# Tarea para OpenCode · construir el notebook V9.4.0-RC3-v2 con la red vial real

Trabajas en `C:\Users\Franklin\Documents\Github\trabajo-investigacion-ii` (repo git, Windows, bash git-bash).
Lee primero `docs/v2_integracion_rutas_reales.md`: describe el proyecto, el análisis de `rutas_entregables.zip`,
el diseño del bloque 02R, los parches y los criterios de aceptación.

## Material ya preparado (no lo reescribas sin motivo)

- `scripts/v2_red_real_block.py` — código del bloque 02R (probado por Hermes: integra la red real en `CSV_DIR`).
- `scripts/v2_red_real_cells.py` — divide ese bloque en 5 celdas (`load_cells()`).
- `scripts/v2_module_patches.py` — `PATCHES` (parches a los módulos embebidos), `CELL_EDIT_MARKDOWN_0`,
  `CELL_EDIT_11`, `CELL_EDIT_31`, `CELL_27_NEW`.
- Notebook origen: `MARL-Transporte de carga pesada_V9_4_0_RC3_Visual.ipynb`.
- Entorno Python: `.venv/Scripts/python.exe` (pandas, numpy, torch CPU, plotly, nbformat, nbclient, scipy, ipykernel).

## Lo que debes hacer

1. Escribe `scripts/build_v2_notebook.py` (nbformat) que:
   - cargue el notebook origen;
   - localice las celdas por su título (`03A · Preparar módulos`, `03B · Exportar todas las hojas`,
     `Entidades relacionadas y cobertura`, `Regresión contra etapa 7.29`, `Experimento 7.40`);
   - reescriba la celda 03A: ejecuta su fuente en un namespace temporal (`ROOT` y `SRC` en un directorio
     temporal, con `sys`, `base64`, `zlib`, `Path`) para obtener `MODULES` y `AUX`; aplica `PATCHES`
     (cada `old` debe aparecer exactamente 1 vez; si no, falla con mensaje claro); emite la nueva fuente:
     cabecera `# @title 03A · Preparar módulos y archivos internos (expandir para auditar)`, `import base64, zlib`,
     `MODULES = {}` + `MODULES['rel'] = repr(texto)` por módulo, `AUX = repr(dict)`, y el tráiler original
     (escritura de MODULES/AUX en `ROOT` y `sys.path.insert`). Conserva el texto original de `AUX` sin cambios;
   - inserte tras `03B` un markdown `## 02R · Red vial real: rutas finales en el motor` y, para cada una de
     las 5 celdas de `v2_red_real_cells.load_cells()`, un markdown `### <título>` y la celda de código;
   - aplique `CELL_EDIT_MARKDOWN_0` (celda 0), `CELL_EDIT_11` (celda 11), `CELL_EDIT_31` (celda 31) y
     sustituya el código de la celda 27 por `CELL_27_NEW`;
   - guarde `MARL-Transporte de carga pesada_V9_4_0_RC3_Visual_v2.ipynb` (mismo nombre exacto).
2. Ejecuta `scripts/build_v2_notebook.py` y comprueba la estructura del notebook generado:
   - número de celdas, títulos, que las celdas 02R estén entre 03B y `Validar datos y relaciones`,
     que la celda 03A contenga `EXPECTED_E78_ROUTES=0` y `nodos_punto` en los módulos, y que la celda 27
     ya no lea `resultados_sensibilidad_train.csv`.
3. Verificación rápida (sin la celda 40 completa): crea `scripts/run_v2_fast.py` que ejecute en un proceso
   las celdas del notebook v2 hasta la 38 (incluida la celda 40 con presupuesto reducido: `RC_BC_EPOCHS=1`,
   `RC_RL_EPOCHS=1`, `train_selected=train_selected[:1]`, `eval_ids=eval_ids[:2]`) usando el mismo truco de
   `exec` por celdas, en un directorio de trabajo temporal con el Excel y el ZIP copiados. Debe terminar sin
   excepciones. No ejecutes la corrida completa (tarda ~60 min): la hará Hermes con nbclient.
4. Deja el repo limpio: no borres ni modifiques el Excel original ni el ZIP, no hagas commit.
5. Informa al final: archivos creados, celdas insertadas, resultado de la verificación rápida y cualquier
   desviación respecto al documento.

## Criterios de aceptación de la verificación rápida

- `02R.1 OK · 18,167 nodos · 33,717 tramos · 5,000 planes (500 primarios + 4,500 alternativas OD)`
- `02R.3 OK · 25 receptores → 19 nodos · mediana 112 m · máx 1197 m · nodos compartidos: 6`
- `02R.4 OK · 1,847 candidatas sobre 10,308 tramos usados`
- `02R.7 OK · validación estática sin incidencias bloqueantes · tramos 33,717 · planes 500`
- `8101-R01`: FIJA 14/14 (2,991.8 km) y HEURISTICA 14/14 (2,993.4 km, 18 desvíos)
- Celda 7: `filas_tramo_vial 33717`, `filas_plan_ruta 500`, referencias inválidas en 0.
- Celda 25: 12 realizaciones TRAIN / 5 evaluación, contrato 121/64/17, 20 tests OK.
- Celda 40 (presupuesto reducido): termina y produce `rc_ep` con FIJA, HEURISTICA_NOMINAL y MAPPO_BASE226.
