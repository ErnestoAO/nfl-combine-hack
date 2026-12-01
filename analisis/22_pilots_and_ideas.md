# 22 - Pilotos empíricos de factibilidad y veredicto de ideas

Scripts: `/private/tmp/claude-501/-Users-santiagofernandezdelcastillo-Downloads-NFL-DATA-BOWL/ace459c2-8773-4865-8a24-483610d2eef2/scratchpad/pilots/` (prep.py, p1_extract.py, p123.py, p2.py, p4.py, p4b.py). Todo REG, jugadas no anuladas por penalización, correlaciones de Spearman, IC95% bootstrap por jugador (1.500-2.000 remuestreos). Son pilotos, no modelos finales.

## Definición del rasgo (idéntico en Combine y NFL)
Quiebre = cambio de rumbo (dir) >45° en 0.4 s con s>=2 yd/s en el disparo y velocidad pico previa (1 s) v_in>=4 yd/s. Rasgos: `decel` (v_in - v_min)/tiempo, `ret` = v_min/v_in, `exr` = v_out/v_in (v_out = máx s en el segundo posterior), `gain` = v_out - v_min, `tr` = tasa máx de giro. Versión `_adj`: residuo tras regresar sobre v_in, ángulo y efectos fijos de drill (Combine) o ruta (NFL).
- Combine WR: 322 quiebres en 106 jugadores (mediana 3 por jugador; casi todos de CURL, SLOT_STRIKE y COMEBACK; ángulo medio 127°, v_in 6.6, v_min 1.7). NFL: 1.536 quiebres (solo jugadas de pase con route_ran, hasta pass_forward) en 254 jugadores; WR con >=5 quiebres: 41 (>=8: ~25 WR).
- Ambos dominios son comparables en geometría (frenazos de ~128°, v_in 5.4-6.6), pero el Combine los hace casi hasta detenerse (v_min 1.7) y la NFL algo menos (1.4 con v_in menor).

## P1. Transferencia Combine -> NFL (WR, n=38 jugadores con >=2 quiebres Combine y >=5 NFL)
| rasgo | rho | IC95% | p perm |
|---|---|---|---|
| decel | 0.02 | [-0.33, 0.38] | 0.91 |
| ret | -0.24 | [-0.55, 0.10] | 0.15 |
| exr | -0.29 | [-0.57, 0.08] | 0.08 |
| gain | -0.18 | [-0.52, 0.16] | 0.26 |
| tr | -0.33 | [-0.60, 0.02] | 0.05 |
| decel_adj / ret_adj / exr_adj / gain_adj / tr_adj | -0.19 / -0.24 / -0.19 / -0.21 / -0.16 | todos incluyen 0 | 0.19-0.37 |

**Resultado: nulo.** Ninguna correlación positiva; si algo, signo negativo (ruido, 10 pruebas). 
Ancla de cordura (WR, n=67-69): -forty vs velocidad NFL p95 de máximos por jugada: **rho 0.56 [0.39, 0.69]**; vs máximo absoluto: 0.39 [0.19, 0.57]; velocidad máxima trackeada en el 40 vs p95 NFL: **0.64 [0.48, 0.75]**; split de 10 yd: 0.18 [-0.07, 0.41]. La transferencia sí existe para velocidad lineal, así que la tubería de datos funciona; el rasgo de quiebre es el que no transfiere (o no se mide).

## P3. Confiabilidad (explica el nulo)
- Combine (rasgos por quiebre, mitades aleatorias de ~3 quiebres, n=103; Spearman-Brown): crudo decel 0.40, ret 0.32, exr y gain **negativos** (artefacto de mezcla de drills: -3.5, ya corregido al quitar efectos fijos de drill); ajustado: decel 0.21, **ret 0.41**, exr 0.20, gain 0.23, tr 0.12.
- NFL (mitades aleatorias n=38): ret 0.30-0.37, exr 0.27-0.47, gain 0.34-0.53, decel 0.16-0.18. Pares/impares de juegos (n=42): ret 0.50 (adj 0.40), gain 0.41 (adj 0.35), tr 0.50 (adj 0.32), decel 0.33 (adj 0.03).
- Techo de atenuación sqrt(SB_c x SB_n) para el mejor rasgo (`ret_adj`): **~0.39**; resto 0.17-0.28. Con n=38 y techo <=0.39, una correlación verdadera de 0.3 daría r observado ~0.1: el piloto no puede detectar nada de ese tamaño. Es decir: nulo, pero también sin potencia. Causa raíz: ~3 quiebres por jugador en el Combine (1 intento por drill, sin repetición).
- Contraste: otros rasgos son muy confiables: separación NFL (residuo de ruta+man/zona) par/impar r=0.52, SB 0.69 (n=77); `player_get_off` DL SB 0.96 (n=82); arranque WR en NFL (distancia en 1 s desde snap) SB 0.93 (n=70); DL PASS_RUSH_DRILL intento1 vs 2: r 0.65-0.69 (n=102).

## P2. Utilidad: separación (WR, residuo tras efectos fijos de ruta + man/zona; n=77 con >=20 jugadas; SD entre jugadores 0.29 yd, ruido esperado 0.11)
Correlación con separación residual: **peso -0.54** (n=77), altura -0.49, forty -0.21 (n=71), 10 yd -0.23, vertical +0.17. (Más pesado/alto = menos separación: confunde rol/ubicación, no es causal.)
Rasgos Combine (n=68), rho bruta / parcial controlando forty y peso [IC95%]:
decel 0.23 / 0.13 [-0.13, 0.36]; ret -0.26 / -0.18 [-0.40, 0.05]; exr -0.21 / -0.13 [-0.35, 0.10]; gain 0.09 / 0.04 [-0.20, 0.26]; tr 0.15 / 0.10 [-0.15, 0.34]. **Todos nulos** tras controlar peso+forty.
Rasgos NFL (n=37; no es transferencia, es relación dentro de la NFL): exr 0.45 / parcial 0.33 [-0.05, 0.62]; gain 0.39 / 0.36 [0.04, 0.61]; ret 0.25 / 0.04; decel -0.03. Hay señal intra-NFL en "velocidad de salida del quiebre", pero n pequeño y mismas jugadas que la separación.

## P1b. Transferencia de arranque (no es quiebre)
WR: distancia en 1 s desde snap (NFL, n=65-70) vs Combine: split 10 yd rho 0.02 [-0.25, 0.27]; forty -0.16; velocidad a 1 s del 40 trackeado -0.04; peso -0.36 [-0.56, -0.14]; parcial dado peso: todo ~0 (|r|<0.08). El arranque NFL del WR es muy confiable (0.93) pero no se predice con el Combine más allá del peso.

## P4. DL: get-off
`player_get_off` (n=66-82, DL con >=50 jugadas) es un tiempo (correlaciona -0.90 con distancia trackeada del 1er segundo). Combine vs get_off: 10 yd 0.68 [0.51, 0.80]; forty 0.71 [0.55, 0.81]; **peso 0.73 [0.60, 0.82]**. Parcial controlando peso: 10 yd 0.23 [-0.04, 0.48]; forty 0.31 [0.08, 0.52]. Métricas de tracking de arranque (40 y PASS_RUSH_DRILL, velocidad a 0.5/1.0 s, aceleración pico): bruta -0.09 a -0.39 (signo correcto), **parcial|peso: -0.05 a -0.12, ICs incluyen 0**; tampoco añaden dado peso+10yd (-0.02, -0.10). Lectura: el get-off NFL es en gran parte masa; el primer paso trackeado del Combine no añade nada medible con n~65-80.

## Veredicto sobre las 3 ideas del usuario
1. **Firma portable (WR, quiebre)**: el piloto más favorable a la idea fue nulo (r -0.2 a +0.02, n=38) y con potencia casi nula por confiabilidad Combine <=0.4 (≈3 quiebres/jugador). Representaciones ricas (wavelets/FPCA/Procrustes) multiplican parámetros con n~40-100: la varianza explotará, no resolverá el ruido de medida. Dos salvedades reales: (a) la prueba de transferencia es posible solo con la mitad de la cohorte; (b) la parte de la hipótesis "tracking del 40 > forty" sí muestra algo (ver propuesta 1). Veredicto: no apostar el trabajo a la transferencia de quiebres; si se mantiene, hacerlo como resultado honesto "qué sobrevive" con techos de confiabilidad por delante (eso mismo es un hallazgo publicable).
2. **Fantasmas de maniobra**: con 3 quiebres/jugador y ningún rasgo condicionante que transfiera, condicionar un simulador por perfil Combine no tiene señal que aprender; el fantasma "genérico" (condicionado a v_in, ángulo, ruta) ya capturaría casi todo. Solo defendible como herramienta descriptiva (distribución de salida dado entrada) y no como prueba de talento. Mayor riesgo/costo, menor evidencia. Descartar o reducir a figura ilustrativa.
3. **Talento x sistema**: es la que mejor encaja con lo que SÍ mostró señal (separación residual con SB 0.69, fuerte estructura de tamaño/rol: peso r=-0.54), pero perfil x tarea con 77 WR y 11 rutas es sobreparametrizado; usar jerárquico con 2-3 familias de ruta (rapidas/breaking/verticales) y solo 2-3 rasgos. Veredicto: la más viable de las tres, pero como "tamaño/velocidad x familia de ruta" y no con firmas de maniobra.

## Ideas propuestas (basadas en señal)
1. **Velocidad lineal trackeada del Combine como medición mejorada (WR/DB/DL)**. Señal: max-s del 40 trackeado vs p95 NFL 0.64 [0.48, 0.75]; tras controlar forty y peso aún parcial 0.31 [0.05, 0.53] (n=67); forty|peso 0.52 [0.32, 0.67]. Es decir, la curva trackeada contiene información que el cronómetro no. Extender a curva completa (fase de aceleración, velocidad máxima, desaceleración) y a otras posiciones; blanco = velocidad pico NFL (muy confiable) y métricas dependientes (separación en rutas profundas, alcance en cobertura). Straightforward, cohorte 418 con 40 trackeado, defendible a los equipos ("¿qué nos dice el tracking que el cronómetro no?").
2. **Separación esperada por tamaño/ruta/velocidad con shrinkage (WR, "separación ajustada por contexto y rol")**. Señal: separación residual con SB 0.69; peso ρ=-0.54, forty -0.21; rasgo NFL de salida del quiebre (exr/gain) ρ=0.39-0.45 y parcial ~0.35. Entregable: modelo jerárquico de separación con efectos de ruta/cobertura/cushion, medir cuánto del residuo es tamaño/rol vs "talento dentro del contexto"; usar rasgo in-game de salida del quiebre (medible con 8+ quiebres, ~25 WR) como el candidato de "movimiento", con Combine como a-priori débil. Honesto y sensato; n pequeño, declararlo.
3. **Get-off de DL ajustado por masa ("get-off sobre lo esperado")**. Señal: get_off SB 0.96 (el más confiable del dataset), 70% de la varianza ligada a peso; parcial residual con forty|peso 0.31 [0.08, 0.52]. Calcular get-off esperado dado peso/posición (EDGE vs interior), identificar jugadores que superan su masa, y comprobar si ese exceso predice presión/sacks (unblocked_pressure) y si el Combine lo anticipa (cola: ya vemos que solo débilmente). Carril más concurrido (ejemplo del organizador), pero la corrección por masa y la confiabilidad dan diferenciación.

## Honestidad sobre limitaciones
n efectivo 38-80, múltiples rasgos probados (sin corrección; solo `tr` bruto con p perm 0.046 es "significativo" y con signo opuesto: ruido). Ningún modelo final ni validación temporal. Caveats: detector sensible a umbrales; Combine con 1 intento por drill; posible no-comparabilidad física (el Combine frena casi a 0, NFL no).
