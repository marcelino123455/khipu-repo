# Hallazgos y mejor método (estado al 28-nov, noche)

> Síntesis para continuar la investigación. Cruza los nueve intentos con las fuentes:
> - `docs/lecturas.md`: la visita de 1549, Julien (1988), Urton y Brezine (2005, 2007) y *Textos andinos*;
> - la inauguración: `docs/fuentes/facebook-vid/README.md`;
> - la charla de etnohistoria de Alejo Rojas: `docs/fuentes/yt-vid/README.md`.
>
> - **Añadido el 29-nov:** los tres libros de Urton (2025 y dos artículos). Lo útil está en `docs/lecturas.md` §8: QU0131 como suma interna publicada, el formato proporcional de los quipus «reales», la razón 5:1, los duplicados como diseño y la procedencia como factor de confusión.
> - **Añadido el 29-nov (madrugada): try-10** (formato de 6 unidades + composición, con todo lo de Urton). Resultados en §1, §3, §5.10–§5.13 y §6; detalle en `try-10/README.md`.
>
> La tabla de consenso se regenera con `python scripts/consenso.py`, que escribe `docs/consenso_metodos.csv`.

## 0. Estado final (29-nov, madrugada): lo que se presenta

- **Respuesta a la pregunta 3** (`README.md`, «Respuesta en una página»): una correspondencia es regularidad si sobrevive a cuatro pruebas: controles publicados recuperados sin codificarlos (Puruchuco, QU0131, QU0287, QU0067, QU1001) más un **control externo** (el detector reproduce las 6.956 sumas del Khipu Field Guide: Spearman 0,89, 90,5 % de recall; try-12); nulos que conservan lo que no se prueba (redondeo, orden menor, **orden mayor**); potencia medida (Huánuco sintético); y reglas de datos validadas (**cero verificado**, hueco medido, cuerdas rotas).
- **Resultado:** el formato completo de Huánuco no supera al azar (try-10, try-11, try-4-m); la **contabilidad ordenada por grupos** sí (grupos vecinos del mismo tamaño z = 14,3; dirección de las sumas 54,8 % frente a 50,2 % al permutar grupos; Locke y sumas internas). Coincide con las respuestas del mentor M5, M6 y M8 (`fuentes/mentoria.md`).
- **Top 5** (regla preregistrada de §9, `docs/top5_final.csv`): QU0343, QU0080, QU0094, QU0269 (+QU0434) y QU0006. QU0191 es el más cercano al formato. QU0136 sale por roturas (19/23).
- **Mejores métodos:** entre fichas, try-9; dentro de la ficha, try-10; **orden y datos, try-11; validación externa, try-12**; en la línea -m, la forma D de try-5-m.
- **Correcciones del 29-nov:** la proporción constante de QU0131 ya la anotó Ascher (no es nuestra); `group_spacing_cm` es el ancho del grupo en 150 quipus (error 10 de `AGENTS.md`); QU0458 es QU0118 leído al revés (error 12).

## 1. En una página

- **Mejor método hasta ahora: try-9** (bloques paralelos y firma de la asignación). Es el único que:
  - recupera solo una contabilidad **publicada** (Puruchuco);
  - usa nulos que conservan el redondeo de cada cuerda;
  - tiene una verificación independiente;
  - mide lo que la charla define como el núcleo del quipu: "totales que se dividen en partes iguales o proporcionales".
- **No mide el formato de las 6 categorías locales.** Lo hace **try-10** (29-nov), que une formato y composición con nulos calibrados:
  - recupera sin codificarlos los controles publicados QU0131 (suma interna, Urton 2025), QU0287 (6 columnas de UR063) y QU0067 (1:2 de Urton), además del bloque local de QU1001;
  - mide la potencia con un Huánuco sintético (87 % de detección del formato);
  - **resultado:** los bloques de 6 unidades del corpus no tienen más composición «tipo Huánuco» que la que da el redondeo (N3c: 9/131, p = 0,21). Es un negativo con potencia medida, coherente con la charla.
- **Pregunta declarada en el `README.md` (29-nov):** principal **3** (evidencia) y secundaria **1** (patrones). Nuestros resultados más sólidos son de validación: controles positivos recuperados (Puruchuco entre fichas, QU0131 dentro de la ficha), nulos calibrados, potencia medida y resultados negativos honestos.
- **Candidatos con más apoyo entre métodos:**
  - **QU0136** (Márquez): TDA, firma 2 + 4 y unidad del 1 %.
  - **QU0269↔QU0434**: un par de quipus con los mismos números en dos museos.
  - **QU0131** (Ica): un reparto proporcional exacto.
  - **QU0492** (Incahuasi): árbol de sumas (try-3), QuipuBLAST y unidad del 1 %.
  - **QU0506** (Armatambo) y **QU0413** (Huaca Pérez): entran con try-10 (formato + composición robusta a N1g) y suman 3 apoyos.
  - **QU0373** (Ica, Ullujalla y Callengo): suma interna nueva de try-10 (7 de 8 posiciones), que no encontramos descrita.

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
| **try-9** | Bloques paralelos (suma, duplicado, reparto) y unidad del 1 % | ✓✓ Composición sin escala ni cierre, Puruchuco, Julien. ✗ No mide las 6 categorías | Control positivo recuperado, N1v con 200 réplicas, N3c y N2 con 999, calibración, verificación independiente | **El mejor entre fichas** |
| try-1-m, try-2-m (compañero) | Filtro de 6 unidades (4 variantes) + composición sin barajado | ✓✓ Formato y composición de la charla, con fuente por criterio. ✗ Sin nulo | Controles positivos (QU1001, QU0287) | Top: QU0552 y QU0506; ninguna zona cumple los 4 criterios |
| **try-10** | Formato de 6 unidades (F-COL, F-ESP) + composición dentro (S_ADJ, S_UNI); 1:2 en cuerdas, Locke, sumas internas | ✓✓ Formato + composición + Urton 2025, sin cierre. ✗ El nulo del formato no es neutro; S_ADJ premia las series constantes | Perfil preregistrado con QU1001; N1v, N3c y N1g con B = 9.999; potencia con Huánuco sintético; controles QU0131, QU0287, QU0067; tests por región; verificación independiente | **El mejor dentro de la ficha.** Negativo con potencia para la composición; positivo para Locke y sumas internas |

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
   - Es el mecanismo de Lupaca que describe Julien. La suma y **también la proporción constante** ya las anotó Ascher (AS120: «p 2j /P 1j = 0.342…», transcrito en el Khipu Field Guide, `lecturas.md` §9), y Urton (2025, fig. 34) publica la suma.
   - Por eso QU0131 es un **control positivo intra-ficha** (reproducido el 29-nov: 7 de 8 posiciones exactas y una por 1), **no un hallazgo nuestro** (corregido el 29-nov: antes dábamos la proporción constante como propia).
4. **QU0048 (Costa Sur) tiene un bloque resumen al principio.** Las cuerdas 1–18 son la suma de 19–36 y 37–54, como los totales al inicio que describe *Textos andinos*. Además, otro tramo suyo reaparece en QU0346 (Nazca).
5. **El redondeo explica los subtotales. La firma de Huánuco es la unidad, y es rara** (try-7 y try-9). Con un nulo que conserva el redondeo, no hay exceso de totales de grupo redondos (371 frente a 358,8; p = 0,21). Contra N2 sí lo hay (p = 0,001).
6. **El formato de las 6 categorías locales es raro.**
   - try-5: N4 = 0, y en todos los niveles los reales quedan por debajo de los barajados.
   - try-7 (análisis C): que haya 6 series alternas no supera al barajado de cuerdas (96 frente a 139,7), y solo supera al barajado de tramos (96 frente a 58,3).
   - try-6: 27 fichas tienen 2 + 4 exactamente una vez, y 11 sin valores ausentes.
7. **Consenso entre métodos** (`scripts/consenso.py`, con try-10 desde el 29-nov):
   - 23 quipus tienen apoyo en 2 o más métodos; por azar se esperarían 11,3 (P < 0,0001).
   - **7 tienen 3 apoyos** (QU0118, QU0136, QU0269, QU0413, QU0434, QU0492 y QU0506); por azar se esperarían 0,66 (P < 0,0001). Contando una sola vez el par QU0269↔QU0434, quedan 6.
   - Antes de try-10 eran 19 y 5. Entran QU0413 y QU0506 por try-10 (formato + composición robusta a N1g).
   - Al quitar el cierre de try-3 (de la regla y de la referencia), QU0329, QU0051, QU0007 y QU0114 pierden ese apoyo. Lo ganan QU0076, QU0450, QU0506, QU0308 y QU0492, y QU0150 lo mantiene.
   - Es orientativo: los métodos no son independientes, y el par QU0269↔QU0434 cuenta dos veces.
8. **Incahuasi se repite** en métodos distintos: QU0492 (try-3, try-8 y try-9), QU0502 (try-3), y QU0501 y QU0485 (try-7). Fue un centro administrativo inca.
9. **Márquez se repite:** QU0136 y QU0118, ambos en Berlín, están entre los quipus con 3 apoyos.
10. **El formato de 6 unidades no lleva composición «tipo Huánuco» más allá del redondeo** (try-10).
    - Con N3c, solo 9 de 131 fichas con bloque de formato dan p ≤ 0,05 en los pares (se esperaban 6,6; p = 0,21), y 9 de 130 en la unidad (p = 0,20).
    - La prueba tiene potencia: el bloque local de QU1001 insertado en 100 fichas reales se detecta en el 87 % de los casos a escala 1 y 1/10 (N3c).
    - Con N1v sí hay exceso (38/196), pero sale en parte de la similitud de magnitudes entre grupos vecinos. Con N1g (barajar dentro del grupo) quedan 19/181 (p = 0,002), y QU1001 no lo muestra (p = 0,19).
    - **Ningún candidato fuerte es a la vez robusto a N1g y de tamaño comparable al bloque de Huánuco (≤ 40 cuerdas).**
11. **El formato solo no discrimina** (try-10). F-COL (6 tramos de 2 colores) sale en exceso frente al barajado de tramos (32 frente a 13,7), pero ese nulo está sesgado a la baja, como en try-7. F-ESP (6 unidades por espaciado) sale **menos** de lo esperado (346 frente a 411,5).
12. **QU0131, control positivo intra-ficha publicado, se recupera** (try-10, B3): G2 + G3 + G4 = G1, p = 0,0001, reparto constante 34 / 43 / 23 % (CV ≤ 0,05; ya anotado por Ascher, `lecturas.md` §9). Lo encontró el equipo en Urton (2025), una fuente que el reto no menciona. Además salen QU0048 y una suma nueva, **QU0373**. Las 6 sumas internas del corpus son de la costa sur.
13. **La regla de Locke se cumple más que por azar** (try-10, B2): 14 cuerdas superiores igualan la suma de sus colgantes vecinas, frente a 1,6 esperadas (p = 0,0001), en 8 fichas (la que más, QU0343 con 4). En cambio, el 1:2 en número de cuerdas de Urton solo aparece en QU0067 (q = 0,003) y no es un patrón regional (B1, p = 0,30).

## 6. Fichas de los candidatos

| Quipu | Apoyos | Qué tiene | Cautela |
| --- | --- | --- | --- |
| **QU0136** (UR1124DETAIL1 / AS124DETAIL1, Márquez, Berlín; 23 cuerdas, sin NULL; **19 de 23 cuerdas rotas**, ver error 11 de `AGENTS.md`) | try-4 (q 0,036), try-6 (el más cercano), try-9 unidad (p_U 0,016) | Total 19.585 ≈ 20.000, con u₁ = 200. Cadena 2:1: **300 · 600 · 1.200**. Una cuerda grande sola: 2.800. Grupos 4.390 · 1.818 · 6.577 · 6.800. **G1 (blanco) es interdecimal**, como un conteo: 120, 106, 50, 73, 189, 320, 379, 972, 471, 1.610, 100. **G3–G4 son múltiplos de 400**: 400, 1.200, 2.800, 4.800, 2.000. Encaja con la distinción de Urton entre conteo e instrucción, y quizá con "lo programado frente a lo ejecutado" de Alejo. | Es un registro "DETAIL1" (una parte de AS124). p_U no sobrevive a BH. La lectura programado/ejecutado es una **hipótesis**. |
| **QU0269** (UR047, Museo Larco, Pueblo Libre) **↔ QU0434** (UR211, Berlín, Ica/Pisco) | QU0269: try-1, try-8, try-9 · QU0434: try-1, try-6, try-9 | Las 43 cuerdas de QU0269 reaparecen en QU0434 (cuerdas 48–90): 32 iguales, 5 distintas y 6 NULL (try-9, p 0,005). | Los **colores no coinciden** (35 % con la mejor correspondencia). Más que el mismo objeto catalogado dos veces, parecen quipus gemelos (Urton 2005, *duplicate accounts*). Hay que verificarlo en el Khipu Field Guide. |
| **QU0118** (UR1107 / AS107, Márquez, Berlín) | try-4, try-5 (N3), try-6 | Tiene el formato 2 + 4 y la alternancia LB/YB | Muchos NULL: la composición no se puede evaluar |
| **QU0131** (UR1120 / AS120, Ica, Berlín) | try-9 (suma y reparto, p 0,005) | Un total con tres partes proporcionales constantes (§5.3) | Solo un método. La suma ya estaba en Ascher y en Urton (2025): es control positivo, no hallazgo. Lo nuevo es la proporción constante |
| **QU0492** (UR270, Incahuasi) | try-3 (q 0,017), try-8, try-9 unidad (p_U 0,071) | Un tramo de 4.034 ≈ 4.000 con u₁ = 40 (8 múltiplos), pares 240/240 y 200/200, un grupo de 1.300 exacto | No es significativo con N3c |
| **QU0329** (UR107, Temple Radicati) | try-2 (era el n.º 1 de try-3 cuando puntuaba el cierre) | Cierre 20/21, mitades 133/104, subtotales 39 ≈ 41 | Dependía del cierre (R4), que la charla descarta en la costa. Sin el cierre sigue con score alto (0,98), pero p = 0,083 y q = 0,45 |
| **QU0552** (Huacho) | try-4, try-6 | Unidad propia de 133; 40 40 40 40; pares 266/266 y 667/667 | Los 40 caen en tramos distintos. Tiene cierre 500/500, raro en la costa |
| **QU0150** (Ica, Berlín) | try-3 (q 0,010, sin cierre: mitades 2.443 \| 1.911), try-4 | Subtotales alternos 573 · 1.210 · 660 · 1.215 · 696; cierre 183/183 | Es un registro tipo tabla (5 × 6), no 6 categorías |
| **QU0506** (UR283, Armatambo) | try-3 (q 0,084), try-6 (2 + 4), try-10 (fuerte y robusto a N1g); también try-1-m y try-2-m (n.º 2) | Bloque F-ESP con pares, 2:1 y 10:1 por encima de N1v y N1g | Su mejor bloque F-ESP tiene 183 cuerdas, lejos de las 15 del bloque local de Huánuco |
| **QU0413** (UR190, Huaca Pérez) | try-1, try-7 (G_N3), try-10 (fuerte y robusto a N1g, p 0,0001) | Composición del bloque F-ESP (76 cuerdas) por encima de N1v y N1g | Solo una combinación del perfil evaluable (N3c poco informativo) |
| **QU0373** (UR149, Ica, Ullujalla y Callengo) | try-10 (B3, p 0,0001) | Las cuerdas 120–128 + 129–137 dan las 111–119 en 7 de 8 posiciones (601 = 324 + 277) | Un solo método. No la encontramos descrita, pero no revisamos todas las fuentes |

## 7. Qué no se sostiene (no lo afirmamos)

- Que algún quipu reproduzca Huánuco completo, o tenga sus valores.
- Que el exceso de subtotales redondos sea evidencia del género: lo explica el redondeo.
- QU0333 como evidencia fuerte: es un artefacto del borde de escala (try-8).
- El cierre 500/500 como criterio en quipus de la costa.
- "Traducción", o que una relación numérica demuestre una "contabilidad".

## 8. Próximos pasos, por prioridad

1. ~~**try-10: formato + composición**~~ (hecho el 29-nov; `try-10/README.md`, `try-10/VERIFICACION.md`). Lo que quedó fuera: unidades > 100 en S_UNI (QU0552 tiene 133), R-PROP entre fichas y las T de nivel −1. El plan original era:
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

## 9. Regla del top 5 final (preregistrada el 29-nov a las 03:55, antes de ver try-11 y try-12)

La pregunta 2 no es la nuestra, pero el jurado pide candidatos (pregunta secundaria 1). El top 5 se elige con esta regla, escrita **antes** de correr los enfoques finales:

1. **Universo:** quipus con ≥ 2 apoyos en `docs/consenso_metodos.csv`, más las fichas con q ≤ 0,10 en `try-11/out/ranking.csv` y las 10 primeras de `try-12/out/fichas.csv` (regla R2).
2. **No son candidatos:** los controles positivos publicados (QU0131, QU0287, QU0297, QU0288, QU0292, QU0290, QU0291, QU0067, QU0048) ni QU1001.
3. **Auditoría (descarta):** cada familia de duplicados cuenta una vez (QU0118↔QU0458, QU0269↔QU0434); una ficha con más de la mitad de las cuerdas rotas no puede apoyarse en evidencia de valores (`try-12/out/auditoria.csv`).
4. **Orden:** número de **familias de evidencia** independientes en las que la ficha tiene señal (q ≤ 0,10, o p ≤ 0,05 si el método no corrige):
   - **forma y orden** (try-6, try-1-m, try-5-m, try-10 formato, try-11);
   - **contabilidad** (try-3, try-7, try-9, try-10 posición, try-12 con nulos);
   - **sumas publicadas por el KFG** para ese khipu (externo).
   Desempates: que la señal se mantenga con R3 (sin cuerdas rotas) y con el nulo de orden mayor; luego, menos NULL.
5. Cada candidato se presenta con lo que coincidió, lo que **no** coincidió y lo que no se pudo evaluar. Nunca como «traducción».
