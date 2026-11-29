# Guion del pitch (3 minutos, ampliable a 5)

Sigue el orden que recomendó la organización: **1) qué problema resolvimos, 2) demo (video de 1 minuto), 3) base técnica, 4) qué falta resolver.** En medio va la idea con un ejemplo, para que la demo se entienda.

Las bases dan dos duraciones: **3 + 2** o **5 + 3** minutos (`docs/cronograma.md`). Este guion es para **3 minutos**. Las líneas «Si hay 5 minutos» se añaden cuando el tiempo es mayor.

- **Slides principales:** 5 (la portada cuenta). Las slides 6 a 16 son de **respaldo**, solo para las preguntas.
- **Jurado:** unas 5 personas, mezcla de quipus y datos. Usamos palabras de quipus (grupo, cuerda, suma, Huánuco) y evitamos la jerga de estadística: en vez de «p = 0,0001», decimos «ninguna de 9.999 mezclas».
- **Estilo:** frases cortas, una idea por frase, hablar despacio.

| Slide | Tema | Tiempo |
| --- | --- | --- |
| 1 | Portada: el problema (pregunta 3) | 0:15 |
| 2 | La idea y un ejemplo (QU0131) | 0:40 |
| 3 | Demo (video de 1 minuto, comentado en vivo) | 0:50 |
| 4 | Cómo lo hicimos (base técnica) | 0:30 |
| 5 | Qué encontramos y qué falta | 0:35 |
| | **Total** | **2:50** (10 s de margen) |

---

## Slide 1 · Portada: el problema (0:15)

**Dice:**
> Buenos días. Somos hack-quipu. Resolvimos la pregunta 3 del reto: cuando un quipu se parece al de Huánuco, ¿cómo saber si es una regla y no una casualidad?
> Se lo mostramos con un ejemplo.

**Muestra:** el título y la pregunta.

---

## Slide 2 · La idea y un ejemplo (0:40)

**Dice:**
> Nuestra idea es simple: un parecido es real si resiste el azar.
> Veamos el quipu QU0131. Tiene cuatro grupos de ocho cuerdas. En la cuerda 1: 8.731 más 11.730 más 5.230 da 25.691, que es el valor del grupo 1. Lo mismo en la cuerda 2 y en la 3. Se cumple en 7 de las 8 cuerdas.
> Esta suma ya la había publicado Urton. Nuestro método la encontró solo.
> Ahora la prueba: mezclamos los números de la ficha 9.999 veces. Ninguna mezcla repite una suma así. Eso es una regla, no una casualidad.

**Muestra:** la tabla; señalar una fila (por ejemplo, la cuerda 1) y luego la caja «La prueba del azar».

**Si hay 5 minutos, añade:** «Esta misma lógica la aplicamos al corpus completo, y no solo a las sumas: también a pares, razones 2 a 1 y orden de los grupos. El número de mezclas va de cientos a miles según la prueba.»

---

## Slide 3 · Demo (0:50)

La slide es solo una pausa. Se reproduce el **video grabado** de la web (máximo 1 minuto) a pantalla completa y se comenta en vivo.

**Link del video (también en la slide):** <https://drive.google.com/file/d/1350c5Rn-HLsKpXZuPChfqcTmTUEO6Ixy/view?usp=sharing>

**Dice (sobre el video):**
> Esta es la demo. Primero, el modelo de Huánuco, dibujado desde el corpus oficial.
> Ahora los controles: el método encuentra lo que ya está publicado.
> Aquí el top 5. Abrimos uno en el explorador y vemos sus grupos.
> Y la prueba en vivo: mezclamos el orden de las unidades y vemos qué dice el azar.

**Guion del video (≈ 55 s, grabar la web en `diegorandolp.github.io/hack-quipu-demo`):**

| Segundo | Qué se ve | Sección de la web |
| --- | --- | --- |
| 0–8 | El quipu de Huánuco con sus grupos | «El modelo» |
| 8–25 | Los controles que el método recupera (Puruchuco, QU0131) | «Validación» |
| 25–40 | El top 5; clic en **QU0080** y se abre en el explorador | «Candidatos» y «Explorador» |
| 40–55 | Elegir 6 unidades y ver el resultado frente a las 720 maneras de ordenarlas | «Prueba en vivo» |

**Consejos para grabar:** pantalla 1080p, zoom del navegador al 125 %, cursor visible, sin sonido (el comentario es en vivo), exportar en MP4. **Plan B:** si el video falla, abrir la URL y recorrer las mismas cuatro secciones.

---

## Slide 4 · Cómo lo hicimos (0:30)

**Dice:**
> ¿Cómo lo hicimos? No usamos aprendizaje automático. Hicimos un detector de reglas y una prueba de azar.
> Uno: los 587 quipus del corpus. Dos: el detector busca grupos que suman a otros grupos. Tres: mezclamos los datos muchas veces y medimos cuánto lo iguala el azar. Cuatro: lo comprobamos con controles: Puruchuco, QU0131, el Khipu Field Guide y un Huánuco falso que escondimos.
> Todo está en Python. La demo es una web en JavaScript que lee el corpus oficial en vivo.

**Muestra:** los cuatro cuadros de izquierda a derecha, y la caja «Herramientas».

**Si hay 5 minutos, añade:** «El azar conserva el redondeo de cada cuerda, para no confundir números redondos con sumas. Y corregimos por mirar muchos quipus a la vez. La semilla es fija: todo se repite con un comando.»

---

## Slide 5 · Qué encontramos y qué falta (0:35)

**Dice:**
> ¿Qué encontramos? El formato completo de Huánuco no aparece: son 9 fichas, y el azar daría 6,6. Pero las sumas ordenadas por grupos sí: 54,8 por ciento, contra 50,2 al mezclar los grupos.
> Tiene sentido: el corpus es de quipus de ejecución, no de planificación.
> Estos son los cinco quipus con más evidencia.
> ¿Qué falta? Probar con quipus de la sierra, porque el corpus es casi todo costa. Las cuerdas rotas pueden falsear valores. Y falta que un especialista lea estos cinco: nosotros solo decimos «estructura compatible», no traducción.
> Gracias.

**Muestra:** las dos columnas y, al final, la caja del top 5.

**Si hay 5 minutos, añade:** «QU0080 es de Arica, la excepción costera que nombró el mentor. El más cercano al formato de Huánuco es QU0191. Dejamos fuera a QU0136 porque 19 de sus 23 cuerdas están rotas.»

---

## Preguntas probables (respuestas cortas)

| Pregunta | Respuesta | Respaldo |
| --- | --- | --- |
| ¿Qué pregunta resolvieron? | La 3 (evidencia) como principal y la 1 (patrones) como secundaria. | 6 |
| ¿Usaron grafos o modelos de ML? | No. Probamos más de diez intentos, entre ellos topología (TDA) y un alineamiento tipo BLAST. Lo que sobrevivió fue un detector de reglas con pruebas de permutación. | 15 |
| ¿Por qué no hay quipus como Huánuco? | El corpus es de ejecución y de la costa; Huánuco es un plan de la sierra (lo dijo el mentor). Y el método sí detecta un Huánuco falso escondido: 200 de 200. | 11 y 15 |
| ¿Qué significa «mezclar al azar»? | Cambiamos al azar los números o los grupos de cada ficha y repetimos muchas veces. Contamos cuántas veces el azar iguala lo real. Semilla fija. | 12 |
| ¿Por qué «sin nudos» vale cero? | El mentor lo confirmó. Solo en cuerdas enteras; si la cuerda está rota, es desconocida. | 9 |
| ¿Por qué no usan el cierre 500 = 500? | Es de un plan de la sierra y en la costa no se espera. Antes nos dio un falso primer lugar. | 10 |
| ¿Cómo comprobaron el método? | Con Puruchuco, QU0131, el Khipu Field Guide (90,5 % de sus sumas) y un Huánuco falso. | 7 y 8 |
| ¿Es una traducción del quipu? | No. Solo decimos «estructura compatible». | 16 |
| ¿Qué hicieron con IA? | Claude Code, Codex y Antigravity/Gemini; cada parte está declarada en el README. Podemos explicar cada módulo. | 16 |
| ¿La regla del top 5 se escribió antes de ver los resultados? | Antes de correr los **dos análisis finales** (orden y sumas del Khipu Field Guide): quedó en `docs/hallazgos.md` a las 03:55 del 29-nov y en git a las 03:57. Ya habíamos visto los diez intentos anteriores, así que no decimos «antes de ver todo». | — |
| ¿Por qué hay quipus duplicados? | Contamos una sola vez cada familia: QU0269 = QU0434, y QU0458 = QU0118 leído al revés. | — |

## Lista antes de subir al escenario
- [ ] Video de la demo (link de Drive de la slide 3): descargado y probado en el computador del evento; no depender de internet.
- [ ] Demo abierta en otra pestaña (`diegorandolp.github.io/hack-quipu-demo`) como plan B.
- [ ] `entrega/slides/slides.pdf` en pantalla completa, en la slide 1.
- [ ] Alguien controla el tiempo: aviso a los 2:30.
- [ ] Si el tiempo es de 3 minutos, **saltar las líneas «Si hay 5 minutos»**.
