# V9.4.0-RC3-v2 · Integración de la red vial real (`rutas_entregables.zip`)

Documento de trabajo para construir `MARL-Transporte de carga pesada_V9_4_0_RC3_Visual_v2.ipynb`
a partir de `MARL-Transporte de carga pesada_V9_4_0_RC3_Visual.ipynb` (RC3 visual, red demo).

## 1. Qué es el proyecto

`MARL-Transporte de carga pesada_V9_4_0_RC3_Visual.ipynb` es el artefacto de tesis (UNI-FIIS, Grupo 8):
un sistema multiagente (MAPPO CTDE, actor 226 / crítico 64 / 17 acciones) que planifica y monitorea
rutas de transporte de carga pesada en el Perú sobre el libro `EYM_V8_FINAL_Costos_Descansos_Peajes_Ajustados.xlsx`
(100 hojas: viajes, entregas, conductor, costos, peajes, descansos, escenarios).

El notebook **lee las hojas del Excel como tablas** (no las modifica) y el motor simula 460 realizaciones
(E73) × 3 vehículos comparando FIJA, HEURISTICA_NOMINAL y MAPPO_BASE226.

Problema: las tablas de **rutas** del Excel son demo/abstractas:

| Hoja Excel (demo) | Filas | Contenido |
|---|---|---|
| `nodo_vial` | 516 | nodos abstractos (ids 900000+, tipos `ABSTRACTO_NO_VALIDADO`, `PUNTO_ENTREGA`) |
| `tramo_vial` | 1 099 | enlaces abstractos (ids 600001+, ~125 km de media) |
| `plan_ruta` | 651 | 500 planes `PLAN_INICIAL_EXPERIMENTAL_RECONSTRUIDO` + variantes (1-6 tramos por plan) |
| `plan_ruta_tramo` | 3 277 | 5,03 tramos por plan |
| `plan_ruta_parada` | 2 556 | paradas de los planes |
| `ruta_candidata` / `ruta_candidata_tramo` | 225 / 450 | alternativas simuladas `SIMULADO_ET3A_NO_VERIFICADO` |

## 2. Qué trae `rutas_entregables.zip` (análisis hecho)

ZIP (25,6 MB) → carpeta `rutas_entregables/` con 6 CSV (UTF-8 con BOM):

| CSV | Filas | Columnas clave |
|---|---|---|
| `version_red.csv` | 1 | `id_red=1`, `RED_VIAL_ORIGINAL_VIAJES_V5`, 18 167 nodos / 33 717 tramos |
| `nodo_vial.csv` | 18 167 | `id_nodo` (ids OSM), `latitud`, `longitud`, `tipo` (interseccion), `id_red=1` |
| `tramo_vial.csv` | 33 717 | `id_tramo` 1..33717, `id_nodo_ini/fin`, `distancia_km`, `tiempo_base_min`, `geometria` GeoJSON, `tipo_via` |
| `plan_ruta.csv` | 5 000 | **10 candidatos por viaje** (500 viajes 200001..200500), `motivo=ALTERNATIVA_CALCULADA_ORDEN_REAL_V5`, `estado=CANDIDATO`, ordenados por `distancia_estimada_km` |
| `plan_ruta_parada.csv` | 19 820 | `id_parada` = ids de la hoja `parada` del Excel (coinciden 100 %) |
| `plan_ruta_tramo.csv` | 3 208 460 | `id_plan`, `id_tramo`, `secuencia` (entrada/salida/costo vacíos) |

Hechos verificados:
- Todos los planes son continuos (0 discontinuidades), `distancia_estimada_km` = suma de tramos y
  `duracion_estimada_min` = suma de `tiempo_base_min` (error máx 0.000000).
- El plan primario de cada viaje es el de menor distancia (= `id_plan` 1, 11, 21, …, 4991); los otros 9
  son rutas alternativas OD reales del mismo viaje.
- Los 500 viajes salen del nodo `4601025043` y llegan a 17 nodos de destino.
- Los tramos usados por algún plan son 10 308 (30,6 % de la red); los planes primarios usan 1 745.
- **Los nodos reales no traen marcas `PUNTO_<id>`** (el motor detecta la entrega al llegar a un nodo
  `codigo_ext = PUNTO_<id_punto>`), así que hay que anclar los 25 receptores a nodos reales.
- Al anclar por cercanía, 6 nodos son compartidos por 2 receptores (8/9, 11/13, 14/15, 16/22, 18/21, 24/25):
  p. ej. los receptores 18 y 21 están en el mismo punto (-5.0925, -80.1625). Por eso el motor debe
  aceptar **varios receptores en un nodo** (`codigo_ext = "PUNTO_18|PUNTO_21"`).

## 3. Diseño de la integración (bloque 02R)

Se inserta **después** de la celda `03B · Exportar todas las hojas a CSV` (que crea `CSV_DIR` con las
100 hojas del Excel en CSV) y **antes** de `Validar datos y relaciones`. El bloque sobrescribe en `CSV_DIR`
las tablas de rutas y remapea las referencias; el Excel queda intacto (su SHA se sigue verificando).

1. **02R.1** Descomprime el ZIP en `ROOT/red_real/`, verifica conteos, unicidad, FKs, continuidad,
   km/duración y los 10 candidatos por viaje. Elige el plan primario por viaje (menor km).
2. **02R.2** Hidrata `plan_ruta_tramo` de los 500 planes primarios (308 580 filas):
   `id_plan_tramo`, `entrada_estimada`/`salida_estimada` acumulando `tiempo_base_min` desde
   `viaje.inicio_viaje_plan`, `costo_estimado = km × 1,05 S/`.
3. **02R.3** Ancla cada receptor a un nodo real **que pertenezca al recorrido de todos los viajes que lo
   sirven** (intersección de vecinos ±2 del nodo más cercano en cada cadena), eligiendo el más cercano.
   Resultado: 25 receptores → 19 nodos (6 compartidos), mediana 112 m, máx 1 197 m, cobertura 100 %.
   Se marcan `codigo_ext = PUNTO_x|PUNTO_y`, `tipo = PUNTO_ENTREGA`; origen `4601025043` → `ORIGEN_REFERENCIAL`.
4. **02R.4** Genera `ruta_candidata` / `ruta_candidata_tramo` sobre el grafo real: para cada tramo usado
   por algún plan (10 308) busca con Dijkstra un desvío ≤10 tramos que no pase por nodos de entrega,
   con ventana `0.60 ≤ t_alt/t_base ≤ 4.00` y `km_alt − km_base ≤ 10 km`. Resultado: **1 847 candidatas**,
   8 797 tramos de desvío (contrato de topología verificado).
5. **02R.5** Escribe en `CSV_DIR`: `tramo_vial` (33 717), `nodo_vial` (18 167), `plan_ruta` (500 primarios,
   `motivo=PLAN_PRIMARIO_RED_REAL_V5`, `estado=PREPARADO_SIMULACION`), `plan_ruta_tramo` (308 580),
   `plan_ruta_parada` (1 982), `version_red`, `ruta_candidata`, `ruta_candidata_tramo` y
   `plan_ruta_alternativa` (4 500 planes no primarios, solo documentación). Remapea
   `realizacion_viaje.id_plan` a los planes primarios, reubica `evento_realizacion.id_tramo` y fija
   `escenario_simulacion.id_red = 1`.
6. **02R.6** Regenera `EYM_Etapa7_4_Eventos_Materializados.csv` (286 eventos E74) sobre los recorridos
   reales: conserva tipo, duración, severidad, aviso y la fracción temporal del viaje; coloca el evento
   en el tramo real que el vehículo ocupa a esa fracción y fija `inicio = llegada_nominal − aviso − 15 min`
   (el aviso llega antes de entrar al tramo). Vacía `etapa78/Tramos_Alternativas_Adicionales.csv`
   (el catálogo E78 demo ya no aplica: `ruta_candidata` es real).
7. **02R.7** Valida con `V8Loader.validate_static()` leyendo de `CSV_DIR` y ejecuta `EYM_DES` sobre
   `8101-R01` con FIJA y HEURISTICA (14/14 entregas).

## 4. Parches a los módulos embebidos (celda 03A)

Están en `scripts/v2_module_patches.py` (`PATCHES`). Resumen:
- `EYM_V8_MDP_Entorno_Prototipo.py` y `EYM_V8_Entorno_Interactivo.py`: `nodos_punto` (nodo → lista de
  receptores) y ARRIVE que admite varios receptores por nodo.
- `EYM_V8_Etapa6_4_Replanificador.py`: `point_node` con todos los receptores, caché `_shortest_cache`
  (el grafo real tiene 18 167 nodos y A04 hace Dijkstra en cada observación), `options_A04` con nodos
  compartidos y **`habilitar_A04 = False`**: el reordenamiento A04 queda enmascarado en la red real.
  Motivo: su planificador solo garantiza topología (`TOPOLOGICA_EXPERIMENTAL_NO_VERIFICADA_FISICAMENTE`);
  sobre la geografía real un reordenamiento multiplica la ruta (medido: 5 612 km frente a 1 768 km y
  10 972 decisiones frente a 1 465 con política aleatoria), lo que alarga los episodios ~7x y puede superar
  el límite de 20 000 decisiones. RC3 ya reportaba 0 reordenamientos A04 ejecutados.
- `diagnostico_734.py`: `_orden_pendiente` con nodos compartidos.
- `EYM_V8_CTDE_Recompensas.py` y `estado_ctde_716.py`: punto pendiente en el nodo siguiente.
- `integracion_714.py`: `EXPECTED_E78_ROUTES = 0` (el catálogo E78 demo de 67 rutas ya no existe).

## 5. Ediciones de celdas existentes

- **Celda 0** (markdown): añadir el párrafo de versión v2 (ver `CELL_EDIT_MARKDOWN_0`).
- **Celda 11** (`Entidades relacionadas…`): dibujar solo los tramos usados por planes (1 745) para que
  el mapa sea legible y el JSON de la figura no crezca.
- **Celda 27** (`Regresión contra etapa 7.29`): se reemplaza por `CELL_27_NEW` (verificación de
  integración real: determinismo de FIJA y entregas completas). La regresión original comparaba contra
  `resultados_sensibilidad_train.csv`, que es de la red demo.
- **Celda 31** (`Experimento 7.40`, función `estimate`): usar `env.nodos_punto` (`CELL_EDIT_31`).

## 6. Cómo construir el notebook v2

Script sugerido: `scripts/build_v2_notebook.py` (nbformat):

1. Cargar `MARL-Transporte de carga pesada_V9_4_0_RC3_Visual.ipynb`.
2. Localizar celdas por título: `03A · Preparar módulos`, `03B · Exportar todas las hojas`,
   `Entidades relacionadas y cobertura`, `Regresión contra etapa 7.29`, `Experimento 7.40`.
3. Celda `03A`: ejecutar su fuente en un namespace con `ROOT=<tmp>`, `SRC=<tmp>/fuente`, `sys`, `base64`,
   `zlib`, `Path` para obtener `MODULES` y `AUX`; aplicar `PATCHES` (cada `old` debe aparecer 1 vez);
   reescribir la celda como:
   ```python
   # @title 03A · Preparar módulos y archivos internos (expandir para auditar)
   # Código recuperado, materializado sin ejecutar los scripts de diagnóstico antiguos.
   # V9.4.0-RC3-v2: nodos compartidos por varios receptores, caché de rutas A04 y catálogo E78 real.
   import base64, zlib
   MODULES = {}
   MODULES['<rel>'] = <repr del texto>
   ...
   AUX = <repr del dict AUX original>
   <el tráiler original: escribir MODULES/AUX en ROOT y añadir rutas a sys.path>
   ```
4. Insertar tras `03B`: markdown `## 02R · Red vial real: rutas finales en el motor`, un markdown corto
   por subbloque y las 5 celdas de `scripts/v2_red_real_cells.load_cells()`.
5. Aplicar `CELL_EDIT_MARKDOWN_0`, `CELL_EDIT_11`, `CELL_EDIT_31` y sustituir la celda 27 por `CELL_27_NEW`.
6. Guardar como `MARL-Transporte de carga pesada_V9_4_0_RC3_Visual_v2.ipynb`.

## 7. Ejecución y aceptación

Ejecutar el notebook completo con `nbclient` desde la raíz del repo (kernel `python3` del `.venv`):
```python
import nbformat
from nbclient import NotebookClient
nb = nbformat.read('MARL-Transporte de carga pesada_V9_4_0_RC3_Visual_v2.ipynb', as_version=4)
NotebookClient(nb, timeout=None, kernel_name='python3', resources={'metadata': {'path': '.'}}).execute()
nbformat.write(nb, 'MARL-Transporte de carga pesada_V9_4_0_RC3_Visual_v2.ipynb')
```
Tiempos medidos: total ≈ 60 min (celda 26 ≈ 7 min, celda 36 ≈ 80 s, celda 40 ≈ 45 min). Ejecutar en
segundo plano con log y avisar del avance.

Criterios de aceptación (todos deben cumplirse en las salidas del notebook):
- 02R: `18,167 nodos · 33,717 tramos · 5,000 planes (500 primarios + 4,500 alternativas OD)`;
  `plan_ruta_tramo primario: 308,580 filas`; `25 receptores → 19 nodos · mediana 112 m · máx 1197 m ·
  nodos compartidos: 6`; `1,847 candidatas`; `286 eventos E74`; validación estática sin incidencias
  bloqueantes con `tramos 33,717 · planes 500`; `8101-R01` FIJA 14/14 2,991.8 km y HEURISTICA 14/14
  2,993.4 km con 18 desvíos.
- Celda 7: `filas_tramo_vial 33717`, `filas_plan_ruta 500`, todas las `referencias_invalidas_*` en 0.
- Celda 25: 12 realizaciones TRAIN / 5 evaluación, contrato 121/64/17, 20 tests OK.
- Celda 27 (nueva): `determinista=True` en la(s) realización(es) verificadas.
- Celda 40: `Comparación RC2 completa. Episodios de evaluación: 15`; `rc_ep` con los 3 métodos
  (`FIJA`, `HEURISTICA_NOMINAL`, `MAPPO_BASE226`) en las 5 realizaciones de evaluación.
- Celdas 42-59: sin errores; el tablero ejecutivo muestra los tres métodos y el ZIP de resultados se
  genera.
- El notebook final debe tener `execution_count` y salidas en todas las celdas de código (sin trazas de error).
