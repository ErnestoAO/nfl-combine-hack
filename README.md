# NFL Big Data Bowl 2027 — Combine → NFL

**Líneas finales:** L1 El Espejo (duelos WR–CB novato vs novato) · L2 La Migración (curvas de aprendizaje) · L3 La Bandada (OL como sistema).
Ver [`analisis/70_lineas_finales.md`](analisis/70_lineas_finales.md).

**Índice de ideas (inglés, para agentes):** [`analisis/80_research_ideas.md`](analisis/80_research_ideas.md) · **Proyecto O-line:** [`oline/README.md`](oline/README.md)

## Estructura
- `analisis/00`–`05`: reglamento, auditoría de datos, revisión de papers (NFL Combine, deportes, otros dominios)
- `analisis/10`–`11`: brief e ideas originales
- `analisis/20`–`22`: ideación (fútbol, cruce de dominios, pilotos empíricos)
- `analisis/30`–`31`: equipo rojo con verificación y panel de jueces simulado
- `analisis/40`: línea final (versión conservadora)
- `analisis/80`: índice de todas las ideas con estado, gate y evidencia (léelo primero)
- `oline/`: proyecto O-line autocontenido (código, resultados agregados, modelo)
- `db/`: plan del proyecto de defensive backs (CB + S): métricas, pruebas y orden de trabajo
- `analisis/60`: **ideas locas** (duelos novato vs novato, peces, palomas, cigüeñas, rotación, causalidad…)
- `eda/01_eda.ipynb`: EDA ejecutada (cohorte, mediciones, tracking del Combine y de partido, outcomes, transferencia de velocidad, factibilidad de duelos WR–CB). Solo agregados y gráficas.
- `scripts/`: pilotos exploratorios (no finales). Requieren los CSV de Kaggle en `nfl-big-data-bowl-2027/` (no incluidos).

## Datos y cómo correr los scripts
1. Descarga los 9 CSV de [Kaggle](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/data) y descomprímelos en `nfl-big-data-bowl-2027/` en la raíz del repo (está en `.gitignore`). Si los tienes en otro lado: `export BDB_DATA=/ruta/a/los/csv`.
2. Dependencias: `pip install -r requirements.txt`.
3. Las rutas salen de [`scripts/paths.py`](scripts/paths.py); los scripts corren desde cualquier carpeta. Los caches Parquet y salidas intermedias van a `data/interim/` (ignorado; cámbialo con `BDB_INTERIM`). Los `r*_out.txt` del equipo rojo se escriben junto a sus scripts.
4. Orden:
   ```bash
   python scripts/pilots/prep.py          # CSV -> Parquet (una vez)
   python scripts/pilots/p1_extract.py    # quiebres Combine/NFL, velocidad máxima
   python scripts/pilots/p123.py          # luego p2.py, p4.py, p4b.py (independientes)
   python scripts/redteam/r0_sensor.py    # independiente
   python scripts/redteam/r1_kin.py       # pipeline cinemático común -> r2_verify.py -> r3_more.py, r4_sep.py
   python scripts/envelope/env.py         # lee los CSV directo; luego env2.py
   ```
