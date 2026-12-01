# Ideas locas (pero defendibles) — NFL Big Data Bowl 2027

> Catálogo de líneas de investigación **innovadoras**, todas ancladas en un paper de las carpetas (NFL Combine, Sports, Various Domains) y en lo que los datos realmente contienen. Sin implementación: esto es el menú de ideas para decidir hacia dónde ir.

---

## 0. El descubrimiento que desbloquea lo más loco

Inicialmente creímos que el tracking de partido "no tiene rivales". **Falso a medias.** Solo contiene a los 510 jugadores de la cohorte (drafts 2023–2025)… pero esos jugadores **se enfrentan entre sí**:

| Hecho (verificado con consulta directa) | Valor |
|---|---|
| Jugadas con jugadores de la cohorte de **ambos equipos** | **67,629** |
| Duelos WR/SLOT_WR vs CB/SLOT_CB pegados (distancia media < 4 yd) | **2,105 jugadas**, 97 WR, 85 CB, **757 parejas distintas** |
| Duelos OL vs DL enganchados (distancia media < 2.5 yd) | **7,449 jugadas**, 76 OL, 116 DL, **1,255 parejas** |
| Jugadas con ≥2 compañeros de la cohorte en la misma posición (misma línea) | G 2,961 · T 2,456 · EDGE 2,434 · DT 1,708 · WR 1,565 · CB 1,203 |

**Por qué es oro:** es el único escenario del mundo donde **los dos lados de un duelo NFL tienen tracking del Combine**. Es un experimento natural: "novato vs novato", ambos medidos en Indianápolis con el mismo instrumento. Casi ningún participante lo va a notar porque leerán "solo jugadores de la cohorte" y asumirán que no hay interacción.

Esto **revive** todas las ideas de agentes que interactúan (peces, palomas, fantasmas, ondas de tráfico) que habíamos matado.

---

## 1. 🐟 "¿Quién baila a quién?" — Flujo de información en el duelo (peces cebra)

**Paper:** Butail, Mwaffo & Porfiri (2016), *transfer entropy* en parejas de peces cebra: quién lidera y quién sigue, a partir solo de trayectorias.

**La idea loca:** en un duelo WR–CB, alguien **dicta** el movimiento y el otro **reacciona**. La *transfer entropy* (TE) mide cuánta información del pasado de A mejora la predicción del futuro de B, y viceversa. TE neta = quién manda.

| Peces | NFL |
|---|---|
| Pez líder / seguidor | WR que dicta / CB que reacciona (o al revés: CB que "presiona" y WR que se adapta) |
| Rumbo de cada pez | Vector de velocidad / rumbo de cada jugador a 10 Hz |
| TE(A→B) − TE(B→A) | **Índice de dominancia del duelo** |
| Experimento con pez robot | Rutas del Combine = "pez robot" (sin rival); partido = interacción real |

**Pregunta de fútbol:** ¿Qué receptores novatos *controlan* a su defensor (lo obligan a reaccionar) y qué CB novatos *imponen* su ritmo (press, jam, trail)? ¿La diferencia de capacidades medidas en el Combine (velocidad máxima trackeada, arrancada, frenado) predice **quién manda**?

**Por qué es potente:**
- Separación es un *resultado*; dominancia es el *mecanismo*. Un WR puede tener poca separación porque el QB tira rápido, pero aún así estar dictando el duelo.
- Ambos lados tienen Combine → modelo de **diferencias** (estilo Bradley–Terry): P(WR domina) = f(Combine_WR − Combine_CB) + contexto.
- Además separa el **"estilo"**: WR que lidera desde la salida (release) vs WR que lidera solo en el quiebre.

**Figura asesina:** el duelo en el campo con flechas de información que cambian de grosor/dirección a lo largo de la ruta ("aquí manda el CB, en el quiebre el WR le roba el control"). Abajo: matriz WR × CB de dominancia (los 757 pares).

**Uso semana a semana:** "Índice de control" por receptor y por CB; matchup board para la semana: ¿mi CB novato reacciona o dicta?

**Riesgo:** TE es hambrienta de datos; con 10 Hz y jugadas de ~3–5 s hay que agregar por pareja/jugador. Versión robusta: TE agregada por jugador o retardo de correlación (palomas, abajo) como respaldo.

---

## 2. 🕊️ "El retardo del espejo" — Jerarquías y tiempo de reacción (palomas)

**Paper:** Nagy, Ákos, Biro & Vicsek (2010), *Nature*: jerarquía en bandadas de palomas a partir de la correlación de rumbos con retardo; el líder se adelanta ~0.1–0.4 s.

**Dos versiones locas:**

### 2a. El retardo del CB (duelo)
- Correlación entre el rumbo del WR y el del CB con retardo τ: el τ en el máximo = **tiempo de espejo** del CB.
- **Descomposición clave:** τ = parte mecánica (lo que explica su frenado/giro del Combine) + **residuo de "procesamiento"** (lee y reacciona más rápido de lo que su cuerpo explicaría).
- Esto convierte el cliché de scout **"juega más rápido de lo que cronometra"** en un número medible.

### 2b. La línea ofensiva como bandada
- Hay **2,961 jugadas con ≥2 guards de la cohorte** y 2,456 con ≥2 tackles en el mismo equipo/jugada.
- Correlación de rumbo con retardo **entre compañeros de línea**: en protecciones deslizadas (slide), ¿quién se mueve primero y quién sigue? → **red jerárquica de la OL** como la de las palomas.
- Pregunta: ¿los novatos con mejor arrancada/reacción en drills del Combine son "líderes" de la bandada o "seguidores" retrasados? ¿Un seguidor retrasado concede más presión?

**Figura asesina:** el diagrama jerárquico de Nagy (nodos y flechas con τ en ms) pero con linieros; y una "regla" de milisegundos para cada CB: τ mecánico vs τ total.

**Uso:** para coaches de OL: quién llega tarde al slide; para coaches de DB: separar "no puede girar" (cuerpo, entrenable con fuerza) de "no lee" (procesamiento, entrenable con film).

**Riesgo:** 10 Hz → τ de 0.2–0.4 s son 2–4 frames; se necesita interpolación de la correlación (pico parabólico) y agregar muchas jugadas.

---

## 3. 🦩 "Aprender a migrar" — La curva de desarrollo del novato (cigüeñas)

**Paper:** Aikens et al. (2024): las cigüeñas jóvenes migran explorando y ahorrando energía; con la experiencia se vuelven **más rápidas, más directas y más consistentes**. Modelos mixtos con pendientes por individuo; consistencia ruta-a-ruta entre años.

| Cigüeñas | NFL |
|---|---|
| Migración anual | Temporada |
| Ruta migratoria | Ruta corrida (`route_ran`) |
| Directness (rectitud) | Eficiencia de la ruta: desplazamiento neto / longitud del camino |
| Consistencia entre años (DTW) | Consistencia entre repeticiones de la misma ruta |
| Experiencia | Snaps acumulados |
| Rasgos del individuo | **Perfil del Combine** |

**Pregunta loca:** el Combine ¿predice **dónde empieza** un novato o **qué tan rápido aprende**? Hipótesis: el Combine (cuerpo) predice el intercepto; la pendiente de aprendizaje (técnica, procesamiento) es otra cosa. Si el Combine predice la pendiente, es un descubrimiento enorme para el draft.

**Datos:** la cohorte 2023 tiene 3 temporadas, la 2024 dos: hay curvas reales.

**El reto lo pide literalmente:** *"design position-specific player development protocols"*. Esta es la única idea que responde directamente a esa frase.

**Figura asesina:** "rutas migratorias": la misma ruta de un WR en semana 1 vs semana 17 vs año 2, superpuestas, convergiendo como las trayectorias de cigüeña; abajo, abanico de curvas de aprendizaje coloreadas por perfil del Combine.

**Uso semana a semana:** monitor de desarrollo: ¿este novato va en la curva esperada para su perfil? alerta si se estanca.

**Riesgo:** supervivencia (los que no aprenden dejan de jugar) — se reporta y se modela.

---

## 4. 🔄 "Rotar al atleta" — Dos sistemas de coordenadas (Plato's Key)

**Paper:** Cheng, Liu, Yau & Ré (2026), *Plato's Key*: una simple **rotación + escala (Procrustes)** traduce las representaciones internas de un modelo de lenguaje a otro; mapas más flexibles casi no mejoran. Hay "memorias oscuras" que no se transfieren.

**La idea loca:** el Combine y el partido son **dos sistemas de coordenadas del mismo atleta**. Aprendemos la rotación que lleva el "espacio Combine" al "espacio partido".

- **La rotación misma es el hallazgo:** ¿el eje "agilidad" del Combine rota hacia el eje "velocidad" del partido? ¿hacia "nada"? Cada posición tiene **su propia rotación** — comparar rotaciones entre WR, DB, DL, OL es comparar "cómo cada posición reinterpreta el cuerpo".
- **Prueba de identidad:** con el perfil del Combine rotado, ¿podemos **reconocer** al jugador entre sus pares en datos de partido (como un lineup policial)? Es la versión biométrica y comprobable de "firma portable".
- **"Atletismo oscuro"** (dark athleticism): jugadores cuyo Combine rotado predice un movimiento de partido que **no muestran** → candidatos a "capacidad desperdiciada" (rol, esquema, lesión, técnica). Esto es hidden talent, literalmente lo que pide el reto.

**Figura asesina:** animación de la rotación: nube de jugadores en el espacio Combine girando hasta alinearse con el espacio partido; los "oscuros" se quedan fuera de lugar y se iluminan.

**Uso:** lista de "atletismo oscuro" para coaches: novatos con capacidad no usada → ajustar rol.

**Diferencia con "firma portable":** no es correlacionar rasgos; es una geometría con un test de identidad y una lista accionable de anomalías.

---

## 5. ⚖️ "La profecía autocumplida del Combine" — Causalidad (Tackling Causality)

**Paper:** Jenkins (2026), *Tackling Causality* (Sloan): andamiaje causal sobre tracking — propensity, AIPW doble-robusto, E-values, límites de Rosenbaum, placebos, test de tiempo invertido, simulación con verdad conocida.

**La idea loca:** el Combine afecta la carrera de un novato **por dos caminos**:
1. **Camino del cuerpo:** su capacidad física lo hace jugar mejor.
2. **Camino de la creencia:** los coaches **creen** en el 40 y le dan snaps/rol por eso.

Si el 40 predice snaps **más allá** de lo que el jugador produce por snap, hay un **sesgo del Combine en las decisiones de los coaches**. Es mediación causal: Combine → (rendimiento por snap) → oportunidades vs Combine → oportunidades directamente.

| Tackling Causality | NFL Combine |
|---|---|
| Tratamiento | Perfil del Combine (p.ej. velocidad trackeada) |
| Selección en el tratamiento | Selección en snaps (draft round, equipo) |
| AIPW / propensity | Probabilidad de recibir snaps dado draft, posición, equipo |
| E-values / Rosenbaum | ¿Cuánto confounding oculto destruiría el hallazgo? |
| Placebo de tiempo invertido | ¿El rendimiento futuro "predice" el Combine? (no debería añadir nada) |

**Pregunta de fútbol:** ¿Los equipos **sobre-premian** la velocidad del Combine con snaps que el rendimiento no justifica? ¿Qué capacidades están **infravaloradas** (rinden por snap pero no reciben oportunidades)? → *hidden talent* y *draft busts* en una sola gráfica.

**Figura asesina:** diagrama causal (DAG) con los dos caminos y el grosor de cada flecha; scatter "rendimiento por snap" vs "snaps recibidos" coloreado por Combine — los infravalorados en una esquina.

**Por qué gana:** los jueces son analistas de equipos; "su propio staff tiene un sesgo medible" es incómodo y valioso. Rigor causal es raro en el BDB.

---

## 6. 🤖 "El Combine es el simulador" — Sim-to-real (RMA)

**Paper:** Kumar et al., *RMA: Rapid Motor Adaptation* — robot entrenado en simulación; un módulo infiere en tiempo real un vector latente del entorno ("extrinsics") a partir del historial reciente de movimiento y adapta la política.

| RMA | NFL |
|---|---|
| Simulador | Combine (tarea cerrada, sin rival) |
| Mundo real | Partido (abierto, con rival) |
| Extrinsics (fricción, carga, terreno) | Contexto del jugador en la NFL: rol, esquema, fatiga, rival |
| Módulo de adaptación (historial de k pasos) | Primeros N snaps del novato |
| "Sim-to-real gap" | Brecha Combine → partido por capacidad |

**Idea loca:** el **relevo**: ¿cuántos snaps de partido necesita un novato para que su perfil "real" supere lo que dijo el Combine? N* por capacidad. Para la velocidad máxima el simulador es bueno (N* grande); para frenado/giro el simulador es malo (N* ≈ 0). Hallazgo del red team: los drills del Combine **casi no frenan desde alta velocidad** — el simulador no muestrea esa parte del mundo real.

**Lección del paper que da el argumento:** inferir el latente relevante para la tarea funcionó mejor que estimar los parámetros físicos brutos (73.5% vs 56.5%).

**Figura:** curvas del relevo (peso del Combine vs snaps) por capacidad. Encaja como "acto 2" de las cigüeñas.

---

## 7. 🚗 "La línea como tráfico" — Estabilidad de cuerda (Stern, ondas de tráfico)

**Paper:** Stern et al. (2018): un solo vehículo autónomo bien controlado disipa las ondas stop-and-go de todo el tráfico.

**Idea loca:** una OL en protección deslizada es un **pelotón de coches**: cada liniero ajusta su velocidad/posición según el de al lado. Un liniero con mal frenado/arrancada **amplifica** la perturbación (inestabilidad de cuerda) y abre huecos; uno bueno la **amortigua**.
- Datos: jugadas con ≥2 linieros de la cohorte del mismo equipo (miles).
- Combine: aceleración/frenado lateral en drills de OL (mirror, pull, kick-slide) → ¿predice si el liniero amortigua o amplifica?
- Versión defensiva: distancia de frenado de un perseguidor (curva gap vs velocidad de cierre, parábola de frenado con su desaceleración del Combine) → ¿llega controlado o se pasa (missed tackle)?

**Figura:** diagrama espacio-tiempo de la línea (como los de ondas de tráfico): bandas de colores que muestran la perturbación propagándose de liniero a liniero.

**Riesgo:** necesita parejas de linieros adyacentes en la cohorte; pequeño pero existente. Idea de alto "wow" visual.

---

## 8. 🎵 "Notas aisladas y la fuga" — Diccionario de movimientos (NMF)

**Paper:** Smaragdis & Brown (2003): NMF aprende las notas de un piano escuchando música polifónica; notas que siempre suenan juntas se aprenden como una sola hasta que aparecen aisladas.

**Idea loca:** el **Combine toca notas aisladas** (arrancar, frenar, girar, retroceder, cambiar de cadera) y **el partido es una fuga polifónica** donde todo se mezcla. Aprendemos un **diccionario de primitivas** en el Combine y descomponemos el movimiento de partido como combinación de esas primitivas.
- ¿Qué "notas" del Combine **suenan** en el partido de cada posición y cuáles **nunca se tocan**?
- Para cada jugador: la "partitura" de su juego en términos de primitivas del Combine.
- Notas del partido que el diccionario del Combine **no puede explicar** → lo que el Combine no mide (residuo de reconstrucción).

**Figura:** partitura musical literal: tiempo en x, primitivas del Combine en y, intensidad de activación como notas. Una ruta de WR "leída como música".

**Valor narrativo:** es el hilo conductor perfecto del writeup: *"El Combine afina instrumentos; el domingo se toca una sinfonía."*

---

## 9. 🪰 "El atlas del comportamiento" — Etograma NFL (MotionMapper, moscas)

**Paper:** Berman et al. (2014): mapa no supervisado de todos los comportamientos estereotipados de la mosca de la fruta (wavelets → t-SNE → regiones = comportamientos).

**Idea loca:** construir el **atlas de movimientos** de novatos NFL (Combine + partido proyectados en el mismo mapa). Luego:
- **Mapa de cobertura:** qué regiones del atlas visita el Combine y cuáles solo existen en partido (frenar desde ≥7 yd/s: solo 137/510 jugadores tienen algo parecido en el Combine).
- **Etograma por posición:** cómo vive un CB vs un WR en el atlas.
- **Diseño de drills:** proponer el drill que llene el hueco del atlas → *development protocol* concreto.

**Figura:** el mapa tipo "continente" con montañas de densidad; el Combine como islas pequeñas; el partido como el continente.

---

## 10. 🧠 "Desmezclar jugador, contexto y fase" (dPCA)

**Paper:** Kobak et al. (2016), *demixed PCA*: descompone la actividad neural en componentes que dependen solo del estímulo, solo de la decisión, solo del tiempo.

**Idea loca:** el movimiento de partido es una mezcla de **quién** (jugador), **qué** (ruta/cobertura/contexto) y **cuándo** (fase: salida, tallo, quiebre, salida). dPCA separa los componentes "puros de jugador" — esos son los que deberían heredarse del Combine.

**Figura:** el clásico panel dPCA: trayectorias en componentes, una columna por factor (jugador, ruta, fase). Muy de neurociencia, muy nuevo en fútbol americano.

---

## 11. 🎲 "Impredecibilidad" — Entropía de permutación (Liga Española)

**Paper:** Martínez et al. (2020), *Entropy*: entropías espaciales y temporales de equipos de LaLiga; complejidad estadística.

**Idea loca:** medir la **predecibilidad** del movimiento:
- WR con tallos de ruta de baja entropía = **"telegrafía"** sus rutas.
- CB de alta entropía en el backpedal = difícil de leer para el QB.
- En el Combine: entropía como **fluidez** del movimiento independiente de la velocidad (es invariante a la amplitud).
- En duelos: ¿el más impredecible gana el duelo (combina con la idea 1)?

**Figura:** plano complejidad–entropía (el de Bandt–Pompe) con cada jugador como punto: "robóticos" vs "caóticos" vs "complejos".

---

## 12. 👀 "Abrir la cadera" — Orientación vs dirección (Wide Open Gazes)

**Paper:** Bekkers (2026), Sloan: modelo de visión/orientación para detectar si un jugador está "abierto" y la ventana de percepción.

**Idea loca:** el tracking de partido tiene **orientación del cuerpo `o`** además de dirección `dir`. La diferencia o − dir es **cuánto desacopla el cuerpo del movimiento**: backpedal, cadera abierta, carrera lateral. Un CB que gira la cadera tarde pierde el duelo.
- El Combine no tiene `o`, pero sí los drills que exigen desacoplar (W-drill, backpedal, box): la proxy es el costo de velocidad al girar.
- Índice de **"hip-flip"** en partido + su predicción desde el Combine.

---

## 13. ⚾ "¿Dónde me paro?" — Posicionamiento óptimo (béisbol, fielder positioning)

**Paper:** Melville et al. (2026): posicionamiento óptimo de fildeadores contra bateadores adaptativos, con contracción bayesiana jerárquica y "presupuesto de tiempo" (tiempo de vuelo − tiempo de carrera).

**Idea loca:** el **cushion** del CB (distancia inicial, en `player_play`) es "dónde se para el fildeador". Dado el **perfil del Combine del WR rival** (velocidad máxima trackeada, arrancada), ¿cuál es el cushion óptimo? Presupuesto de tiempo = lo que tarda el WR en cerrar el cushion vs lo que tarda el CB en reaccionar (palomas).
- Contracción jerárquica: un novato tiene pocos snaps → su prior es su perfil del Combine.

**Uso semana a semana:** tabla de cushion recomendado contra cada WR novato del próximo rival. **Esto es literalmente usable el domingo.**

---

## 14. 👻 "Fantasmas validables" — La idea 2 del usuario, resucitada

Antes estaba muerta (sin rivales no se valida). **Con los duelos novato-vs-novato, revive:**
- Fantasma de CB condicionado por su perfil del Combine → se compara con el **CB real de la cohorte** en ese mismo duelo.
- "Ghost Lap": el WR contra **sí mismo**, con sus límites del Combine corriendo su ruta real — cuánto tiempo pierde por fase (salida, tallo, quiebre).
- Diferencia con el ganador 2026: ese usó fantasmas de defensores genéricos; aquí **el fantasma es el propio cuerpo del jugador medido en Indianápolis**.

---

## 15. Herramientas transversales (no son la tesis, son el rigor)

| Herramienta | Paper | Para qué |
|---|---|---|
| **LEACE** (borrado de conceptos) | Belrose et al. NeurIPS 2023 | Borrar todo lo que el cronómetro y el peso explican → lo que queda es "movimiento más allá del stopwatch". Aplicable a cualquier idea. |
| **Contracción jerárquica** | Melville (béisbol) | Novatos con pocos snaps → prior del Combine. |
| **EPV descompuesto** | Fernández, Bornn & Cervone 2021 | Vincular el Combine a **etapas** de la jugada (salida, quiebre, llegada), no a totales. |
| **sPOD** | Reiss et al. 2018 | "Alinear antes de reducir": registrar rutas en el marco del quiebre. |
| **COD deficit** | Dos'Santos 2018/2021 | Separar giro de velocidad lineal; el giro es entrenable (+3.5% en 6 semanas). |
| **Bézier + EM** | Chu et al. 2019 | Clasificar rutas por forma. |
| **Baseline a vencer** | Teramoto 2016 | El Combine tradicional explica 25–45%, sobre todo vía oportunidades. |
| **Invariancia de medición** | Red team (propio) | Combine y partido usan pipelines distintos de `s/a`: recalcular todo desde x,y igual. Sin esto todo es artefacto. |
| **Ventanas de volumen fijo** | Guardiola/Barcelona (Buldú) | Comparar jugadores a igual número de snaps. |
| **Velocidad aprovechada** | Del Coso 2020 (LaLiga) | Velocidad de partido / velocidad del Combine (≈ 82% en WR). |

---

## 16. ¿Cómo se juntan en 3 líneas locas pero con una sola historia?

### 🥇 Línea A — "EL DUELO": novato vs novato
**Ideas 1 (peces) + 2a (palomas) + 14 (fantasmas) + 13 (cushion).**
La única base donde ambos lados del duelo tienen Combine. Pregunta: *¿las diferencias de cuerpo medidas en Indianápolis deciden quién manda en el duelo, cuánto tarda el defensor en espejar, y dónde debería pararse?*
- Por qué gana: único (nadie verá los duelos), visual (flechas de información, milisegundos de espejo), usable semana a semana (matchup board, cushion recomendado), y responde al ejemplo del organizador (separación de WR/DB) con un mecanismo que nadie más tendrá.
- Fuentes: Butail, Nagy, Melville, Jenkins (causal), Fernández/EPV (etapas), LEACE.

### 🥈 Línea B — "LA BANDADA": la línea ofensiva como sistema colectivo
**Ideas 2b (jerarquía de palomas) + 7 (ondas de tráfico) + duelos OL–DL (1,255 parejas).**
Pregunta: *¿quién lidera y quién llega tarde en la línea, quién amortigua y quién amplifica la perturbación, y el Combine lo anticipa?*
- Por qué gana: trench play es ejemplo del organizador, pero **nadie** lo va a tratar como bandada o tráfico. Figura espacio-tiempo espectacular.

### 🥉 Línea C — "LA MIGRACIÓN": cómo aprende un novato
**Ideas 3 (cigüeñas) + 6 (RMA) + 4 (rotación/atletismo oscuro) + 8 (notas y fuga).**
Pregunta: *¿el Combine predice dónde empieza un novato o qué tan rápido aprende, cuándo deja de importar el Combine, y quién tiene capacidad que no está usando?*
- Por qué gana: responde literalmente a "development protocols"; tiene la mejor narrativa (migración, simulador→realidad, notas→sinfonía).

### 🃏 Comodín — "LA PROFECÍA AUTOCUMPLIDA"
**Idea 5 (Tackling Causality)**, se puede usar como capítulo final de cualquiera de las tres: *¿el Combine hace mejores jugadores o solo convence a los coaches?*

---

## 17. Mapa de fuentes → ideas (todas usadas)

| Fuente | Idea(s) |
|---|---|
| BDB 2027 prompt | Marco general, rúbrica, "development protocols", ejemplos a evitar/superar |
| Teramoto 2016 | Baseline a vencer |
| Dos'Santos 2018, 2021 | COD deficit, giro entrenable (C, 12) |
| Chu 2019 | Clasificar rutas (A, C) |
| Wide Open Gazes | 12 Abrir la cadera |
| Béisbol fielder positioning | 13 Cushion óptimo, contracción |
| Tackling Causality | 5 Profecía autocumplida |
| Entropías LaLiga | 11 Impredecibilidad |
| Network science passing | Redes de la bandada (B) |
| Velocidad máxima LaLiga | Velocidad aprovechada |
| Guardiola Barcelona | Ventanas de volumen fijo |
| Aikens cigüeñas | 3 Migración |
| Smaragdis NMF | 8 Notas y fuga |
| Kobak dPCA | 10 Desmezclar |
| Berman MotionMapper | 9 Atlas |
| Reiss sPOD | Alineación de rutas |
| Plato's Key | 4 Rotar al atleta |
| RMA | 6 Simulador → realidad |
| Butail peces | 1 Quién baila a quién |
| Fernández EPV | Etapas de la jugada |
| Nagy palomas | 2 Retardo del espejo / bandada |
| Stern tráfico | 7 La línea como tráfico |
| LEACE | Borrar el cronómetro |
