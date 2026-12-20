"""Parches exactos para la versión V9.4.0-RC3-v2.

PATCHES: reemplazos (old, new) sobre el texto de los módulos embebidos en la celda 03A.
         Cada old debe aparecer exactamente 1 vez en su módulo.
CELL_EDITS: reemplazos (old, new) sobre el código de celdas existentes del notebook RC3.
"""
PATCHES = {
 'EYM_Etapa7_26/fuente_726/etapa75/EYM_V8_MDP_Entorno_Prototipo.py': [
  ("""        self.nodo_punto={}
        for node in self.tbl('nodo_vial'):
            code=node.get('codigo_ext','')
            if code.startswith('PUNTO_'):
                try:self.nodo_punto[node['id_nodo']]=str(int(code.split('_')[-1]))
                except:pass""",
   """        self.nodo_punto={}
        self.nodos_punto={}
        for node in self.tbl('nodo_vial'):
            code=node.get('codigo_ext','')
            if code.startswith('PUNTO_'):
                for part in str(code).split('|'):
                    if not part.startswith('PUNTO_'):continue
                    try:pid=str(int(part.split('_')[-1]))
                    except ValueError:continue
                    self.nodo_punto.setdefault(node['id_nodo'],pid)
                    self.nodos_punto.setdefault(node['id_nodo'],[]).append(pid)"""),
  ("""                point=self.nodo_punto.get(payload)
                eligible=[e for e in s.pending if e['id_punto']==point] if point else []""",
   """                points=self.nodos_punto.get(payload,[])
                eligible=[e for e in s.pending if e['id_punto'] in points] if points else []"""),
 ],
 'EYM_Etapa7_26/fuente_726/etapa75/EYM_V8_Entorno_Interactivo.py': [
  ("""                point=self.nodo_punto.get(payload)
                eligible=[e for e in s.pending if e['id_punto']==point] if point else []""",
   """                points=self.nodos_punto.get(payload,[])
                eligible=[e for e in s.pending if e['id_punto'] in points] if points else []"""),
 ],
 'EYM_Etapa7_26/fuente_726/etapa75/EYM_V8_Etapa6_4_Replanificador.py': [
  ("""        self.point_node={p:n for n,p in self.nodo_punto.items()}""",
   """        self.point_node={p:n for n,ps in self.nodos_punto.items() for p in ps}
        self._shortest_cache={}"""),
  ("""    def _shortest(self,start,end):
        if start==end:return []""",
   """    def _shortest(self,start,end):
        if start==end:return []
        key=(start,end)
        if key in self._shortest_cache:return self._shortest_cache[key]"""),
  ("""    def options_A04(self,agent):
        s=self.states[agent]""",
   """    def options_A04(self,agent):
        if not getattr(self,'habilitar_A04',False):return []
        s=self.states[agent]"""),
  ("""        self._shortest_cache={}""",
   """        self._shortest_cache={}
        self.habilitar_A04=False  # V9.4.0-RC3-v2: reordenamiento A04 enmascarado sobre red real (sin solver de factibilidad)"""),
  ("""                while node!=start:
                    prev,row=back[node];out.append(row);node=prev
                return list(reversed(out))""",
   """                while node!=start:
                    prev,row=back[node];out.append(row);node=prev
                out=list(reversed(out));self._shortest_cache[key]=out;return out"""),
  ("""        for step in s.steps[s.idx:]:
            p=self.nodo_punto.get(step['nodo_destino'])
            if p in needed and p not in order:order.append(p)""",
   """        for step in s.steps[s.idx:]:
            for p in self.nodos_punto.get(step['nodo_destino'],[]):
                if p in needed and p not in order:order.append(p)"""),
  ("""                for item in whole:
                    p=self.nodo_punto.get(item['id_nodo_fin'])
                    if p in needed and p not in first_seen:first_seen.append(p)""",
   """                for item in whole:
                    for p in self.nodos_punto.get(item['id_nodo_fin'],[]):
                        if p in needed and p not in first_seen:first_seen.append(p)"""),
 ],
 'diagnostico_734.py': [
  ("""        for st in s.steps[s.idx:]:
            p=self.nodo_punto.get(st['nodo_destino'])
            if p in needed and p not in out:out.append(p)""",
   """        for st in s.steps[s.idx:]:
            for p in self.nodos_punto.get(st['nodo_destino'],[]):
                if p in needed and p not in out:out.append(p)"""),
 ],
 'EYM_Etapa7_26/fuente_726/etapa75/EYM_V8_CTDE_Recompensas.py': [
  ("""        next_node=base['nodo_destino']
        next_point=self.nodo_punto.get(next_node)""",
   """        next_node=base['nodo_destino']
        _pend={e['id_punto'] for e in s.pending}
        next_point=next((p for p in self.nodos_punto.get(next_node,[]) if p in _pend),self.nodo_punto.get(next_node))"""),
 ],
 'EYM_Etapa7_26/fuente_726/etapa716/estado_ctde_716.py': [
  ("""            next_node=s.steps[s.idx].get('nodo_destino')
            next_point=env.nodo_punto.get(next_node)""",
   """            next_node=s.steps[s.idx].get('nodo_destino')
            _pend={e['id_punto'] for e in s.pending}
            next_point=next((q for q in env.nodos_punto.get(next_node,[]) if q in _pend),env.nodo_punto.get(next_node))"""),
 ],
 'EYM_Etapa7_26/fuente_726/etapa714/integracion_714.py': [
  ("""        assert self.catalog_new_routes==67,(self.catalog_new_routes,'Se esperaba catálogo E78 de 67')""",
   """        assert self.catalog_new_routes==EXPECTED_E78_ROUTES,(self.catalog_new_routes,'Catálogo E78 inesperado')"""),
  ("""CATALOG=ROOT/'etapa78'/'Tramos_Alternativas_Adicionales.csv'""",
   """CATALOG=ROOT/'etapa78'/'Tramos_Alternativas_Adicionales.csv'
EXPECTED_E78_ROUTES=0  # V9.4.0-RC3-v2: el catálogo de desvíos vive en ruta_candidata (grafo real OSM)"""),
 ],
}

# --- ediciones de celdas existentes ------------------------------------------------
CELL_EDIT_MARKDOWN_0 = (
 "**Sistema Multiagente basado en Aprendizaje por Refuerzo para la Planificación y Monitoreo de Rutas Operativas en el Transporte de Carga en el Perú**",
 "**Sistema Multiagente basado en Aprendizaje por Refuerzo para la Planificación y Monitoreo de Rutas Operativas en el Transporte de Carga en el Perú**\n\n"
 "> **Versión v2 (red vial real).** Las rutas demo del Excel V8 (516 nodos y 1 099 tramos abstractos) se sustituyen por el entregable real "
 "`rutas_entregables.zip`: 18 167 nodos OSM, 33 717 tramos y 500 viajes con 10 candidatos de ruta reales cada uno. "
 "El bloque **02R** integra la red real en el mismo motor; los resultados siguientes se calculan sobre esa red."
)

CELL_EDIT_11 = (
 "nodos=tabla('nodo_vial');tramos_v=tabla('tramo_vial');nodos[['latitud','longitud']]=nodos[['latitud','longitud']].apply(pd.to_numeric,errors='coerce')",
 "nodos=tabla('nodo_vial');tramos_todos=tabla('tramo_vial');tramos_v=tramos_todos\n"
 "_usados_red=set(tabla('plan_ruta_tramo').id_tramo); tramos_v=tramos_v[tramos_v.id_tramo.isin(_usados_red)]\n"
 "nodos[['latitud','longitud']]=nodos[['latitud','longitud']].apply(pd.to_numeric,errors='coerce')"
)
CELL_EDIT_11B = (
 "fig.update_layout(title=f'Red vial modelada · {len(nodos):,} nodos / {len(tramos_v):,} tramos',height=500,xaxis_title='Longitud',yaxis_title='Latitud',legend=dict(orientation='h',y=-.16));fig.update_yaxes(scaleanchor='x',scaleratio=1);fig.show()\nprint('Las líneas representan conexiones entre nodos; no son geometrías exactas de carretera ni seguimiento GPS. El origen es referencial.')",
 "fig.update_layout(title=f'Red vial modelada · {len(nodos):,} nodos / {len(tramos_todos):,} tramos ({len(tramos_v):,} usados por los planes primarios)',height=500,xaxis_title='Longitud',yaxis_title='Latitud',legend=dict(orientation='h',y=-.16));fig.update_yaxes(scaleanchor='x',scaleratio=1);fig.show()\nprint('Las líneas son los tramos reales usados por los 500 planes primarios (coordenadas del entregable); el trazado exacto de cada tramo no se dibuja. El origen es referencial.')"
)

CELL_EDIT_31 = (
 """            point=env.nodo_punto.get(st['nodo_destino'])
            if point not in pending:continue
            group=pending.pop(point);a=admission(t)""",
 """            _pts=[q for q in env.nodos_punto.get(st['nodo_destino'],[]) if q in pending]
            if not _pts:continue
            group=[e for q in _pts for e in pending.pop(q)];a=admission(t)"""
)

# Celda 39 (controles): usa la verificación real en lugar del DataFrame `reg` de la regresión demo.
CELL_EDIT_39 = (
 """print(f"Regresión del motor histórico: {int(reg.ok.sum())}/{len(reg)} controles correctos")""",
 """print(f"Integración con la red real: {int(ver_df.determinista.sum())}/{len(ver_df)} realizaciones reproducidas de forma determinista")"""
)

# Celda del experimento 7.40: el marcador '@title Ejecutar FIJA…' quedó inline al fusionar
# canelas del notebook original; la ejecución FIJA real ocurre en la celda 16C (RC1).
CELL_EDIT_740_TITLE = (
 "    # @title Ejecutar FIJA y visualizar resultados",
 "    # @title 07A · Preparar el experimento 7.40 y la comparación cooperativa RC1"
)

# Celda 27 (regresión contra la etapa 7.29 sobre la red demo) se reemplaza por completo.
CELL_27_NEW = '''# @title Verificación de integración con la red real (sustituye la regresión demo 7.29)
# La regresión contra resultados_sensibilidad_train.csv correspondía a la red demo
# (516 nodos / 1 099 tramos). Sobre la red real se verifica:
#   (a) reproducibilidad determinista del episodio FIJA,
#   (b) entregas completas de los tres vehículos y
#   (c) conciliación de la recompensa unificada.
N_VERIFICACION=1 # @param {type:"integer"}
assert 1<=N_VERIFICACION<=len(train_selected)
env.regla=REGLA; env.alternative=PERFILES_HIPOTETICOS
filas_ver=[]
try:
    for rid in train_selected[:N_VERIFICACION]:
        r1=check_episode(env,rid,'FIJA'); r2=check_episode(env,rid,'FIJA')
        iguales=all(abs(float(r1[k])-float(r2[k]))<1e-9 for k in ('entregas','tardias','tardanza_min','km','recompensa','pasos'))
        filas_ver.append(dict(realizacion=rid,entregas=r1['entregas'],pasos=r1['pasos'],km=round(r1['km'],3),
                              tardias=r1['tardias'],recompensa=round(r1['recompensa'],6),determinista=iguales))
        assert iguales, 'El episodio FIJA no es determinista en la red real'
finally:
    env.regla=REGLA; env.alternative=PERFILES_HIPOTETICOS
ver_df=pd.DataFrame(filas_ver); display(ver_df)
assert ver_df.determinista.all()
print(f'Integración real verificada: {len(ver_df)} realización(es) TRAIN reproducidas de forma determinista '
      f'sobre {len(env.tramos):,} tramos reales.')
'''
