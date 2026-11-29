# Respuestas de mentoría (canal del evento, 28–29-nov)

> Preguntas que se hicieron en el canal de la hackatón y **respuestas del mentor** (Alejo Rojas y equipo de
> mentores). Lo que manda son las **respuestas**: las preguntas se resumen para dar contexto. Se recogió el
> 29-nov de madrugada. Son respuestas orales y breves: si contradicen la ficha QU1001, manda la ficha y la
> discrepancia se documenta (igual que con la inauguración, `facebook-vid/README.md`).
>
> Dónde se usa cada respuesta: última columna. «Regla» = cambia cómo trabajamos (ver `AGENTS.md`).

## 1. Respuestas

| # | Pregunta (resumen) | Respuesta del mentor (textual) | Qué cambia |
| --- | --- | --- | --- |
| M1 | ¿Qué es un grupo? Si espaciado y color no coinciden, ¿cuál define la unidad de suma? ¿Comparar por bloques grandes o por categorías? | «Grupos son de cuerdas colgantes. El grupo manda sobre el color. La unidad de suma es la misma que la de los sumandos. La comparación es por categorías y por macro categorías.» | Confirma posición > color. **Regla:** comparar en los **dos niveles** (6 categorías locales y macro estatal/local) |
| M2 | ¿Cómo se marcan los grupos? ¿Exigir los huecos de `group_spacing_cm` o basta el orden de cuerdas? | «Grupos son lo más importante. Pueden ser por los espacios vacíos o por los grupos cromáticos.» | Justifica a la vez las variantes por espacio (V2, F-ESP) y por color (V1, V3, F-COL) |
| M3 | ¿El 500 = 500 es parte del género? ¿Tienen que ser los valores más altos? | «500=500 es resultado de una división de un quipu de planificación estatal inca. Los valores altos en casos estructurales.» | Confirma que el cierre **no** es criterio (error 1 de `AGENTS.md`) |
| M4 | Una ficha con bloques y categorías pero sin cierres, ¿representa el género? | «Sin "cierres", como valores cerrados. Sí, lo más importante es el orden de las cuerdas.» | Un fragmento sin cierre **cuenta**. El **orden** es lo más importante |
| M5 | ¿Los quipus del corpus son de plan (bloques iguales) o de ejecución (desvíos)? | «La gran mayoría de quipus se esperan sean de ejecución. Los bloques iguales o desiguales no determinan la función. Lo que determina la función es el orden.» | **Regla:** el tipo de cuenta (asignación frente a ejecución) **no** es filtro de género; solo calificador. Lo que se prueba es el orden |
| M6 | Para el nulo, ¿qué orden importa más: el de las cuerdas dentro del grupo o el de los grupos completos? | «El orden mayor es más determinante.» | **Regla:** el nulo principal del orden permuta **unidades o grupos completos** (orden mayor), conservando su contenido |
| M7 | ¿La cuerda 1 es siempre el mismo extremo físico? | «Siempre desde la izquierda. En casos de algunos casos dudosos revisar el anclaje, V como R.» | Se lee en `recorded_order`; el anclaje recto/verso (`okr_cord.ATTACHMENT_TYPE`) solo se revisa en casos dudosos |
| M8 | ¿Cuáles son los 10 pasos del «algoritmo constructivo»? ¿El emparejamiento 400+400, 150+150, 200+200 es típico del género? | «10 pasos constructivos: selección de material, hilado, teñido, torcido, cordón, ordenamiento, color, nudo, marca. 400+400... es típico de un plan inca de la sierra. El dataset sería de quipus de ejecución de la Costa, excepto los de Leymebamba y Arica.» | Los **pares iguales** son de plan serrano: en la costa no se exigen (solo informan) |
| M9 | ¿Un registro del género tiene 20–45 colgantes o puede tener más de 100? | «El número de cuerdas no determina la función si no se relaciona con el nivel administrativo, valores menos detallados y menos cuerdas de nivel superior.» | El tamaño no es filtro de género. Un nivel administrativo alto tiene **menos cuerdas y valores menos detallados** |
| M10 | Una colgante sin nudos: ¿cero, dato perdido o «no aplica»? | «Sin nudos=0.» | **Regla (cero verificado, §2):** `no_knots` en cuerda **entera** = 0; en cuerda rota sigue siendo NULL |
| M11 | ¿Es plausible que fichas de Ica y Pachacamac sean de este género? | «La procedencia no determina la función, pero lugares importantes pueden ayudar.» | La procedencia no filtra; un centro administrativo (Incahuasi, Pachacamac, Puruchuco) es contexto, no prueba |
| M12 | «Local (otros)» dice 68 + 80 + 40, pero la ficha tiene 68, 40, 40. ¿Las dos GG de 40 son los 80 cargadores? ¿Faltan las vírgenes? | «Sí, es 68+80+40 y no hay registro de vírgenes.» | G5 = 68 + (40 + 40 = 80 cargadores). Sigue fuera del modelo básico (error 2) |
| M13 | ¿Los quipus comparten las mismas reglas de colores, orden, notación de nudos y servicios? | «Colores no, es relativo a cada localidad. Orden sí, eso es estándar. Notación de nudos sí, es estándar. Servicios sí, es estándar.» | **Regla:** el color solo vale como **frontera** (qué color sea da igual); el **orden** de las categorías es estándar y se puede comparar entre quipus |

## 2. La regla del «cero verificado» (M10 + datos)

- El mentor dice que una colgante **sin nudos vale 0**. Pero en nuestros datos `value_status = 'no_knots'`
  mezcla dos cosas: cuerdas enteras sin nudos (un 0 real) y cuerdas **rotas** que perdieron la parte con nudos.
- La terminación de cada cuerda está en `data/large/quipus.sqlite` (`okr_cord.TERMINATION`: B rota, C cortada,
  R deshilachada, K termina en nudo, U sin terminar, D doblada). En las cuerdas de nivel 1 con `no_knots`:
  7.171 K, 785 U, 6 D (enteras), 3.268 B, 296 R, 1.019 sin dato.
- **Comprobación con el control publicado de Puruchuco** (`docs/lecturas.md` §3): los dos casos donde `no_knots`
  escondía un valor perdido son **cuerdas rotas y cortas**: QU0291 #28 (B, 6 cm; debería valer 5) y QU0290 #31
  (B, 3,5 cm; debería valer 161). Casi todas las demás cuerdas `no_knots` de UR066/UR067/UR068 son enteras
  (K). Que la regla acierte en las 4 posiciones comprobables se verifica con código en el intento que la usa.
- **Regla:** `no_knots` + terminación K, U o D → **0**. Terminación B, R, C, vacía o registro sin terminación
  (fichas `as1_as9:`) → **NULL**. `invalid_contribution` y `omitted_knots` → NULL siempre.
- Los intentos anteriores al 29-nov usan NULL ≠ 0 para todo `no_knots` y no se rehacen; los intentos nuevos
  usan el cero verificado como análisis principal y NULL ≠ 0 como sensibilidad (o al revés, si lo dicen).

## 3. Qué no cambia
- QU1001 depurado (G1–G4) sigue siendo la referencia; G5, G6–G7 y las subsidiarias quedan fuera.
- «Estructura compatible», nunca «traducción».
- El color concreto no se compara entre quipus (M13), como ya decía la charla («tu blanco es mi marrón»).

## 4. Comprobaciones en los datos que se apoyan en estas respuestas (29-nov)
- **M7, dirección de lectura.** QU0458 (UR237) es QU0118 (AS107) leído al revés: mismo museo (Berlín), misma
  secuencia invertida salvo 3 cuerdas. El sentido de `recorded_order` depende del registrador, así que el
  «siempre desde la izquierda» del mentor no está garantizado en el corpus: hay que contar esa pareja una vez.
- **M2, grupos por espacio.** `group_spacing_cm` no siempre es el hueco: en 150 de 368 quipus es el ancho del
  grupo (`AGENTS.md`, error 10). Los grupos por espacio se comparan con el **hueco medido** de `okr_cord_cluster`.
