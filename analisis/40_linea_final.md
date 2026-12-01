# Línea de investigación final — NFL Big Data Bowl 2027

## "El Combine como instrumento: qué mide, qué no mide y cuándo el partido toma el relevo"

Síntesis de 10 agentes (Sonnet, Opus, Fable): auditoría de datos, lectura de 20 papers, 3 ideadores, pilotos empíricos, equipo rojo con verificación y panel de jueces simulado. Detalle en `00`–`31` de esta carpeta.

---

## 1. Por qué esta línea y no otra (lo que los datos ya decidieron)

| Hecho verificado | Fuente | Consecuencia |
|---|---|---|
| El tracking de partido solo contiene jugadores de la cohorte: sin rivales, compañeros ni balón | 01 | Mueren fantasmas vs defensor, pares WR–CB, retardos de reacción |
| `s`/`a`/`dis` del Combine y del partido salen de **pipelines distintos**: Combine ≈ diferencias crudas, partido filtrado; jitter de posición 3.4× mayor en partido; `dis` del Combine no es el paso | 30 | Toda comparación con columnas del proveedor compara manzanas con naranjas. **La mayoría de participantes caerá aquí** |
| "95–97% frena más fuerte en partido" era artefacto (percentiles de frames con pool de Combine dominado por rectas). Comparación justa: 0.9% [0.3, 2.6] | 30 | Primer hallazgo metodológico publicable: cómo NO comparar Combine y partido |
| Frenado desde ≥7 yd/s: 37% supera su mejor marca del Combine; solo 137/510 jugadores tienen algún frenado de Combine que empiece así de rápido; varios drills de cambio de dirección (90° break DB, W-drill, gauntlets) casi no frenan | 30 | El Combine **no muestrea** el frenado a alta velocidad |
| Fiabilidad: frenado en Combine 0.28–0.41 entre drills; frenado en partido 0.88; rasgos de quiebre del Combine ≤0.41 | 22, 30 | El Combine mide el frenado con mucho ruido; el partido lo mide bien en pocas jugadas |
| Velocidad máxima transfiere (WR 0.64, DL 0.63, DB 0.21, OL 0.14). El 40 trackeado añade sobre cronómetro + peso **solo en WR**: 0.36 [0.10, 0.55], n=64 | 22, 30 | Única señal positiva limpia de tracking |
| Nada del Combine predice separación de WR controlando peso (\|r\| ≤ 0.16) | 22, 30 | No prometer "el Combine predice separación" |

**El carril concurrido** (ejemplo del organizador: COD/frenado de WR/DB en drills → separación) tiene un problema de raíz: el drill mide frenado con fiabilidad ~0.3, lo mide a baja velocidad y además con columnas no comparables. Nuestra entrega es la que explica **por qué** ese carril falla y qué hacer en su lugar. Eso es único, correcto y útil.

## 2. Pregunta principal

> Para cada capacidad de movimiento (velocidad máxima, arrancada, frenado a alta velocidad, giro a velocidad), ¿cuánta información fiable sobre el jugador NFL aporta el tracking del Combine, más allá de cronómetro y peso, y después de cuántas jugadas de partido deja de importar?

Foco: **WR** (n≈69 con ≥50 jugadas; única posición con señal positiva y con resultado de separación). Una tabla compacta de las otras tres posiciones (DB, DL, OL) aparece solo como comprobación de generalidad.

## 3. Tres piezas, una sola medida

Todo se calcula con **un único pipeline cinemático**: x,y → Savitzky–Golay, misma ventana en Combine y partido, `play_direction` normalizado y ventana de partido cortada antes del contacto.

1. **Mapa de validez (lo que mide).** Por capacidad: fiabilidad en Combine (drills espejo L/R, intentos), fiabilidad en partido (split-half), correlación Combine→partido parcial (peso, 40/10-yd) y techo por atenuación. Resultado: escalera de transferencia. Velocidad máxima: transfiere y el tracking añade. Arrancada: la explica el cronómetro. Frenado y giro: no medibles con los drills actuales.
2. **Mapa de cobertura (lo que no mide).** Distribución de velocidad × desaceleración y velocidad × giro de partido frente a la del Combine. Las zonas del partido que el Combine nunca muestrea (frenar desde ≥7 yd/s) quedan visibles en una figura. *Rescata la idea de MotionMapper sin el aparato.*
3. **Relevo Combine→partido (cuándo deja de importar).** Modelo bayesiano jerárquico por capacidad: el prior es el Combine (con su fiabilidad real) y la verosimilitud son las jugadas de partido. Para cada capacidad se calcula **N\***, las jugadas a partir de las cuales el partido pesa más que el Combine. Hipótesis: N\* grande para velocidad máxima, porque el Combine informa; N\* ≈ 0 para frenado, porque el Combine es casi ruido. *Contracción jerárquica del paper de béisbol; "can run vs do run" de ecología como marco.*

## 4. Producto usable por un equipo

- **Draft:** una ficha por prospecto, con qué números del Combine confiar (velocidad trackeada > cronómetro en WR) y cuáles ignorar (tiempos de drills de cambio de dirección como proxy de frenado).
- **Semana a semana:** un monitor de novatos. Su capacidad estimada (posterior) contra su perfil de Combine, con la banda de incertidumbre que se estrecha cada semana y alertas de "usa X% de su velocidad del Combine" (fatiga, lesión, rol).
- **Liga y desarrollo:** una recomendación concreta de diseño de drill. Un drill de sprint-a-stop desde ≥7 yd/s con 2 intentos. Con Spearman–Brown se calcula cuántos intentos hacen falta para llegar a una fiabilidad de 0.7.

## 5. Plan de análisis pre-registrado (máximo 5 análisis)

| # | Análisis | Métrica principal |
|---|---|---|
| A1 | Desajuste de pipelines y cómo genera el artefacto | % de jugadores que "superan su Combine" con vendor-`a` frente al pipeline común |
| A2 | Mapa de cobertura | Fracción de la masa de partido fuera del soporte del Combine, por capacidad |
| A3 | Escalera de transferencia (**primaria**) | ρ parcial dentro de WR (control: peso, 40, 10-yd), con IC bootstrap por jugador, corrección Holm y techo de fiabilidad |
| A4 | Valor fuera de muestra | CV agrupada por jugador: ¿el tracking reduce el error de la capacidad de partido frente a cronómetro + peso? Control negativo por permutación Combine↔jugador |
| A5 | Relevo N\* | N\* por capacidad con intervalo; validación prediciendo la 2ª mitad de temporada con la 1ª |

**Si los resultados de separación salen nulos (lo probable):** lo decimos. El claim es sobre medición, y el resultado deportivo se reporta como comprobación, no como tesis.

## 6. Figuras (≤8)

1. Animación o estáticos: el mismo WR en el drill frente al partido, con la zona de frenado ≥7 yd/s marcada
2. A1: "el artefacto", con barras vendor frente a pipeline común
3. A2: mapa de cobertura velocidad × desaceleración (densidad de partido, contorno del Combine)
4. A3: escalera de transferencia (puntos e IC, con el techo de fiabilidad sombreado)
5. A4: ganancia fuera de muestra frente al baseline, con el control de permutación
6. A5: curvas del relevo (peso del prior frente a jugadas, una por capacidad)
7. Ficha de monitor semanal de un novato real
8. Tabla compacta DB/DL/OL de generalidad

## 7. Qué hicimos con cada idea

| Idea | Destino |
|---|---|
| U1 Firma portable | **Absorbida**: su pregunta es nuestra pregunta, sin wavelets/NMF/Procrustes (con ~1 intento por drill la señal compartida es solo velocidad) |
| U2 Fantasmas de maniobra | **Descartada**: sin rival no se valida; Ghost Lap (el fantasma es el propio jugador) tampoco superó al fantasma genérico |
| U3 Talento × sistema | **Descartada como tesis**: separación dominada por peso; búsqueda perfil×ruta = caminos que se bifurcan |
| Same Route, Two Fields | Descartada: fiabilidad de drills de ruta ≈0.3, todos los tests nulos |
| DL get-off sobre esperado | Descartada: get-off ≈ masa; el residuo viene del cronómetro, no del tracking |
| 40 trackeado | **Absorbida** como peldaño positivo de la escalera |

## 8. Gates de la semana 1 (si fallan, se ajusta el alcance)

- El N\* de velocidad máxima es estimable con un IC útil (los WR 2023–24 tienen suficientes jugadas).
- El monitor semanal es estable semana a semana: la velocidad máxima posterior no salta más que su IC.
- Confirmar el significado de los campos de presión de OL/DL, si se usan en la tabla de generalidad.
- Fijar umbrales (ventana de suavizado, corte pre-contacto) con datos de entrenamiento y congelarlos.

## 9. Riesgo principal y cómo lo cubrimos

**Menor "wow" que un fantasma animado.** Lo cubre lo siguiente:

- **Un hallazgo sorprendente y verificable:** la mayoría de comparaciones Combine↔partido están mal hechas, y mostramos el porqué.
- **Una figura de cobertura muy visual.**
- **Un producto semanal concreto.**
- **Nulos convertidos en decisiones:** qué ignorar y qué drill añadir.

Para analistas de equipo (los jueces), "esto es lo que tus números del Combine sí y no te dicen" es directamente accionable.
