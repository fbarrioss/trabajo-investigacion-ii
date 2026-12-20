#!/usr/bin/env python3
# scripts/build_v2_notebook.py
#
# Construye MARL-Transporte de carga pesada_V9_4_0_RC3_Visual_v2.ipynb a partir del
# notebook origen MARL-Transporte de carga pesada_V9_4_0_RC3_Visual.ipynb, siguiendo
# docs/v2_opencode_task.md al pie de la letra:
#
#   * reescribe la celda 03A (módulos embebidos + PATCHES de v2_module_patches.py);
#   * inserta tras 03B el bloque 02R (5 celdas de v2_red_real_cells.load_cells());
#   * aplica CELL_EDIT_MARKDOWN_0, CELL_EDIT_11, CELL_EDIT_31 y sustituye la celda 27
#     por CELL_27_NEW;
#   * guarda como MARL-Transporte de carga pesada_V9_4_0_RC3_Visual_v2.ipynb.
#
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
if str(REPO / 'scripts') not in sys.path:
    sys.path.insert(0, str(REPO / 'scripts'))

import nbformat  # noqa: E402 (entorno .venv)
from v2_red_real_cells import load_cells, MENU_TITLE, MENU_CODE  # noqa: E402
from v2_module_patches import (  # noqa: E402
    PATCHES,
    CELL_EDIT_MARKDOWN_0,
    CELL_EDIT_11,
    CELL_EDIT_31,
    CELL_EDIT_39,
    CELL_EDIT_11B,
    CELL_EDIT_740_TITLE,
    CELL_27_NEW,
)

ORIG_NAME = 'MARL-Transporte de carga pesada_V9_4_0_RC3_Visual.ipynb'
OUT_NAME = 'MARL-Transporte de carga pesada_V9_4_0_RC3_Visual_v2.ipynb'

T03A = '03A · Preparar módulos'
T03B = '03B · Exportar todas las hojas'
TENT = 'Entidades relacionadas y cobertura'
TREG = 'Regresión contra etapa 7.29'
TEXP = 'Experimento 7.40'
TVAL = 'Validar datos y relaciones'


def cell_src(c):
    s = c.get('source', '')
    return ''.join(s) if isinstance(s, list) else s


def set_source(c, text):
    c['source'] = text.splitlines(keepends=True)


def find_one(nb, pred, what):
    idx = [i for i, c in enumerate(nb.cells) if pred(c)]
    if len(idx) != 1:
        raise SystemExit(
            f'ERROR: se esperaba exactamente 1 celda para "{what}", se encontraron {idx}'
        )
    return idx[0]


def apply_edit(cells, i, old, new, what):
    s = cell_src(cells[i])
    if s.count(old) != 1:
        raise SystemExit(
            f'ERROR: {what}: el patrón a reemplazar aparece {s.count(old)} veces en la celda {i} (se requiere 1)'
        )
    set_source(cells[i], s.replace(old, new, 1))


def build():
    orig = REPO / ORIG_NAME
    out = REPO / OUT_NAME
    if not orig.exists():
        raise SystemExit(f'ERROR: no se encuentra el notebook origen: {orig}')

    nb = nbformat.read(orig, as_version=4)

    # --- localizar celdas por título --------------------------------------
    i03a = find_one(nb, lambda c: c.cell_type == 'code' and T03A in cell_src(c), T03A)
    i03b = find_one(nb, lambda c: c.cell_type == 'code' and T03B in cell_src(c), T03B)
    ient = find_one(nb, lambda c: c.cell_type == 'code' and TENT in cell_src(c), TENT)
    ireg = find_one(nb, lambda c: c.cell_type == 'code' and TREG in cell_src(c), TREG)
    def es_experimento_740(c):
        if c.cell_type != 'code':
            return False
        return any(l.strip().startswith('"""Experimento 7.40') for l in cell_src(c).splitlines())
    iexp = find_one(nb, es_experimento_740, TEXP)
    ival = find_one(nb, lambda c: c.cell_type == 'code' and TVAL in cell_src(c), TVAL)

    # --- reescribir celda 03A ---------------------------------------------
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        srcd = root / 'EYM_Etapa7_26' / 'fuente_726'
        srcd.mkdir(parents=True)
        ns = {
            'ROOT': root,
            'SRC': srcd,
            'sys': sys,
            'base64': __import__('base64'),
            'zlib': __import__('zlib'),
            'Path': Path,
            '__builtins__': __builtins__,
        }
        exec(compile(cell_src(nb.cells[i03a]), '<celda 03A>', 'exec'), ns)
        modules = ns['MODULES']
        aux = ns['AUX']

        for rel, reps in PATCHES.items():
            if rel not in modules:
                raise SystemExit(f'ERROR: módulo embebido ausente para parchear: {rel}')
            text = modules[rel]
            for old, new in reps:
                n = text.count(old)
                if n != 1:
                    raise SystemExit(
                        f'ERROR: parche de {rel}: el patrón {old!r} aparece {n} veces '
                        f'(se requiere exactamente 1)'
                    )
                text = text.replace(old, new)
            modules[rel] = text

        lineas = [
            '# @title 03A · Preparar módulos y archivos internos (expandir para auditar)',
            '# Código recuperado, materializado sin ejecutar los scripts de diagnóstico antiguos.',
            '# V9.4.0-RC3-v2: nodos compartidos por varios receptores, caché de rutas A04 y catálogo E78 real.',
            'import base64, zlib',
            'MODULES = {}',
        ]
        for rel, texto in modules.items():
            lineas.append(f"MODULES[{rel!r}] = {texto!r}")
        lineas.append('')
        lineas.append('AUX = ' + repr(aux))
        lineas.append('')

        orig_lines = cell_src(nb.cells[i03a]).splitlines(keepends=False)
        k = next(
            (i for i, l in enumerate(orig_lines)
             if l.startswith('for rel, contenido in MODULES.items():')), None
        )
        if k is None:
            raise SystemExit('ERROR: no se encontró el tráiler original de la celda 03A')
        lineas.extend(orig_lines[k:])
        set_source(nb.cells[i03a], '\n'.join(lineas) + '\n')

    # --- ediciones de celdas existentes (índices originales) -------------
    apply_edit(nb.cells, 0, CELL_EDIT_MARKDOWN_0[0], CELL_EDIT_MARKDOWN_0[1],
               'CELL_EDIT_MARKDOWN_0 (celda 0)')
    apply_edit(nb.cells, ient, CELL_EDIT_11[0], CELL_EDIT_11[1],
               f'CELL_EDIT_11 (celda {ient} · {TENT})')
    apply_edit(nb.cells, iexp, CELL_EDIT_31[0], CELL_EDIT_31[1],
               f'CELL_EDIT_31 (celda {iexp} · {TEXP})')
    apply_edit(nb.cells, iexp, CELL_EDIT_740_TITLE[0], CELL_EDIT_740_TITLE[1],
               f'CELL_EDIT_740_TITLE (celda {iexp} · {TEXP})')
    set_source(nb.cells[ireg], CELL_27_NEW.rstrip('\n') + '\n')
    ictrl = find_one(nb, lambda c: c.cell_type == 'code' and 'Escenarios y controles del entorno' in cell_src(c), 'controles')
    apply_edit(nb.cells, ictrl, CELL_EDIT_39[0], CELL_EDIT_39[1], 'CELL_EDIT_39 (controles)')
    imap = find_one(nb, lambda c: c.cell_type == 'code' and 'Red vial modelada' in cell_src(c), 'mapa red vial')
    apply_edit(nb.cells, imap, CELL_EDIT_11B[0], CELL_EDIT_11B[1], 'CELL_EDIT_11B (mapa red vial)')

    # --- insertar bloque 02R justo tras 03B --------------------------------
    titulos, codigos = load_cells()
    bloque = [
        nbformat.v4.new_markdown_cell('## 02R · Red vial real: rutas finales en el motor')
    ]
    for k, (titulo, codigo) in enumerate(zip(titulos, codigos)):
        if k == 4:  # antes de 02R.7 va el resumen del menú de alternativas OD
            bloque.append(nbformat.v4.new_markdown_cell(f'### {MENU_TITLE}'))
            bloque.append(nbformat.v4.new_code_cell(MENU_CODE))
        bloque.append(nbformat.v4.new_markdown_cell(f'### {titulo}'))
        bloque.append(nbformat.v4.new_code_cell(f'# @title {titulo}\n' + codigo))

    nuevas = []
    for i, c in enumerate(nb.cells):
        nuevas.append(c)
        if i == i03b:
            nuevas.extend(bloque)
    nb.cells = nuevas

    nbformat.write(nb, out)
    return out


def verificar(out):
    nb = nbformat.read(out, as_version=4)
    c03a = find_one(nb, lambda c: c.cell_type == 'code' and '03A · Preparar módulos' in cell_src(c), '03A')
    c03b = find_one(nb, lambda c: c.cell_type == 'code' and '03B · Exportar todas las hojas' in cell_src(c), '03B')
    cval = find_one(nb, lambda c: c.cell_type == 'code' and 'Validar datos y relaciones' in cell_src(c), 'Validar')
    c27 = find_one(nb, lambda c: c.cell_type == 'code' and cell_src(c).startswith('# @title Verificación de integración'), 'celda 27 nueva')

    src03a = cell_src(nb.cells[c03a])
    src27 = cell_src(nb.cells[c27])

    # índices del bloque 02R insertado (entre 03B y Validar)
    idx02r = [i for i, c in enumerate(nb.cells)
              if c03b < i < cval and ('02R · Red vial real' in cell_src(c) or c.cell_type == 'code')]
    print(f'Total de celdas: {len(nb.cells)}  (origen 60 + 13 insertadas = 73 esperadas)')
    print(f'  03A en índice {c03a} | 03B en índice {c03b} | Validar en índice {cval}')
    print(f'  Celdas del bloque 02R entre 03B y Validar: {idx02r[0]}..{idx02r[-1]}  (contadas: {len(idx02r)})')
    print(f'  03A contiene EXPECTED_E78_ROUTES=0: {"EXPECTED_E78_ROUTES=0" in src03a}')
    print(f'  03A contiene nodos_punto en módulos: {"nodos_punto" in src03a}')
    lee_demo = "read_csv(ROOT/'resultados_sensibilidad_train.csv')" in src27
    print('  Celda 27 (nueva) no lee el CSV de la regresión demo: ' + str(not lee_demo))
    print(f'  Celda 27 fuente es CELL_27_NEW: {src27.strip() == CELL_27_NEW.strip()}')
    print('Notebook v2 escrito en:', out)


def main():
    out = build()
    verificar(out)


if __name__ == '__main__':
    main()
