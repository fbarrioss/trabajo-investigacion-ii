#!/usr/bin/env python3
"""Ejecuta el notebook V9.4.0-RC3-v2 completo con nbclient y guarda las salidas en el mismo archivo.

Uso:  .venv/Scripts/python.exe scripts/execute_v2_notebook.py
"""
import sys, time
from pathlib import Path
import nbformat
from nbclient import NotebookClient
from nbclient.exceptions import CellExecutionError

REPO = Path(__file__).resolve().parents[1]
NB = REPO / 'MARL-Transporte de carga pesada_V9_4_0_RC3_Visual_v2.ipynb'
LOG = REPO / 'scripts' / 'execute_v2_notebook.log'


def log(msg):
    line = f'[{time.strftime("%H:%M:%S")}] {msg}'
    print(line, flush=True)
    with LOG.open('a', encoding='utf-8') as f:
        f.write(line + '\n')


def main():
    LOG.write_text('', encoding='utf-8')
    nb = nbformat.read(NB, as_version=4)
    for c in nb.cells:
        if c.cell_type == 'code':
            c.outputs = []
            c.execution_count = None
    t0 = time.time()
    state = {'t': time.time()}

    def on_start(cell=None, cell_index=None, **kw):
        state['t'] = time.time()
        src = cell.source if cell is not None else ''
        first = (src.split('\n')[0] if src else '')[:80]
        log(f'INICIO celda {cell_index}: {first}')

    def on_done(cell=None, cell_index=None, **kw):
        log(f'  fin celda {cell_index} en {time.time()-state["t"]:.1f}s')

    def on_error(cell=None, cell_index=None, **kw):
        src = cell.source if cell is not None else ''
        log(f'  ERROR en celda {cell_index}: {src[:200]!r}')

    client = NotebookClient(
        nb, timeout=None, kernel_name='python3',
        resources={'metadata': {'path': str(REPO)}},
        record_timing=True, on_cell_start=on_start, on_cell_complete=on_done, on_cell_error=on_error,
    )
    try:
        client.execute()
    except CellExecutionError as e:
        nbformat.write(nb, NB)
        log('FALLO: ' + str(e)[-2000:])
        return 1
    nbformat.write(nb, NB)
    log(f'OK: notebook ejecutado en {time.time()-t0:.0f}s')
    return 0


if __name__ == '__main__':
    sys.exit(main())
