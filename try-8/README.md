# try-8 · QuipuBLAST v2 · Huánuco en Open Quipu

> Este método se desarrolló como «try-3a». El 28-nov pasó a `try-5/`, porque el try-3 oficial es el árbol de sumas, y al migrar a este repo se renombró a `try-8/`, porque aquí `try-5/` ya es otro intento (grupos y color). `SPEC.md`, `VERIFICACION.md` y `logs/` conservan las rutas antiguas (`try-3/` y `try-5/`).

La pregunta principal es la **3**, sobre cuánto respaldo tiene la correspondencia al variar el orden y la consulta. La pregunta **1** se responde con un ranking de estructuras compatibles y la **2** con la evidencia cuerda a cuerda de hasta cinco quipus.

## Resultados de la corrida

**11 quipus cumplen el filtro v2.** La tabla muestra los 5 primeros.

| Ficha | Puesto por E | E | q BH Gumbel | p_senuelo | Cobertura Q | Cobertura de valores | S* | S*/S_max | Unidad implícita | E (unidad ≥ 3) | S_inv/S* |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| QU0333 / KH0349 (borde inferior) | 1 | 0.04708 | 0.03111 | 0.005 | 96.2% | 76.0% | 28.87 | 29.2% | 1 | 0.466 | 0.922 |
| QU0110 / KH0113 | 2 | 0.09429 | 0.03111 | 0.005 | 88.5% | 95.7% | 31.75 | 32.1% | 3.302 | 0.03332 | 0.524 |
| QU0193 / KH0198 | 3 | 0.1165 | 0.03111 | 0.035 | 88.5% | 87.0% | 16.26 | 16.4% | 104.4 | 0.08952 | 0.416 |
| QU0492 / KH0507 | 7 | 0.6598 | 0.09425 | 0.005 | 80.8% | 76.2% | 19.83 | 20.0% | 104.4 | 0.6598 | 0.721 |
| QU0191 / KH0196 | 8 | 0.8793 | 0.09722 | 0.05 | 69.2% | 66.7% | 9.15 | 9.2% | 7.113 | 0.9144 | 0.073 |

Entre las 498 fichas evaluables hubo 1 con E ≤ 0,05, 23 con q BH empírico ≤ 0,10 y 17 con q BH Gumbel ≤ 0,10. El E mínimo del ranking fue 0.04708. El CSV contiene también las 107 no evaluables y sus motivos. [Ranking completo](out/hits.csv) · [Alineamientos y comparación entre quinto y sexto](out/top5.md).

## Qué demuestra y qué no

1. **El orden importa.** QU1001 real obtiene 93 fichas con p empírico ≤ 0,05. Los 200 corpus nulos tienen una media de 24.53 fichas, un intervalo central del 95 % de 16–32 y un rango de 12–37. El p global unilateral es **0,00498**. Con 200 corpus nulos, el mínimo alcanzable es 1/201 = 0,00498.

2. **La orientación de Huánuco queda sin demostrar.** La consulta invertida obtiene **84** fichas frente a **93** con la real. Las 20 barajadas con prueba completa obtienen **20–35**, con media 28.45. Las rachas de valor y color también sobreviven a la inversión. El exceso global detecta estructura serial y por sí solo es insuficiente para atribuirla al modelo de Huánuco. [Figura de especificidad](out/especificidad.png).

3. **Distancia frente al autocontrol.** Una copia alinea 26/26 con s* = 1 y S_max = 99.0. El primero por E, QU0333, tiene S* = 28.87 (29.2% de S_max). El mayor S* de todo el conjunto elegible es 31.75 y el mayor dentro del top 5 es 31.75 (QU0110). En los controles, las medianas van de 75.03 a 99.00. Incluso la variante de control más degradada tiene una mediana superior a todos los elegibles.

4. **El ranking es sensible a los pesos.** Dar más peso al valor con (1, 3, 1) conserva 4/10 puestos del top 10 por E y da τ-b = 0.617. En v1 conservaba 3/10.

5. **La dualidad 2.000/1.880 apenas se pudo evaluar.** 495/498 fichas presentan algún bloque incompleto y solo 3/498 tienen ambos bloques principales completos. En el top 5, 5/5 carecen de razón estatal/local.

6. **El E del primer puesto es frágil frente a la escala.** El único E ≤ 0,05 corresponde a **QU0333**, en el borde inferior (s* = 1/40, unidad 1). Su E = 0.04708 queda a 0.0029202 del umbral 0,05 (5.8% por debajo). En el tramo, 15/20 valores conocidos son 1 o 2, donde la tolerancia de valor es más ancha. Con unidad ≥ 3, QU0333 tiene E = 0.46598. Deja de cumplir E ≤ 0,05 con esa rejilla. La invertida obtiene S = 26.62 frente a S* = 28.87 (92.2%). **QU0110** es el candidato del top 5 menos dependiente de la escala en esta comparación (unidad 3.3, E con unidad ≥ 3 de 0.033324 y S_inv/S* = 52.4%). QU0191 queda justo en p_senuelo = 0,05. Una excedencia más lo situaría en 0,055.

## Cambios v2 y verificación independiente de v1

Los pesos, la tolerancia, el coste de huecos y los umbrales se fijan en `CONFIG` antes de puntuar el corpus. Las cifras siguientes documentan los motivos de la ronda 1.

- **v2, rejilla y autocontrol.** En v1 la escala más cercana a 1 era 0,958 y la copia obtuvo S* = 93,66. Con s = 1 el control independiente obtuvo 99,0 (21 de posición, 52 de valor y 26 de color). La v2 centra la rejilla en 1, verifica el máximo con los pesos vigentes y reporta S*/S_max.

- **v2, calibración por ficha.** En los propios nulos v1, la Gumbel común dio 1,6 % de p ≤ 0,05 y 0,01 % de p ≤ 0,01. En fichas reales dio 3,0 % de p ≤ 0,05, frente al 18,3 % empírico. El E mínimo rondaba 9,6 pese a 16 fichas con p empírico de 1/501. El ensayo independiente por momentos, con mitad de ajuste y mitad retenida, dio 4,4 % y 0,43 % a esos dos umbrales. La v2 estima E por ficha, conserva el modelo común como diagnóstico y ajusta BH por separado en ambos conjuntos de p que intervienen en el informe.

- **v2, permutaciones en controles.** En v1 el 0/264 con E < 0,05 se comparaba con una proporción nominal de apenas 0,008 %. La v2 da su propio nulo a cada réplica, mide tasas a 0,05 y 0,01 y muestra recall empírico y degradación de S*.

- **v2, especificidad.** En la verificación con B = 200 hubo 89 fichas para la consulta real, 85 para la invertida y 29–41 para cinco barajadas. Era una señal compatible con orden serial general. La v2 añade consultas señuelo y exige p_senuelo ≤ 0,05. En el ensayo independiente con K = 199, QU0506 obtuvo 0,155 y QU0270 0,12. QU0110, QU0329, QU0333 y QU0028 superaron ese filtro de la verificación.

- **v2, bordes.** En v1 126/498 fichas (25 %) tocaron el límite inferior, incluidas QU0333 y QU0506, y 21/91 de las fichas con p empírico ≤ 0,05. Se marca el borde y se repite el ranking con unidad implícita mínima 3.

## Uso del corpus

Se leyeron 605 fichas de 600 quipus del inventario Medium. 18 carecen de cuerdas de nivel 1. Las fichas se separaron por QU y `record_index`, preservando KH y el orden `recorded_order, cord_id`. De las 107 excluidas, 80 incumplen el mínimo de 8 cuerdas y 69 el de 4 valores conocidos, con 42 en ambas categorías.

De las 37,526 cuerdas de nivel 1, 12,724 tienen valor NULL, 1,117 carecen de color y 103 tienen grupo desconocido. Las sumas y razones con valores ausentes o deleciones quedan sin calcular. QU1001 solo participa como consulta, con 26 cuerdas de nivel 1 y siete grupos.

Fuentes locales de Open Quipu Medium y Huánuco, commit `00f56d77fd021ead55177dd046c34340638c2609`, basados en OKR 2.1.0. [DOI de OKR](https://doi.org/10.5281/zenodo.18025748) · [Esquema y procedencia](../docs/datos.md) · [Ficha de Huánuco](../docs/huanuco.md).

## Método

QuipuBLAST usa la idea de BLAST para localizar las 26 cuerdas de la consulta dentro de cualquier tramo de otra ficha. El alineamiento glocal admite omisiones de la consulta y cuerdas residuales en el objetivo. Smith–Waterman encuentra tramos parciales como diagnóstico.

Los pares aportan por posición, valor y color con pesos (3, 2, 1). La posición usa fines de grupo y el color usa repeticiones con la cuerda anterior y jaspeado compartido. Los espaciados de QU1001 son ilustrativos. El valor usa tolerancia base log₁₀(1,5), ampliada para valores pequeños. Un valor ausente tiene aporte neutro y se registra como desconocido. El hueco cuesta 3 al abrir y 1 por cada cuerda adicional.

S* maximiza sobre 33 escalas ancladas en log₁₀(s) = k/12, con 1/40, 1 y 10 exactos. En un empate se prioriza la escala más baja, el primer extremo T y luego el par, la deleción y la inserción. El autocontrol comprueba escala, traza y máximo teórico calculado por separado (21 de posición, 52 de valor, 26 de color).

Las sumas proyectan estatal (Q1–Q6 y Q25), local (Q7–Q21 y Q26) y relleno (Q22–Q24). La igualdad del cierre y la biyección húngara son diagnósticos. El p cromático usa las mezclas con al menos un par de colores conocidos.

## Validación y calibración

Semilla **2026** y **500 permutaciones por ficha o réplica**. Cada mezcla fija las fronteras, permuta valor y color juntos, conserva el jaspeado asociado y recalcula el color respecto a la cuerda anterior. Reoptimiza todas las escalas. El p empírico cuenta empates y usa la corrección de una unidad. En el test global, cada permutación se contrasta con la observada y el resto de mezclas. Los 200 corpus usan las primeras 200 mezclas de cada ficha.

Cada Gumbel por ficha usa μ = media − γβ y β = desviación estándar × √6/π sobre sus mezclas. Un nulo constante usa la cola empírica. Se multiplica `p_gumbel_ficha` por **498** para obtener E, el número de fichas en las que pudo hacerse la búsqueda. Se reportan `q_BH` de los p empíricos y `q_BH_gumbel` de los p por ficha. La selección requiere E ≤ 0,05 o q_BH_gumbel ≤ 0,10, ambas coberturas ≥ 0,5 y p_senuelo ≤ 0,05, con una ficha por QU.

El diagnóstico común por máxima verosimilitud dio μ(n) = -18.9492 +5.6672·ln(n) y β = 6.6507. Sus columnas `p_gumbel_comun` y `E_comun` usan el mismo multiplicador 498 para comparar ambos nulos. En fichas reales, p común ≤ 0,05 en 16/498 (3.2%). La selección usa únicamente el ajuste por ficha.

Para el QQ-plot se ajustó con 250 mezclas por ficha y se reservaron 250, con 124,500 p retenidos en el panel A. El ajuste común de la tabla también usó la primera mitad. El panel B usa el control i.i.d. independiente. [QQ-plot de calibración](out/calibracion_qq.png).

| Umbral nominal p ≤ | Gumbel por ficha | Gumbel común |
| ---: | ---: | ---: |
| 50.0% | 52.697% | 53.587% |
| 20.0% | 22.270% | 19.243% |
| 5.0% | 4.419% | 1.653% |
| 1.0% | 0.427% | 0.016% |
| 0.1% | 0.013% | 0.000% |

### Controles positivos

Se insertó cada variante de QU1001 en una posición aleatoria de una ficha real, con el mismo fondo y posición entre variantes de una réplica. Se usaron escalas, ruido lognormal, cuerdas residuales del corpus, Q7↔Q10 y Q8↔Q13 fuera de lugar y 5 o 10 NULL. Cada réplica volvió a ajustar su nulo con sus mezclas. Renombrar colores preservando el jaspeado es una **invariancia por construcción**, verificada con una aserción sobre S* real y permutado al usar mezclas emparejadas. Esa fila documenta la igualdad. Las demás variantes perturbadas miden sensibilidad a cambios de la señal.

| Variante | Recall E < 0,05 | Recall p empírico ≤ 0,05 | Mediana S* | Mediana S*/S_max |
| --- | ---: | ---: | ---: | ---: |
| QU1001 sin cambios | 50/50 (100%) | 50/50 (100%) | 99.00 | 100.0% |
| Escala ×0.1 | 50/50 (100%) | 50/50 (100%) | 98.89 | 99.9% |
| Escala ×0.5 | 50/50 (100%) | 50/50 (100%) | 90.10 | 91.0% |
| Escala ×3 | 50/50 (100%) | 50/50 (100%) | 92.32 | 93.3% |
| Ruido σ=0.1 | 50/50 (100%) | 50/50 (100%) | 89.23 | 90.1% |
| Ruido σ=0.25 | 50/50 (100%) | 50/50 (100%) | 75.03 | 75.8% |
| 3 cuerdas residuales | 50/50 (100%) | 50/50 (100%) | 88.50 | 89.4% |
| 6 cuerdas residuales | 50/50 (100%) | 50/50 (100%) | 78.00 | 78.8% |
| 2 pares fuera de lugar | 50/50 (100%) | 50/50 (100%) | 84.36 | 85.2% |
| 20% valores NULL | 50/50 (100%) | 50/50 (100%) | 89.00 | 89.9% |
| 40% valores NULL | 50/50 (100%) | 50/50 (100%) | 79.00 | 79.8% |
| Colores remapeados | 50/50 (100%) | 50/50 (100%) | 99.00 | 100.0% |

### Control negativo

Se generaron 300 fichas evaluables. Se muestrearon longitudes de fichas reales con cuerdas de nivel 1 y cuerdas i.i.d. con sus valores, colores y fronteras. Se repitieron 40 sorteos que no cumplían los mínimos de evaluación. Cada ficha aceptada ajustó su Gumbel con 500 mezclas propias.

- FPR con E < 0,05 de **0/300 (0.00%)**. Equivale a p < 0.0001 y una tasa nominal de 0.010%.
- p por ficha ≤ 0,05 en **12/300 (4.00%)**.
- p por ficha ≤ 0,01 en **0/300 (0.00%)**.

### Consultas señuelo

Se probaron 199 consultas que barajan valor y color juntos con fronteras fijas. `p_senuelo` compara S* real con esos 199 S* usando (1 + excedencias con empate)/200. Su resolución es 0,005. Carece de corrección por multiplicidad y se usa exclusivamente como filtro adicional de selección.

La consulta invertida se evalúa por separado. Invierte orden y fronteras convirtiendo cada inicio original en fin. La invertida y las primeras 20 barajadas repiten el test empírico por ficha con las mismas 500 permutaciones por objetivo.

| Consulta | Fichas con p empírico ≤ 0,05 |
| --- | ---: |
| QU1001 real | 93 |
| QU1001 invertida | 84 |
| Barajada 1 | 30 |
| Barajada 2 | 28 |
| Barajada 3 | 20 |
| Barajada 4 | 21 |
| Barajada 5 | 31 |
| Barajada 6 | 26 |
| Barajada 7 | 31 |
| Barajada 8 | 29 |
| Barajada 9 | 35 |
| Barajada 10 | 25 |
| Barajada 11 | 29 |
| Barajada 12 | 31 |
| Barajada 13 | 30 |
| Barajada 14 | 28 |
| Barajada 15 | 24 |
| Barajada 16 | 26 |
| Barajada 17 | 35 |
| Barajada 18 | 32 |
| Barajada 19 | 31 |
| Barajada 20 | 27 |

### Sensibilidad y borde de escala

**121/498 (24.3%)** alcanzaron s* = 1/40 (unidad implícita 1). Entre las 93 con p empírico ≤ 0,05 hubo 19 en ese borde. Otras 15 alcanzaron el límite superior. `escala_en_borde` marca cualquiera de los dos extremos. En el límite inferior, el óptimo puede estar por debajo y la tolerancia de valor es más ancha.

En cada escenario se recalculó E por ficha con las mismas mezclas. El solapamiento cuenta fichas que aparecen entre los diez primeros de ambos rankings. Por ejemplo, el 8/10 de la rejilla restringida se refiere a los puestos de ranking. Los valores de E pueden cambiar incluso para las fichas que permanecen. Kendall τ-b compara el orden antes de aplicar los filtros del top 5.

| Cambio | Top 10 por E compartido | Kendall τ-b |
| --- | ---: | ---: |
| (2, 2, 2) | 5/10 | 0.598 |
| (1, 3, 1) | 4/10 | 0.617 |
| Unidad implícita ≥ 3 | 8/10 | 0.677 |

Fichas con E ≤ 0,05 por escenario. Principal (1), (2, 2, 2) (1), (1, 3, 1) (3), Unidad implícita ≥ 3 (1).

## Comparación con try-1 y try-2

- try-1 comparte **0/5** con los elegidos y **0/5** con el top 5 general por E.
- try-2 comparte **0/5** con los elegidos y **0/5** con el top 5 general por E.

| Enfoque previo | Mejor ficha de ese QU en QuipuBLAST | Puesto por E | E |
| --- | --- | ---: | ---: |
| try-1 | QU0055 / KH0056 | 281 | 152.4 |
| try-1 | QU0226 / KH0232 | 37 | 9.9634 |
| try-1 | QU0298 / KH0311 | 189 | 77.741 |
| try-1 | QU0458 / KH0473 | 327 | 226.12 |
| try-1 | QU0219 / KH0225 | 401 | 361.28 |
| try-2 | QU0300 / KH0313 | 243 | 121.5 |
| try-2 | QU0263 / KH0270 | 179 | 72.322 |
| try-2 | QU0175 / KH0180 | 23 | 5.366 |
| try-2 | QU0329 / KH0343 | 13 | 1.3831 |
| try-2 | QU0375 / KH0391 | 340 | 254.69 |

## Límites

La calibración por ficha reduce la mezcla de nulos heterogéneos. El ajuste Gumbel sigue extrapolando una cola más allá de la resolución empírica y los controles i.i.d. no reproducen todas las dependencias del corpus. El nulo por ficha mantiene longitud, composición y fronteras, de modo que incorpora las oportunidades de alineamiento de registros largos. Las correspondencias describen estructura compatible y su interpretación requiere evidencia arqueológica.

## Reproducción

Desde la raíz, con los SQLite locales. La corrida completa tardó **56.72 s**.

```bash
.venv/bin/python try-8/quipublast.py
```

El programa usa NumPy, SciPy, Numba y Matplotlib. `--quick` reduce B a 50, usa 49 señuelos y repite el test empírico con cinco barajadas y la invertida. Las salidas rápidas quedan en `out/quick/`.

- [Alineamientos](out/alineamientos_top5.png)
- [Nulo frente al orden real](out/nulo_vs_real.png)
- [Calibración QQ](out/calibracion_qq.png)
- [Sensibilidad de los controles](out/sensibilidad_controles.png)
- [Especificidad de la consulta](out/especificidad.png)

## Declaración de uso de IA

Se usó OpenAI Codex para implementar y verificar el pipeline, generar las tablas y figuras y redactar los informes. Las cifras de la ronda 1 proceden de la verificación independiente comunicada por el revisor.
