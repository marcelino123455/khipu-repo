# try-3-m: filtrado final del top (orden → color → proporción → tonos)

Compara cada zona candidata de 6 unidades con la parte local de Huánuco (G3 y G4 de QU1001) en **4 pasos separados**.

- **Candidatos:** las zonas con 2 o más criterios en try-2-m, más QU0136 (top de try-6) y QU0287 (Puruchuco, como control).
- **Las 6 unidades** de cada zona salen de las mismas variantes de try-1-m.

Para correrlo, desde la raíz del repo:

```
python try-3-m/filtro_final.py
```

Salida: `out/filtro_final.csv`.

## Los 4 pasos

| Paso | Pregunta | Cómo se mide | Fuente |
| --- | --- | --- | --- |
| **1. Orden** | ¿Los tamaños de las 6 unidades se parecen a los de Huánuco? | Similitud de proporciones con **4-2-1-4-1-3** (ficha QU1001) o **2-2-1-4-1-3** (documento de 1549 sin el oro y la plata, versión A). Se toma la mejor de las dos | Ficha QU1001; documento de 1549 (Helmer 1955–56 → [docs/lecturas.md](../docs/lecturas.md) §1) |
| **2. Patrón cromático** | ¿El color se organiza como en Huánuco? | Con el color dominante de cada unidad se miden dos cosas: **alternancia** (color de una unidad = color de dos unidades antes, y distinto del de la anterior) y **economía** (2 ÷ número de colores). Se promedian | Alejo: mínimo de colores, "dos colores para seis categorías", "tu blanco es mi marrón" ([yt-vid](../docs/fuentes/yt-vid/README.md) §1) |
| **3. Proporción** | ¿Las sumas de las 6 unidades se reparten como en Huánuco? | Similitud con 360 : 440 : 240 : 180 : 40 : 120 (ficha) o 180 : 440 : 240 : 180 : 40 : 120 (documento). Sin valores absolutos. **Si falta un valor, no se evalúa** (vacío ≠ 0) | Alejo: "no pensar en valores absolutos"; AGENTS.md, regla 1 |
| **4. Tonos** | ¿El patrón de claro y oscuro sigue al del modelo? | Cada código Ascher se pasa a luminosidad según su descripción (white = 1; light o pale = 0,75; moderate, grayish o medium = 0,5; dark o deep = 0,25). Se calcula la correlación r con la secuencia del modelo, AB W AB W AB W = 0,75 1 0,75 1 0,75 1. Cuenta **\|r\|**, porque "tu blanco es mi marrón". También se reporta si alternan **dos familias de color** | [docs/datos.md](../docs/datos.md) (diccionario Ascher); Alejo |

**Suposiciones del equipo:**
- la conversión de códigos a luminosidad;
- los pesos iguales de los 4 pasos;
- la marca de "valores chicos", que se activa cuando todas las sumas son menores que 60.

**Sobre el orden de los pasos:** este orden lo pidió el equipo. Alejo prioriza **posición > valor > color**. Por eso cada paso se reporta por separado.

## Resultados

QU1001, el control, da 1,00 en los 4 pasos.

**Zonas evaluadas en los 4 pasos y con valores de escala útil:**

| # | Quipu (zona) | 1. Orden | 2. Cromático | 3. Proporción | 4. Tonos (r) | Promedio |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | **QU0552** (G3+G4, 2 + 4) | 0,80 | **0,17** | 0,82 | **1,00** | 0,70 |
| 2 | **QU0552** (G1–G6, 6 grupos) | **0,88** | 0,46 | 0,76 | 0,58 | 0,67 |
| 3 | QU0136 (G2+G3, 2 + 4) | 0,79 | 0,46 | 0,66 | −0,45 | 0,59 |
| 4 | QU0226 (G2–G7) | 0,82 | 0,50 | 0,46 | 0,54 | 0,58 |
| 5 | QU0076 (G24–G29) | 0,80 | 0,50 | 0,57 | −0,33 | 0,55 |
| 6 | QU0184 (G1–G6) | 0,72 | 0,50 | 0,46 | 0,00 | 0,42 |

**Con algún paso no evaluable** (no se pueden comparar en igualdad de condiciones):
- QU0506 (2.º en try-2-m): le falta un valor, así que la proporción no se evalúa.
- QU0492, QU0030 y QU0233: tienen faltantes.

**Casos con valores chicos:**
- **QU0418 (G28+G29):** alterna dos colores (MB W MB W MB W) **igual que Huánuco**, con tonos r = 1 y cromático 1. Pero sus sumas son 5, 6, 5, 3, 6 y 2, así que la proporción no es fiable. Además, en try-6 su forma 2 + 4 aparecía **dos veces**.
- **QU0256 (Atarco):** alterna AB y MB, con r = −1, el patrón invertido ("tu blanco es mi marrón"). Pero le faltan valores y sus unidades son todas iguales, de 5 cuerdas, lo que parece una tabla.

## Lectura

1. **QU0552 sigue primero**, ahora con un dato nuevo:
   - en su zona 2 + 4, la **luminosidad alterna igual que en Huánuco** (claro, más claro, claro…; r = 1,00), aunque usa 6 colores distintos;
   - lo que falla es el **patrón cromático** (0,17): no hay dos colores que se turnen.
2. **Nadie del corpus tiene los 4 pasos altos a la vez.** Los que alternan dos colores como Huánuco (QU0418, QU0256) tienen valores chicos o faltantes. Los que tienen buena proporción (QU0552) no alternan colores.
3. **Puruchuco (QU0287)** da cromático 0,50 y tonos de 0,34 a 0,63. Es coherente con su seriación de 4 colores, que es otra tradición (Urton y Brezine 2007, p. 366).

---

## Paso 0: ¿filtrar por tipo de cuenta?

Para correrlo, desde la raíz del repo: `python try-3-m/tipo_cuenta.py`. Salidas: `out/tipo_cuenta.csv` y `out/tipo_cuenta.png`.

**Tipos.** El tipo sale de C7 (`try-2-m/c7_calculados.py`), que busca en cada quipu **su propia unidad**:
- **Asignación (unidad propia):** existe una unidad u (entre 2 y 1.000) cuyos múltiplos aparecen entre los **valores distintos** del quipu **más de lo esperable por azar**. Entre números cualesquiera, 1 de cada u es múltiplo de u; se aplica una prueba binomial con corrección de Bonferroni.
  - Cada quipu tiene la suya: Julien 1988 (pp. 264 y 268–269) dice que la unidad es un % del total de cada provincia, por ejemplo el 1 % de 4.000 = 40.
  - **Huánuco da u = 20** (78 % de sus valores distintos).
- **Asignación (repartos):** aparecen las dos formas de redondear un total redondo dividido en partes, por ejemplo 133 y 134 = 400 ÷ 3.
- **Sin unidad (posible ejecución):** ninguna unidad destaca. Podría ser una cuenta de lo cumplido o un quipu de otro género.

Se cuentan **valores distintos** y no cuerdas, porque un valor repetido muchas veces (por ejemplo, diez cuerdas de 47) no es una unidad.

**Versión anterior descartada:** exigía 80 % de múltiplos de 10. Ese umbral no tenía fuente, y además suponía que todos los quipus usaban la misma unidad.

### Esquema de citas

**A favor de usar el tipo de cuenta:**

| Fuente | Qué dice |
| --- | --- |
| Visitación 1549, p. 40 | Huánuco responde a "¿qué servicio hacía esta provincia al Ynga?": es una **lista de tributo en trabajo** |
| Julien 1988, pp. 264–266 | Es una **asignación** calculada con porcentajes de un total ideal de 4.000 (1 % = 40). Por eso sus números son redondos |
| Julien 1988, p. 270 | Hay **dos clases de números**: la asignación usa el total ideal (redondo) y el reparto usa el total real (irregular) |
| Urton y Brezine 2007, p. 371 | Las instrucciones del Estado traen "**even decimal values or … standard proportional shares**"; las cuentas locales, valores "interdecimales" (41, 89, 53) |
| Urton y Brezine 2007, p. 380, notas 12–13 | Contraste directo: Huánuco tiene "**predominantly even, proportional numbers**"; el quipu de Xauxa (Murra), "primarily **uneven** numbers" de bienes entregados |
| Pärssinen y Kiviharju 2004, PDF 4–5 (Acosta, Cobo) | "Había **diferentes quipos para diferentes géneros de cosas**" (tributos, tierras, ceremonias, guerra) |
| Alejo, charla | Huánuco es "el caso de **planificación estatal ideal**"; esos quipus "deben ser **muy pocos** en la base de datos" |

**En contra de usarlo como filtro duro:**

| Fuente | Qué dice | Por qué importa |
| --- | --- | --- |
| **Alejo, charla** | "Lo que deberíamos esperar son quipus de **ejecución o de rendimiento**… **el formato se mantendría**, sobre todo el nivel local" | **Descartar las cuentas de ejecución dejaría fuera justo lo que él dice que hay que buscar** |
| **Urton y Brezine 2007, pp. 372–373** | UR63 parece de valores "interdecimales" **pero tiene un control interno calculado** (la suma de las cuerdas blancas es igual a la del último grupo) | Un quipu "irregular" puede ser administrativo y calculado |
| **Julien 1988, pp. 262–263** | El reparto lupaca de 1567 es **proporcional al censo**, pero da números **no redondos** (41, 39, 38, 46…) | "Calculado" no siempre significa "redondo" |
| Urton y Brezine 2007, p. 368 | Las cuentas oficiales tienen **"close matches"** (2.904 frente a 2.908) | Una cuenta oficial también tiene valores imperfectos |
| Suposición del equipo | El nivel de significancia (0,001 con Bonferroni), el rango de unidades (2 a 1.000) y el mínimo de repartos de 100 no salen de ninguna fuente | La clasificación es aproximada |

**Decisión:** usar el tipo de cuenta como **calificador y forma de priorizar**, no para excluir. Responde a la pregunta "¿es del **mismo tipo** que Huánuco, una asignación?", que es distinta de "¿tiene la misma forma?".

### Cómo rinde como filtro (figura `out/tipo_cuenta.png`)

| Etapa | Fichas | Asignación | Sin unidad | No evaluable | % de asignación (entre las evaluables) |
| --- | --- | --- | --- | --- | --- |
| Corpus | 587 | 38 | 403 | 146 | **8,6 %** |
| Forma de 6 unidades (try-1-m) | 100 | 12 | 81 | 7 | 12,9 % |
| 2 o más criterios de contabilidad (try-2-m) | 20 | **5** | 15 | 0 | **25,0 %** |
| Top 5 (try-2-m) | 5 | **2** | 3 | 0 | **40,0 %** |

**Lectura:**
1. **La proporción de asignaciones sube en cada etapa:** 8,6 % en el corpus, 12,9 % con la forma, 25 % con la contabilidad y 40 % en el top 5. Los más parecidos a Huánuco tienden a ser **del mismo tipo** que Huánuco, una asignación. Eso respalda que el tipo es relevante.
2. **Los 5 del mismo tipo que Huánuco con 2 o más criterios** son:
   - **QU0552** (Huacho; repartos; 3 de 4);
   - **QU0506** (Armatambo; u = 10; 3 de 4);
   - **QU0184** (Pachacamac; u = 10, 94 %);
   - **QU0431** (Pachacamac; u = 10);
   - **QU0434** (Ica y Pisco; u = 10, 100 %).
3. **Los 2 primeros del top son asignaciones.** Los otros 3 (QU0030, QU0492 y QU0233) no muestran una unidad propia.
4. **Límite:** son pocos casos (5 de 20 y 2 de 5), así que el aumento es una **tendencia**, no una prueba. Además, casi todas las unidades que aparecen son 10, es decir, redondeo decimal. Eso coincide con "even decimal values" (Urton y Brezine 2007, p. 371), pero no distingue entre provincias.
