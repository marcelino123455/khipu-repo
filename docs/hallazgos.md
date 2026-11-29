# Hallazgos y mejor método (estado al 28-nov, noche)

> Síntesis para continuar la investigación. Cruza los nueve intentos con las fuentes:
> - `docs/lecturas.md`: la visita de 1549, Julien (1988), Urton y Brezine (2005, 2007) y *Textos andinos*;
> - la inauguración: `docs/fuentes/facebook-vid/README.md`;
> - la charla de etnohistoria de Alejo Rojas: `docs/fuentes/yt-vid/README.md`.
>
> - **Añadido el 29-nov:** los tres libros de Urton (2025 y dos artículos). Lo útil está en `docs/lecturas.md` §8: QU0131 como suma interna publicada, el formato proporcional de los quipus «reales», la razón 5:1, los duplicados como diseño y la procedencia como factor de confusión.
>
> La tabla de consenso se regenera con `python scripts/consenso.py`, que escribe `docs/consenso_metodos.csv`.

## 1. En una página

- **Mejor método hasta ahora: try-9** (bloques paralelos y firma de la asignación). Es el único que:
  - recupera solo una contabilidad **publicada** (Puruchuco);
  - usa nulos que conservan el redondeo de cada cuerda;
  - tiene una verificación independiente;
  - mide lo que la charla define como el núcleo del quipu: "totales que se dividen en partes iguales o proporcionales".
- **No mide el formato de las 6 categorías locales.** Ese formato lo miden try-5 y try-6, que son los intentos más alineados con la charla en ese punto, pero no tienen una validación fuerte. El siguiente paso es unir las dos cosas (§8).
- **Pregunta recomendada:** la principal sería la **3** (evidencia) y la secundaria la **1** (patrones). Nuestros resultados más sólidos son de validación: un control positivo recuperado, nulos calibrados y resultados negativos honestos. La pregunta 1 tiene una respuesta parcial: el formato completo de Huánuco no aparece, y hay pocos candidatos con apoyo de varios métodos. El equipo debe confirmarlo en el `README.md`.
- **Candidatos con más apoyo entre métodos:**
  - **QU0136** (Márquez): TDA, firma 2 + 4 y unidad del 1 %.
  - **QU0269↔QU0434**: un par de quipus con los mismos números en dos museos.
  - **QU0131** (Ica): un reparto proporcional exacto.
  - **QU0492** (Incahuasi): árbol de sumas (try-3), QuipuBLAST y unidad del 1 %.

## 2. Qué piden las fuentes (los criterios con los que juzgamos)

| Criterio | Fuente | En concreto |
| --- | --- | --- |
| Buscar el **formato**, no los valores absolutos | Charla §1.1 y §6 | "No deberíamos esperar que exista un quipu arqueológico con estos valores". El corpus tiene quipus de **ejecución o rendimiento**, no de planificación |
| **6 categorías locales**, en orden fijo | Charla §1.2–1.3; diapositiva 5 (`lecturas.md` §1b); visita de Canta 1549 (`fuentes/visita-canta-1549.md`) | Extractores → tejedores → pastores → productores → cazadores → artesanos (en Canta 1549 aparecen los mismos 6 oficios: mineros, roperos, ovejeros, chácaras, pajareros y alpargateros/olleros) |
| **El espaciado manda sobre el color** | Charla §1.4–1.5 | 6 grupos separados por espacio, o 2 colores alternados. Qué colores sean da igual: los de QU1001 los eligió Alejo |
| **Composición:** un total que se parte en partes iguales o proporcionales | Charla §1.7; Julien 1988; visitas de Huánuco y Canta 1549 | Pares 400/400 (o 10/10 en Canta), razones 2:1 (120:60 en Huánuco; 100:50 en Canta) y 10:1 (400:40 en Huánuco; 100:10 en Canta), unidad 40 = 1 % de 4.000 ("de cada cient yndios… tress") |
| En la costa **no hay cierre 500/500** | Charla §1.6; visita de Guaura y Canta 1549 (`fuentes/visita-canta-1549.md`, líns. 389–391 y 655–657) | La población costera no iba a la guerra (*"no daban ningunos por ser yungas"*, Guaura 1549), mientras que la sierra sí (*"çinquenta yndios para la guerra"*, Canta 1549), y el corpus es en un 90–98 % de Lima e Ica |
| **Fuera del modelo básico:** el 68, las cuerdas azules y verdes y las subsidiarias | Charla §2; Julien (el 68 es el sobrante) | Excluir G5 y las subsidiarias de QU1001 al comparar |
| **Puruchuco como control positivo** | Inauguración; Urton y Brezine 2005, 2007 | Jerarquía UR063/UR073 → UR064/UR068 → UR066/UR067 (`lecturas.md` §3) |
| **Comparar la lógica, no la silueta** | Urton y Brezine 2007, nota 4 | QU1001 es un quipu reconstruido a partir de un texto (*encipherment*) |
| Estructura compatible, nunca traducción; **NULL ≠ 0** | Bases; `lecturas.md` §3 | En Puruchuco, `no_knots` vale 0 dos veces y esconde un valor perdido otras dos |

## 3. Los nueve intentos frente a esos criterios

| Intento | Qué mide | Coherencia con las fuentes | Validación | Veredicto |
| --- | --- | --- | --- | --- |
| try-1 | Motivo `[A][B](relleno)[c1][c2]` | ✗ Depende del cierre c1/c2, que en la costa no se espera | 199 permutaciones, BH, test global p = 0,005 | Superado |
| try-2 | 9 rasgos, KMeans y distancia | ✗ `cierre_grande` pesa 0,64 | 1000 permutaciones en el top, BH | Superado |
| try-3 (oficial) | Árbol de sumas: pares, subtotales y mitades contra QU1001 depurado (G1–G4) | ✓ Pares y subtotales son composición. Corregido el 28-nov: sin cierre (ni regla ni referencia) y con el control de Puruchuco publicado. ✗ Su R5 no recupera Puruchuco, porque las relaciones publicadas son entre quipus | 4999 permutaciones por ficha, BH, test global p = 0,005 | Ranking útil: 8 fichas con q ≤ 0,10 |
| try-4 | TDA (picos, periodicidad y bloques) con Wasserstein | ✓ No depende de la escala, mira la forma. ✗ Cuesta explicarlo con las fuentes | 199 permutaciones en el top 25, BH | Complemento |
| try-5 | Grupos → tramos de color → valor (6 categorías, niveles N1–N4) | ✓✓ Es el formato de la charla, aunque exige alternancia exacta | 200 barajados por ficha | **Negativo honesto:** N4 = 0, y los reales quedan por debajo de los barajados |
| try-6 | Firma 2 + 4 | ✓ El espaciado manda sobre el color y los colores son intercambiables. ✗ Exige 2 + 4, y la charla acepta 6 tramos en un grupo o 6 grupos | Ninguna (filtro determinista) | Filtro de formato que hay que generalizar |
| try-7 | Contabilidad D1–D7 con N1, N2 y N3 | ✓ Unidad base, pares y 6 series | B = 999, BH, controles | Mostró que el redondeo explica los subtotales |
| try-8 | QuipuBLAST: alinear QU1001 | ✗ Compara la silueta y los valores con escala | 200 corpus nulos, consultas invertida y señuelo | El orden importa, pero no es específico de Huánuco (invertida 84 frente a 93). No sirve como método principal |
| **try-9** | Bloques paralelos (suma, duplicado, reparto) y unidad del 1 % | ✓✓ Composición sin escala ni cierre, Puruchuco, Julien. ✗ No mide las 6 categorías | Control positivo recuperado, N1v con 200 réplicas, N3c y N2 con 999, calibración, verificación independiente | **El mejor hasta ahora** |

## 4. Por qué try-9 es el mejor método (frente a la rúbrica)

- **Validación y coherencia (15 + 25 puntos).** Es el único intento que recupera una contabilidad **publicada** sin codificarla a mano.
  - A + B + C de UR068 (QU0292) = UR067 (QU0291): 11 iguales y 2 cercanas.
  - Contra UR066 (QU0290): 13 iguales y 1 cercana.
  - En los dos, p_hit = 0,005, y las discrepancias son **las mismas** que publica el artículo (2.904/2.908 y 161/162).
- **Responde a la objeción de try-7.** El nulo N3c conserva el redondeo de cada cuerda, así que lo que sobrevive no se explica por números redondos.
- **Mide lo que dice la charla:** "el quipu se arma con totales que se dividen en partes iguales o proporcionales; se puede leer de los parciales al total o del total a los parciales". Las relaciones R-SUMA y R-PROP son exactamente eso, en cualquier escala y sin exigir el cierre 500/500.
- **Da un resultado coherente sobre el género.** En QU1001, lo único significativo es la unidad del 1 % (18 de 26 cuerdas son múltiplos de 40; p ≈ 5·10⁻⁵). En el corpus esa firma es rara (3 fichas frente a 3,5 esperadas). Encaja con la charla: el corpus tiene quipus de ejecución, no asignaciones.
- **Solución computacional (25).** Búsqueda tipo BLAST con semillas, nulos por réplica, semilla fija y salidas reproducibles por hash. Dos supervisores lo verificaron con código propio (`try-9/VERIFICACION_*.md`).
- **Límites:**
  - no mide el formato de 6 categorías;
  - R-PROP solo compara bloques dentro de una misma ficha;
  - no admite huecos (UR073 no se encuentra);
  - no ve bloques de menos de 4 cuerdas (el 120:60 de QU1001);
  - el 33,9 % de las cuerdas no tiene valor.

## 5. Hallazgos, con su evidencia

1. **El control positivo de Puruchuco funciona** con el conjunto correcto (§4). Con el supuesto `no_knots` = 0 también salen los totales publicados de UR068 (3.498 ≈ 3.500; A 1.430, B 1.447, C 621) y el control interno de UR063. Pero ese supuesto falla 2 de 4 veces, así que NULL ≠ 0 se mantiene.
2. **En el corpus hay más aritmética entre bloques paralelos que por azar** (try-9, N1v con 200 réplicas):

   | Relación | Real | Media nula | p |
   | --- | --- | --- | --- |
   | Suma posición por posición | 15 | 1,85 | 0,010 |
   | Duplicados | 103 | 19,2 | 0,005 |
   | Repartos proporcionales | 20 | 1,55 | 0,015 |

3. **QU0131 (Ica, Berlín) es un reparto.**
   - Las cuerdas 1–8 son la suma de 9–16, 17–24 y 25–32.
   - Cada parte se lleva la misma fracción en las 8 posiciones: 33,9 %, 42,6 % y 23,5 %.
   - Es el mecanismo de Lupaca que describe Julien. La suma ya figuraba entre las sumas de Ascher (AS120) y la publica Urton (2025, fig. 34, p. 70, con análisis de Kononenko); la proporcionalidad constante no la encontramos descrita en ninguno de los dos.
   - Por eso la suma sirve de **control positivo intra-ficha** (reproducida el 29-nov: 7 de 8 posiciones exactas y una por 1). El hallazgo propio es la proporción constante (`lecturas.md` §8).
4. **QU0048 (Costa Sur) tiene un bloque resumen al principio.** Las cuerdas 1–18 son la suma de 19–36 y 37–54, como los totales al inicio que describe *Textos andinos*. Además, otro tramo suyo reaparece en QU0346 (Nazca).
5. **El redondeo explica los subtotales. La firma de Huánuco es la unidad, y es rara** (try-7 y try-9). Con un nulo que conserva el redondeo, no hay exceso de totales de grupo redondos (371 frente a 358,8; p = 0,21). Contra N2 sí lo hay (p = 0,001).
6. **El formato de las 6 categorías locales es raro.**
   - try-5: N4 = 0, y en todos los niveles los reales quedan por debajo de los barajados.
   - try-7 (análisis C): que haya 6 series alternas no supera al barajado de cuerdas (96 frente a 139,7), y solo supera al barajado de tramos (96 frente a 58,3).
   - try-6: 27 fichas tienen 2 + 4 exactamente una vez, y 11 sin valores ausentes.
7. **Consenso entre métodos** (`scripts/consenso.py`):
   - 19 quipus tienen apoyo en 2 o más métodos; por azar se esperarían 8,6 (P ≈ 0,0001).
   - **5 tienen 3 apoyos** (QU0136, QU0118, QU0269, QU0434 y QU0492); por azar se esperarían 0,42 (P < 0,0001).
   - Al quitar el cierre de try-3 (de la regla y de la referencia), QU0329, QU0051, QU0007 y QU0114 pierden ese apoyo. Lo ganan QU0076, QU0450, QU0506, QU0308 y QU0492, y QU0150 lo mantiene.
   - Es orientativo: los métodos no son independientes, y el par QU0269↔QU0434 cuenta dos veces.
8. **Incahuasi se repite** en métodos distintos: QU0492 (try-3, try-8 y try-9), QU0502 (try-3), y QU0501 y QU0485 (try-7). Fue un centro administrativo inca.
9. **Márquez se repite:** QU0136 y QU0118, ambos en Berlín, están entre los cuatro con 3 apoyos.

## 6. Fichas de los candidatos

| Quipu | Apoyos | Qué tiene | Cautela |
| --- | --- | --- | --- |
| **QU0136** (UR1124DETAIL1 / AS124DETAIL1, Márquez, Berlín; 23 cuerdas, sin NULL) | try-4 (q 0,036), try-6 (el más cercano), try-9 unidad (p_U 0,016) | Total 19.585 ≈ 20.000, con u₁ = 200. Cadena 2:1: **300 · 600 · 1.200**. Una cuerda grande sola: 2.800. Grupos 4.390 · 1.818 · 6.577 · 6.800. **G1 (blanco) es interdecimal**, como un conteo: 120, 106, 50, 73, 189, 320, 379, 972, 471, 1.610, 100. **G3–G4 son múltiplos de 400**: 400, 1.200, 2.800, 4.800, 2.000. Encaja con la distinción de Urton entre conteo e instrucción, y quizá con "lo programado frente a lo ejecutado" de Alejo. | Es un registro "DETAIL1" (una parte de AS124). p_U no sobrevive a BH. La lectura programado/ejecutado es una **hipótesis**. |
| **QU0269** (UR047, Museo Larco, Pueblo Libre) **↔ QU0434** (UR211, Berlín, Ica/Pisco) | QU0269: try-1, try-8, try-9 · QU0434: try-1, try-6, try-9 | Las 43 cuerdas de QU0269 reaparecen en QU0434 (cuerdas 48–90): 32 iguales, 5 distintas y 6 NULL (try-9, p 0,005). | Los **colores no coinciden** (35 % con la mejor correspondencia). Más que el mismo objeto catalogado dos veces, parecen quipus gemelos (Urton 2005, *duplicate accounts*). Hay que verificarlo en el Khipu Field Guide. |
| **QU0118** (UR1107 / AS107, Márquez, Berlín) | try-4, try-5 (N3), try-6 | Tiene el formato 2 + 4 y la alternancia LB/YB | Muchos NULL: la composición no se puede evaluar |
| **QU0131** (UR1120 / AS120, Ica, Berlín) | try-9 (suma y reparto, p 0,005) | Un total con tres partes proporcionales constantes (§5.3) | Solo un método. La suma ya estaba en Ascher y en Urton (2025): es control positivo, no hallazgo. Lo nuevo es la proporción constante |
| **QU0492** (UR270, Incahuasi) | try-3 (q 0,017), try-8, try-9 unidad (p_U 0,071) | Un tramo de 4.034 ≈ 4.000 con u₁ = 40 (8 múltiplos), pares 240/240 y 200/200, un grupo de 1.300 exacto | No es significativo con N3c |
| **QU0329** (UR107, Temple Radicati) | try-2 (era el n.º 1 de try-3 cuando puntuaba el cierre) | Cierre 20/21, mitades 133/104, subtotales 39 ≈ 41 | Dependía del cierre (R4), que la charla descarta en la costa. Sin el cierre sigue con score alto (0,98), pero p = 0,083 y q = 0,45 |
| **QU0552** (Huacho) | try-4, try-6 | Unidad propia de 133; 40 40 40 40; pares 266/266 y 667/667 | Los 40 caen en tramos distintos. Tiene cierre 500/500, raro en la costa |
| **QU0150** (Ica, Berlín) | try-3 (q 0,010, sin cierre: mitades 2.443 \| 1.911), try-4 | Subtotales alternos 573 · 1.210 · 660 · 1.215 · 696; cierre 183/183 | Es un registro tipo tabla (5 × 6), no 6 categorías |

## 7. Qué no se sostiene (no lo afirmamos)

- Que algún quipu reproduzca Huánuco completo, o tenga sus valores.
- Que el exceso de subtotales redondos sea evidencia del género: lo explica el redondeo.
- QU0333 como evidencia fuerte: es un artefacto del borde de escala (try-8).
- El cierre 500/500 como criterio en quipus de la costa.
- "Traducción", o que una relación numérica demuestre una "contabilidad".

## 8. Próximos pasos, por prioridad

1. **try-10: formato + composición**, el criterio de la charla (§5 de `yt-vid/README.md`). Se puede reutilizar `try-6/dos_cuatro.py` para grupos y tramos, y `try-9/bloques.py` para las relaciones y los nulos.
   - **Unidades:** 6 grupos seguidos separados por espacio, **o** 6 tramos que alternan 2 colores cualesquiera dentro de 1 o 2 grupos, que no se repitan como tabla. Se admiten 6 tramos en un grupo, no solo 2 + 4.
   - **Composición dentro de las unidades**, en cualquier escala: pares iguales, razón 2:1 repetida, razón 10:1, una cuerda grande sola, series del mismo valor, múltiplos de una unidad propia, y R-SUMA o R-PROP entre tramos.
   - **Opcional:** una parte estatal separada por un espacio mayor. **Sin exigir** el cierre 500/500.
   - **Referencia:** QU1001 depurado (sin G5 ni subsidiarias).
   - **Validación:** N3c (conserva el redondeo), barajado de tramos (conserva los tramos de color), controles positivos sintéticos (QU1001 insertado con ruido, como en try-8) y Puruchuco para las relaciones.
   - **Añadidos por Urton (2025), detalle en `lecturas.md` §8.4:**
     - QU0131 como segundo control positivo, dentro de la ficha.
     - Formato proporcional por conteo de cuerdas (grupos consecutivos 1:2) como rasgo de posición, con barajado de grupos como nulo.
     - La razón 5:1 como detector de sensibilidad.
     - Nulos y rankings **estratificados por procedencia**, y los pares duplicados contados una sola vez.
2. ~~**Corregir try-3 y los controles**~~ (hecho el 28-nov). Las reglas que salen de estos errores están en «Errores ya corregidos» de `AGENTS.md`.
   - **try-3, sin cierre en la regla:**
     - R4 ya no puntúa y queda como columna informativa.
     - El score usa R1–R3 y pide al menos 2 evaluables.
   - **try-3, sin cierre en la referencia:**
     - La referencia es QU1001 depurado (G1–G4: 800, 700, 800, 580).
     - R3 parte la ficha entera. Antes apartaba sus 2 últimos grupos, y R2 contaba G6 = G7 = 500.
     - Sensibilidad con G1–G5 (con el 68): salen los mismos 8 candidatos más QU0552.
   - **try-3, validación:** 4999 permutaciones por ficha, todo dentro del script; antes, el paso fino del top 20 se hacía aparte. Resultado: 210 fichas evaluables, 8 con q ≤ 0,10 y test global p = 0,005.
   - **try-3, control de Puruchuco:** usa la jerarquía publicada. R5 sale en 2 de 6 frente al 18 % del resto (P = 0,28), así que no discrimina: las relaciones publicadas son entre quipus. La diapositiva lo dice así.
   - **try-7, control de Puruchuco:** era el «try-4» del repo anterior. Pasa a la jerarquía publicada y recupera 1 de las 5 relaciones publicadas (el duplicado UR066 ↔ UR067), ninguna de las sumas.
   - **try-9:** lee el top 5 vigente de try-3 desde `try-3/out/ranking.csv`; antes lo tenía fijado en el código.
   - **Límite que no se puede corregir sin romper NULL ≠ 0:** solo 35 de las 210 fichas, y 1 de los 8 candidatos (QU0150), tienen las 3 reglas evaluables. R3 necesita la suma completa de todos los grupos. El ranking lo reporta en la columna `n_reglas`.
3. **Investigar los candidatos** en el Khipu Field Guide (`khipufieldguide.com/catalog/<KH>.html`) y en los databooks de Ascher:
   - QU0136/AS124 (¿dónde está el resto del registro?) y QU0118/AS107;
   - el par QU0269/UR047 ↔ QU0434/UR211;
   - las notas de AS120 (QU0131).
4. **Ampliar try-9:** R-PROP entre fichas, sumas con huecos (UR073) y bloques de menos de 4 cuerdas (el 120:60).
5. **Entrega:**
   - confirmar la pregunta principal en el `README.md`;
   - declarar el uso de IA: Claude (Claude Code), OpenAI Codex (try-8 y try-9a), Antigravity con Gemini (try-7 y try-9b) y lo que haya usado cada compañero;
   - las slides;
   - la demo.

## 9. Cómo continuar sin perder contexto

- **Reglas de datos:** las de `AGENTS.md`. NULL ≠ 0, la ficha es `quipu_id` + `record_index`, QU1001 nunca compite, y las semillas son fijas.
- **Patrón de trabajo de try-7, try-8 y try-9:**
  1. una `SPEC.md` escrita con todo el contexto;
  2. una implementación delegada;
  3. una verificación independiente con código propio (`VERIFICACION*.md`);
  4. una ronda de corrección como mucho.

  Conviene mantenerlo para try-10.
- **Página visual (privada) con QU1001 y los candidatos:** https://claude.ai/artifact/SY2QkXinfH1CRi3An7vKVM. Usa la numeración del repo anterior: su "try-6" es el try-9 de aquí, "try-5" es try-8 y "try-4" es try-7. Contiene valores del corpus, así que solo se comparte dentro del evento.
- **El repo anterior** (`diegorandolp/hack-quipu`, ahora privado) tiene `data/` y PDF oficiales **en el historial**. No debe volver a ser público sin limpiar ese historial. Este repo ignora `data/`, `*.sqlite` y `docs/books/`.
