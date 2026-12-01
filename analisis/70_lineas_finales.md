# 3 líneas finales de innovación — NFL Big Data Bowl 2027

Orden de prioridad: **L1 es la apuesta principal**, L2 es la segunda línea fuerte (y complementaria), L3 es el moonshot con gate.

**Base común obligatoria (día 1, sirve a las tres):** un solo pipeline cinemático. Posición x,y → Savitzky–Golay → velocidad/aceleración/rumbo, **idéntico** en Combine y partido (las columnas `s/a/dis` del proveedor usan procesos distintos en cada archivo; compararlas crea artefactos). Normalizar `play_direction`, solo temporada regular, umbrales fijados con datos de entrenamiento y congelados.

---

## L1 — "EL ESPEJO": duelos novato vs novato (WR vs CB)

### La idea
En 2,105 jugadas, un WR novato y un CB novato están pegados (757 parejas, 97 WR, 85 CB): **los dos tienen tracking del Combine**. Medimos cuánto tarda el CB en copiar los cambios de rumbo del WR — el **retardo del espejo** (*Mirror Lag*, en milisegundos) — y lo partimos en dos:

> **Retardo total = parte del cuerpo (explicada por su Combine) + parte de lectura (residuo)**

La parte del cuerpo se entrena en el gimnasio; la parte de lectura, con film. Es el cliché de scout "*juega más rápido (o más lento) de lo que cronometra*", convertido en número.

### Por qué
- **Único:** casi nadie verá que hay duelos entre novatos; todos asumirán "no hay rivales".
- **Va al corazón del ejemplo del organizador** (separación de WR/DB) pero con un mecanismo, no una correlación más.
- **Ambos lados medidos con el mismo instrumento:** permite un modelo de **diferencias** (cuerpo del WR vs cuerpo del CB).
- **Accionable:** separa lo entrenable físicamente de lo entrenable cognitivamente.

### Fuente
- **Nagy et al. 2010 (palomas, *Nature*)** — correlación de rumbos con retardo; el retardo en el pico = quién sigue a quién y con cuánto atraso. Es la métrica principal.
- *(Opcional, solo como chequeo de robustez)* **Butail et al. 2016 (peces cebra)** — transfer entropy para confirmar la **dirección** (quién dicta). Si no aporta, se omite.

### Cómo se hace
1. **Duelo:** pares WR–CB de equipos opuestos, sincronizados por frame, CB más cercano de la cohorte durante la mayor parte de la ruta; desde snap hasta `pass_forward`.
2. **Retardo:** correlación entre los vectores unitarios de velocidad de WR y CB para retardos de 0 a ±1 s; pico interpolado (parabólico) para tener resolución sub-frame (10 Hz = 100 ms por frame).
3. **Modelo del duelo (efectos cruzados):**
   `retardo ~ contexto (ruta, man/zone, alineación, cushion) + (1|WR) + (1|CB)`
   → cuánto del retardo es del CB, cuánto del WR, cuánto es ruido.
4. **Vínculo con el Combine:** la habilidad del CB (y del WR) estimada en 3 se explica con su Combine (velocidad máxima trackeada, arrancada, frenado y giro con el pipeline común) **controlando 40 y peso**. Lo explicado = "cuerpo"; el residuo = "lectura".
5. **Vínculo con el resultado:** retardo → `separation_at_pass_forward` y resultado del pase (completo/EPA). Esto prueba que el retardo **importa** en la NFL.

### Producto end-to-end
- **Para el draft:** *"Ficha de espejo"* de cada CB/WR prospecto: retardo esperado según su Combine, con banda de incertidumbre, comparado con sus pares de posición.
- **Semana a semana:** *"Matchup board"* — para cada CB novato: retardo medido en la temporada (cuerpo vs lectura), tendencia semanal, y retardo esperado contra los WR del próximo rival.
- **Desarrollo:** CB con alto retardo **de lectura** → film/reconocimiento; alto retardo **de cuerpo** → trabajo de frenado/giro.

### Cómo se consume / interactividad
- **Writeup:** animación del duelo (WR y CB en el campo, con una "goma" que se estira cuando el CB va atrasado) + medidor de milisegundos; una gráfica de barras apiladas cuerpo vs lectura por CB.
- **Interactivo (notebook con Plotly o app ligera enlazada):** eliges WR y CB → reproduce sus duelos reales con el retardo frame a frame; slider de jugada; panel "¿y si?" que muestra el retardo **esperado** para cualquier pareja (incluidas las que nunca se enfrentaron) según sus Combines.

### Cómo sabemos que funciona (validez)
- **Validez del medidor:** con trayectorias sintéticas con retardo conocido (100, 200, 300 ms) a 10 Hz recuperamos el retardo correcto.
- **Placebo:** en pares que **no** están en duelo (lejos, en lados opuestos) el retardo no debe tener estructura.
- **Sentido físico:** el retardo debe crecer en rutas con quiebre fuerte (comeback, out) y ser casi nulo en rutas rectas.
- **Importa en el campo:** mayor retardo → más separación al lanzamiento.

### Cómo sabemos que es estadísticamente bueno
- **Fiabilidad:** split-half del retardo por CB (jugadas pares/impares). Si es < 0.5, el rasgo no es estable → se reporta y se agrega más (gate).
- **Varianza:** proporción atribuible a CB vs WR con intervalos (bootstrap por jugador).
- **Valor incremental fuera de muestra:** validación cruzada **dejando fuera a jugadores completos** (si un CB está en test, todos sus duelos lo están). Comparar: contexto → +40/peso → +Combine trackeado.
- **Control negativo:** permutar el Combine entre CBs → la ganancia debe desaparecer.
- **Pre-registro:** métrica principal = correlación parcial entre retardo del CB y su frenado/giro del Combine (controlando 40 y peso). Una sola prueba principal, el resto exploratorio.
- **Potencia:** con ~85 CB, se detecta r ≈ 0.3; si el resultado es nulo con IC estrecho, el hallazgo es "el retardo es lectura, no cuerpo" — **también es un resultado accionable**.

### Gate (semana 1)
≥ 40 CB con ≥ 15 duelos limpios, fiabilidad del retardo ≥ 0.5, validación sintética OK. Si falla → L1 se reduce al análisis por CB agregado o se pasa a L2 como principal.

---

## L2 — "LA MIGRACIÓN": cómo aprende un novato

### La idea
Las cigüeñas jóvenes migran explorando; con la experiencia se vuelven **más rápidas, más directas y más consistentes**. Los novatos NFL también. Medimos la **curva de aprendizaje** de cada novato (rutas más directas, más consistentes, quiebre más rápido) a lo largo de sus snaps y preguntamos:

> **¿El Combine predice dónde empieza el jugador, o qué tan rápido aprende?**

### Por qué
- El prompt pide literalmente **"position-specific player development protocols"**: esta es la línea que lo responde.
- Hipótesis fuerte y falsable: el Combine (cuerpo) predice el **punto de partida**, pero no la **velocidad de aprendizaje**. Si sí la predice → descubrimiento de draft enorme. Si no → "el aprendizaje es otra cosa que el Combine no mide" (también útil).
- Usa lo que el partido mide muy bien (rasgos de movimiento muy estables jugada a jugada).

### Fuente
- **Aikens et al. 2024 (cigüeñas, aprendizaje de la migración)** — modelos mixtos con pendiente por individuo; rectitud y consistencia de ruta entre repeticiones.

### Cómo se hace
1. **Métricas por ruta (WR, dentro de cada familia de ruta):** rectitud (desplazamiento neto / longitud), tiempo snap→quiebre, consistencia (distancia entre trayectorias normalizadas de la misma ruta en bloques de 4 partidos).
2. **Modelo de crecimiento:** `métrica ~ log(snaps acumulados) + contexto + (1 + log(snaps) | jugador)`.
3. **Combine como moderador:** ¿predice el **intercepto** (inicio) o la **pendiente** (aprendizaje)?
4. **Relevo:** a partir de cuántos snaps el dato de partido pesa más que el Combine para predecir la siguiente semana.

### Producto end-to-end
- **Draft:** "Perfil de arranque vs perfil de aprendizaje": qué esperar del prospecto en semana 1 y si hay señal sobre su ritmo.
- **Semana a semana:** **Monitor de desarrollo** por novato: su curva real vs la curva esperada para su perfil; alerta si se estanca o retrocede (posible lesión, cambio de rol).
- **Desarrollo:** qué componente mejora con snaps (técnica) y cuál no (cuerpo) → foco de entrenamiento por posición.

### Cómo se consume / interactividad
- **Writeup:** "rutas migratorias" — la misma ruta del mismo WR en semana 1, semana 17 y año 2, superpuestas y convergiendo; abanico de curvas de aprendizaje coloreadas por perfil del Combine.
- **Interactivo:** seleccionar jugador → su curva con banda esperada; deslizador de semana que anima cómo se "endereza" su ruta.

### Cómo sabemos que funciona
- **Construcción:** la rectitud y consistencia deben ser estables dentro de un bloque y cambiar entre bloques solo con experiencia.
- **Predicción real:** con las primeras N semanas se predice la segunda mitad de la temporada mejor que (a) solo el Combine y (b) solo el promedio de la posición.
- **Control:** la "mejora" no debe aparecer en métricas que no deberían aprenderse (p.ej., velocidad máxima).

### Cómo sabemos que es estadísticamente bueno
- **Pendientes individuales reales:** prueba de razón de verosimilitud/bootstrap de la varianza de pendientes (> 0).
- **Supervivencia:** los que no aprenden juegan menos → sensibilidad con pesos por probabilidad de seguir jugando y comparando subconjuntos con volumen fijo de snaps.
- **Validación temporal:** entrenar con 2023–24, probar en la primera temporada de la clase 2025.
- **Pre-registro:** métrica principal = rectitud de rutas con quiebre; hipótesis principal = Combine → intercepto sí, pendiente no.

### Gate (semana 1)
≥ 50 WR con ≥ 3 bloques de 4 partidos con ≥ 10 rutas por bloque; varianza de pendientes distinguible de cero.

---

## L3 (moonshot) — "LA BANDADA": la línea ofensiva como sistema

### La idea
En miles de jugadas hay **2 o más linieros novatos del mismo equipo** juntos. Medimos la línea como una bandada: **quién se mueve primero y quién sigue** (retardo entre compañeros), y si un liniero lento en reaccionar **amplifica** el desajuste a lo largo de la línea, como un coche que provoca un embotellamiento.

> **¿Hay linieros que "arrastran" a la línea y otros que la "estabilizan"? ¿El Combine lo anticipa? ¿Provoca presión?**

### Por qué
- Trench play es ejemplo del organizador, pero **nadie** lo tratará como sistema colectivo.
- Reutiliza el medidor de retardo de L1 (mismo código, otra arena).
- Figura espacio-tiempo de altísimo impacto visual.

### Fuente
- **Nagy et al. 2010 (palomas)** — jerarquía por retardo entre compañeros.
- **Stern et al. 2018 (ondas de tráfico)** — un agente puede amplificar o amortiguar la perturbación del grupo.

### Cómo se hace
1. Pares de linieros adyacentes de la cohorte en el mismo snap de protección de pase.
2. Retardo lateral entre compañeros tras el snap → red líder/seguidor.
3. Amplificación: el desajuste lateral del liniero B respecto de A crece o decrece.
4. Combine (arrancada lateral y frenado en drills de OL con el pipeline común) → posición en la jerarquía y amplificación; resultado: `pressure_allowed`.

### Producto
Panel "química de la línea": para cada combinación de linieros, quién va tarde y dónde se abre el hueco; ficha de prospecto OL: "¿estabilizador o amplificador?".

### Cómo sabemos que funciona / es estadísticamente bueno
Igual que L1 (validación sintética del retardo, placebo con jugadas de carrera hacia el lado opuesto, fiabilidad split-half, CV dejando fuera jugadores, permutación). 

### Gate (semana 1)
≥ 30 parejas de linieros adyacentes con ≥ 30 snaps de pase juntos. **Si no se cumple, L3 se descarta sin culpa.**

---

## Cómo encajan

| | L1 El Espejo | L2 La Migración | L3 La Bandada |
|---|---|---|---|
| Pregunta | ¿Cuerpo o lectura en el duelo? | ¿Dónde empieza y qué tan rápido aprende? | ¿Quién arrastra a la línea? |
| Posición | WR/CB | WR (luego DB) | OL |
| Paper núcleo | Palomas (+ peces opcional) | Cigüeñas | Palomas + tráfico |
| Producto semanal | Matchup board de CB | Monitor de desarrollo | Química de la línea |
| Producto draft | Ficha de espejo | Arranque vs aprendizaje | Estabilizador vs amplificador |
| Riesgo | Medio (n de duelos) | Medio (supervivencia) | Alto (n de parejas) |

**Recomendación:** entregar **una sola** al final (≤2000 palabras, <10 figuras). L1 es la apuesta; L2 se desarrolla en paralelo hasta el gate y gana si L1 falla; L3 solo si su gate pasa rápido, y como mucho entra como una figura dentro de L1 ("el mismo medidor también lee la línea").

**Checklist estadístico común (las tres):** pipeline único · CV dejando fuera jugadores completos · bootstrap por jugador · permutación del Combine como control negativo · fiabilidad reportada junto a cada correlación · una métrica principal pre-registrada · baseline fuerte (contexto + 40 + peso + puntaje NGS) · nulos reportados como decisiones.
