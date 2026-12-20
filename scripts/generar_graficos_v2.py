# -*- coding: utf-8 -*-
"""Genera los PNG de cierre V2 (red vial real) en docs/v2_resultados/.

Lee los CSV de la corrida v2 (eym_v94_rc3_runtime/resultados/.../RC2_cooperativo_*/)
y el notebook v1 ejecutado para la comparacion pareada de regimen.
"""
import io
import json
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "docs" / "v2_resultados"
SALIDA.mkdir(parents=True, exist_ok=True)

TITULO = "V9.4.0-RC3-v2 · red vial real (rutas_entregables.zip)"
DPI = 150

# --- Localizar la corrida v2 mas reciente con episodios.csv + ppo.csv ---
base = RAIZ / "eym_v94_rc3_runtime" / "resultados"
candidatos = [
    p.parent
    for p in base.rglob("episodios.csv")
    if (p.parent / "ppo.csv").exists()
]
assert candidatos, "No se encontro ninguna corrida v2 con episodios.csv y ppo.csv"
CORRIDA = max(candidatos, key=lambda p: p.stat().st_mtime)
print(f"Corrida v2: {CORRIDA}")

episodios = pd.read_csv(CORRIDA / "episodios.csv")
resumen = pd.read_csv(CORRIDA / "resumen.csv")
ppo = pd.read_csv(CORRIDA / "ppo.csv")
imitacion = pd.read_csv(CORRIDA / "imitacion.csv")

METODOS = ["FIJA", "HEURISTICA_NOMINAL", "MAPPO_BASE226"]
NOMBRES = {
    "FIJA": "FIJA",
    "HEURISTICA_NOMINAL": "Heurística",
    "MAPPO_BASE226": "MAPPO mejorado",
}
COLORES = {"FIJA": "#64748b", "HEURISTICA_NOMINAL": "#C68A32", "MAPPO_BASE226": "#087F75"}

escenarios = sorted(episodios["realizacion"].unique())


def guardar(fig, nombre):
    ruta = SALIDA / nombre
    fig.savefig(ruta, dpi=DPI, bbox_inches="tight")
    plt.close(fig)
    print(f"  {ruta} ({ruta.stat().st_size} bytes)")


# ---------------------------------------------------------------- 01
def grafico_01_cumplimiento():
    piv = episodios.pivot_table(
        index="realizacion", columns="metodo", values="cumplidas", aggfunc="sum"
    ).reindex(escenarios)[METODOS]
    x = np.arange(len(piv.index))
    ancho = 0.26
    fig, ax = plt.subplots(figsize=(10, 5.5))
    for j, m in enumerate(METODOS):
        vals = piv[m].to_numpy(dtype=float)
        ax.bar(x + (j - 1) * ancho, vals, ancho, label=NOMBRES[m], color=COLORES[m])
        for xi, v in zip(x + (j - 1) * ancho, vals):
            ax.text(xi, v + 0.08, f"{v:.0f}", ha="center", va="bottom", fontsize=8)
    ax.set_xticks(x)
    ax.set_xticklabels([e.replace("E73-", "") for e in piv.index])
    ax.set_xlabel("Escenario de evaluación")
    ax.set_ylabel("Entregas cumplidas")
    ax.set_title(f"{TITULO}\nCumplimiento por escenario y método")
    ax.legend(title="Método")
    ax.set_ylim(0, piv.max().max() * 1.15)
    ax.grid(axis="y", alpha=0.3)
    guardar(fig, "01_cumplimiento_escenarios.png")


# ---------------------------------------------------------------- 02
KPIS = [
    ("cumplidas", "Compromisos cumplidos", 1),
    ("atrasadas", "Guías atrasadas", 1),
    ("atraso_h", "Atraso acumulado (h)", 2),
    ("costo", "Costo directo (S/)", 0),
    ("km", "Kilómetros", 0),
    ("duracion_h", "Duración (h)", 2),
    ("cola_cruzada_min", "Cola FCFS cruzada (min)", 2),
    ("excesos_jornada", "Excesos de jornada", 1),
]


def grafico_02_metricas():
    fig, axes = plt.subplots(2, 4, figsize=(14, 8))
    axes = axes.ravel()
    for ax, (col, titulo, dec) in zip(axes, KPIS):
        vals = resumen.set_index("metodo").loc[METODOS, col]
        y = np.arange(len(METODOS))
        ax.barh(y, vals, color=[COLORES[m] for m in METODOS], height=0.6)
        ax.set_yticks(y)
        ax.set_yticklabels([NOMBRES[m] for m in METODOS], fontsize=9)
        ax.set_title(titulo, fontsize=10)
        ax.invert_yaxis()
        for yi, v in zip(y, vals):
            ax.text(v, yi, f" {v:,.{dec}f}", va="center", fontsize=8)
        ax.grid(axis="x", alpha=0.3)
    fig.suptitle(f"{TITULO}\nKPI agregados v2 por método", fontsize=12)
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    guardar(fig, "02_metricas_agregadas.png")


# ---------------------------------------------------------------- 03
BC_PRECISION = float(imitacion["accuracy"].iloc[-1])


def grafico_03_acciones():
    agg = episodios.groupby("metodo")["A03"].sum().reindex(METODOS)
    fig, ax = plt.subplots(figsize=(8, 5))
    x = np.arange(len(METODOS))
    barras = ax.bar(x, agg.values, color=[COLORES[m] for m in METODOS], width=0.55)
    for b, m in zip(barras, METODOS):
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.6,
                f"{int(b.get_height())}", ha="center", fontsize=11, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels([NOMBRES[m] for m in METODOS])
    ax.set_ylabel("Cambios de ruta A03 (total)")
    ax.set_title(f"{TITULO}\nDecisiones adaptativas ejecutadas")
    ax.set_ylim(0, agg.max() * 1.25)
    ax.grid(axis="y", alpha=0.3)
    ax.text(0.99, 0.95,
            f"Precisión de imitación (BC, última época): {BC_PRECISION*100:.2f} %",
            transform=ax.transAxes, ha="right", va="top",
            bbox=dict(boxstyle="round", facecolor="#eef2f7", edgecolor="#94a3b8"))
    guardar(fig, "03_decisiones_acciones.png")


# ---------------------------------------------------------------- 04
def grafico_04_entrenamiento():
    ppo_ep = (ppo.groupby(["metodo", "epoca"], as_index=False)["reward_media"]
                .mean().sort_values(["metodo", "epoca"]))
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.8))
    for m in METODOS:
        sub = ppo_ep[ppo_ep.metodo == m]
        if sub.empty:
            continue
        ax1.plot(sub["epoca"], sub["reward_media"], marker="o",
                 color=COLORES.get(m, "#333"), label=NOMBRES.get(m, m))
    ax1.set_xlabel("Época")
    ax1.set_ylabel("Recompensa media")
    ax1.set_title("Recompensa por época (PPO)")
    ax1.legend(fontsize=8)
    ax1.grid(alpha=0.3)

    im = imitacion.sort_values("epoch")
    ax2.plot(im["epoch"], im["loss"], marker="o", color="#087F75", label="Pérdida BC")
    ax2b = ax2.twinx()
    ax2b.plot(im["epoch"], im["accuracy"] * 100, marker="s", color="#C68A32",
              label="Precisión BC (%)")
    ax2.set_xlabel("Época de imitación")
    ax2.set_ylabel("Pérdida (log-loss)", color="#087F75")
    ax2b.set_ylabel("Precisión BC (%)", color="#C68A32")
    ax2.set_title("Aprendizaje por imitación (BC)")
    ax2.grid(alpha=0.3)
    h1, l1 = ax2.get_legend_handles_labels()
    h2, l2 = ax2b.get_legend_handles_labels()
    ax2.legend(h1 + h2, l1 + l2, fontsize=8, loc="center right")
    fig.suptitle(f"{TITULO}\nCurva de entrenamiento", fontsize=12)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    guardar(fig, "04_curva_entrenamiento.png")


# ---------------------------------------------------------------- 05
def tabla_html_celda(nb_path, fragmento):
    """Devuelve la primera tabla HTML de la celda cuyo fuente contiene fragmento."""
    nb = json.loads(Path(nb_path).read_text(encoding="utf-8"))
    for c in nb["cells"]:
        src = "".join(c.get("source", []))
        if fragmento not in src:
            continue
        for o in c.get("outputs", []):
            html = o.get("data", {}).get("text/html")
            if not html:
                continue
            html = "".join(html) if isinstance(html, list) else html
            tabs = pd.read_html(io.StringIO(html), flavor="lxml")
            if tabs:
                return tabs[0]
    return None


def kpis_desde_tabla_delta(tabla):
    """Extrae Base (FIJA) y MAPPO de la tabla Referencia/Indicador/Base/MAPPO."""
    out = {}
    for _, r in tabla.iterrows():
        ref = str(r.get("Referencia", ""))
        ind = str(r.get("Indicador", ""))
        if ref not in ("FIJA", "Heurística"):
            continue
        clave = {
            "Compromisos cumplidos": "cumplidas",
            "Guías atrasadas": "atrasadas",
            "Atraso acumulado": "atraso_h",
            "Cola FCFS cruzada": "cola_cruzada_min",
            "Costo directo parcial": "costo",
        }.get(ind)
        if clave:
            out.setdefault(ref, {})[clave] = float(r["Base"])
    # MAPPO: tomar de cualquier fila (el valor es el mismo en todas)
    fila_m = tabla[tabla.get("Indicador") == "Compromisos cumplidos"]
    if len(fila_m):
        r = fila_m.iloc[0]
        out.setdefault("MAPPO", {})["cumplidas"] = float(r["MAPPO"])
    for _, r in tabla.iterrows():
        ind = str(r.get("Indicador", ""))
        clave = {
            "Guías atrasadas": "atrasadas",
            "Atraso acumulado": "atraso_h",
            "Cola FCFS cruzada": "cola_cruzada_min",
            "Costo directo parcial": "costo",
        }.get(ind)
        if clave:
            out.setdefault("MAPPO", {})[clave] = float(r["MAPPO"])
    return out


def grafico_05_v1_vs_v2():
    nb_v1 = RAIZ / "MARL-Transporte de carga pesada_V9_4_0_RC3_Visual.ipynb"
    nb_v2 = RAIZ / "MARL-Transporte de carga pesada_V9_4_0_RC3_Visual_v2.ipynb"

    t1 = tabla_html_celda(nb_v1, "Cuánto mejora o empeora frente a FIJA")
    t2 = tabla_html_celda(nb_v2, "Cuánto mejora o empeora frente a FIJA")
    assert t1 is not None and t2 is not None, "No se encontraron las tablas de mejora"

    k1 = kpis_desde_tabla_delta(t1)
    k2 = kpis_desde_tabla_delta(t2)
    v2res = resumen.set_index("metodo")
    # Completar v2 desde resumen.csv (mas preciso que la tabla redondeada)
    k2["FIJA"] = {
        "cumplidas": float(v2res.loc["FIJA", "cumplidas"]),
        "atrasadas": float(v2res.loc["FIJA", "atrasadas"]),
        "atraso_h": float(v2res.loc["FIJA", "atraso_h"]),
        "cola_cruzada_min": float(v2res.loc["FIJA", "cola_cruzada_min"]),
        "costo": float(v2res.loc["FIJA", "costo"]),
    }
    k2["MAPPO"] = {
        "cumplidas": float(v2res.loc["MAPPO_BASE226", "cumplidas"]),
        "atrasadas": float(v2res.loc["MAPPO_BASE226", "atrasadas"]),
        "atraso_h": float(v2res.loc["MAPPO_BASE226", "atraso_h"]),
        "cola_cruzada_min": float(v2res.loc["MAPPO_BASE226", "cola_cruzada_min"]),
        "costo": float(v2res.loc["MAPPO_BASE226", "costo"]),
    }

    paneles = [
        ("cumplidas", "Compromisos cumplidos"),
        ("atrasadas", "Guías atrasadas"),
        ("atraso_h", "Atraso acumulado (h)"),
        ("costo", "Costo directo (S/)"),
        ("cola_cruzada_min", "Cola FCFS cruzada (min)"),
    ]
    fig, axes = plt.subplots(1, len(paneles), figsize=(16, 4.2))
    etiquetas = ["FIJA · v1", "FIJA · v2", "MAPPO · v1", "MAPPO · v2"]
    colores_b = ["#94a3b8", "#64748b", "#5eead4", "#087F75"]
    for ax, (kpi, titulo) in zip(axes, paneles):
        vals = [k1["FIJA"][kpi], k2["FIJA"][kpi], k1["MAPPO"][kpi], k2["MAPPO"][kpi]]
        ax.bar(range(4), vals, color=colores_b, width=0.65)
        for i, v in enumerate(vals):
            ax.text(i, v, f"{v:,.1f}", ha="center", va="bottom", fontsize=7,
                    rotation=90)
        ax.set_xticks(range(4))
        ax.set_xticklabels(etiquetas, fontsize=7, rotation=20, ha="right")
        ax.set_title(titulo, fontsize=9)
        ax.grid(axis="y", alpha=0.3)
    fig.suptitle(
        "V9.4.0-RC3 · v1 (red demo, 516 nodos) vs v2 (red real OSM, 18 167 nodos)\n"
        "Redes distintas: comparación de régimen, no de magnitud",
        fontsize=11,
    )
    fig.tight_layout(rect=[0, 0, 1, 0.88])
    guardar(fig, "05_v1_vs_v2.png")


if __name__ == "__main__":
    grafico_01_cumplimiento()
    grafico_02_metricas()
    grafico_03_acciones()
    grafico_04_entrenamiento()
    grafico_05_v1_vs_v2()
    print("Listo.")
