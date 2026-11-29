# try-2-m: composición de valores ("partes que suman un todo")

## La idea

`try-6` y `try-1-m` deciden **dónde** podría estar el bloque de las 6 categorías locales: por grupos y cambios de color. Este intento se pregunta **si los números de ese bloque están armados como los de Huánuco**.

Hay tres reglas de partida:

- **No se comparan valores absolutos.** Alejo: "no deberíamos esperar que exista un quipu arqueológico con estos valores" ([docs/fuentes/yt-vid/README.md](../docs/fuentes/yt-vid/README.md), §1.1).
- **No se baraja.** El barajado cambia justo la estructura que se mide; ver [try-6/README.md](../try-6/README.md), "Sin barajado".
- **Cada criterio tiene que tener una fuente.** Si no la tiene, se descarta o se marca como suposición del equipo.

Cómo correrlo, desde la raíz del repo:

```
python try-2-m/composicion.py
```

El script lee:

- los candidatos de `try-6/out/hallazgos.csv` (columna `seleccionado`);
- los de `try-1-m/out/hallazgos.csv`, si ese archivo existe (usa sus columnas `cuerda_ini` y `cuerda_fin`).

La **zona local** de cada candidato es el rango de cuerdas que declaró el filtro estructural.

## Grafo de decisiones

```mermaid
flowchart TD
  A[Candidato estructural<br/>try-6 / try-1-m] --> Z{Zona local<br/>≤ 40 cuerdas?}
  Z -- no --> NE[C1 y C2 no evaluables:<br/>en zonas largas las relaciones salen por tamaño]
  Z -- sí --> C1[C1 unidad común]
  Z -- sí --> C2[C2 proporciones del documento]
  A --> C3[C3 partición en partes iguales]
  A --> C5[C5 espacio mayor antes de la zona]
  A --> C4[C4 cuerda-suma<br/>se reporta, no puntúa]
  A --> C6[C6 cierre 500/500<br/>se reporta, no puntúa]
  A -.-> X1[ABAB 120 60 120 60<br/>DESCARTADO]
  A -.-> X2[Valores redondos<br/>DESCARTADO como exigencia]
  A -.-> X3[Barajado<br/>DESCARTADO]
  C1 & C2 & C3 & C5 --> R[Orden: n.º de criterios cumplidos<br/>desempate: C2, luego menos faltantes]
```

| Nodo | Evidencia a favor | Evidencia en contra o límite | Decisión |
| --- | --- | --- | --- |
| **C1 unidad común** | Los servicios se armaban con 1 casa por pachaca: 40 pachacas × 1 % = 40 (Julien 1988, p. 264 → [docs/lecturas.md](../docs/lecturas.md) §2). Unidad base 40 (charla, `docs/fuentes/yt-vid/README.md` §1.7) | En otra provincia la unidad cambia. Una unidad 10/100/1000 es solo redondeo decimal | **Aceptado**: es la mayor unidad u ≥ 10, sin contar 10, 100 ni 1000, que divide a ≥ 80 % de los valores conocidos de la zona. En Huánuco sale **u = 40** |
| **C2 proporciones** | En el documento de 1549 están plumas 120 : miel 60 (**2:1**), cumbicos 400 : tintes 40 (**10:1**), ovejas 240 (**cuerda sola grande**) y la serie 40 40 40 (Helmer 1955–56 → [docs/lecturas.md](../docs/lecturas.md) §1) | — | **Aceptado**: fracción de esas 4 relaciones presentes; cuenta si es ≥ 0,5 |
| ABAB (120 60 120 60) | Solo aparece en la ficha QU1001 | Lo agregó Alejo; el oro y la plata responden a otra pregunta (Helmer 1955–56 → [docs/lecturas.md](../docs/lecturas.md) §1 y §1b) | **Descartado** |
| **C3 partición** | Un total se divide en partes iguales: 1.000 → 2 × 500 (Urton y Brezine 2007, p. 362). Los pares 400+400, 150+150 y 500+500 (charla §3 y §6) | En fichas largas siempre aparece algún par | **Aceptado**: ≥ 2 pares de vecinas iguales (≥ 10) que sean ≥ 20 % de los pares evaluables. *El umbral del 20 % es una suposición del equipo; QU1001 da 10/25* |
| **C4 cuerda-suma** | Las sumas van en una cuerda aparte o en la primera colgante (Pärssinen y Kiviharju 2004, PDF 7). Puruchuco usa sumas entre niveles (Urton y Brezine 2007, p. 368) | **QU1001 no la tiene**: sus totales son implícitos. Con valores chicos coincide por azar | **Se reporta, no puntúa** (tolerancia 1 % de la suma, sin mínimo) |
| **C5 contraste** | Alejo: espacio entre la parte estatal y la local, y "el criterio general sería el espaciado" (charla §4 y preguntas). En QU1001 el espacio antes de G3 es 4 cm y la mediana 2,5 | Los centímetros de QU1001 son ilustrativos. En el corpus, `group_spacing_cm` está en el 99,7 % de las cuerdas | **Aceptado**: el espacio después del grupo anterior a la zona es mayor que la mediana de espacios de la ficha |
| **C6 cierre 500/500** | Existe en QU1001 | En la costa no se espera (charla §10). Julien 1988 p. 268: las listas de servicios de costa y sierra eran distintas | **Se reporta, no puntúa** |
| Valores redondos | Las instrucciones del Estado traen valores decimales o proporcionales | Las cuentas locales traen valores irregulares, por ejemplo 41, 89, 53 (Urton y Brezine 2007, p. 371) | **No se exigen** |
| Zona ≤ 40 cuerdas | La zona local de Huánuco tiene 15 cuerdas | En zonas de 50 a 100 cuerdas, C1 y C2 se cumplen por tamaño | *Suposición del equipo*: C1 y C2 no se evalúan si la zona supera 40 cuerdas |

## Método final

Por cada zona local se calcula C1, C2, C3 y C5; C4 y C6 solo se reportan. El **orden** sigue estas reglas, sin pesos:

1. número de criterios cumplidos (C1, C2 ≥ 0,5, C3 y C5);
2. C2 más alto;
3. menos valores faltantes en la zona.

Las columnas de `out/puntajes.csv`:

- cada criterio, con su detalle (`unidad`, `C2_detalle`, `pares_iguales`, `C4_detalle`, `espacio_previo_cm`);
- `zona_cuerdas`, `faltantes_zona` y `no_evaluable`;
- `fuente` (try-6 o try-1-m) y `costa` (según la procedencia).

La salida completa de la última ejecución está en `out/salida.txt`.

## Controles (`out/controles.csv`)

| Control | Resultado | ¿Pasa? |
| --- | --- | --- |
| QU1001, zona G3+G4 (cuerdas 7 a 21) | C1 = 1 (**u = 40**), C2 = **1,00** (2:1, 10:1, sola grande y serie), C3 = 1 (10/25), C5 = 1, C4 = 0, C6 = 1 | ✅ Cumple todo lo que su documento respalda. C4 = 0 es lo esperado |
| UR68 = QU0292, suma ≈ 3.500 (Urton y Brezine 2007, p. 373) | Las cuerdas con valor suman 3.501, pero **22 cuerdas no tienen valor registrado** | ⚠️ **No evaluable.** Como vacío ≠ 0 ([AGENTS.md](../AGENTS.md), regla 1), la suma total no se conoce. Una versión anterior de este control sumaba ignorando los vacíos y lo daba por cumplido; está corregido |
| UR67 = QU0291 contiene 2.904 y 161 (p. 368) | Sí | ✅ |
| Puruchuco con C4 | QU0297 (UR73) c67 = suma de G1 (10); QU0292 (UR68) c73 = suma de G6 (13) | Parcial: hay cuerda-suma, con valores chicos |
| Puruchuco con C1 y C2 | Fichas de 32 a 111 cuerdas, completas | No evaluable con el tope de 40 cuerdas. Su lógica es otra (seriación de 4 colores y sumas **entre** quipus) |

## Resultados

Se evaluaron **126 zonas de 100 quipus**: 27 de try-6 (todas también en try-1-m) y 99 solo de try-1-m. **50 zonas son de costa.**

**Cuántas zonas cumplen cada criterio:**

| Criterio | Zonas que lo cumplen | Zonas evaluables |
| --- | --- | --- |
| C1 | 2 | — |
| C2 ≥ 0,5 | 28 | 88 |
| C3 | 14 | — |
| C5 | 58 | 93 |
| C4 (solo reportado) | 55 | — |
| C6 (solo reportado) | 0 | — |

**Reparto por número de criterios cumplidos:**

| Criterios cumplidos | 0 | 1 | 2 | 3 | 4 |
| --- | --- | --- | --- | --- | --- |
| Zonas | 48 | 56 | 20 | 2 | **0** |

**Ninguna zona cumple los 4 criterios.**

### Top 10

| # | Quipu (zona) | Procedencia | Criterios | Evidencia |
| --- | --- | --- | --- | --- |
| 1 | **QU0552** (G3+G4, c7–12) | Huacho (costa) | 3 (C1, C2, C3) | `20 \| 133 ┊ 40 \| 40 \| 40 \| 40`: unidad 20, serie de cuatro 40 y cuerda sola grande (133). No tiene espacio mayor antes de la zona |
| 2 | **QU0506** (G13+G14, c157–164) | Armatambo (costa) | 3 (C2, C3, C5) | `90 4 \| ? 17 ┊ 40 \| 40 \| 80 \| 20`: par 2:1 (40 → 80 → 20) y cuerda grande; 28/53 pares iguales en la ficha. Falta 1 valor |
| 3 | QU0552 (G1–G6, c1–16) | Huacho | 2 (C2 0,75, C3) | La misma ficha con la zona de 6 grupos de try-1-m: 2:1, cuerda sola grande y serie |
| 4 | QU0030 (G8–G13) | "Aankoop" | 2 (C2 0,75, C5) | 10:1 (20 → 2), cuerda grande y serie 100 100 100. Zona de 30 cuerdas con valores de 2 a 2.565 |
| 5 | QU0492 (G13–G20) | Incahuasi | 2 (C2 0,75, C5) | 2:1 y serie; además cuerda-suma c105 = 1.296 ≈ G7 (1.300). 8 faltantes |
| 6 | QU0233 (G62–G67) | Leymebamba (sierra) | 2 (C2 0,75, C5) | 2:1 y serie; cuerda-suma c40 = G29 (24). 14 faltantes |
| 7 | QU0186 (G2–G7) | Ica–Pisco | 2 (C2 0,5, C5) | `3 25 3 24 3 16 2 14 3 10 1 6`: 10:1 (10 → 1) y cuerda grande. Valores de 1 a 25 |
| 8 | QU0226 (G2–G7) | — | 2 (C2 0,5, C5) | 2:1 y cuerda grande; cuerda-suma c33 = G5 (32) |
| 9 | QU0392 (G3–G8) | Ica, Callango | 2 (C2 0,5, C5) | 2:1 y serie de ≥ 3 iguales |
| 10 | QU0007 (G5–G12) | — | 2 (C2 0,5, C5) | 2:1 y cuerda grande; cuerda-suma c20 = G5 (131) |

QU0136, el más parecido visualmente según try-6, queda en el **puesto 26**: solo cumple C2 (0,5: 2:1 y cuerda grande). No tiene unidad común, ni pares iguales, ni dato de espacio antes de la zona.

## Límites

- **C1 casi no se cumple (2 zonas).** Cuadra con Urton y Brezine 2007 (p. 371): las cuentas locales tienen valores irregulares. La unidad común es propia de la planificación, como en Huánuco.
- **C2 sigue siendo sensible al tamaño de la zona**, incluso con el tope de 40 cuerdas. Una zona de 30 cuerdas tiene más pares donde encontrar un 2:1.
- **El tope de 40 cuerdas y el umbral del 20 % en C3 son suposiciones del equipo**, aunque calibradas con QU1001.
- **C5 usa `group_spacing_cm`.** No se sabe si los registradores midieron igual en todos los quipus, y en QU1001 ese dato es ilustrativo.
- **Puruchuco no sirve como control para C1 y C2** con este diseño: su composición es **entre quipus** (UR63 → UR68 → UR67), no dentro de una zona de 6 categorías.
- **El resultado depende de los candidatos de try-1-m**, que se generaron en paralelo. Si cambian, hay que volver a correr el script.
- **Costa frente a sierra.** Huánuco es un quipu de **sierra**, y sus categorías locales tienen contenido de sierra: pastores de llamas (240), coca, plumas y miel (Helmer 1955–56 → [docs/lecturas.md](../docs/lecturas.md) §1). En la costa, las fuentes dicen dos cosas:
  - **Cambia el contenido.** Julien (1988, p. 268) dice que había **listas de servicios distintas** para la costa y la sierra. Alejo lo confirma para el cierre: la población de la costa no iba a la guerra, así que **el 500/500 no debería aparecer** ([transcripción](../docs/fuentes/yt-vid/trans-etohistoria-quipu-huanuco.txt), preguntas finales). Por eso C6 no puntúa.
  - **Podría mantenerse la forma.** Alejo dice que la secuencia de 6 categorías es "lo más estándar inca" y que en los quipus de Lima e Ica "deberíamos encontrar alguna forma de representación de esta escala local". Puruchuco, en la costa, tiene 6 subunidades locales (Urton y Brezine 2007, pp. 366, 373).

  Este intento solo compara **proporciones y forma de componer**, nunca el contenido. **Que un quipu de costa tenga exactamente 6 unidades es una suposición** con apoyo parcial (Alejo y Puruchuco), no un hecho probado.
- **Cómo leer el resultado.** Un candidato como QU0552 **comparte la forma de componer** la parte local de Huánuco: unidad propia, pares 2 : 1 y 10 : 1, partes iguales. **No** se afirma que registre las mismas 6 categorías ni los mismos servicios. Una coincidencia es "estructura compatible", nunca una traducción ([AGENTS.md](../AGENTS.md), regla 7).
- **Proporción costa/sierra.** El corpus es 46 % costa, 16 % sierra u otro y 38 % desconocido. Entre las 20 zonas con 2 o más criterios hay 9 de costa (45 %), 5 de sierra u otro (25 %) y 6 desconocidas. Es decir, **no hay sesgo hacia la costa**: los mejores son costeños porque la base lo es. La clasificación sale del texto de `provenance` y es aproximada (por ejemplo, Incahuasi, en el valle de Cañete, quedó como "otro").

---

## C7: ¿qué tipo de registro es? Valores calculados frente a valores contados

`python try-2-m/c7_calculados.py` genera tres archivos:
- `out/c7_corpus.csv`: el resultado para todo el corpus.
- `out/puntajes_c7.csv`: el ranking de composición con el tipo de cada quipu.

**C7 no mide parecido con Huánuco**, así que no suma al puntaje. Lo que mide es el **tipo de registro**.

**Fuentes:**
- Urton y Brezine 2007, p. 371: las instrucciones del Estado tienen "even decimal values or calculations of values in standard proportional shares"; las cuentas locales tienen valores irregulares.
- Julien 1988, p. 264: la asignación de Huánuco se calculó con porcentajes de 4.000.

**Cómo se mide** (en cada ficha; las cuerdas sin valor no se cuentan):
- **redondos:** la fracción de valores de 10 o más que son múltiplos de 10.
- **repartos:** si aparecen las **dos formas de redondear** un total redondo dividido en k partes. Por ejemplo, 133 y 134 salen de 400 ÷ 3, y 666 y 667 de 2.000 ÷ 3. Se usan k = 3, 6, 7 o 9.
- **C7 = 1** si se cumplen las tres condiciones siguientes. Los tres topes son suposiciones del equipo:
  - hay **al menos 2 repartos distintos**;
  - los repartos son de **100 o más**;
  - explican **al menos la mitad** de los pares de números consecutivos (n, n+1) de 100 o más que tiene la ficha.

**Primera versión descartada:** sin esos topes, C7 marcaba 106 fichas. Casi todas eran 11/12 (100 ÷ 9), 14/15 (100 ÷ 7) y 33/34 (100 ÷ 3), que aparecen solos en quipus con muchos valores chicos.

**Resultados en el corpus** (441 fichas con al menos 4 valores de 10 o más):

| Tipo | Fichas |
| --- | --- |
| Irregular (menos del 50 % redondos): cuenta local o de ejecución | 318 |
| Mixto | 85 |
| **Redondo** (80 % o más redondos): asignación, **como Huánuco** (QU1001: 96 %) | **35** (sobre todo Pachacamac, Ica y Pisco) |
| **Calculado por repartos** | **3**: **QU0552** (400/3, 800/3, 2000/3), QU0231 (Leymebamba; 700/6, 400/3) y QU0440 (Ocucaje; 1000/9, 5000/9) |

**En el ranking de composición:**
- **QU0552** (1.º) es el **único del top con valores calculados por repartos**. Es una señal fuerte de que es un registro de asignación, del mismo tipo que Huánuco, aunque ninguna fuente habla de este quipu.
- **QU0506** (2.º) es **mixto** (60 % redondos).
- Los demás del top 10 son **irregulares**, es decir, cuentas locales o de ejecución.
- Hay 6 quipus de tipo "redondo" entre los candidatos de try-1-m: QU0009, QU0051, QU0184, QU0431, QU0434 y QU0567.
