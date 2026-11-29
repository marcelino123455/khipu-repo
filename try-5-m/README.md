# try-5-m · Forma C (Pareto) y Forma D (azar)

**Pregunta principal 3.** ¿Cuánta evidencia hay contra el azar en las zonas de seis unidades locales del corpus? **Secundaria 1.** ¿Qué fichas muestran una estructura compatible con el modelo de Huánuco? C ordena las zonas sin pesos y D mide la evidencia conjunta. La comparación incluye los embudos A y B de [try-4-m](../try-4-m/embudo.py).

## Reproducción

Desde la raíz, con Open Quipu Medium, Large y la ficha del modelo disponibles en `data/` ([ediciones y esquema](../docs/datos.md)):

```bash
.venv/bin/python try-5-m/formas.py
.venv/bin/python try-5-m/formas.py --cero-verificado
```

Ambos comandos calculan las dos políticas. El primero escribe el detalle principal en [out/](out/) y el segundo publica las zonas, los rankings y los gráficos de la sensibilidad en [out/cero_verificado/](out/cero_verificado/). La corrida completa tarda alrededor de 6 segundos. El cálculo es determinista y enumera las 720 permutaciones del orden mayor de cada zona.

## 1. Decisiones y fuentes

| Nodo | A favor | En contra o límite | Decisión |
| --- | --- | --- | --- |
| Seis unidades locales (V1–V4) | La ficha da G3+G4 en 2 + 4 tramos. El mentor admite fronteras por huecos o por color (M1, M2). UR063 tiene seis subunidades seriadas (Urton y Brezine 2007, pp. 366–367, 372–373 → [lecturas §3](../docs/lecturas.md#3-urton-y-brezine-2005-2007-la-jerarquía-de-puruchuco)). [Ficha](../docs/huanuco.md), [mentoría](../docs/fuentes/mentoria.md) | Seis unidades también pueden formar una tabla. El tope de tres intrusas y, para V4, el período 3–5, la unión de grupos de hasta tres cuerdas y el tramo máximo de exactamente seis son decisiones del equipo | Reutilizar las variantes de [try-1-m](../try-1-m/README.md). Unir hallazgos con las mismas seis partes. Marcar tamaños iguales y repetición de firma dentro de la variante |
| Forma descriptiva | Tamaños 4-2-1-4-1-3 en QU1001 y 2-2-1-4-1-3 al retirar el oro y la plata de la visita (Helmer, pp. 40–41 → [lecturas §1 y §1b](../docs/lecturas.md#1-la-fuente-del-modelo-la-visita-de-1549-helmer)). [Charla §3](../docs/fuentes/yt-vid/README.md#3-decisiones-de-alejo-que-no-vienen-del-documento) | La reconstrucción ubica oro y plata de otra pregunta en la primera unidad | Comparar tamaños normalizados por distancia L1. Usar el mejor parecido en C |
| Orden mayor | La secuencia de categorías es estándar según M13. M4–M6 priorizan el orden y recomiendan permutar unidades completas. [Mentoría](../docs/fuentes/mentoria.md), [charla §1](../docs/fuentes/yt-vid/README.md#1-lo-más-importante-en-7-puntos) | Los tamaños permiten empates. Las proporciones de sumas son referencias de planificación y una unidad con un faltante o suma cero impide evaluar esa prueba | Permutar las seis unidades enteras. Usar las dos referencias de tamaños y, para las sumas, 360:440:240:180:40:120 y 180:440:240:180:40:120 de [try-3-m](../try-3-m/filtro_final.py). Corregir el mejor p y mid-p por Bonferroni ×2 cuando se evalúan ambos |
| Composición | Hay partes iguales y razones 2:1 y 10:1 (Helmer, pp. 40–41 → [lecturas §1](../docs/lecturas.md#1-la-fuente-del-modelo-la-visita-de-1549-helmer)). [Inauguración §4](../docs/fuentes/facebook-vid/README.md#4-el-khipu-modelo-de-huánuco-la-clave-de-todo-), [mentoría M8](../docs/fuentes/mentoria.md) | Los pares iguales son propios de un plan serrano. En ejecución también pueden reflejar autocorrelación local o repetición de cuentas | Contar pares vecinos positivos que exhiben alguna de las tres relaciones. La PMF exacta usa las frecuencias de valores de la ficha y conserva la ubicación de los faltantes y los saltos |
| Color | Dos colores alternados pueden delimitar seis categorías. Los colores concretos son locales (M13). [Charla §1](../docs/fuentes/yt-vid/README.md), [mentoría](../docs/fuentes/mentoria.md) | V3 ya selecciona alternancia. El registro puede tener unidades sin color dominante | Usar el color dominante, con desempate por primera aparición. La PMF usa frecuencias de la ficha y exige cambio entre tramos contiguos del mismo grupo |
| Hueco anterior | La frontera estatal/local está entre las cuerdas 6 y 7 de QU1001. [Charla §2](../docs/fuentes/yt-vid/README.md), [ficha](../docs/huanuco.md) | Los centímetros de QU1001 son ilustrativos. Una zona inicial carece de hueco anterior y V2 selecciona por contraste de huecos | Comparar con los huecos internos registrados de la ficha, una vez por grupo. Repetir C y D retirando la prueba del hueco, con la misma detección V2 |
| Tipo de cuenta | La asignación de Huánuco se calcula sobre un total ideal (Julien 1988, pp. 264–266, 270 → [lecturas §2](../docs/lecturas.md#2-julien-1988-qué-tipo-de-quipu-es-el-de-huánuco)). M5 espera sobre todo cuentas de ejecución. [Mentoría](../docs/fuentes/mentoria.md) | El redondeo puede producir una unidad dominante. El mínimo de 10 y el rango 2–1.000 son convenciones heredadas | Informar la unidad de la ficha, su cobertura sobre valores distintos y la cola binomial con Bonferroni. El tipo queda como calificador |
| Ceros verificados | M10 dice que una cuerda sin nudos vale cero. Las cuerdas rotas QU0291 #28 y QU0290 #31 esconden valores perdidos. [Mentoría §2](../docs/fuentes/mentoria.md#2-la-regla-del-cero-verificado-m10--datos), [lecturas §3](../docs/lecturas.md#3-urton-y-brezine-2005-2007-la-jerarquía-de-puruchuco) | Una cuerda sin terminación registrada carece de verificación física | Mantener NULL en el análisis principal. En sensibilidad, `no_knots` y terminación K, U o D pasan a 0 si el valor estaba vacío. Conservar NULL para las demás terminaciones y las fichas `as1_as9:` |

## 2. Qué se evaluó

Se leyeron **587 fichas** por `quipu_id` + `record_index`, con cuerdas de nivel 1 en `recorded_order`. Se reprodujeron los hallazgos estructurales de try-1-m y se obtuvieron **126 zonas de 100 fichas**. Se marcaron 4 zonas con firma repetida y 29 con tamaños iguales. Las otras 487 fichas quedaron sin zona. La referencia moderna QU1001 se limitó a G1–G4 y se evaluó aparte de los rankings arqueológicos.

- **C.** Dominancia por similitud de tamaños y −log₁₀ del mid-p de composición, color, hueco y orden. Una prueba sin dato aporta −∞. Para elegir la mejor zona por ficha se ordena por frente, número de criterios evaluados y suma de las cuatro evidencias disponibles. Los empates restantes se ordenan por identificador, ficha y zona.
- **D.** Fisher sobre los mid-p disponibles, con un mínimo de tres pruebas. El p de ficha es el menor p de sus zonas multiplicado por todas sus zonas detectadas, con tope de 1. BH se aplica entre fichas con p evaluable. El desempate usa el p de zona y luego el identificador de ficha. Stouffer usa las mismas pruebas, zonas y correcciones como sensibilidad.
- **Cobertura.** D pudo evaluar **123 zonas de 97 fichas**. Orden por sumas solo fue evaluable en **30/126** zonas. La composición puede usar pares observados en una zona incompleta y el CSV conserva el número de valores faltantes. Las zonas sin pares, color dominante registrado o hueco previo evaluable aparecen como tales.

## 3. Resultados y controles

| Puesto | C · ficha (cuerdas) | D · ficha (cuerdas) | q de D |
| --- | --- | --- | ---: |
| 1 | QU0101 (28–45) | QU0101 (28–45) | 0,0000884 |
| 2 | QU0076 (82–108) | QU0076 (82–108) | 0,000398 |
| 3 | QU0140 (23–109) | QU0140 (23–109) | 0,0646 |
| 4 | QU0463 (153–168) | QU0316 (1–115) | 0,0646 |
| 5 | QU0233 (436–463) | QU0233 (436–463) | 0,1238 |

En D, QU0101 tiene 12 de 12 pares evaluables en relación frente a 2,18 esperados y tres cuerdas sin valor. QU0076 tiene 15 de 23 frente a 2,73 y su zona está completa. QU0140 tiene 21 de 53 frente a 9,83 y 26 faltantes. QU0316 tiene 43 de 48 frente a 30,78 y 46 faltantes. La composición explica gran parte del resultado en las cuatro fichas bajo el umbral de D.

| Control | Cobertura y resultado principal |
| --- | --- |
| **QU1001**, referencia | **Cuerdas 7–21 (G3+G4), V1 y V3**, frente **1** con cinco criterios. En el orden mayor, p de tamaños = **4/720 = 0,00556** por empates y p de sumas = **1/720 = 0,00139**. D da **p = 0,000374**, **q calibrado = 0,0122** al insertarlo en la familia de 98 fichas evaluables |
| **QU0287** (UR063) | V2, cuerdas 1–76, frente **3**, y V4, cuerdas 1–111, frente **4**. Ambas zonas son evaluables en D y la ficha da q = 1. Se recupera el formato de seis unidades de la tradición de Puruchuco |
| **QU0297, QU0288, QU0292, QU0290 y QU0291** | Sin zona de seis unidades detectada. Su función como controles de sumas y duplicados corresponde a pruebas entre fichas (Urton y Brezine 2007, pp. 366–375 → [lecturas §3](../docs/lecturas.md#3-urton-y-brezine-2005-2007-la-jerarquía-de-puruchuco)) |
| **QU0131** | Sin zona de seis unidades. La suma interna publicada tiene cuatro grupos (Urton 2025, pp. 68–70 → [lecturas §8](../docs/lecturas.md#8-urton-2025-y-sus-dos-artículos-qué-aportan-al-reto-29-nov)) |
| **QU0067** | Una zona V2, cuerdas 319–386, frente 2 y q = 0,584. Su estructura publicada es un 1:2 en número de cuerdas, una propiedad distinta de las razones entre valores (Urton 2025, pp. 118–123 → [lecturas §8](../docs/lecturas.md#8-urton-2025-y-sus-dos-artículos-qué-aportan-al-reto-29-nov)) |

Los ocho controles arqueológicos se reportan en [controles.csv](out/controles.csv), con las dos políticas de faltantes y el q bajo la calibración que incluye QU1001. El panel de azar de los controles, con BH dentro de ese panel, tiene dos fichas evaluables y 0 rechazos frente a 0,078 esperados.

## 4. Cuánto se espera por azar

| Prueba y corte | Evaluable, principal → cero | Obs. / esp., principal | p global, principal | Obs. / esp., cero verificado |
| --- | ---: | ---: | ---: | ---: |
| Composición p ≤ 0,05 | 119 → 122 | 12 / 2,789 | 2,25 × 10⁻⁵ | 10 / 3,147 |
| Color p ≤ 0,05 | 124 → 124 | 13 / 2,112 | 1,76 × 10⁻⁷ | 13 / 2,112 |
| Hueco p ≤ 0,05 | 93 → 93 | 5 / 1,131 | 0,00489 | 5 / 1,131 |
| Orden mayor p ≤ 0,05 | 126 → 126 | 4 / 2,525 | 0,246 | 6 / 2,526 |
| D, p de zona ≤ 0,01 | 123 → 123 | 6 / 0,461 | 7,90 × 10⁻⁶ | 4 / 0,478 |
| D, q de ficha ≤ 0,10 | 97 → 97 | 4 / 0,0218 | 6,34 × 10⁻⁶ | 3 / 0,0239 |

Cada esperado de zona suma las probabilidades exactas de caer bajo el umbral dadas las distribuciones discretas de cada ficha. Para el orden combinado, se reutiliza **la misma permutación** en tamaños y sumas. Para Fisher, se combinan las masas de mid-p de las pruebas evaluables bajo independencia. La cola global de los conteos de zonas es Poisson-binomial. El esperado de q aplica Bonferroni y el paso ascendente de BH a las distribuciones de las fichas y acota con colas Poisson-binomiales el aporte de los rangos altos. En el panel principal esa cota suma como máximo 3,5 × 10⁻⁸ rechazos esperados y 5,0 × 10⁻⁹ a la cola global. Con QU1001 insertado se observan 5 rechazos frente a 0,0216 esperados. [azar.csv](out/azar.csv)

Las cifras conjuntas son condicionales a las zonas detectadas y a los nulos de trabajo. V3 selecciona alternancia y V2 selecciona huecos. Además, algunas zonas se solapan y la composición usa extracciones independientes de la distribución de la ficha, por lo que los excesos pueden reflejar autocorrelación o selección. El orden mayor en el análisis principal, evaluado por sí solo, da 4 frente a 2,525 esperados. La recuperación de QU1001 comprueba que el diseño puede recuperar la propia referencia.

## 5. Sensibilidad

- **Cero verificado.** Se incorporan 7.962 ceros a nivel 1. Las zonas con faltantes pasan de 96 a 75 y las evaluables por orden de las sumas, de 30 a 37. D conserva 123 zonas y 97 fichas evaluables. QU1001 sigue en el frente 1 con el mismo p de zona y q calibrado = 0,00916. QU0316 deja de pasar q ≤ 0,10. Siguen QU0140, QU0101 y QU0076.
- **Puruchuco y los ceros.** QU0290 #31 y QU0291 #28 siguen como NULL. En la suma de UR068, #16 sí pasa a cero. #56 (R) y #65 (B) conservan sus faltantes, de modo que los cotejos con los totales 1 y 2 del nivel III siguen incompletos bajo la regla conservadora. [controles.csv](out/controles.csv)
- **Quitar forma o hueco.** En el análisis principal C tiene 39 zonas arqueológicas en el frente 1. Quedan 33 sin similitud de tamaños y 15 sin la prueba del hueco previo. QU1001 sigue en el frente 1 en las dos variantes. Sin el hueco, D evalúa 118 zonas de 94 fichas y obtiene cuatro fichas bajo q ≤ 0,10.
- **Stouffer.** Con NULL solo QU0101 pasa q ≤ 0,10. Con cero verificado pasan dos fichas. [sensibilidad.csv](out/sensibilidad.csv)

| Política | Top 10 C | Top 10 D |
| --- | --- | --- |
| Principal | QU0101, QU0076, QU0140, QU0463, QU0233, QU0298, QU0418, QU0492, QU0256, QU0560 | QU0101, QU0076, QU0140, QU0316, QU0233, QU0463, QU0055, QU0298, QU0492, QU0256 |
| Cero verificado | QU0140, QU0101, QU0076, QU0463, QU0418, QU0298, QU0233, QU0492, QU0560, QU0344 | QU0140, QU0101, QU0076, QU0463, QU0298, QU0233, QU0055, QU0492, QU0316, QU0344 |

## 6. Comparación de las cuatro formas

La columna de estabilidad indica cuántas fichas del top 5 principal siguen en el top 5 de cada sensibilidad. Los IDs y los parámetros completos están en [comparacion_formas.csv](out/comparacion_formas.csv). Las salidas A y B se leen de los CSV versionados y sus funciones se repiten en memoria para el cero verificado. Quitar solo la prueba cuantitativa del hueco deja sus rankings iguales, pues el hueco anterior es descriptivo en A y B. V2 conserva el uso de huecos para detectar zonas en las cuatro formas.

| Forma | Fichas finales, principal → cero | ¿Pasa QU1001? | QU0287 | Azar y coherencia con la mentoría | Top 5 común, cero / sin hueco |
| --- | ---: | --- | --- | --- | ---: |
| **A**, posición → valor → color | 0 → 0 | Sí | Detectado, fuera del final | Tasa por tramos del corpus. El orden mayor sirve de desempate. Exige tipo de cuenta de la zona y alternancia final | 4 / 5 |
| **B**, tipo → posición → valor → color | 0 → 0 | Sí | Detectado, fuera del final | La misma tasa de composición. Filtra primero por tipo de cuenta de la ficha y exige alternancia final | 4 / 5 |
| **C**, frente 1 | 34 → 31 | Sí | Frente 3 | Mid-p por criterio. Admite espacio o color, prueba el orden mayor y deja el tipo como calificador | 4 / 4 |
| **D**, q ≤ 0,10 | 4 → 3 | Sí, calibración | q = 1 | Fisher, corrección por zonas, BH y cifra de azar conjunta. Comparte las decisiones de C sobre orden, color y tipo | 3 / 4 |

A y B dependen de la unicidad elegida, el mínimo de valor 10, la rareza de composición de la zona modelo y los umbrales de asignación y repartos. C y D heredan los parámetros de V1–V4 y el desempate para el color dominante. C elige estos cinco objetivos y los desempates de cobertura y evidencia. D añade el mínimo de tres pruebas, la combinación de mid-p y el umbral de q, con la independencia como supuesto del nulo conjunto.

**Veredicto.** La línea -m recomienda **C para priorizar estructuras compatibles y D para medir la evidencia bajo estos nulos**. A y B recuperan la referencia, pero dejan el corpus sin fichas finales. Tres fichas pasan D bajo ambas políticas de faltantes. El cambio con Stouffer y la recuperación del formato de QU0287 sin señal conjunta acotan la interpretación de ese ranking.

## Archivos y cambios

- [zonas.csv](out/zonas.csv) trae criterios, p, mid-p, mínimo p alcanzable, faltantes y cobertura por zona. `cuerdas` usa `recorded_order` y `posiciones_ficha` conserva el índice posicional de los intentos previos.
- [ranking_C.csv](out/ranking_C.csv) y [ranking_D.csv](out/ranking_D.csv) eligen una zona por ficha. [diagramas.txt](out/diagramas.txt) muestra ambos top 5 y la referencia. [formas.png](out/formas.png) proyecta los frentes calculados en cinco dimensiones sobre composición y orden, y muestra los conteos de azar.
- En [comun.py](comun.py) se corrigió la cancelación numérica en la PMF de composición, el p mínimo para soportes con empates o resultados imposibles y las etiquetas de los diagramas para usar `recorded_order`. Se añadieron el acceso a las masas exactas y la lectura de Large para el cero verificado.
- Se usó OpenAI Codex para implementar, ejecutar y verificar el análisis y redactar este informe.
