# Brief Ronda 2 — Ideación

Objetivo: UNA línea de investigación para el NFL Big Data Bowl 2027 que sea única e innovadora, pero sensata en sports analytics, straightforward (no abre 20 frentes), sólida y con potencial de ganar. Deadline 6 ene 2027 (~5 semanas). ≤2000 palabras, <10 figuras.

Lee TODO lo de `_analisis/` (00 overview/rubric, 01 data audit — CRÍTICO, 02 prompt+combine papers, 03 sports papers, 04/05 cross-domain papers) y `_analisis/11_ideas_usuario.md`.

Hechos duros de la auditoría (01):
- Cohorte 510 (2023:160, 2024:177, 2025:173). combine_position: DB 122, OL 121, DL 118, WR 107, TE 42. Sin LB/RB.
- Game tracking = SOLO jugadores de la cohorte (sin rivales, compañeros ni balón). Mediana 1–4 trackeados/jugada. 10Hz, desde pre-snap al final. Filtrar PRE/POST.
- Métricas precalculadas en player_play: WR/TE route_ran, separation_at_pass_forward (88%), cushion; DB cushion, coverage_assignment; OL pressure_allowed, sack_allowed, dropback_duration; DL player_get_off, sack, unblocked_pressure.
- n efectivo (≥50 jugadas): WR 69, CB 43, DL 88, OL 77, DB ~70, TE 24. Solo 36 WR con ≥50 targets.
- Combine tracking: 40yd trackeado 418 jugadores; 3-cone 160; shuttle 170; drills de skill por posición (WR gauntlet + ~10 route drills; DB, DL, OL drills). BALL trackeado en drills WR/TE. Sin orientación `o`. Drill names cambian por año.
- Rúbrica: Football 30% (uso semana a semana por equipos, complejidad del fútbol, unicidad), DS 30%, Writing 20%, Viz 20%. Jueces = analistas de los 32 equipos.
- Los ejemplos del organizador (COD de WR/DB vs separación; OL/DL first step vs presión) serán el carril más concurrido.
