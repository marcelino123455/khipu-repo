# try-1-m: filtro estructural "6 unidades locales"

**La idea:** encontrar en el corpus una zona con **6 unidades locales seguidas**, igual que las 6 categorías locales de Huánuco (extractores, tejedores, pastores, productores, cazadores y artesanos).

Este intento generaliza try-6. try-6 solo reconocía una manera de marcar esas 6 unidades (2 tramos de color en un grupo y 4 en el siguiente). Aquí se prueban **todas las maneras que las fuentes documentan** y se descartan las que no tienen respaldo.

Es un **filtro estructural**: solo mira grupos, huecos y cambios de color, no valores. El parecido en los valores lo evalúa try-2-m, que trabaja sobre `out/hallazgos.csv`.

Cómo correrlo, desde la raíz del repo:

```
python try-1-m/filtro.py
```

---

## 1. Grafo de decisiones

```mermaid
flowchart TD
    P[Pregunta: ¿cómo se marcan las 6 categorías locales en un quipu?] --> E{¿Con qué se separan?}
    E -->|color dentro de grupos| C{¿Cómo es el color?}
    E -->|solo espaciado| V2[V2 ESPACIO: 6 grupos con huecos externos mayores ✅]
    C -->|2 + 4 tramos en 2 grupos| V1[V1 2+4 ✅ ficha QU1001]
    C -->|2 colores alternos A B A B A B| V3[V3 ALTERNA ✅ Alejo: dos series de tres]
    C -->|ciclo de 3-5 colores que se repite| V4[V4 SERIE ✅ Puruchuco UR63]
    C -->|6 colores distintos, uno por categoría| X1[❌ descartada: Alejo lo llama redundante]
    V1 & V2 & V3 & V4 --> I{¿Cuerdas sueltas entre bloques?}
    I -->|sí, 1 cuerda| T[Tolerar hasta 3 ✅ documento 1549: 10, 20, 68, 80, 40]
    T --> D{¿El bloque se repite en la ficha?}
    D -->|sí| M[Marcar 'duplicado', no descartar ✅ copias de control]
    D -->|no| OK[Candidato]
    M --> OK
    OK --> V[Validar con controles positivos, sin barajado ✅]
    X2[Exigir ABAB 120 60 120 60] --> N1[❌ no está en el documento]
    X3[Exigir valores 800/700/500 o cierre 500/500] --> N2[❌ fuera del alcance de un filtro estructural]
```

## 2. Cada nodo con su evidencia

| Nodo | A favor | En contra o límite | Decisión |
| --- | --- | --- | --- |
| **Unidad: grupos por espaciado y luego color** | "Posición > valor > color" ([docs/fuentes/facebook-vid/README.md](../docs/fuentes/facebook-vid/README.md) §3). "El criterio general sería el espaciado" ([docs/fuentes/yt-vid/transcripcion-limpia.md](../docs/fuentes/yt-vid/transcripcion-limpia.md) §10) | Los centímetros de QU1001 son *illustrative* (`data/huanuco/model_group_spacing.csv`) | ✅ Se usan los grupos de `okr_group_id` y los huecos **relativos**, no los cm |
| **V1: 2 + 4 tramos** | Es la forma de QU1001: G3 da 2 tramos y G4 da 4 ([try-6/README.md](../try-6/README.md); [docs/huanuco.md](../docs/huanuco.md)) | El reparto 2 + 4 sale del dibujo de Alejo, no del documento ([books/book-to-sol/quipu-chupachos-1549.md](../../../books/book-to-sol/quipu-chupachos-1549.md) §3) | ✅ Se acepta como **una** de las formas |
| **V2: 6 grupos por espacio** | "Si tengo un quipu solo de servicios locales … haría **seis grupos**"; "la solución alternativa sería seis grupos de cuerdas separados" ([yt-vid/transcripcion-limpia.md](../docs/fuentes/yt-vid/transcripcion-limpia.md) §9–§10). En Puruchuco las subunidades se marcan "por espaciado y/o color" (Urton y Brezine 2007, p. 366 → [books/book-to-sol/README.md](../../../books/book-to-sol/README.md) §3) | No distingue "6 categorías" de "una tabla de 6 filas" | ✅ Se acepta, con la marca `tamaños_iguales` (ver límites) |
| **V3: alternancia de 2 colores** | "Dos colores para seis categorías … dos series de tres, alternando" ([yt-vid/transcripcion-limpia.md](../docs/fuentes/yt-vid/transcripcion-limpia.md) §9). "Tu blanco es mi marrón": el color concreto da igual (§10) | Los colores de QU1001 los eligió Alejo; el documento no los menciona (§9) | ✅ Cualquier par de colores |
| **V4: seriación de color** | UR63 = QU0287: 6 subunidades con una **seriación de 4 colores** repetida, interpretadas como 6 grupos locales (Urton y Brezine 2007, pp. 366, 372–373 → [book-to-sol](../../../books/book-to-sol/README.md) §3). También aparece en Tupicocha (p. 377) | Es una tradición de la costa central; no es la forma de Huánuco | ✅ Se acepta: buena parte del corpus es de costa. Según la procedencia registrada, **46 % costa, 16 % sierra u otro y 38 % desconocido**; Alejo calcula que el 90–98 % de los quipus arqueológicos son de Lima e Ica ([yt-vid/README.md](../docs/fuentes/yt-vid/README.md) §1, punto 2) |
| **6 colores distintos** | — | "Seis colores sería realmente redundante y absurdo" ([yt-vid/transcripcion-limpia.md](../docs/fuentes/yt-vid/transcripcion-limpia.md) §10) | ❌ Descartada |
| **Exigir ABAB (120 60 120 60)** | Está en QU1001 | **No está en el documento**: solo hay plumas 120 y miel 60. El oro y la plata vienen de otra pregunta ([quipu-chupachos-1549.md](../../../books/book-to-sol/quipu-chupachos-1549.md) §1–§3) | ❌ Descartada (además, es un criterio de valores) |
| **Intrusas (cuerdas sueltas)** | La lista de 1549 tiene cuerdas pequeñas fuera de las categorías (10, 20, 68, 80, 40), y la de 20 está "fuera de orden" (Julien 1988, p. 274, nota 5 → [book-to-sol](../../../books/book-to-sol/README.md) §2) | El tope de 3 es una **decisión del equipo** | ✅ En V2 y V4 se saltan hasta 3 grupos de 1 cuerda. En V4, un grupo de ≤ 3 cuerdas que continúa la serie se une al anterior (en UR63, 15 + 3 forma una subunidad de 18 en el libro, p. 367) |
| **Bloque repetido** | Hay "matching khipus", es decir duplicados que sirven de control (Urton y Brezine 2007, pp. 358–359, 363) | También puede ser una tabla (QU0009, QU0150) | ✅ Se marca `duplicado` y no se descarta. Se reporta aparte |
| **V4 exige exactamente 6** | Son 6 categorías | Una serie más larga es otra organización | ✅ **Decisión del equipo**: un tramo máximo de exactamente 6 subunidades |
| **Sin barajado** | Barajar cambia justo lo que se mide (un 4-2 puede volverse 2-4) | — | ✅ **Decisión del usuario**. Se valida con controles positivos |
| **Valores y cierre 500/500** | — | Alejo: "no pensar en valores absolutos" y en la costa no hay cierre de guerra ([yt-vid/README.md](../docs/fuentes/yt-vid/README.md) §1, puntos 1 y 6) | ❌ Fuera de este filtro (los evalúa try-2-m) |

## 3. Método final, paso a paso

1. **Ficha** = `quipu_id` + `record_index`, con las cuerdas de nivel 1 ordenadas por `recorded_order`. QU1001 solo se usa como control ([AGENTS.md](../AGENTS.md), reglas de datos 2 y 5).
2. **Grupos** = cuerdas seguidas con el mismo `okr_group_id`. El **hueco** después de cada grupo es `group_spacing_cm`; para QU1001 se toma de `model_group_spacing.csv`.
3. **Tramos** = dentro de cada grupo, un tramo nuevo cada vez que cambia el color. Si a una cuerda le falta el color, esa zona no cuenta en V1, V3 y V4.
4. **Las 4 variantes**, cada una buscada en toda la ficha:
   - **V1 2+4:** un grupo con 2 tramos seguido de un grupo con 4.
   - **V2 espacio:** 6 grupos seguidos cuyos dos huecos externos son **mayores** que todos los internos. Se saltan hasta 3 grupos de 1 cuerda, siempre que ningún bloque aceptado sea de 1 cuerda.
   - **V3 alterna:** en 1 o 2 grupos, exactamente 6 tramos que alternan A B A B A B.
   - **V4 serie:** cada grupo se etiqueta como "seriado" cuando un color ancla reaparece cada *p* cuerdas (*p* entre 3 y 5). Los grupos cortos (≤ 3 cuerdas) que siguen la serie se unen al anterior. Se acepta un tramo máximo de **exactamente 6** subunidades con el mismo ancla.
5. **Marcas en cada hallazgo:**
   - cuántas cuerdas no tienen valor (`faltantes`);
   - cuántas intrusas se saltaron (`intrusas`);
   - si la misma firma aparece 2 o más veces en la ficha (`duplicado`);
   - si todas las unidades tienen el mismo tamaño (`tamaños_iguales`), lo que hace sospechar una tabla.
6. **Controles positivos**, sin barajado: QU1001 debe pasar, y Puruchuco QU0287 (UR63) y QU0297 (UR73) se usan como referencia.

## 4. Resultados

Se revisaron 587 fichas del corpus (Medium), sin contar QU1001.

| Variante | Fichas con hallazgo | Sin duplicado | Sin duplicado ni faltantes | QU1001 | QU0287 | QU0297 |
| --- | --- | --- | --- | --- | --- | --- |
| V1 2+4 | 31 | 30 | 12 | ✅ | ❌ | ❌ |
| V2 espacio | 63 | 63 | 12 | ❌ | ✅ | ❌ |
| V3 alterna | 19 | 18 | 3 | ✅ | ❌ | ❌ |
| V4 serie | 2 | 2 | 0 | ❌ | ✅ | ❌ |
| **Cualquiera** | **100** | **99** | **25** | ✅ | ✅ | ❌ |

**Controles positivos:**
- **QU1001** pasa por **V1 y V3** (G3+G4, con tramos de 4-2-1-4-1-3). No pasa por V2 porque sus 6 categorías se marcan con color, no con 6 grupos.
- **QU0287 (UR63)** pasa por **V4**: 6 subunidades de 20-21-15-20-20-15 cuerdas; el libro da 20-18-18-20-20-15 (p. 367). También pasa por V2 con 20-15-3-3-15-20. **Es el control positivo independiente de Huánuco**, porque fue identificado por otros autores como 6 grupos locales.
- **QU0297 (UR73)** no pasa por ninguna variante. Está **roto**: conserva 69 de unas 111 cuerdas (Urton y Brezine 2007, p. 367), así que el resultado es el esperado.

**Diferencia con try-6:** V1 da 30 fichas sin duplicado, frente a las 27 de try-6. Aquí solo se marca como duplicado cuando **la misma firma** se repite; try-6 descartaba cualquier ficha con el patrón 2 + 4 dos veces (por ejemplo, QU0421 tiene dos pares 2 + 4 con tamaños distintos).

### Candidatos (sin duplicado y sin faltantes, sin tamaños todos iguales)

Primero van los que cumplen **dos variantes**.

| # | Quipu | Variante(s) | Unidades (tamaños) | Por qué mirarlo |
| --- | --- | --- | --- | --- |
| 1 | **QU0552** | V1 + V2 | V2: 4-2-2-4-2-2 (G1–G6) | Las 6 unidades están separadas por espacio, **y después viene un grupo con 500 500**. Además tiene la serie 40 40 40 40 |
| 2 | **QU0226** | V1 + V2 | V1: 1-3 ┊ 1-1-1-3; V2: 6-5-5-5-6-8 | Dos formas independientes en la misma ficha |
| 3 | QU0136 | V1 | 1-1 ┊ 1-2-1-4 | Valores grandes; ya era el 1.º en try-4 (TDA) |
| 4 | QU0101 | V1 | 3-2 ┊ 1-1-1-2 | Los tamaños más parecidos a 4-2-1-4-1-3 |
| 5 | QU0239 | V1 | 1-2 ┊ 2-1-1-2 | |
| 6 | QU0228 | V1 | 1-1 ┊ 1-1-1-3 | |
| 7 | QU0421 | V1 | 1-5 ┊ 1-2-1-2 | Tiene otro 2 + 4 con firma distinta |
| 8 | QU0370 | V3 | 1-2-1-2-1-1 | Alterna 2 colores |
| 9 | QU0184 | V2 | 2-2-2-2-5-5 | |
| 10 | QU0171 | V2 | 7-2-2-2-2-7 | |
| 11 | QU0342 | V2 | 6-8-6-6-6-6 | |
| 12 | QU0499 | V2 | 4-5-7-4-5-5 | |
| 13 | QU0567 | V2 | 2-3-3-3-3-3 | |
| 14 | QU0240 | V2 | 5-5-5-5-5-6 (G10–G15) | Tiene otro bloque con todos los tamaños iguales: probable tabla |

**Tamaños todos iguales**, probables tablas: QU0051, QU0120, QU0260, QU0317, QU0428 y la zona V1 de QU0552 (todas 1-1-1-1-1-1), más QU0265 y QU0298 en V3, y QU0076, QU0160, QU0186, QU0392 y QU0240 (G2–G7) en V2. Están en el CSV con `tamaños_iguales = True`.

## 5. Salidas en `out/`

- `hallazgos.csv`: una fila por ficha, variante y hallazgo. Columnas: `quipu_id`, `record_index`, `variante`, `n_cuerdas`, `cuerda_ini`, `cuerda_fin`, `grupos`, `tamaños`, `valores`, `faltantes`, `intrusas`, `veces_en_ficha`, `duplicado`, `tamaños_iguales`. **Es la entrada de try-2-m.**
- `resumen.csv`: la tabla de §4.
- `diagramas.txt`: cuerda / valor / color de cada hallazgo no duplicado y de los controles. `|` marca un cambio de tramo, `┊` un cambio de grupo y `┊…┊` un salto de intrusas.

## 6. Límites

- **V2 no distingue "6 categorías" de "tabla de 6 filas".** La marca `tamaños_iguales` ayuda, pero la decisión final depende de los valores (try-2-m).
- **Los huecos de V2 dependen de cómo se registró `group_spacing_cm`.** En el corpus hay 6.552 de 6.557 grupos con hueco registrado; los grupos sin hueco se saltan, porque un vacío no se estima.
- **Varios topes son decisiones del equipo, no datos de las fuentes:** 3 intrusas, un periodo de 3 a 5 para la seriación y exactamente 6 en V4.
- **El número 6 en la costa es una suposición.** Las 6 categorías de Huánuco son de **sierra**: pastores de llamas, coca, plumas, miel. Julien (1988, p. 268) dice que las listas de servicios de la costa y de la sierra **eran distintas**. A favor de buscar 6 en la costa hay dos apoyos: Alejo, que llama a la secuencia de 6 "lo más estándar inca", y Puruchuco, que en la costa tiene 6 subunidades locales (Urton y Brezine 2007, pp. 366, 373). Es un apoyo **parcial**, no una prueba. Por eso este filtro busca la **forma** (6 unidades seguidas) y nunca el contenido.
- **El cierre 500/500 no se exige.** Según Alejo, en la costa **no debería aparecer**, porque esa población no iba a la guerra (transcripción de la charla, preguntas finales).
- **El filtro no mira valores:** la presencia de la estructura no implica la contabilidad de Huánuco. Una coincidencia indica "estructura compatible", nunca una traducción ([AGENTS.md](../AGENTS.md), regla 7).
