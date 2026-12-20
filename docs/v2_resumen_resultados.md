# Cierre V2 — Resumen de resultados (red vial real)

Corrida: `eym_v94_rc3_runtime/resultados/fb2b10335c28edaa/RC2_cooperativo_16d232e19564_20261220T184930647848/` (o el directorio `RC2_cooperativo_*` más reciente de esa carpeta; las métricas son idénticas entre corridas por determinismo)
(seed 42, escenarios de evaluación `E73-TRAIN-013`…`E73-TRAIN-017`, red OSM real de `rutas_entregables.zip`: 18 167 nodos / 33 717 tramos).
Gráficos asociados en `docs/v2_resultados/`.

## 1. Resultados v2 — tabla agregada por método

Suma sobre los 5 escenarios de evaluación (desde `episodios.csv` / `resumen.csv`):

| Indicador | FIJA | Heurística nominal | MAPPO mejorado |
|---|---:|---:|---:|
| Guías planificadas | 51 | 51 | 51 |
| Entregas realizadas | 51 | 51 | 51 |
| Compromisos cumplidos | 50 | 50 | 50 |
| Guías atrasadas | 1 | 1 | 1 |
| Atraso acumulado (h) | 14.00 | 14.00 | 14.00 |
| Costo directo parcial (S/) | 10 836.69 | 10 840.79 | 10 836.69 |
| Kilómetros | 9 253.99 | 9 257.89 | 9 253.99 |
| Duración acumulada (h) | 430.59 | 430.58 | 430.59 |
| Cola total (min) | 112.77 | 112.82 | 112.77 |
| Cola FCFS cruzada (min) | 112.77 | 112.82 | 112.77 |
| Cambios A03 | 0 | 47 | 0 |
| Excesos de jornada | 1 | 1 | 1 |

Nivel de servicio: **98.04 %** en los tres métodos. Atraso, costo, kilómetros, duración y cola son idénticos entre FIJA y MAPPO; la heurística nominal añade ~4 S/ de costo y ~4 km sin mejorar ningún compromiso.

Frases del notebook v2 (salida de la celda *Cuánto mejora o empeora frente a FIJA y heurística*):

- **Frente a FIJA:** +0 compromisos, +0.00 pp de servicio, +0.00 h de atraso, +0.00 min FCFS y S/ +0.00 de costo parcial.
- **Frente a heurística nominal:** +0 compromisos, +0.00 pp de servicio, +0.00 h de atraso, −0.05 min FCFS y S/ −4.10 de costo parcial.
- *Una diferencia pequeña frente a la heurística no implica superioridad estadística ni seguridad operacional.*

Cumplimiento por escenario (idéntico para los tres métodos): TRAIN-013: 13, TRAIN-014: 8, TRAIN-015: 6, TRAIN-016: 12, TRAIN-017: 11. Resultado: *0 escenarios mejores, 5 iguales, 0 peores* frente a FIJA. MAPPO ejecutó **0 cambios A03 y 0 reordenamientos A04**; la precisión de imitación BC alcanzó ~99.17 %.

## 2. Comparación v1 vs v2

Las dos corridas usan **redes viales distintas**: v1 sobre la red demo abstracta (516 nodos / 1 099 tramos) y v2 sobre la red OSM real de `rutas_entregables.zip` (18 167 nodos / 33 717 tramos). Las tablas siguientes se extrajeron de los notebooks ejecutados (`pd.read_html` sobre las salidas HTML).

### 2.1 Tabla "Cuánto mejora o empeora frente a FIJA" — v1 (red demo)

| Referencia | Indicador | Base (FIJA/Heur.) | MAPPO | Cambio | Lectura |
|---|---|---:|---:|---:|---|
| FIJA | Nivel de servicio | 90.20 | 94.12 | +3.92 pp | Mejora |
| FIJA | Compromisos cumplidos | 46 | 48 | +2 | Mejora |
| FIJA | Guías atrasadas | 5 | 3 | −2 | Mejora |
| FIJA | Atraso acumulado (h) | 70.88 | 42.90 | −27.98 | Mejora |
| FIJA | Cola FCFS cruzada (min) | 163.66 | 121.74 | −41.92 | Mejora |
| FIJA | Costo directo (S/) | 10 590.47 | 10 614.36 | +23.89 | Deterioro |
| FIJA | Duración acumulada (h) | 499.42 | 460.82 | −38.60 | Mejora |
| FIJA | Excesos de jornada | 2 | 1 | −1 | Mejora |
| Heurística | Nivel de servicio | 94.12 | 94.12 | 0.00 | Igual |
| Heurística | Compromisos cumplidos | 48 | 48 | 0 | Igual |
| Heurística | Cola FCFS cruzada (min) | 154.87 | 121.74 | −33.13 | Mejora |
| Heurística | Costo directo (S/) | 10 666.38 | 10 614.36 | −52.02 | Mejora |
| Heurística | Duración acumulada (h) | 459.11 | 460.82 | +1.71 | Deterioro |

Resumen v1: *Frente a FIJA: +2 compromisos, +3.92 pp de servicio, −27.98 h de atraso, −41.92 min FCFS y S/ +23.89 de costo parcial.*

### 2.2 Tabla "Cuánto mejora o empeora frente a FIJA" — v2 (red real)

| Referencia | Indicador | Base (FIJA/Heur.) | MAPPO | Cambio | Lectura |
|---|---|---:|---:|---:|---|
| FIJA | Nivel de servicio | 98.04 | 98.04 | 0.00 | Igual |
| FIJA | Compromisos cumplidos | 50 | 50 | 0 | Igual |
| FIJA | Guías atrasadas | 1 | 1 | 0 | Igual |
| FIJA | Atraso acumulado (h) | 14.00 | 14.00 | 0 | Igual |
| FIJA | Cola FCFS cruzada (min) | 112.77 | 112.77 | 0 | Igual |
| FIJA | Costo directo (S/) | 10 836.69 | 10 836.69 | 0 | Igual |
| FIJA | Duración acumulada (h) | 430.59 | 430.59 | 0 | Igual |
| FIJA | Excesos de jornada | 1 | 1 | 0 | Igual |
| Heurística | Nivel de servicio | 98.04 | 98.04 | 0.00 | Igual |
| Heurística | Compromisos cumplidos | 50 | 50 | 0 | Igual |
| Heurística | Cola FCFS cruzada (min) | 112.82 | 112.77 | −0.05 | Mejora |
| Heurística | Costo directo (S/) | 10 840.79 | 10 836.69 | −4.10 | Mejora |
| Heurística | Duración acumulada (h) | 430.58 | 430.59 | +0.01 | Deterioro |

### 2.3 Cumplimiento por escenario — v1 vs v2

| Escenario | FIJA v1 | Heur. v1 | MAPPO v1 | FIJA v2 | Heur. v2 | MAPPO v2 |
|---|---:|---:|---:|---:|---:|---:|
| TRAIN-013 | 13 | 13 | 13 | 13 | 13 | 13 |
| TRAIN-014 | 8 | 8 | 8 | 8 | 8 | 8 |
| TRAIN-015 | 6 | 6 | 6 | 6 | 6 | 6 |
| TRAIN-016 | 10 | 10 | 10 | 12 | 12 | 12 |
| TRAIN-017 | 9 | 11 | 11 | 11 | 11 | 11 |

En v1, MAPPO mejoró el escenario TRAIN-017 (9→11 frente a FIJA, +2 compromisos) con 41 cambios A03. En v2 los tres métodos empatan en todos los escenarios y MAPPO ejecuta 0 acciones.

## 3. Veredicto honesto

Las dos versiones **no comparten la red vial**: v1 usa la red demo abstracta de 516 nodos / 1 099 tramos (~125 km por tramo) y v2 la red OSM real de 18 167 nodos / 33 717 tramos con geometría y tiempos por tramo. Por tanto **los KPI absolutos no son comparables** entre versiones (p. ej., 90 % vs 98 % de servicio responde a redes y datos distintos, no a una mejora del algoritmo).

Lo comparable es el **régimen de la decisión**:

- En **v1**, MAPPO sí movió la aguja: +2 compromisos cumplidos y −27.98 h de atraso frente a FIJA, a costa de 41 cambios de ruta A03 y +23.89 S/ de costo.
- En **v2**, MAPPO **converge a FIJA**: 0 cambios A03, 0 reordenamientos A04 y métricas idénticas. La explicación del propio análisis es que sobre la red real los desvíos locales son cortos (~5 tramos), insuficientes para mover las fechas de entrega; la heurística nominal, en cambio, solo añade costo (+4.10 S/) y kilómetros sin beneficio.

**Conclusión:** no es posible afirmar una mejoría absoluta de MAPPO entre v1 y v2 — **cambió el problema**. Lo que sí se observa es que la política aprendida deja de tener palancas operativas cuando la red es realista y los compromisos ya están casi todos cubiertos por la ruta nominal (98 % de nivel de servicio en los tres métodos).
