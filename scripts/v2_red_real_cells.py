"""Bloque 02R de la versión V9.4.0-RC3-v2: integración de rutas_entregables.zip.

Genera un módulo Python con:
  CELLS   -> lista de (tipo, titulo, codigo) con las celdas que se insertan tras "03B Exportar hojas a CSV"
  PATCHES -> reemplazos exactos (old, new) que se aplican al texto de los MODULES embebidos en la celda 03A
  CELL_EDITS -> reemplazos exactos para celdas existentes del notebook RC3

Este archivo se mantiene como fuente única: scripts/build_v2_notebook.py lo importa.
"""
from pathlib import Path

_BLOCK = Path(__file__).with_name('v2_red_real_block.py')

def _split_blocks(text: str):
    marks = ['# ---------- 02R.1', '# ---------- 02R.3', '# ---------- 02R.4', '# ---------- 02R.5', '# ---------- 02R.7']
    idx = [text.index(m) for m in marks] + [len(text)]
    parts = [text[idx[i]:idx[i+1]].rstrip() + '\n' for i in range(len(marks))]
    parts[0] = text[:idx[0]] + parts[0]   # el preámbulo (imports y referencias demo) va en la primera celda
    lineas = parts[0].split('\n')
    if lineas and lineas[0].startswith('# @title'):
        lineas = lineas[1:]
        while lineas and lineas[0].startswith('#'):
            lineas = lineas[1:]
    parts[0] = '\n'.join(lineas).lstrip('\n')
    return parts

def load_cells():
    text = _BLOCK.read_text(encoding='utf-8')
    parts = _split_blocks(text)
    titles = ['02R.1-2 · Descompresión, verificación e hidratación de la red real',
              '02R.3 · Anclaje de los 25 receptores a nodos reales del recorrido',
              '02R.4 · Catálogo de alternativas (ruta_candidata) sobre el grafo real',
              '02R.5-6 · Tablas reales, remapeo de referencias y eventos E74 sobre la red real',
              '02R.7 · Verificación del motor con la red real']
    return titles, parts

MENU_TITLE = '02R.5b · Menú de alternativas OD entregadas (10 candidatos por viaje)'
MENU_CODE = Path(__file__).with_name('v2_red_real_menu.py').read_text(encoding='utf-8')


if __name__ == '__main__':
    titles, parts = load_cells()
    for t, p in zip(titles, parts):
        print(len(p), t)
