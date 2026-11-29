# try-4-m: embudo de filtros (formas A y B)

**La idea.** Juntar en un solo embudo lo que hicieron try-6, try-1-m, try-2-m y try-3-m (la línea del compañero). Cada ficha del corpus (587, sin QU1001) tiene que superar los pasos **en orden y sin barajar nada**. Si falla uno, sale. La cifra de azar sale de contar los tramos reales del corpus con el mismo largo, con el orden de cada ficha intacto. Hay dos formas:

- **A:** el orden de importancia de Alejo Rojas, **posición > valor > color**.
- **B:** el **tipo de cuenta primero** (la ficha entera tiene que ser una asignación) y después los mismos pasos de posición, composición y color.

El script importa, sin copiarlas, las funciones de `try-1-m/filtro.py` (variantes V1–V4), `try-2-m/c7_calculados.py` (tipo de cuenta) y `try-3-m/filtro_final.py` (luminosidad y proporciones, solo para desempatar). Cómo correrlo, desde la raíz del repo:

```
python try-4-m/embudo.py
```

Lee `data/medium/quipus.sqlite`, `data/huanuco/` y, solo para las comprobaciones y la comparación, las salidas de try-6, try-1-m, try-2-m y try-3-m. Escribe en `out/` (§6). El cierre 500/500 se calcula como columna informativa y no entra en ningún paso.

---

## 1. Grafo de decisiones

**Forma A** (los números de cada flecha salen de `out/embudo.csv`):

```mermaid
flowchart TD
    C["587 fichas (sin QU1001)"] --> A1{"A1 posición<br/>forma de 6 unidades, una sola vez"}
    A1 -->|"92 pasan"| A2a{"A2a valor<br/>composición tan rara como la de QU1001"}
    A1 -.->|"495 fallan"| F1[Fuera]
    A2a -->|"0 pasan"| A2b{"A2b valor<br/>tipo de cuenta de la zona = asignación"}
    A2a -.->|"70 no evaluables, 22 fallan"| F2[Fuera]
    A2b --> A3{"A3 color<br/>2 colores alternados"}
    A3 --> OK["Candidato: ninguno"]
    C -.-> X1["Cierre 500/500, G5, 68 y subsidiarias: no entran"]
    C -.-> X2["Barajado de cuerdas o grupos: no se usa"]
    C -.-> X3["Un color concreto: no se compara"]
```

**Forma B** (invalidada como filtro de género por M5, ver §2):

```mermaid
flowchart TD
    C["587 fichas (sin QU1001)"] --> B0{"B0 tipo de cuenta de la FICHA = asignación"}
    B0 -->|"38 pasan"| B1{"B1 posición<br/>forma de 6 unidades, una sola vez"}
    B0 -.->|"403 fallan, 146 no evaluables"| F0[Fuera]
    B1 -->|"11 pasan"| B2{"B2 valor<br/>composición"}
    B1 -.->|"27 fallan"| F1[Fuera]
    B2 -->|"0 pasan"| B3{"B3 color<br/>2 colores alternados"}
    B2 -.->|"6 no evaluables, 5 fallan"| F2[Fuera]
    B3 --> OK["Candidato: ninguno"]
    B0 -.-> X["M5: el tipo de cuenta no define el género"]
```

## 2. Validación de cada paso, con su fuente

«M#» son las respuestas del mentor de [docs/fuentes/mentoria.md](../docs/fuentes/mentoria.md). «Charla» es `docs/fuentes/yt-vid/` (`README.md` y `transcripcion-limpia.md`). Las citas de libros llevan su resumen en [docs/lecturas.md](../docs/lecturas.md).

| Nodo | A favor | En contra o límite | Decisión |
| --- | --- | --- | --- |
| **Ficha y orden de las cuerdas** | M4: «lo más importante es el orden de las cuerdas». M7: «siempre desde la izquierda», o sea `recorded_order`. `docs/fuentes/facebook-vid/README.md` §3: posición > valor > color | M7 pide revisar el anclaje solo en casos dudosos | Aceptado. Ficha = `quipu_id` + `record_index`, solo nivel 1. El anclaje no se usa |
| **A1 posición** (V1 2+4, V2 6 grupos por espacio, V3 alternancia, V4 serie) | Charla `transcripcion-limpia.md` §10: «el criterio general sería el espaciado… haría seis grupos» (`README.md` §1, puntos 3 y 4). M1: «el grupo manda sobre el color». M2: «pueden ser por los espacios vacíos o por los grupos cromáticos», lo que respalda V2 por espacio y V1, V3 y V4 por color. M13: «orden sí, eso es estándar». V4: Urton y Brezine 2007, p. 366 → [docs/lecturas.md](../docs/lecturas.md) §3 (UR063: 6 subunidades seriadas) | V2 no distingue «6 categorías» de «una tabla de 6 filas» (`try-1-m/README.md` §6). El reparto 2 + 4 es del dibujo de Rojas, no del documento (`docs/lecturas.md` §1b). Que la costa tenga 6 unidades es una suposición con apoyo parcial | Aceptado: las 4 variantes de try-1-m |
| **Una sola vez en la ficha** | QU1001 tiene la forma una vez (`try-6/README.md`, «Una sola vez»). Una forma repetida parece una tabla | Ninguna charla lo pide | **Supuesto del equipo** (barrido `unicidad`) |
| **A2a composición** (par, 2:1, 10:1, serie de 3) | Charla `README.md` §1, punto 7: «totales que se dividen en partes iguales o proporcionales», más «no pensar en valores absolutos» (`transcripcion-limpia.md` §10). Julien 1988, pp. 264–266 → [docs/lecturas.md](../docs/lecturas.md) §2 (porcentajes de un total ideal, unidad 40). Visitas de 1549 → [docs/lecturas.md](../docs/lecturas.md) §1 y §4b (bloques 100/50/10 en Canta) | **M8:** 400+400 «es típico de un plan inca de la sierra» y el dataset es de ejecución de la costa, así que no se espera exigir los pares. **M5:** «los bloques iguales o desiguales no determinan la función». No busca 5:1 (`docs/lecturas.md` §8.2, punto 5) | Aceptado con cautela. Se mide la relación y no la cifra, sin barajar, contra todos los tramos del mismo largo del corpus. El umbral se calibra con QU1001 (§4.2) |
| **A2b tipo de cuenta de la zona** | Julien 1988, pp. 264–270 → [docs/lecturas.md](../docs/lecturas.md) §2 (asignación frente a reparto y censo). Urton y Brezine 2007, p. 371 → [docs/lecturas.md](../docs/lecturas.md) §3 («valores decimales pares o porciones proporcionales estándar»). `try-3-m/README.md`, «Paso 0» | **M5:** el tipo de cuenta no es filtro de género, solo calificador. La charla pide buscar quipus de ejecución (`README.md` §1, punto 1). Casi todas las unidades son 10, redondeo decimal (`try-3-m/README.md`) | Aceptado solo para explorar. En A no cambia el resultado: A2a ya deja 0 fichas antes |
| **B0 tipo de cuenta de la FICHA** | Las mismas fuentes que A2b | **M5 lo invalida como filtro de género:** «lo que determina la función es el orden». B0 saca 549 de 587 fichas antes de mirar el orden (B1) | La forma B queda como **contraste**, no como método. Da lo mismo que A (0) |
| **A3 color** | Charla §9: «dos series de tres, alternando dos colores»; §10: «tu blanco es mi marrón». `facebook-vid/README.md` §3: el color es patrón estructural. **M13:** «colores no, es relativo a cada localidad». M1 | Charla §10: «si no hay colores también se entiende el sistema». Exigir la alternancia es más estricto que la fuente (barrido `color`). El color dominante por unidad es decisión del equipo | Aceptado: solo frontera y alternancia de 2 colores cualesquiera. Va último (valor > color) |
| **Cierre 500/500, G5, subsidiarias** | M3: «500=500 es resultado de una división de un quipu de planificación estatal». M12 (G5 = 68 + 80). Charla `README.md` §1, punto 6. `AGENTS.md`, errores 1 y 2 | — | Excluidos. Comprobación «ningún paso usa el cierre» = True. QU1001 se evalúa depurado (G1–G4) |
| **NULL ≠ 0** | `AGENTS.md`, regla 1. `docs/lecturas.md` §3: «ni siquiera `no_knots` permite tratar el NULL como cero» | M10: «sin nudos = 0». El cero verificado (`mentoria.md` §2) **no se aplicó**: la línea -m usa NULL ≠ 0 | Un paso con NULL da «no evaluable», nunca «falla». Con el cero verificado habría menos no evaluables (pendiente) |
| **Nivel macro estatal/local** | M1: «la comparación es por categorías y por macro categorías». Charla §4: espacio entre la cuerda 6 y la 7 | El embudo solo prueba el nivel de las 6 categorías locales | Parcial: el hueco previo sale en `contraste_previo_info`, sin puntuar |
| **Sin barajado** | `try-1-m/README.md` §2 y `try-6/README.md`: barajar cambia lo que se mide | **M6:** «el orden mayor es más determinante» pide un nulo que permute unidades completas | Aceptado. La prueba del orden mayor queda para `try-5-m/SPEC.md` §2 |

**Supuestos del equipo** (sin fuente; el barrido de cada uno está en `out/sensibilidad.csv`, resumen en §4.6):

| Parámetro (`BASE`) | Valor | Origen | Barrido: efecto en el primer paso que lo usa |
| --- | --- | --- | --- |
| `intrusas` | 3 | try-1-m; la lista de 1549 trae cuerdas sueltas (`docs/lecturas.md` §1) | 0, 1, 2: pasan A1 101, 85 y 90 (base 92) |
| `unicidad` | `variante` | try-6 | `firma` y `ninguna`: pasan A1 99 y 100 |
| `min_val` | 10 | try-2-m | 1: el umbral sube a 0,00614 y A2a sigue en 0 |
| `alfa` | 0,001 (Bonferroni × 999) | try-2-m | 0,05 y 0,01: pasan B0 55 y 48 (base 38) |
| `min_reparto` | 100 | try-2-m | 10: pasan B0 48 |
| `min_repartos` | 2 | try-2-m | 1: pasan B0 45 |
| `comp` (umbral) | tan rara como QU1001 | calibrado con QU1001, sin fuente propia | 1 a 4 tipos mínimos: pasan A2a 29, 11, 4 y 1 |

## 3. Método paso a paso

1. **Fichas:** las 587 de `data/medium` (nivel 1, por `recorded_order`), sin QU1001. QU1001 corre aparte como referencia depurada (G1–G4).
2. **A1:** `zonas_forma` pide una zona de 6 unidades por cada variante, y la variante solo cuenta si la forma aparece exactamente una vez. Una ficha avanza si **alguna** de sus zonas supera todos los pasos hasta ahí.
3. **A2a:** se miran los 4 tipos de relación entre cuerdas vecinas con valores ≥ 10 (par, 2:1, 10:1 y serie de 3). Se compara con todos los tramos contiguos del mismo largo del corpus (`out/nulo_composicion.csv`). Pasa si la zona es tan rara como la zona local de QU1001.
4. **A2b:** el tipo de cuenta de la zona es el C7 de try-2-m: unidad propia (binomial con Bonferroni) o repartos de un total redondo. El mismo C7 aplicado a toda la ficha es el B0 (`s_tipo_ficha`).
5. **A3:** el color dominante de cada una de las 6 unidades tiene que alternar exactamente 2 colores (A B A B A B).
6. Cada paso devuelve **pasa**, **falla** o **no evaluable**. Si la zona tiene un NULL y no pasa con lo conocido, queda no evaluable, no falla.
7. Cada rasgo se mide también por separado en todas las fichas (`tasas_base_fichas.csv`), para saber cuánto cuesta cada paso, y se contrasta con pruebas hipergeométricas sin barajar.

## 4. Resultados

### 4.1 Los dos embudos

![Embudos de try-4-m](out/embudo.png)

| Paso | Entran | Pasan | No evaluables | Fallan | Tasa base del rasgo en toda ficha | ¿Pasa QU1001? |
| --- | --- | --- | --- | --- | --- | --- |
| A1 posición | 587 | **92** | 0 | 495 | 92/587 = 0,157 | Sí (V1 y V3, cuerdas 7–21) |
| A2a composición | 92 | **0** | 70 | 22 | 2/559 = 0,004 | Sí (p = 0,00037) |
| A2b tipo de la zona | 0 | — | — | — | solo existe dentro de una zona | Sí (unidad 20) |
| A3 color | 0 | — | — | — | 16/587 = 0,027 | Sí (AB W AB W AB W) |
| B0 tipo de la ficha | 587 | **38** | 146 | 403 | 38/441 = 0,086 | Sí (unidad 10) |
| B1 posición | 38 | **11** | 0 | 27 | 0,157 | Sí |
| B2 composición | 11 | **0** | 6 | 5 | 0,004 | Sí |
| B3 color | 0 | — | — | — | 0,027 | Sí |

**Ninguna ficha supera los 4 pasos, ni en A ni en B.** Las 92 fichas de A1 vienen de 101 zonas (V2 en 57 fichas, V1 en 27, V3 en 15, V4 en 2). Una ficha puede tener varias variantes. La mediana de la zona es de 22 cuerdas.

### 4.2 El umbral de composición

La zona local de QU1001 (cuerdas 7–21, 15 cuerdas) tiene los 4 tipos a la vez. Entre los **30.126 tramos de 15 cuerdas** del corpus, solo una fracción de **0,00037** (unos 11 tramos) tiene los 4 tipos:

| Largo | Tramos | p(≥ 1 tipo) | p(≥ 2) | p(≥ 3) | p(≥ 4) |
| --- | --- | --- | --- | --- | --- |
| 6 | 34.635 | 0,0931 | 0,0235 | 0,00257 | 0 |
| 15 | 30.126 | 0,1825 | 0,0567 | 0,0119 | **0,00037** |
| 16 | 29.682 | 0,1901 | 0,0600 | 0,0130 | 0,00044 |

Como p(≥ 3 tipos) nunca baja de 0,0026 con 6 cuerdas o más, **el umbral equivale a exigir los 4 tipos juntos en 15 cuerdas o menos**. Eso incluye el par, que M8 dice que en la costa no se espera. En las 101 zonas, 76 tienen algún NULL (no evaluables), 25 fallan y ninguna pasa. La menor p es 0,0034 (QU0425, zona de 50 cuerdas con 11 faltantes, no evaluable) y la menor entre las que fallan es 0,013 (QU0552).

### 4.3 Comprobaciones (`out/comprobaciones.csv`, las 6 en True)

- V1 una vez = los 27 seleccionados de try-6 (27 contra 27).
- El tipo de ficha coincide con el C7 de try-2-m con los mismos parámetros (0 fichas distintas de 587).
- QU1001 supera los 4 pasos de A y los 4 de B.
- A con el tipo medido sobre la ficha da lo mismo que B. Es trivial: los dos conjuntos finales están vacíos.
- Ningún paso usa el cierre 500/500.

### 4.4 Controles (`out/controles.csv`)

| Control | Publicado como | Forma detectada | Pasos A | Tipo de ficha | Qué se ve |
| --- | --- | --- | --- | --- | --- |
| QU0287 | UR063 (nivel I) | V2 y V4, una vez cada una | 1 | falla | 54 de 111 cuerdas sin valor: A2a no evaluable |
| QU0297, QU0288, QU0292, QU0290, QU0291 | UR073, UR064, UR068, UR066, UR067 | ninguna | 0 | falla | Sus relaciones publicadas son **entre quipus** |
| QU0131 | UR1120/AS120, suma interna (Urton 2025, pp. 68–70 → [docs/lecturas.md](../docs/lecturas.md) §8.2) | ninguna | 0 | falla | La columna informativa lo recupera: «G1 = suma de G1-G4 sin él: 7 exactas, 8 aprox. de 8» |

El embudo reconoce a QU1001, pero **no recupera los controles publicados** de Puruchuco (`AGENTS.md`, error 3) porque mira dentro de cada ficha y no busca ese formato. Solo QU0287 pasa A1. Por eso estos controles **no validan** el embudo: solo muestran qué no mide.

### 4.5 Independencia entre rasgos (`out/independencia.csv`)

Hipergeométricas con el **mismo N = 441** (fichas evaluables en los 4 rasgos). F = forma (85 fichas), C = composición como la de QU1001 (2), T = asignación (38), K = alternancia de 2 colores (15).

| Par | Juntos observado | Esperado por azar | p |
| --- | --- | --- | --- |
| F y C | 1 | 0,39 | 0,35 |
| F y T | 11 | 7,3 | 0,090 |
| F y K | 15 | 2,9 | 6e-12 (**no informativa:** V3 define forma y alternancia a la vez) |
| C y T | 2 | 0,17 | **0,0072** (con Bonferroni × 6 = 0,043) |
| C y K | 0 | 0,07 | 1,0 |
| T y K | 0 | 1,29 | 1,0 |
| F, C y T (binomial, q = producto de tasas) | 1 | 0,033 | 0,033 |
| F, C, T y K (binomial) | 0 | **0,0011** | 1,0 |

- Las dos únicas fichas con C son **QU0420** y **QU0425**, y las dos son asignaciones. Solo QU0425 tiene además forma (V2, cuerdas 21–70), pero su zona no es evaluable.
- La asignación y la alternancia de 2 colores **no coinciden en ninguna ficha** (0 frente a 1,29).
- Si los 4 rasgos fueran independientes, un embudo de 4 pasos esperaría 0,0011 fichas en 441.

### 4.6 Sensibilidad (`out/sensibilidad.csv`)

Con las **20 variaciones** de `sensibilidad.csv`, `final_A` y `final_B` valen 0 en todas, y QU1001 pasa en todas. Lo que se mueve:

- **Umbral de composición** (≥ 1, 2, 3 y 4 tipos): pasan A2a 29, 11, 4 y 1; A2b 3, 1, 1 y 0; A3 siempre 0. En B pasan B2 8, 3, 2 y 1, y B3 siempre 0. Con 4 tipos entra QU0425 solo por la zona de 50 cuerdas, sin el nivel de azar.
- **Color** (`sin_color_V2` y `economia`): sin cambios.
- **Variantes:** solo V1 da 27 fichas en A1 (las de try-6); V1 + V3, 40; V1 + V2 + V3, 92 (V4 solo suma a QU0287, que ya estaba por V2).
- **`decimales` = False** (sin unidades 10, 100 y 1000): B0 baja a 21 fichas.

### 4.7 Quiénes llegan más lejos

En A, las 92 fichas superan solo A1, así que el orden sale de los criterios cumplidos (`n_criterios_cumplidos`). **Ninguna es candidata**: es la lista de quienes más se acercan.

| # | Quipu | Zona (variante, cuerdas, tamaños) | Composición (p) | Tipo de ficha | Color | Cae en |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | **QU0552** (Huacho) | V2, 1–16, 4-2-2-4-2-2 | par + 2:1 + serie, p = 0,013 | asignación por repartos (400/3, 800/3, 2000/3) | falla | A2a |
| 2 | QU0136 (Márquez) | V1, 12–21, 1-1-1-2-1-4 | 2:1, p = 0,138 | asignación, unidad 100 | falla | A2a |
| 3 | QU0184 (Pachacamac) | V2, 1–18, 2-2-2-2-5-5 | par, p = 0,204 | asignación, unidad 10 | falla (todo W) | A2a |
| 4 | QU0370 (colección Belli) | V3, 23–30, 1-2-1-2-1-1 | ninguna, p = 1 | sin unidad | **pasa** (MB AB MB AB MB AB) | A2a |
| 5 | QU0120 (Ica) | V1, 227–232, 1-1-1-1-1-1 | 2:1, p = 0,093 | asignación, unidad 10 | falla | A2a |

En B, el top es QU0552, QU0136, QU0184, QU0120 y **QU0051** (sin procedencia, V1 en 9–14, valores chicos 1 70 9 4 8 70, unidad 10). QU0370 sale porque no es asignación. Las cinco caen en **B2** (composición, falla).

Los candidatos de los otros intentos (`out/comparacion_intentos.csv`) tampoco pasan A2a: try-6 27 de 27 superan A1, try-1-m 13 de 14, try-2-m 18 de 20 y try-3-m 5 de 5, y **0 superan A2a**. En B, llegan a B2 (tipo + forma) 6, 3, 5 y 3, y ninguna lo supera.

### 4.8 Qué no se pudo evaluar

- **A2a:** 70 de las 92 fichas con forma (76 %) tienen NULL en su mejor zona. No sabemos si pasarían.
- **B0:** 146 de 587 fichas no tienen 4 valores ≥ 10 y el tipo no se puede medir. En B2 quedan 6 no evaluables.
- **Color:** 8 de las 101 zonas tienen color incompleto.
- **Cero verificado (M10):** no se aplicó, y habría convertido en evaluables a algunas zonas.
- **Nivel macro:** solo informativo (§2).
- **Procedencia:** `region` es una clasificación aproximada del texto de `provenance`. Los 5 quipus de Arica del corpus quedan como «costa», y M8 dice que Arica y Leymebamba son excepciones.

## 5. Lectura honesta

**Con filtros duros, ningún quipu del corpus supera los 4 pasos, y QU1001 sí.** Es un **resultado negativo informativo**: el formato completo de Huánuco (6 unidades + composición + tipo + color) no aparece en el corpus. Es coherente con lo que dijeron las fuentes: «no deberíamos esperar que exista un quipu arqueológico con estos valores» y «en la base de datos deben ser muy pocos especímenes» (charla §10), la gran mayoría de quipus son de ejecución (M5) y el corpus es de ejecución de la costa (M8).

Pero **no es una prueba de que no haya quipus de este género**. El embudo duro es demasiado estricto por cinco razones:

1. **Cada paso multiplica tasas base pequeñas** (en el N común de 441: 0,193 · 0,0045 · 0,086 · 0,034). La binomial conjunta espera 0,0011 fichas con los 4 rasgos y 0,033 con 3 (§4.5). Aunque haya semejanza parcial, el embudo casi no deja pasar a nadie, y el 0 observado se parece al 0 esperado.
2. **A2a exige los 4 tipos en 15 cuerdas o menos**, con el par incluido (§4.2), cuando M8 dice que en la costa no se espera. Es el paso que decide, y es el más discutible.
3. **Falta información, no hay una evaluación negativa:** el 76 % de las fichas con forma no se puede evaluar en A2a por NULL (NULL ≠ 0).
4. **Los rasgos no son independientes** (§4.5): la composición y la asignación van juntas (C y T), y la asignación y la alternancia nunca coinciden. Un filtro en cadena mezcla efectos.
5. **Tres de los pasos no son criterios de género según el mentor:** el tipo de cuenta (M5), los pares (M8) y el color concreto (M13). Quedan como calificadores.

Falta además la **potencia**: no se midió si el embudo detecta un Huánuco escondido en el corpus. Eso lo hace try-10 con un Huánuco sintético (`docs/hallazgos.md` §1: 87 % de detección). Lo que sí queda en pie:

- QU1001 pasa los 4 pasos con los mismos parámetros, así que el embudo reconoce a su referencia.
- Los más cercanos (QU0552, QU0136, QU0184 y QU0120) tienen forma y tipo, pero su composición queda lejos (p ≥ 0,013 frente a 0,00037). QU0552 destaca porque su tipo es una asignación calculada por repartos (400/3, 800/3, 2000/3).
- QU0425 es la única ficha con forma, asignación y los 4 tipos en una ventana de 15 cuerdas, pero su zona tiene 11 faltantes.

Todo esto es «estructura compatible», nunca una traducción (`AGENTS.md`, regla 7).

**Por qué importa para las formas C y D.** Un embudo duro responde sí o no y arrastra las tasas base de cada paso. Por eso `try-5-m/` prueba dos formas que **no descartan por un solo paso** (`try-5-m/SPEC.md` §3): la **C (Pareto)** ordena por frentes sin pesos y reporta cuántos criterios se evaluaron en cada ficha, y la **D (evidencia contra el azar)** combina el p exacto de cada criterio dentro de su propia ficha. La prueba del orden mayor que pide M6 también está allí.

## 6. Salidas en `out/`

- `embudo.csv` y `embudo.png`: los pasos de A, B y de A con el tipo medido en la ficha, con la tasa base de cada rasgo.
- `candidatos_A.csv` y `candidatos_B.csv`: una fila por ficha (su mejor zona) con todos los criterios y el paso donde cae.
- `zonas.csv`: las 101 zonas de 6 unidades con toda la evidencia, más las de QU1001 (`referencia = True`).
- `comprobaciones.csv`, `controles.csv`, `independencia.csv`, `sensibilidad.csv`, `nulo_composicion.csv`, `tasas_base_fichas.csv` y `comparacion_intentos.csv`: las tablas de §4.
- `diagramas.txt`: cuerda, valor y color de QU1001 y del top 5 de cada forma.

## Por qué la línea try-4-m / try-5-m

try-4-m (formas A y B) y [try-5-m](../try-5-m/README.md) (formas C y D) son **un solo intento en cuatro formas**: las mismas zonas de 6 unidades (try-1-m), los mismos criterios con fuente (try-2-m y try-3-m) y los mismos controles. Comparación completa en `try-5-m/out/comparacion_formas.csv`.

| Forma | Cómo decide | Fichas finales | QU1001 | Cifra de azar | Coherencia con el mentor |
| --- | --- | --- | --- | --- | --- |
| A · embudo posición > valor > color | Filtro duro en cada paso | **0** (de 92 con forma) | Pasa | Tasa base por tramos del mismo largo | ✓ orden de Rojas; ✗ exige pares, que M8 da como serranos |
| B · tipo de cuenta primero | Filtro duro, empieza por «asignación» | **0** (de 38 asignaciones) | Pasa | Binomial de la unidad | **✗ invalidada por M5**: «los bloques iguales o desiguales no determinan la función» |
| C · Pareto, sin pesos | Frente no dominado | 34 en el frente 1 | Frente 1 | mid-p por criterio (sin corrección conjunta) | ✓ orden mayor explícito (M6), color local (M13) |
| **D · evidencia contra el azar** | Fisher de mid-p exactos por zona, Bonferroni por ficha, BH entre fichas | **4 con q ≤ 0,10** (3 con cero verificado) | **q = 0,012** si compitiera | **Observados frente a esperados exactos** (Poisson-binomial) | ✓ M2, M5, M6, M13 |

**Veredicto: la forma D es la que recomienda la línea -m.** Es la única que:
1. responde con números a la pregunta del compañero («¿es válido incluir porcentajes al azar?»): **sí, si cada esperado sale del nulo exacto de la propia zona** (no de 0,05 × n, porque las pruebas son discretas), con el mismo denominador para observados y esperados, y si se reporta cuántas pruebas entró cada zona (`n_pruebas_D`);
2. sigue detectando la referencia: QU1001 insertado entre las 98 fichas evaluables queda con q = 0,012;
3. no descarta por un solo paso (A y B rechazan todo el corpus porque multiplican tasas base pequeñas: el esperado conjunto de los 4 rasgos es 0,0011 fichas, `independencia.csv`) ni necesita pesos (como C).

**Lo que la forma D no demuestra** (y por qué los enfoques finales try-11 y try-12 van más allá):
- **El exceso de color (13 frente a 2,1) es circular**: 14 de las 15 zonas con color significativo son V3, que se eligen justamente porque alternan dos colores. No es evidencia.
- **El exceso de composición (12 frente a 2,8)** usa un nulo con valores independientes; try-10 mostró que la similitud de magnitudes entre cuerdas vecinas infla los pares (con N1g el exceso baja a la mitad). Las 4 fichas de D (QU0101, QU0076, QU0140, QU0316) se apoyan sobre todo en la composición, y QU0076 tiene seis unidades iguales (4-4-4-4-4-4), un indicio de tabla.
- **La prueba más limpia, la del orden exacto de las 6 unidades (M6), no da exceso:** 4 zonas frente a 2,5 esperadas (p = 0,25); con el cero verificado, 6 frente a 2,5 (p = 0,04), un exceso pequeño.
- **El hueco** usa `group_spacing_cm`, que en 150 de 368 quipus mide el ancho del grupo y no el hueco (`AGENTS.md`, error 10). try-11 lo rehace con el hueco medido.

**Por qué esta línea es la mejor de las -m:** consolida try-1-m, try-2-m y try-3-m sin perder su regla de oro (cada paso tiene una fuente, y lo que no la tiene se marca como supuesto y se barre en `sensibilidad.csv`), incorpora las respuestas del mentor (M1–M13) y añade lo que les faltaba: una cifra de azar calibrada y la comparación honesta de cuatro maneras de decidir. Su resultado es coherente con el resto del repo: **el formato completo de Huánuco no aparece en el corpus más allá del azar** (A y B: 0 fichas; D: el orden exacto no supera al azar), como se espera de quipus de ejecución de la costa (M5, M8).
