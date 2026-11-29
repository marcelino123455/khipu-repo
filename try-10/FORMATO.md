# Try-10 · Formato y composición

Corrida **completa** sobre Open Quipu Medium. Salidas en `try-10/out/formato/`. La unidad es la ficha (QU + record_index) de cuerdas de nivel 1.

## Reproducción

```bash
.venv/bin/python try-10/formato.py --quick
.venv/bin/python try-10/formato.py
```

Semilla 2026. 999 réplicas de formato y 9999 de composición por ficha. Calibración y potencia con 199 y 199 réplicas, respectivamente. Esta corrida tomó 69.6 s hasta generar las figuras (26.1 s hasta terminar los nulos de corpus, 1.7 s de calibración y potencia, 40.1 s de sensibilidad). Pico RSS del proceso 497 MiB.

## Método

- F-COL enumera ventanas de uno o dos grupos completos con seis rachas alternas de dos códigos Ascher.
- F-ESP corta en huecos medidos ≥ t y busca seis unidades con límites externos estrictamente mayores que sus separaciones internas. Deduplica por partición, con t igual al menor separador interno.
- Los extremos de la ficha son límites abiertos. Los huecos internos desconocidos impiden usar ese límite o atravesarlo. N-hueco baraja los huecos medidos, incluido el terminal cuando está registrado.
- N-tramo baraja rachas por segmentos separados por color faltante. N-tramo-g limita cada permutación a un grupo conocido. Ambos conservan las longitudes de las rachas y vuelven a fusionar los vecinos del mismo color al reconstruir la ficha. Las fronteras de grupo permanecen fijas.
- S_ADJ cuenta pares positivos vecinos 1:1, 2:1 y 10:1, incluso entre unidades. S_UNI busca el máximo porcentaje de múltiplos entre unidades 3–100, excluyendo 5, 10, 50 y 100. Exige cuatro múltiplos y elige la unidad mayor si hay empate.
- N1v baraja valores conocidos en toda la ficha. N1g los baraja dentro de cada grupo conocido. N3c muestrea dentro de ±25 % preservando el paso de redondeo original. Los valores faltantes permanecen en su sitio.
- Max-T estandariza cada bloque con su propia media y desviación nula. Compara los máximos de cada réplica compartida con el máximo observado. Usa la cola superior y la corrección +1.
- Se mantiene el perfil preregistrado en la primera ronda con QU1001 depurado, G1–G4. El score promedia −log₁₀ p de las combinaciones disponibles. BH se aplica por combinación a todas las fichas con p. N1g, N-tramo-g y el tope de cuerdas son sensibilidades.
- Las fichas fuertes tienen q ≤ 0,10 en alguna combinación del perfil y p ≤ 0,05 en todas las del perfil con p disponible. Las marcas estructurales se reportan por bloque.
- La región se asigna por coincidencia exacta con el mapa de la especificación. Las procedencias sin asignación quedan en desconocido. Cada nulo permuta dentro de una ficha.

Fuentes del criterio y de los contrastes. [Lecturas](../docs/lecturas.md) · [Charla de Rojas](../docs/fuentes/yt-vid/README.md) · [Especificación](SPEC.md).

## Controles y perfil de QU1001

**QU1001 F-COL en 7–21**. Recuperado. Bloques detectados en G1–G4: 1.

Tamaños **4–2–1–4–1–3**. S_ADJ = 9 de 14 pares elegibles. S_UNI = 1, u = 20. Valores 120 · 60 · 120 · 60 · 400 · 40 · 240 · 40 · 40 · 40 · 60 · 40 · 40 · 40 · 40.

| Combinación | p max-T | En el perfil |
| --- | --- | --- |
| S_ADJ_N1v | 0,0225 | Sí |
| S_ADJ_N3c | 0,0006 | Sí |
| S_ADJ_N1g | 0,1869 | — |
| S_UNI_N1v | 0,0712 | — |
| S_UNI_N3c | 0,0001 | Sí |
| S_UNI_N1g | — | — |

[Puruchuco, Santa y los demás controles](out/formato/controles.md).

Con u = 40 hay 12 de 15 valores divisibles en el bloque local (0,8). S_UNI y S_ADJ se calculan con las mismas reglas que en Medium.

**Perfil activo** S_ADJ_N1v, S_ADJ_N3c, S_UNI_N3c

## Formato real frente a nulo

| Tipo | Nulo | Métrica | Disponibles | Real | Media nula | IC 95 % | p sup. | p inf. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F-COL | N-tramo | bloques | 506 | 32 | 9,25 | 4–16 | 0,001 | 1 |
| F-COL | N-tramo | fichas | 506 | 20 | 7,178 | 3–12 | 0,001 | 1 |
| F-ESP | N-hueco | bloques | 322 | 346 | 411,5 | 384–438 | 1 | 0,001 |
| F-ESP | N-hueco | fichas | 322 | 210 | 232,7 | 220–245 | 1 | 0,001 |
| F-COL | N-tramo-g | bloques | 506 | 32 | 13,73 | 7–21 | 0,001 | 1 |
| F-COL | N-tramo-g | fichas | 506 | 20 | 11,03 | 6–16 | 0,001 | 1 |

Intervalos de conteos permutados, percentiles 2,5 y 97,5. La cola superior contrasta enriquecimiento y la inferior describe déficits. N-tramo-g conserva el inventario de colores y las longitudes de racha de cada grupo antes de la fusión. Así se aísla la contribución de la alineación entre colores y grupos. El exceso global de bloques F-COL se mantiene con N-tramo-g. [Resultados por región](out/formato/formato_nulo.csv).

## Test global de composición y calibración

| Combinación | Perfil | p ≤ 0,05 | Evaluables | Omitidas por duplicado | Esperadas | p binomial |
| --- | --- | --- | --- | --- | --- | --- |
| S_ADJ_N1v | Sí | 38 | 196 | 1 | 9,8 | 7,308e-13 |
| S_ADJ_N3c | Sí | 9 | 131 | 1 | 6,55 | 0,2099 |
| S_ADJ_N1g | — | 19 | 181 | 1 | 9,05 | 0,001941 |
| S_UNI_N1v | — | 6 | 116 | 0 | 5,8 | 0,5251 |
| S_UNI_N3c | Sí | 9 | 130 | 1 | 6,5 | 0,2038 |
| S_UNI_N1g | — | 0 | 0 | 0 | 0 | — |

El test binomial usa 5 % y cola superior. Los duplicados de try-9 con p_hit ≤ 0,05 se agrupan por ficha enlazada. Para cada combinación se conserva el menor p y su región. Esta selección y la discreción de los p hacen que la comparación binomial sea orientativa. [Resultados por región](out/formato/global.csv).

N1v rompe la similitud local de magnitudes al mezclar los valores de toda la ficha. N1g conserva la escala de cada grupo y su posición respecto a los vecinos. La caída de la señal con N1g indica que esa organización explica parte del exceso de N1v. Entre las 182 fichas con ambos p de pares, antes de contar los duplicados una vez, p ≤ 0,05 en 37 con N1v y 19 con N1g. S_UNI es constante bajo N1g porque los bloques abarcan grupos completos y el nulo conserva sus multiconjuntos de valores. Su p y su q quedan sin evaluar.

| Calibración | Pseudofichas | Con p | Tasa p ≤ 0,05 | Tasa p ≤ 0,10 | Media p |
| --- | --- | --- | --- | --- | --- |
| S_ADJ_N1v | 100 | 93 | 0 | 0,02151 | 0,6072 |
| S_UNI_N1v | 100 | 57 | 0,03509 | 0,1228 | 0,586 |
| S_ADJ_N1g | 100 | 84 | 0,02381 | 0,03571 | 0,554 |
| S_UNI_N1g | 100 | 0 | — | — | — |

La calibración usa pseudofichas del nulo respectivo y réplicas nuevas e independientes. S_ADJ es un conteo entero. Los empates frecuentes con el observado se incluyen en la cola superior, lo que hace conservador el test. [Conteos e intervalos de calibración](out/formato/calibracion.csv).

## Potencia

Las tasas usan como denominador todas las anfitrionas muestreadas. La detección de formato exige un F-COL que cubra al menos 12 de las 15 cuerdas insertadas. En la fila sin inserción se cuenta cualquier F-COL. El CSV identifica también los casos cuyo bloque de máximo z solapa la inserción. [Todas las escalas y niveles de ruido](out/formato/potencia.csv).

| Escala | Ruido | Caso | Insertadas | Formato | S_ADJ_N1v | S_ADJ_N3c | S_UNI_N3c |
| --- | --- | --- | --- | --- | --- | --- | --- |
| — | — | sin inserción | 0 | 7/100 | 7/100 | 1/100 | 1/100 |
| 1 | 0 | real | 87 | 87/100 | 80/100 | 87/100 | 87/100 |
| 1 | 0 | señuelo | 87 | 87/100 | 61/100 | 55/100 | 87/100 |
| 1 | 0,2 | real | 81 | 81/100 | 59/100 | 60/100 | 79/100 |
| 1 | 0,2 | señuelo | 81 | 81/100 | 38/100 | 32/100 | 79/100 |

Se sortean 100 anfitrionas de al menos diez cuerdas. Si faltan dos colores, huecos medidos o una frontera interna entre grupos conocidos, la anfitriona se conserva en el denominador y no admite la inserción. El caso con ruido requiere además valores conocidos para los reemplazos. El señuelo baraja los mismos quince valores después del ruido. Ambos casos comparten anfitriona, frontera y colores. En empates de frecuencia de color se usa el orden lexicográfico de los códigos. Las anfitrionas sin inserción dan una tasa base que puede incluir señales del propio corpus.

A escala 1/20 abundan valores tan pequeños que solo admiten el original dentro de ±25 %. A escala ×5, valores como 200, 300 y 2.000 caen en pasos gruesos de 100, 100 y 1.000, respectivamente, y también quedan inmóviles. Cuando superan la mitad del bloque, N3c se vuelve poco informativo. En el bloque original quedan inmóviles 12/15 a escala 1/20 y 12/15 a escala ×5. S_UNI del bloque depende del multiconjunto de valores y es igual en la inserción original y en el señuelo barajado. El p de ficha puede variar cuando el máximo incluye otros bloques.

## Top 10

| Puesto | Ficha | Región | Score | Combos | p menor | q de ese p | Fuerte |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | QU0140 | costa_sur | 4 | 1 | 0,0001 | 0,00197 | Sí |
| 2 | QU0262 | desconocido | 4 | 1 | 0,0001 | 0,00197 | Sí |
| 3 | QU0413 | costa_central | 4 | 1 | 0,0001 | 0,00197 | Sí |
| 4 | QU0506 | costa_central | 4 | 1 | 0,0001 | 0,00197 | Sí |
| 5 | QU0347 | costa_central | 3,232 | 3 | 0,0001 | 0,00197 | Sí |
| 6 | QU0316 | desconocido | 3,097 | 1 | 0,0008 | 0,01313 | Sí |
| 7 | QU0548 | costa_central | 2,921 | 1 | 0,0012 | 0,01818 | Sí |
| 8 | QU0502 | costa_sur | 2,872 | 3 | 0,0001 | 0,00197 | — |
| 9 | QU0212 | costa_central | 2,796 | 1 | 0,0016 | 0,0197 | Sí |
| 10 | QU0076 | desconocido | 2,727 | 3 | 0,0001 | 0,00197 | — |

Candidatos fuertes. QU0140, QU0262, QU0413, QU0506, QU0347, QU0316, QU0548, QU0212, QU0555, QU0094, QU0393, QU0163, QU0425
Fuertes con todas las combinaciones del perfil evaluadas. QU0347, QU0094

El mejor bloque maximiza z en la combinación con menor p de la ficha. [Detalle por cuerda](out/formato/top10.md).

## Sensibilidad

| Variante | Con ranking | Fuertes | Coincidencias top 10 | Perfil alterno de QU1001 |
| --- | --- | --- | --- | --- |
| razones 1, 2, 5, 10 | 200 | 12 | 9/10 | S_ADJ_N3c · S_UNI_N3c |
| N3c ±20 % | 200 | 14 | 9/10 | S_ADJ_N1v |
| N3c ±30 % | 200 | 13 | 10/10 | S_ADJ_N1v · S_ADJ_N3c · S_UNI_N3c |
| F-COL en 1 grupo | 198 | 12 | 10/10 | Vacío |
| solo bloques ≤ 40 cuerdas | 123 | 2 | 2/10 | S_ADJ_N1v · S_ADJ_N3c · S_UNI_N3c |

Los rankings alternos fijan el perfil original para aislar cada cambio. [Coincidencias y p de QU1001](out/formato/sensibilidad.csv).

Con el tope de 40 cuerdas de try-2-m se recalculan max-T y BH sobre los bloques admitidos. Fuertes con el tope (2). QU0212 · QU0555 [Ranking con el tope](out/formato/ranking_hasta_40.csv).

## Comparación con otros intentos

| Salida | Top 10 | Fuertes |
| --- | --- | --- |
| try-1-m · filtro | 5 · QU0076, QU0140, QU0316, QU0502, QU0506 | 4 · QU0140, QU0316, QU0425, QU0506 |
| try-2-m · composición | 5 · QU0076, QU0140, QU0316, QU0502, QU0506 | 4 · QU0140, QU0316, QU0425, QU0506 |
| try-6 · 2 + 4 | 1 · QU0506 | 1 · QU0506 |
| try-3 · q_bh ≤ 0,10 | 3 · QU0076, QU0502, QU0506 | 1 · QU0506 |
| try-9 · p_U ≤ 0,10 | 0 · — | 0 · — |
| try-6 · selección | 1 · QU0506 | 1 · QU0506 |
| try-9 · hits_dup (p_hit ≤ 0,05) | 0 · — | 1 · QU0094 |
| try-9 · hits_prop (p_hit ≤ 0,05) | 1 · QU0076 | 0 · — |
| try-9 · hits_suma (p_hit ≤ 0,05) | 1 · QU0076 | 0 · — |
| try-9 · cualquier hit (p_hit ≤ 0,05) | 1 · QU0076 | 1 · QU0094 |

Los cruces usan QU y record_index. En los hits de try-9 entran ambos extremos de la relación. La tabla de try-6 incluye todos sus hallazgos y distingue la selección publicada.

## Qué se pudo evaluar y límites

- Se leyeron **587 fichas** de Medium. 506 tenían alguna ventana F-COL de al menos seis cuerdas con color completo y 322 podían probar F-ESP.
- **216 fichas** tuvieron formato y **371** quedaron sin bloque. Encontramos 378 bloques en el corpus, de los cuales 325 superaron los mínimos de cobertura. 15 fichas con formato quedaron sin bloque de composición evaluable.
- **200 fichas** tuvieron algún p del perfil. Fichas con cobertura de composición y sin p del perfil: 1. Fichas sin p por combinación S_ADJ_N1v 390/587, S_ADJ_N3c 455/587, S_ADJ_N1g 405/587, S_UNI_N1v 471/587, S_UNI_N3c 456/587, S_UNI_N1g 587/587.
- N3c tuvo 126 bloques con más de la mitad de positivos inmóviles entre los evaluables, repartidos en 82 fichas. También se omiten bloques con dispersión nula igual a cero.
- Una coincidencia indica estructura compatible. El orden fijo de extractores, tejedores, pastores, productores, cazadores y artesanos requiere conocer el contenido. Los datos tampoco permiten comprobar si un número registra cantidad o identidad. Urton (2025, p. 215) estima que cerca de un décimo podría ser de este último tipo.
- El corpus sobrerrepresenta la costa. La asignación regional es descriptiva y los tests de procedencias pequeñas tienen poca potencia. El espaciado de QU1001 es ilustrativo.
- La revisión independiente reprodujo los 32 F-COL y S_ADJ bloque a bloque. Para F-ESP señaló QU0515 como único caso límite por un grupo terminal con id 0. Se conserva el tratamiento original del grupo desconocido.
- Procedencias con cadena sin mapeo explícito. Ninguna.

Open Quipu Medium y Huánuco, commit 00f56d77fd021ead55177dd046c34340638c2609. [Esquema y referencia del corpus](../docs/datos.md).

## Candidatos robustos

| Candidato fuerte | robusto_N1g | p N1g (pares) | Bloque ≤ 40 | Cuerdas | Combos | Faltantes | Tipo |
| --- | --- | --- | --- | --- | --- | --- | --- |
| QU0140 | No | 0,0792 | No | 269 | 1 | 139 | F-ESP |
| QU0262 | No | 0,6012 | No | 167 | 1 | 22 | F-ESP |
| QU0413 | Sí | 0,0001 | No | 76 | 1 | 10 | F-ESP |
| QU0506 | Sí | 0,0027 | No | 183 | 1 | 11 | F-ESP |
| QU0347 | No | 0,0888 | No | 50 | 3 | 14 | F-ESP |
| QU0316 | Sí | 0,0028 | No | 115 | 1 | 46 | F-ESP |
| QU0548 | Sí | 0,012 | No | 43 | 1 | 6 | F-ESP |
| QU0212 | Sin p | — | Sí | 15 | 1 | 0 | F-ESP |
| QU0555 | No | 0,6733 | Sí | 22 | 1 | 3 | F-ESP |
| QU0094 | Sí | 0,0016 | No | 319 | 3 | 61 | F-ESP |
| QU0393 | Sí | 0,0279 | No | 67 | 1 | 17 | F-ESP |
| QU0163 | No | 0,0566 | Sí | 18 | 1 | 1 | F-COL |
| QU0425 | No | 0,6166 | No | 50 | 1 | 11 | F-ESP |

Cumplen los tres criterios (fuerte, robusto_N1g y bloque ≤ 40 cuerdas). Ninguno.

N1g se contrasta por ficha. El tamaño, el tipo y los faltantes corresponden al mejor bloque del ranking principal. El bloque de máximo z de N1g puede ser otro.
