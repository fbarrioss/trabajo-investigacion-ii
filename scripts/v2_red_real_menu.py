# @title 02R.5b · Menú de alternativas OD entregadas (10 candidatos por viaje)
# El entregable trae 10 rutas reales por viaje (1 primaria + 9 alternativas OD). La primaria
# (menor distancia) es la que simula el motor; las 9 restantes quedan documentadas en
# plan_ruta_alternativa y se resumen aquí (dispersión de km/tiempo).
_alt_menu = pd.read_csv(CSV_DIR/'plan_ruta_alternativa.csv', encoding='utf-8-sig', dtype=str, keep_default_na=False)
_prim_menu = pd.read_csv(CSV_DIR/'plan_ruta.csv', encoding='utf-8-sig', dtype=str, keep_default_na=False)
for _df in (_alt_menu, _prim_menu):
    _df['km'] = pd.to_numeric(_df.distancia_estimada_km); _df['mn'] = pd.to_numeric(_df.duracion_estimada_min)
_pm = _prim_menu.set_index('id_viaje')[['km','mn']]
_am = _alt_menu.merge(_pm, left_on='id_viaje', right_index=True, suffixes=('','_prim'))
_g = _am.groupby('id_viaje').agg(alternativas=('id_plan','size'), km_min=('km','min'), km_max=('km','max'),
                                 min_min=('mn','min'), min_max=('mn','max'))
_g['km_primaria'] = _pm.km; _g['min_primaria'] = _pm.mn
_g['spread_km_pct'] = 100*(_g.km_max/_g.km_primaria-1); _g['spread_min_pct'] = 100*(_g.min_max/_g.min_primaria-1)
resumen_menu = pd.DataFrame([
    ('Viajes con menú de 10 candidatos', len(_g)),
    ('Alternativas OD documentadas', len(_am)),
    ('Dispersión mediana de km (máx. alternativa vs primaria)', f'{_g.spread_km_pct.median():.2f} %'),
    ('Dispersión mediana de tiempo', f'{_g.spread_min_pct.median():.2f} %'),
    ('Dispersión máxima de km / tiempo', f'{_g.spread_km_pct.max():.1f} % / {_g.spread_min_pct.max():.1f} %'),
    ('Alternativas más rápidas que la primaria (nominal)', f'{int((_am.mn < _am.mn_prim).sum())} de {len(_am)}'),
    ('Alternativas más cortas que la primaria (nominal)', f'{int((_am.km < _am.km_prim).sum())} de {len(_am)}'),
], columns=['Indicador','Valor'])
display(resumen_menu)
display(_g[['alternativas','km_primaria','km_min','km_max','spread_km_pct','min_primaria','min_min','min_max','spread_min_pct']].describe().round(2).T)
print('El motor simula la ruta primaria (menor distancia) y ofrece desvíos locales A03 de ruta_candidata; '
      'las 9 alternativas OD quedan como menú documentado y no reordenan el itinerario (A04 enmascarado).')
