#!/usr/bin/env python3
"""Valida el notebook V9.4.0-RC3-v2 ejecutado: salidas, sin errores y criterios de aceptación."""
import sys, re
from pathlib import Path
import nbformat

REPO = Path(__file__).resolve().parents[1]
NB = REPO / 'MARL-Transporte de carga pesada_V9_4_0_RC3_Visual_v2.ipynb'


def output_text(cell):
    parts = []
    for o in cell.get('outputs', []):
        if o.output_type == 'stream':
            parts.append(o.get('text', ''))
        elif o.output_type in ('execute_result', 'display_data'):
            d = o.get('data', {})
            parts.append(d.get('text/plain', '') if isinstance(d.get('text/plain', ''), str) else ''.join(d.get('text/plain', [])))
    return '\n'.join(parts)


def main():
    nb = nbformat.read(NB, as_version=4)
    cells = nb.cells
    code = [(i, c) for i, c in enumerate(cells) if c.cell_type == 'code']
    ok = True

    def check(cond, msg):
        nonlocal ok
        print(('  OK   ' if cond else '  FALLA') + ' · ' + msg)
        ok = ok and bool(cond)

    print(f'Celdas totales: {len(cells)} · celdas de código: {len(code)}')
    sin_salida = [i for i, c in code if c.execution_count is None or not c.outputs]
    errores = [i for i, c in code if any(o.output_type == 'error' for o in c.get('outputs', []))]
    check(not sin_salida, f'todas las celdas de código tienen execution_count y salidas (faltan: {sin_salida})')
    check(not errores, f'sin celdas con salida de error (con error: {errores})')

    texto = '\n'.join(output_text(c) for _, c in code)
    esperados = {
        '02R.1': '18,167 nodos · 33,717 tramos · 5,000 planes (500 primarios + 4,500 alternativas OD)',
        '02R.2': 'plan_ruta_tramo primario: 308,580 filas',
        '02R.3': '25 receptores → 19 nodos · mediana 112 m · máx 1197 m · nodos compartidos: 6',
        '02R.4': '1,847 candidatas sobre 10,308 tramos usados',
        '02R.6': '286 eventos E74 reubicados',
        '02R.7': 'validación estática sin incidencias bloqueantes · tramos 33,717 · planes 500',
        '02R.7b': 'realización 8101-R01 ejecutada completa sobre la red real',
        'validación': "'filas_tramo_vial': 33717",
        'plan_ruta': "'filas_plan_ruta': 500",
        'RC1': 'Comparación RC2 completa. Episodios de evaluación: 15',
    }
    for k, v in esperados.items():
        check(v in texto, f'criterio {k}: {v!r}')

    # verificación de integración real (celda 38) y determinismo
    ver = [output_text(c) for i, c in code if 'Verificación de integración con la red real' in c.source]
    check(bool(ver) and 'True' in ver[0], 'celda de verificación de integración real con determinista=True')
    check(any('Integración real verificada' in output_text(c) for _, c in code), 'mensaje de integración real verificada')

    # resultados: los tres métodos en las 5 realizaciones de evaluación (tabla 04C y tablero)
    res = [output_text(c) for _, c in code if 'Escenarios, concentración de la mejora' in c.source]
    bloque = '\n'.join(res)
    for m in ('FIJA', 'Heurística', 'MAPPO mejorado'):
        check(m in bloque, f'resultados incluyen el método {m}')
    check(all(f'TRAIN-0{n}' in bloque for n in (13, 14, 15, 16, 17)), 'resultados incluyen las 5 realizaciones de evaluación')
    # tablero ejecutivo (celda 54) con figura plotly
    tab = [c for _, c in code if 'Tablero ejecutivo' in c.source]
    check(bool(tab) and any('plotly' in str(o.get('data', {}).keys()) for o in tab[0].get('outputs', [])),
          'tablero ejecutivo con figura plotly')
    print('\nRESULTADO GLOBAL:', 'VALIDADO' if ok else 'CON FALLAS')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
