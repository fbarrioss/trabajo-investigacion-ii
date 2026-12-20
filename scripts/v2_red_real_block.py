# @title 02R · Red vial real: integrar rutas_entregables.zip y retirar la red demo
# Sustituye las tablas de rutas demo del Excel V8 (516 nodos, 1,099 tramos, 651 planes)
# por el entregable real (18,167 nodos OSM, 33,717 tramos, 500 viajes x 10 candidatos).
# El Excel no se modifica: se sobrescriben los CSV derivados en CSV_DIR que alimentan al motor.
import zipfile, heapq, math
from collections import defaultdict, Counter

# --- referencias demo que se necesitan antes de sobrescribir CSV_DIR ---
demo_pl = pd.read_csv(CSV_DIR/'plan_ruta.csv', encoding='utf-8-sig', dtype=str, keep_default_na=False)
demo_pt = pd.read_csv(CSV_DIR/'plan_ruta_tramo.csv', encoding='utf-8-sig', dtype=str, keep_default_na=False)
demo_tv = pd.read_csv(CSV_DIR/'tramo_vial.csv', encoding='utf-8-sig', dtype=str, keep_default_na=False)
demo_rv = pd.read_csv(CSV_DIR/'realizacion_viaje.csv', encoding='utf-8-sig', dtype=str, keep_default_na=False)
viaje_csv = pd.read_csv(CSV_DIR/'viaje.csv', encoding='utf-8-sig', dtype=str, keep_default_na=False)
demo_tiempo = dict(zip(demo_tv.id_tramo, demo_tv.tiempo_base_min.astype(float)))
demo_H_plan = {int(k): sum(demo_tiempo[t] for t in v.id_tramo)
               for k, v in demo_pt[demo_pt.id_plan.isin(demo_pl.id_plan)].groupby('id_plan')}
demo_plan_de_viaje = dict(zip(demo_rv.id_viaje.astype(int), demo_rv.id_plan.astype(int)))
def _parse_dt(x):
    try: return parse_dt(x)
    except Exception: return None
demo_salida = {}
for r in viaje_csv.itertuples():
    dt = _parse_dt(r.inicio_viaje_plan)
    if dt is not None: demo_salida[int(r.id_viaje)] = dt.hour*60 + dt.minute + dt.second/60 - 480

ZIP_RUTAS = Path.cwd()/'rutas_entregables.zip'
if not ZIP_RUTAS.exists():
    from google.colab import files
    subidos = files.upload()
    cand = [Path(p) for p in subidos if p.lower().endswith('.zip')]
    assert len(cand)==1, 'Subir únicamente rutas_entregables.zip'
    ZIP_RUTAS = cand[0]
assert ZIP_RUTAS.exists(), 'Falta rutas_entregables.zip en el directorio de trabajo'
RED_DIR = ROOT/'red_real'; RED_DIR.mkdir(parents=True, exist_ok=True)

# ---------- 02R.1 Descomprimir y verificar el entregable ----------
MIEMBROS = ['nodo_vial.csv','tramo_vial.csv','plan_ruta.csv','plan_ruta_parada.csv','plan_ruta_tramo.csv','version_red.csv']
with zipfile.ZipFile(ZIP_RUTAS) as z:
    nombres = set(z.namelist())
    for m in MIEMBROS:
        assert f'rutas_entregables/{m}' in nombres, f'Falta {m} en el ZIP'
        z.extract(f'rutas_entregables/{m}', RED_DIR)
RD = RED_DIR/'rutas_entregables'
nv = pd.read_csv(RD/'nodo_vial.csv', encoding='utf-8-sig', dtype=str, keep_default_na=False)
tv = pd.read_csv(RD/'tramo_vial.csv', encoding='utf-8-sig', dtype=str, keep_default_na=False)
pl = pd.read_csv(RD/'plan_ruta.csv', encoding='utf-8-sig', dtype=str, keep_default_na=False)
pp = pd.read_csv(RD/'plan_ruta_parada.csv', encoding='utf-8-sig', dtype=str, keep_default_na=False)
pt = pd.read_csv(RD/'plan_ruta_tramo.csv', encoding='utf-8-sig', usecols=['id_plan','id_tramo','secuencia'],
                 dtype={'id_plan':'int32','id_tramo':'int32','secuencia':'int32'})
vr = pd.read_csv(RD/'version_red.csv', encoding='utf-8-sig', dtype=str, keep_default_na=False)

assert len(nv)==int(vr.total_nodos.iloc[0]) and len(tv)==int(vr.total_tramos.iloc[0])
assert nv.id_nodo.is_unique and tv.id_tramo.is_unique and pl.id_plan.is_unique
assert pt.id_plan.isin(pl.id_plan.astype(int)).all() and pt.id_tramo.isin(tv.id_tramo.astype(int)).all()
assert pp.id_plan.astype(int).isin(pl.id_plan.astype(int)).all()
ini = dict(zip(tv.id_tramo.astype(int), tv.id_nodo_ini)); fin = dict(zip(tv.id_tramo.astype(int), tv.id_nodo_fin))
tkm = dict(zip(tv.id_tramo.astype(int), tv.distancia_km.astype(float)))
ttm = dict(zip(tv.id_tramo.astype(int), tv.tiempo_base_min.astype(float)))
seqs = {int(k): v for k, v in pt.sort_values(['id_plan','secuencia']).groupby('id_plan').id_tramo.apply(list).items()}
saltos = sum(1 for s in seqs.values() for a,b in zip(s, s[1:]) if fin[a]!=ini[b])
assert saltos==0, f'Planes discontinuos: {saltos}'
km_plan = {k: sum(tkm[t] for t in v) for k,v in seqs.items()}
min_plan = {k: sum(ttm[t] for t in v) for k,v in seqs.items()}
dif_km = max(abs(km_plan[int(r.id_plan)]-float(r.distancia_estimada_km)) for r in pl.itertuples())
dif_min = max(abs(min_plan[int(r.id_plan)]-float(r.duracion_estimada_min)) for r in pl.itertuples())
assert dif_km<1e-3 and dif_min<1e-3, (dif_km, dif_min)
assert (pl.groupby('id_viaje').size()==10).all(), 'Se esperan 10 candidatos por viaje'

# Plan primario por viaje = menor distancia estimada (el entregable ya los ordena así).
pl['_km'] = pl.distancia_estimada_km.astype(float)
prim = pl.sort_values(['id_viaje','_km','id_plan'], kind='mergesort').groupby('id_viaje', sort=True).head(1).copy()
prim_ids = set(prim.id_plan.astype(int))
plan_de_viaje = dict(zip(prim.id_viaje.astype(int), prim.id_plan.astype(int)))
viaje_de_plan = {v:k for k,v in plan_de_viaje.items()}
assert len(prim)==500 and len(prim_ids)==500
alt = pl[~pl.id_plan.astype(int).isin(prim_ids)].copy()
alt['id_plan_primario'] = alt.id_viaje.astype(int).map(plan_de_viaje).astype(str)
print(f'02R.1 OK · {len(nv):,} nodos · {len(tv):,} tramos · {len(pl):,} planes ({len(prim)} primarios + {len(alt):,} alternativas OD)')
print(f'        km plan vs suma de tramos: máx {dif_km:.6f} km · duración: máx {dif_min:.6f} min · discontinuidades: {saltos}')

# ---------- 02R.2 Hidratación temporal de los planes primarios ----------
salida_dt = {int(r.id_viaje): _parse_dt(r.inicio_viaje_plan) for r in viaje_csv.itertuples()}
veh_de_viaje = dict(zip(viaje_csv.id_viaje.astype(int), viaje_csv.id_vehiculo))
hid = pt[pt.id_plan.isin(prim_ids)].sort_values(['id_plan','secuencia'], kind='mergesort').copy()
hid['distancia_km'] = hid.id_tramo.map(tkm); hid['tiempo_base_min'] = hid.id_tramo.map(ttm)
hid['acum_min'] = hid.groupby('id_plan', sort=False).tiempo_base_min.cumsum()
hid['entrada_min'] = hid.acum_min - hid.tiempo_base_min
hid['costo_estimado'] = (hid.distancia_km*1.05).round(4)
t0 = pd.to_datetime(hid.id_plan.map(lambda p: salida_dt.get(viaje_de_plan[p])))
hid['entrada_estimada'] = (t0 + pd.to_timedelta(hid.entrada_min, unit='min')).dt.strftime('%Y-%m-%d %H:%M:%S')
hid['salida_estimada'] = (t0 + pd.to_timedelta(hid.acum_min, unit='min')).dt.strftime('%Y-%m-%d %H:%M:%S')
hid['id_plan_tramo'] = np.arange(1, len(hid)+1)
assert hid[['entrada_estimada','salida_estimada']].notna().all().all()
n_tramos_prim = hid.groupby('id_plan').size().to_dict()
print(f'02R.2 OK · plan_ruta_tramo primario: {len(hid):,} filas · {len(n_tramos_prim)} planes · tramos/plan mediana {int(np.median(list(n_tramos_prim.values())))}')

# ---------- 02R.3 Anclaje de los 25 receptores a nodos reales del recorrido ----------
pe = pd.read_csv(CSV_DIR/'punto_entrega.csv', encoding='utf-8-sig', dtype=str, keep_default_na=False)
parada = pd.read_csv(CSV_DIR/'parada.csv', encoding='utf-8-sig', dtype=str, keep_default_na=False)
entrega = pd.read_csv(CSV_DIR/'entrega.csv', encoding='utf-8-sig', dtype=str, keep_default_na=False)
asign = pd.read_csv(CSV_DIR/'asignacion.csv', encoding='utf-8-sig', dtype=str, keep_default_na=False)
p2 = parada[['id_parada','id_entrega']].merge(entrega[['id_entrega','id_punto']], on='id_entrega', how='left', validate='one_to_one')
par2punto = dict(zip(p2.id_parada.astype(int), p2.id_punto.astype(int)))
ent2 = entrega.merge(asign[['id_asignacion','id_viaje']], on='id_asignacion', how='left', validate='many_to_one')
trips_de_punto = ent2.groupby('id_punto').id_viaje.apply(lambda s: sorted(set(s.astype(int)))).to_dict()
coord = {int(r.id_punto): (float(r.latitud), float(r.longitud)) for r in pe.itertuples()}
nlat = dict(zip(nv.id_nodo.astype(int), nv.latitud.astype(float))); nlon = dict(zip(nv.id_nodo.astype(int), nv.longitud.astype(float)))
R = 6371.0088
def _hav(a,b,c,d):
    p=np.radians; dlat=p(c-a); dlon=p(d-b)
    return 2*R*np.arcsin(np.sqrt(np.sin(dlat/2)**2+np.cos(p(a))*np.cos(p(c))*np.sin(dlon/2)**2))
chain_de_plan = {p: [ini[s[0]]] + [fin[t] for t in s] for p,s in seqs.items() if p in prim_ids}
ancla = {}
for pid, (la0, lo0) in coord.items():
    comunes = None
    for trip in trips_de_punto.get(str(pid), []):
        plan = plan_de_viaje.get(trip)
        if plan is None: continue
        chain = chain_de_plan[plan]
        d = _hav(la0, lo0, np.array([nlat[int(n)] for n in chain]), np.array([nlon[int(n)] for n in chain]))
        j = int(np.argmin(d)); loc = set(chain[max(0,j-2):min(len(chain),j+3)])
        comunes = loc if comunes is None else (comunes & loc)
    assert comunes, f'Receptor {pid} sin nodo común en sus recorridos'
    best = min(comunes, key=lambda n: _hav(la0, lo0, nlat[int(n)], nlon[int(n)]))
    ancla[pid] = (best, round(float(_hav(la0, lo0, nlat[int(best)], nlon[int(best)])*1000), 1))
nodos_punto = defaultdict(list)
for pid, (n, _) in ancla.items(): nodos_punto[n].append(pid)
for n in nodos_punto: nodos_punto[n].sort()
sin_cob = 0
for pid, (n, _) in ancla.items():
    for trip in trips_de_punto.get(str(pid), []):
        if n not in chain_de_plan.get(plan_de_viaje.get(trip), []): sin_cob += 1
assert sin_cob==0, f'Anclajes fuera de recorrido: {sin_cob}'
tabla_ancla = pd.DataFrame([(p, n, d, '|'.join(f'PUNTO_{q}' for q in nodos_punto[n])) for p,(n,d) in sorted(ancla.items())],
                           columns=['id_punto','id_nodo','distancia_m','codigo_ext'])
tabla_ancla.to_csv(OUTPUT/'anclaje_receptores_red_real.csv', index=False)
print(f'02R.3 OK · 25 receptores → {len(nodos_punto)} nodos · mediana {tabla_ancla.distancia_m.median():.0f} m · máx {tabla_ancla.distancia_m.max():.0f} m · nodos compartidos: {sum(len(v)>1 for v in nodos_punto.values())}')

# ---------- 02R.4 Catálogo ruta_candidata / ruta_candidata_tramo sobre el grafo real ----------
graph = defaultdict(list)
for r in tv.itertuples():
    graph[r.id_nodo_ini].append((r.id_nodo_fin, r.id_tramo, float(r.tiempo_base_min), float(r.distancia_km)))
for lst in graph.values(): lst.sort(key=lambda z:(z[2], z[1]))
punto_nodos = {str(n) for n in nodos_punto}
def desvio(src, dst, prohibido, max_edges=10):
    pq=[(0.0,src,())]; visto=set()
    while pq:
        cost, nodo, camino = heapq.heappop(pq)
        if nodo==dst: return camino
        if nodo in visto or len(camino)>=max_edges: continue
        visto.add(nodo)
        for fin_, tid, tm, km in graph.get(nodo, []):
            if tid==prohibido or fin_ in visto or (fin_ in punto_nodos and fin_!=dst): continue
            heapq.heappush(pq, (cost+tm, fin_, camino+(tid,)))
    return ()
usados = sorted({t for s in seqs.values() for t in s})
tmap = tv.set_index('id_tramo')
cand, pasos, rechazos = [], [], Counter()
for tid in usados:
    b = tmap.loc[str(tid)]
    src, dst = b.id_nodo_ini, b.id_nodo_fin
    bt, bk = float(b.tiempo_base_min), float(b.distancia_km)
    camino = desvio(src, dst, str(tid))
    if not camino: rechazos['sin_camino']+=1; continue
    tm = sum(float(tmap.loc[x].tiempo_base_min) for x in camino); km = sum(float(tmap.loc[x].distancia_km) for x in camino)
    if not (0.60 <= tm/bt <= 4.00 and (km-bk) <= 10.0): rechazos['fuera_de_ventana']+=1; continue
    cid = f'RED1-ALT-{tid}'
    cand.append({'id_candidata':cid,'id_tramo_base':str(tid),'id_red':'1','km_base':round(bk,5),'km_alternativa':round(km,5),
                 'min_base':round(bt,5),'min_alternativa':round(tm,5),'topologia_ok':'1','restricciones_fisicas_verificadas':'0',
                 'uso_autorizado':'SOLO_SIMULACION','procedencia':'GRAFO_RED_REAL_V5'})
    for i, x in enumerate(camino, 1): pasos.append({'id_candidata':cid,'secuencia':str(i),'id_tramo':str(x)})
cat = pd.DataFrame(cand); cat_steps = pd.DataFrame(pasos)
malos = 0
for c in cat.itertuples():
    s = cat_steps[cat_steps.id_candidata==c.id_candidata].sort_values('secuencia', key=lambda x: x.astype(int)).id_tramo.tolist()
    b = tmap.loc[str(c.id_tramo_base)]
    if ini[int(s[0])]!=b.id_nodo_ini or fin[int(s[-1])]!=b.id_nodo_fin: malos+=1; continue
    if any(fin[int(x)]!=ini[int(y)] for x,y in zip(s, s[1:])): malos+=1
assert malos==0, f'Catálogo incompatible con el motor: {malos}'
print(f'02R.4 OK · {len(cat):,} candidatas sobre {len(usados):,} tramos usados · {len(cat_steps):,} tramos de desvío · rechazos {dict(rechazos)}')

# ---------- 02R.5 Escribir las tablas reales en CSV_DIR y remapear referencias ----------
def _escribir(nombre, df, cols=None):
    cols = cols or list(df.columns)
    df[cols].to_csv(CSV_DIR/f'{nombre}.csv', index=False, encoding='utf-8-sig')
    return len(df)

nv_out = nv.copy()
nv_out['codigo_ext'] = [ '|'.join(f'PUNTO_{q}' for q in nodos_punto[n]) if n in nodos_punto
                        else ('ORIGEN_V5' if n=='4601025043' else c)
                        for n, c in zip(nv_out.id_nodo, nv_out.codigo_ext) ]
nv_out['tipo'] = [ 'PUNTO_ENTREGA' if n in nodos_punto else ('ORIGEN_REFERENCIAL' if n=='4601025043' else 'interseccion') for n in nv_out.id_nodo ]
nv_out['id_red'] = '1'; nv_out['procedencia_v8'] = 'RED_REAL_OSM'
COL_TV = ['id_tramo','id_red','id_nodo_ini','id_nodo_fin','codigo_ext','nombre','tipo_via','distancia_km','velocidad_base',
          'tiempo_base_min','carriles','superficie','pendiente_pct','peso_max_kg','alto_max_m','ancho_max_m','riesgo_vial','geometria','fuente']
pl_out = prim.drop(columns=['_km']).copy()
pl_out['motivo'] = 'PLAN_PRIMARIO_RED_REAL_V5'; pl_out['estado'] = 'PREPARADO_SIMULACION'
pl_out['costo_estimado'] = (pl_out.distancia_estimada_km.astype(float)*1.05).round(4)
COL_PL = ['id_plan','id_viaje','version','fecha_creacion','motivo','id_evento_origen','estado','distancia_estimada_km','duracion_estimada_min','costo_estimado']
res = {}
res['tramo_vial'] = _escribir('tramo_vial', tv, COL_TV)
res['nodo_vial'] = _escribir('nodo_vial', nv_out)
res['plan_ruta'] = _escribir('plan_ruta', pl_out, COL_PL)
res['plan_ruta_tramo'] = _escribir('plan_ruta_tramo', hid, ['id_plan_tramo','id_plan','id_tramo','secuencia','entrada_estimada','salida_estimada','costo_estimado'])
res['plan_ruta_parada'] = _escribir('plan_ruta_parada', pp[pp.id_plan.astype(int).isin(prim_ids)])
res['version_red'] = _escribir('version_red', vr)
res['ruta_candidata'] = _escribir('ruta_candidata', cat)
res['ruta_candidata_tramo'] = _escribir('ruta_candidata_tramo', cat_steps)
res['plan_ruta_alternativa'] = _escribir('plan_ruta_alternativa', alt[['id_plan','id_viaje','id_plan_primario','distancia_estimada_km','duracion_estimada_min','version','fecha_creacion','motivo','estado']])

rv = pd.read_csv(CSV_DIR/'realizacion_viaje.csv', encoding='utf-8-sig', dtype=str, keep_default_na=False)
sin_plan = 0
for i, row in rv.iterrows():
    nuevo = plan_de_viaje.get(int(float(row.id_viaje)))
    if nuevo is None: sin_plan += 1; continue
    rv.at[i,'id_plan'] = str(nuevo); rv.at[i,'version_plan'] = '1'; rv.at[i,'n_tramos'] = str(int(n_tramos_prim.get(nuevo, 0)))
assert sin_plan==0
rv.to_csv(CSV_DIR/'realizacion_viaje.csv', index=False, encoding='utf-8-sig')

# hoja evento_realizacion del Excel: se reubica el tramo en el recorrido real del viaje de su realización
ev = pd.read_csv(CSV_DIR/'evento_realizacion.csv', encoding='utf-8-sig', dtype=str, keep_default_na=False)
rv_demo = demo_rv[['id_realizacion','id_viaje']].drop_duplicates()
viaje_de_realizacion = dict(zip(rv_demo.id_realizacion, rv_demo.id_viaje.astype(int)))
for i, row in ev.iterrows():
    trip = viaje_de_realizacion.get(row.id_realizacion); plan = plan_de_viaje.get(trip)
    if plan is None: continue
    s = seqs[plan]; total = max(min_plan[plan], 1.0)
    frac = min(0.999, max(0.0, float(row.inicio_real_simulado_min or 0)/total))
    ev.at[i,'id_tramo'] = str(s[int(frac*len(s))])
ev.to_csv(CSV_DIR/'evento_realizacion.csv', index=False, encoding='utf-8-sig')

esc = pd.read_csv(CSV_DIR/'escenario_simulacion.csv', encoding='utf-8-sig', dtype=str, keep_default_na=False)
esc['id_red'] = '1'
esc.to_csv(CSV_DIR/'escenario_simulacion.csv', index=False, encoding='utf-8-sig')
print('02R.5 OK · tablas reales escritas en CSV_DIR:', {k:f'{v:,}' for k,v in res.items()})
print(f'        realizacion_viaje remapeada a {rv.id_plan.nunique()} planes primarios · evento_realizacion reubicado')

# ---------- 02R.6 Eventos materializados E74 sobre los recorridos reales ----------
e74 = pd.read_csv(SRC/'EYM_Etapa7_4_Eventos_Materializados.csv', encoding='utf-8-sig', dtype=str, keep_default_na=False)
for i, row in e74.iterrows():
    trip = int(float(row.id_viaje_afectado)); plan = plan_de_viaje[trip]; s = seqs[plan]
    H_demo = demo_H_plan.get(demo_plan_de_viaje.get(trip)); sal_demo = demo_salida.get(trip, 0.0)
    f = 0.0 if not H_demo else min(0.999, max(0.0, (float(row.inicio_min_desde_08)-sal_demo)/max(H_demo,1.0)))
    cum = np.concatenate([[0.0], np.cumsum([ttm[t] for t in s])])
    k = int(np.searchsorted(cum, f*cum[-1], side='right')-1); k = max(0, min(len(s)-1, k))
    sal = salida_dt.get(trip)
    salida_min = (sal.hour*60+sal.minute+sal.second/60-480) if sal is not None else 0.0
    retardo = float(row.retardo_aviso_min); dur = float(row.duracion_min)
    t_enter = salida_min + cum[k]
    inicio = max(0.0, t_enter - retardo - 15.0)
    notif = min(inicio + retardo, max(inicio, t_enter - 1.0))
    e74.at[i,'id_plan_base'] = str(plan); e74.at[i,'id_tramo'] = str(s[k]); e74.at[i,'secuencia_tramo'] = str(k+1)
    e74.at[i,'nodo_inicio'] = str(ini[s[k]]); e74.at[i,'nodo_fin'] = str(fin[s[k]])
    e74.at[i,'inicio_min_desde_08'] = f'{inicio:.3f}'; e74.at[i,'fin_min_desde_08'] = f'{inicio+dur:.3f}'
    e74.at[i,'notificado_min_desde_08'] = f'{notif:.3f}'; e74.at[i,'id_vehiculo'] = str(veh_de_viaje.get(trip, ''))
e74.to_csv(SRC/'EYM_Etapa7_4_Eventos_Materializados.csv', index=False, encoding='utf-8-sig')
pd.DataFrame(columns=['id_candidata','id_tramo_base','secuencia','id_tramo','nodo_origen','nodo_destino','distancia_km','tiempo_base_min']).to_csv(
    SRC/'etapa78'/'Tramos_Alternativas_Adicionales.csv', index=False, encoding='utf-8-sig')
print(f'02R.6 OK · {len(e74)} eventos E74 reubicados en los recorridos reales · catálogo E78 vacío (ruta_candidata ya es real)')

# ---------- 02R.7 Verificación con el motor (lectura desde CSV_DIR) ----------
def _read_csv_v8(self, name):
    if name not in self.sheet_paths: raise KeyError(name)
    with (CSV_DIR/(name+'.csv')).open(encoding='utf-8-sig', newline='') as f: return list(csv.DictReader(f))
V8Reader.read = _read_csv_v8
loader_red = V8Loader(SRC/NOMBRE_EXCEL)
metrics_red, issues_red = loader_red.validate_static()
bloqueantes = [x for x in issues_red if x.get('bloqueante')]
loader_red.close()
assert not bloqueantes, f'Validación estática con la red real: {bloqueantes[:2]}'
assert metrics_red['filas_tramo_vial']==len(tv) and metrics_red['filas_plan_ruta']==len(prim)
print(f'02R.7 OK · validación estática sin incidencias bloqueantes · tramos {metrics_red["filas_tramo_vial"]:,} · planes {metrics_red["filas_plan_ruta"]:,}')
from EYM_V8_MDP_Entorno_Prototipo import EYM_DES
_eng = EYM_DES(SRC/NOMBRE_EXCEL)
_prueba = {}
for _m in ('FIJA','HEURISTICA'):
    _r = _eng.run(realization='8101-R01', method=_m)
    _prueba[_m] = _r
    print(f'   {_m:11s} entregas {_r["entregas_completadas"]}/{_r["entregas_planificadas"]} · {_r["distancia_km_total"]:,.1f} km · desvíos A03 {_r["desvios_elegidos"]}')
assert all(x['entregas_completadas']==x['entregas_planificadas'] for x in _prueba.values()), 'La red real no completa las entregas en 8101-R01'
_eng.close()
print('02R.7b OK · realización 8101-R01 ejecutada completa sobre la red real (FIJA y HEURISTICA)')
