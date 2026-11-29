# Quipus con menor E y evidencia del alineamiento

Cumplen los criterios **5 quipus**. Se eligió la ficha con menor E entre las que satisfacen E ≤ 0,05 o q BH Gumbel ≤ 0,10, p_senuelo ≤ 0,05 y al menos 50 % de cobertura de consulta y de valores. Cada QU aparece una sola vez.

Las tablas muestran el mejor alineamiento glocal. El símbolo «—» indica una celda sin dato aplicable.

| Ficha | Puesto por E | E | q BH Gumbel | p_senuelo | Cobertura Q | Cobertura de valores | S* | S*/S_max | Unidad implícita | E (unidad ≥ 3) | S_inv/S* |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| QU0193 / KH0198 | 2 | 0.03629 | 0.01276 | 0.04 | 88.5% | 87.0% | 16.26 | 16.4% | 104.4 | 0.06199 | 0.416 |
| QU0333 / KH0349 (borde inferior) | 3 | 0.03828 | 0.01276 | 0.02 | 96.2% | 76.0% | 28.87 | 29.2% | 1 | 0.6288 | 0.922 |
| QU0110 / KH0113 | 4 | 0.0519 | 0.01298 | 0.02 | 88.5% | 95.7% | 31.75 | 32.1% | 3.302 | 0.02392 | 0.524 |
| QU0492 / KH0507 | 5 | 0.2728 | 0.05456 | 0.02 | 80.8% | 76.2% | 19.83 | 20.0% | 104.4 | 0.2728 | 0.721 |
| QU0134 / KH0137 | 8 | 0.8138 | 0.09073 | 0.02 | 80.8% | 90.5% | 11.04 | 11.1% | 33.02 | 0.8138 | 0.232 |

## QU0193 / KH0198 (elegible)

Escala 2.6102, unidad implícita 104.41, tramo T 1–23, p empírico 0.01961 y p_senuelo 0.04. **Cruza el umbral de E al exigir unidad ≥ 3.** E pasa de 0.036286 a 0.061987.

- Coincidieron 6 fines de grupo, 13 valores con aporte positivo, 11 relaciones cromáticas con la cuerda anterior y 0 pares jaspeados.
- Discrepancias de frontera (6), valores con aporte negativo (7) y discrepancias cromáticas (11). El DP registra 3 deleciones de Q y 0 inserciones de T.
- Quedaron sin evaluar el valor en 3 pares, la frontera en 0 y la relación cromática en 1. La señal ausente aporta cero al score.
- Sumas en T de estatal (—), local (—) y relleno (—). Razón estatal/local — frente a 1,064 en QU1001. Igualdad del cierre Q25/Q26 sin evaluar.
- Bloques incompletos con sus cuerdas pendientes. estatal: Q25 (valor NULL). local: Q12 (valor NULL), Q16 (deleción), Q17 (deleción), Q26 (valor NULL). relleno: Q22 (deleción).
- Biyección óptima AB → W, W → AB. Fracción 0.391 sobre 23 pares con color, con p de permutación 0.843.
- Smith–Waterman obtuvo S = 18.2 a escala 0.05623 en Q 1–21 y T 20–41.

| Orden Q | Valor Q | Color Q | Grupo Q | Orden T | Valor T | Valor T/s | Color T | Fin de grupo T | Posición | Valor | Color |
| ---: | ---: | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | ---: |
| 1 | 400 | W | G1 | 1 | 989 | 378.9 | MB:W | no | +0 | +1.733 | +0 |
| 2 | 400 | W:KB | G1 | 2 | 564 | 216.1 | AB | sí | +3 | -1.030 | +1 |
| 3 | 150 | KB | G2 | 3 | 533 | 204.2 | W | no | +0 | +0.488 | +1 |
| 4 | 150 | KB | G2 | 4 | 532 | 203.8 | AB | sí | -1.5 | +0.497 | -0.5 |
| 5 | 200 | W | G2 | 5 | 512 | 196.2 | W | no | +0 | +1.905 | +1 |
| 6 | 200 | W | G2 | 6 | 513 | 196.5 | AB | sí | +3 | +1.914 | -0.5 |
| 7 | 120 | AB | G3 | 7 | 304 | 116.5 | W | no | +0 | +1.854 | +1 |
| 8 | 60 | AB | G3 | 8 | 305 | 116.9 | AB | sí | -1.5 | -1.237 | -0.5 |
| 9 | 120 | AB | G3 | 9 | 400 | 153.2 | W | no | +0 | +0.803 | -0.5 |
| 10 | 60 | AB | G3 | 10 | 302 | 115.7 | AB | sí | -1.5 | -1.189 | -0.5 |
| 11 | 400 | W | G3 | 11 | 47 | 18.01 | W | no | +0 | -2.000 | +1 |
| 12 | 40 | W | G3 | 12 | — | — | AB | sí | +3 | +0.000 | -0.5 |
| 13 | 240 | AB | G4 | 13 | 627 | 240.2 | W | no | +0 | +1.996 | +1 |
| 14 | 40 | W | G4 | 14 | 102 | 39.08 | W | no | +0 | +1.888 | -0.5 |
| 15 | 40 | W | G4 | 15 | 103 | 39.46 | AB | sí | -1.5 | +1.935 | -0.5 |
| 16 | 40 | W | G4 | deleción | — | — | — | — | — | — | — |
| 17 | 60 | W | G4 | deleción | — | — | — | — | — | — | — |
| 18 | 40 | AB | G4 | 16 | 35 | 13.41 | W | no | +0 | -2.000 | +1 |
| 19 | 40 | W | G4 | 17 | 103 | 39.46 | AB | sí | -1.5 | +1.935 | +1 |
| 20 | 40 | W | G4 | 18 | 92 | 35.25 | W | no | +0 | +1.390 | -0.5 |
| 21 | 40 | W | G4 | 19 | 107 | 40.99 | AB | sí | +3 | +1.882 | -0.5 |
| 22 | 68 | BL | G5 | deleción | — | — | — | — | — | — | — |
| 23 | 40 | GG | G5 | 20 | 22 | 8.429 | W | no | +0 | -2.000 | +1 |
| 24 | 40 | GG | G5 | 21 | 23 | 8.812 | AB | sí | +3 | -2.000 | -0.5 |
| 25 | 500 | W | G6 | 22 | — | — | W | no | -1.5 | +0.000 | +1 |
| 26 | 500 | W:KB | G7 | 23 | — | — | AB | sí | +3 | +0.000 | +1 |

## QU0333 / KH0349 (borde inferior) (elegible)

Escala 0.025, unidad implícita 1, tramo T 244–270, p empírico 0.01961 y p_senuelo 0.02. **Cruza el umbral de E al exigir unidad ≥ 3.** E pasa de 0.038282 a 0.6288.

- Coincidieron 3 fines de grupo, 15 valores con aporte positivo, 20 relaciones cromáticas con la cuerda anterior y 0 pares jaspeados.
- Discrepancias de frontera (4), valores con aporte negativo (4) y discrepancias cromáticas (4). El DP registra 1 deleciones de Q y 2 inserciones de T.
- Quedaron sin evaluar el valor en 6 pares, la frontera en 0 y la relación cromática en 1. La señal ausente aporta cero al score.
- Sumas en T de estatal (—), local (—) y relleno (—). Razón estatal/local — frente a 1,064 en QU1001. Igualdad del cierre Q25/Q26 sin evaluar.
- Bloques incompletos con sus cuerdas pendientes. estatal: Q25 (valor NULL). local: Q11 (valor NULL), Q13 (deleción), Q18 (valor NULL), Q21 (valor NULL). relleno: Q23 (valor NULL), Q24 (valor NULL).
- Biyección óptima AB → RB, GG → 0L, W → W, W:KB → KB. Fracción 0.56 sobre 25 pares con color, con p de permutación 0.0588.
- Smith–Waterman obtuvo S = 31.37 a escala 0.025 en Q 1–25 y T 244–269.

| Orden Q | Valor Q | Color Q | Grupo Q | Orden T | Valor T | Valor T/s | Color T | Fin de grupo T | Posición | Valor | Color |
| ---: | ---: | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | ---: |
| 1 | 400 | W | G1 | 244 | 8 | 320 | AB | no | +0 | +1.109 | +0 |
| 2 | 400 | W:KB | G1 | 245 | 15 | 600 | RB | sí | +3 | +0.381 | +1 |
| 3 | 150 | KB | G2 | 246 | 10 | 400 | W | no | +0 | -1.056 | +1 |
| 4 | 150 | KB | G2 | 247 | 6 | 240 | W | no | +0 | +0.535 | +1 |
| 5 | 200 | W | G2 | 248 | 2 | 80 | W | no | +0 | -1.118 | -0.5 |
| 6 | 200 | W | G2 | 249 | 4 | 160 | W | no | -1.5 | +1.241 | +1 |
| 7 | 120 | AB | G3 | 250 | 2 | 80 | RB | no | +0 | +0.830 | +1 |
| 8 | 60 | AB | G3 | 251 | 1 | 40 | RB | no | +0 | +1.115 | +1 |
| 9 | 120 | AB | G3 | 252 | 1 | 40 | RB | no | +0 | -1.170 | +1 |
| 10 | 60 | AB | G3 | 253 | 1 | 40 | RB | no | +0 | +1.115 | +1 |
| inserción | — | — | — | 254 | 1 | 40 | 0L | no | — | — | — |
| inserción | — | — | — | 255 | — | — | 0L | no | — | — | — |
| 11 | 400 | W | G3 | 256 | — | — | 0L | no | +0 | +0.000 | -0.5 |
| 12 | 40 | W | G3 | 257 | 1 | 40 | 0L | sí | +3 | +2.000 | +1 |
| 13 | 240 | AB | G4 | deleción | — | — | — | — | — | — | — |
| 14 | 40 | W | G4 | 258 | 1 | 40 | W | no | +0 | +2.000 | +1 |
| 15 | 40 | W | G4 | 259 | 1 | 40 | W | no | +0 | +2.000 | +1 |
| 16 | 40 | W | G4 | 260 | 1 | 40 | W | no | +0 | +2.000 | +1 |
| 17 | 60 | W | G4 | 261 | 1 | 40 | W | no | +0 | +1.115 | +1 |
| 18 | 40 | AB | G4 | 262 | — | — | RB | no | +0 | +0.000 | +1 |
| 19 | 40 | W | G4 | 263 | 1 | 40 | RB | no | +0 | +2.000 | -0.5 |
| 20 | 40 | W | G4 | 264 | 1 | 40 | RB | no | +0 | +2.000 | +1 |
| 21 | 40 | W | G4 | 265 | — | — | RB | no | -1.5 | +0.000 | +1 |
| 22 | 68 | BL | G5 | 266 | 1 | 40 | 0L | no | +0 | +0.777 | +1 |
| 23 | 40 | GG | G5 | 267 | — | — | 0L | no | +0 | +0.000 | -0.5 |
| 24 | 40 | GG | G5 | 268 | — | — | 0L | no | -1.5 | +0.000 | +1 |
| 25 | 500 | W | G6 | 269 | — | — | AB | sí | +3 | +0.000 | +1 |
| 26 | 500 | W:KB | G7 | 270 | 2 | 80 | KB | no | -1.5 | -2.000 | +1 |

## QU0110 / KH0113 (elegible)

Escala 0.08254, unidad implícita 3.3016, tramo T 6–29, p empírico 0.01961 y p_senuelo 0.02.

- Coincidieron 3 fines de grupo, 21 valores con aporte positivo, 16 relaciones cromáticas con la cuerda anterior y 0 pares jaspeados.
- Discrepancias de frontera (2), valores con aporte negativo (1) y discrepancias cromáticas (6). El DP registra 3 deleciones de Q y 1 inserciones de T.
- Quedaron sin evaluar el valor en 1 pares, la frontera en 0 y la relación cromática en 1. La señal ausente aporta cero al score.
- Sumas en T de estatal (—), local (—) y relleno (11). Razón estatal/local — frente a 1,064 en QU1001. Igualdad del cierre Q25/Q26 sin evaluar.
- Bloques incompletos con sus cuerdas pendientes. estatal: Q25 (deleción). local: Q11 (deleción), Q13 (valor NULL), Q26 (deleción).
- Biyección óptima AB → B, W → BB. Fracción 0.478 sobre 23 pares con color, con p de permutación 0.314.
- Smith–Waterman obtuvo S = 35.75 a escala 0.08254 en Q 1–24 y T 6–29.

| Orden Q | Valor Q | Color Q | Grupo Q | Orden T | Valor T | Valor T/s | Color T | Fin de grupo T | Posición | Valor | Color |
| ---: | ---: | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | ---: |
| 1 | 400 | W | G1 | 6 | 31 | 375.6 | DB | no | +0 | +1.711 | +0 |
| 2 | 400 | W:KB | G1 | 7 | 36 | 436.1 | B | sí | +3 | +1.602 | +1 |
| 3 | 150 | KB | G2 | 8 | 15 | 181.7 | B | no | +0 | +1.206 | -0.5 |
| 4 | 150 | KB | G2 | 9 | 12 | 145.4 | B | no | +0 | +1.871 | +1 |
| 5 | 200 | W | G2 | 10 | 13 | 157.5 | B | no | +0 | +0.971 | -0.5 |
| 6 | 200 | W | G2 | 11 | 8 | 96.92 | B | no | -1.5 | -1.121 | +1 |
| 7 | 120 | AB | G3 | 12 | 8 | 96.92 | B | no | +0 | +1.148 | -0.5 |
| 8 | 60 | AB | G3 | 13 | 8 | 96.92 | B | no | +0 | +0.373 | +1 |
| 9 | 120 | AB | G3 | 14 | 11 | 133.3 | B | no | +0 | +1.582 | +1 |
| 10 | 60 | AB | G3 | 15 | 6 | 72.69 | B | no | +0 | +1.349 | +1 |
| 11 | 400 | W | G3 | deleción | — | — | — | — | — | — | — |
| 12 | 40 | W | G3 | 16 | 5 | 60.58 | B | sí | +3 | +0.761 | +1 |
| 13 | 240 | AB | G4 | 17 | — | — | DB | no | +0 | +0.000 | +1 |
| inserción | — | — | — | 18 | 8 | 96.92 | W | no | — | — | — |
| 14 | 40 | W | G4 | 19 | 4 | 48.46 | BB | no | +0 | +1.427 | +1 |
| 15 | 40 | W | G4 | 20 | 5 | 60.58 | BB | no | +0 | +0.761 | +1 |
| 16 | 40 | W | G4 | 21 | 4 | 48.46 | BB | no | +0 | +1.427 | +1 |
| 17 | 60 | W | G4 | 22 | 3 | 36.35 | BB | no | +0 | +0.299 | +1 |
| 18 | 40 | AB | G4 | 23 | 2 | 24.23 | BB | no | +0 | +0.504 | -0.5 |
| 19 | 40 | W | G4 | 24 | 4 | 48.46 | BB | no | +0 | +1.427 | -0.5 |
| 20 | 40 | W | G4 | 25 | 3 | 36.35 | BB | no | +0 | +1.714 | +1 |
| 21 | 40 | W | G4 | 26 | 6 | 72.69 | BB | sí | +3 | +0.217 | +1 |
| 22 | 68 | BL | G5 | 27 | 5 | 60.58 | B | no | +0 | +1.594 | +1 |
| 23 | 40 | GG | G5 | 28 | 4 | 48.46 | B | no | +0 | +1.427 | -0.5 |
| 24 | 40 | GG | G5 | 29 | 2 | 24.23 | B | no | -1.5 | +0.504 | +1 |
| 25 | 500 | W | G6 | deleción | — | — | — | — | — | — | — |
| 26 | 500 | W:KB | G7 | deleción | — | — | — | — | — | — | — |

## QU0492 / KH0507 (elegible)

Escala 2.6102, unidad implícita 104.41, tramo T 72–95, p empírico 0.01961 y p_senuelo 0.02.

- Coincidieron 6 fines de grupo, 11 valores con aporte positivo, 11 relaciones cromáticas con la cuerda anterior y 0 pares jaspeados.
- Discrepancias de frontera (2), valores con aporte negativo (5) y discrepancias cromáticas (5). El DP registra 5 deleciones de Q y 3 inserciones de T.
- Quedaron sin evaluar el valor en 5 pares, la frontera en 0 y la relación cromática en 5. La señal ausente aporta cero al score.
- Sumas en T de estatal (—), local (—) y relleno (335). Razón estatal/local — frente a 1,064 en QU1001. Igualdad del cierre Q25/Q26 sin evaluar.
- Bloques incompletos con sus cuerdas pendientes. estatal: Q3 (deleción), Q4 (deleción), Q5 (deleción), Q6 (valor NULL), Q25 (valor NULL). local: Q11 (valor NULL), Q12 (valor NULL), Q13 (valor NULL), Q18 (deleción), Q19 (deleción).
- Biyección óptima W → W, W:KB → NB. Fracción 0.579 sobre 19 pares con color, con p de permutación 0.275.
- Smith–Waterman obtuvo S = 24.5 a escala 2.154 en Q 8–26 y T 79–95.

| Orden Q | Valor Q | Color Q | Grupo Q | Orden T | Valor T | Valor T/s | Color T | Fin de grupo T | Posición | Valor | Color |
| ---: | ---: | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | ---: |
| 1 | 400 | W | G1 | 72 | 78 | 29.88 | W | no | +0 | -2.000 | +0 |
| 2 | 400 | W:KB | G1 | 73 | 1720 | 659 | NB | sí | +3 | -0.457 | +1 |
| 3 | 150 | KB | G2 | deleción | — | — | — | — | — | — | — |
| 4 | 150 | KB | G2 | deleción | — | — | — | — | — | — | — |
| 5 | 200 | W | G2 | deleción | — | — | — | — | — | — | — |
| 6 | 200 | W | G2 | 74 | — | — | — | sí | +3 | +0.000 | +0 |
| 7 | 120 | AB | G3 | 75 | 205 | 78.54 | W | no | +0 | -0.075 | +0 |
| 8 | 60 | AB | G3 | 76 | 200 | 76.62 | W | no | +0 | +0.812 | +1 |
| 9 | 120 | AB | G3 | 77 | 160 | 61.3 | W | no | +0 | -1.288 | +1 |
| 10 | 60 | AB | G3 | 78 | 172 | 65.9 | W | no | +0 | +1.545 | +1 |
| inserción | — | — | — | 79 | 100 | 38.31 | W | no | — | — | — |
| inserción | — | — | — | 80 | 200 | 76.62 | W | no | — | — | — |
| inserción | — | — | — | 81 | 107 | 40.99 | W | no | — | — | — |
| 11 | 400 | W | G3 | 82 | — | — | W | no | +0 | +0.000 | -0.5 |
| 12 | 40 | W | G3 | 83 | — | — | W | sí | +3 | +0.000 | +1 |
| 13 | 240 | AB | G4 | 84 | — | — | W | sí | -1.5 | +0.000 | -0.5 |
| 14 | 40 | W | G4 | 85 | 100 | 38.31 | W | no | +0 | +1.792 | -0.5 |
| 15 | 40 | W | G4 | 86 | 100 | 38.31 | W | no | +0 | +1.792 | +1 |
| 16 | 40 | W | G4 | 87 | 100 | 38.31 | W | no | +0 | +1.792 | +1 |
| 17 | 60 | W | G4 | 88 | 200 | 76.62 | W | no | +0 | +0.812 | +1 |
| 18 | 40 | AB | G4 | deleción | — | — | — | — | — | — | — |
| 19 | 40 | W | G4 | deleción | — | — | — | — | — | — | — |
| 20 | 40 | W | G4 | 89 | 100 | 38.31 | W | no | +0 | +1.792 | +1 |
| 21 | 40 | W | G4 | 90 | 124 | 47.51 | W | sí | +3 | +1.171 | +1 |
| 22 | 68 | BL | G5 | 91 | 143 | 54.79 | W | no | +0 | +0.949 | -0.5 |
| 23 | 40 | GG | G5 | 92 | 62 | 23.75 | W | no | +0 | -0.512 | -0.5 |
| 24 | 40 | GG | G5 | 93 | 130 | 49.81 | W | sí | +3 | +0.943 | +1 |
| 25 | 500 | W | G6 | 94 | — | — | — | sí | +3 | +0.000 | +0 |
| 26 | 500 | W:KB | G7 | 95 | 1123 | 430.2 | NB | no | -1.5 | +1.260 | +0 |

## QU0134 / KH0137 (elegible)

Escala 0.8254, unidad implícita 33.016, tramo T 1–21, p empírico 0.01961 y p_senuelo 0.02.

- Coincidieron 2 fines de grupo, 15 valores con aporte positivo, 14 relaciones cromáticas con la cuerda anterior y 0 pares jaspeados.
- Discrepancias de frontera (4), valores con aporte negativo (4) y discrepancias cromáticas (6). El DP registra 5 deleciones de Q y 0 inserciones de T.
- Quedaron sin evaluar el valor en 2 pares, la frontera en 0 y la relación cromática en 1. La señal ausente aporta cero al score.
- Sumas en T de estatal (—), local (—) y relleno (122). Razón estatal/local — frente a 1,064 en QU1001. Igualdad del cierre Q25/Q26 no.
- Bloques incompletos con sus cuerdas pendientes. estatal: Q1 (valor NULL), Q2 (deleción). local: Q11 (deleción), Q13 (deleción), Q18 (deleción), Q19 (deleción), Q21 (valor NULL).
- Biyección óptima AB → B, W → G0, W:KB → LB. Fracción 0.571 sobre 21 pares con color, con p de permutación 0.0588.
- Smith–Waterman obtuvo S = 19.06 a escala 0.8254 en Q 3–21 y T 2–20.

| Orden Q | Valor Q | Color Q | Grupo Q | Orden T | Valor T | Valor T/s | Color T | Fin de grupo T | Posición | Valor | Color |
| ---: | ---: | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | ---: |
| 1 | 400 | W | G1 | 1 | — | — | B | no | +0 | +0.000 | +0 |
| 2 | 400 | W:KB | G1 | deleción | — | — | — | — | — | — | — |
| 3 | 150 | KB | G2 | 2 | 140 | 169.6 | B | no | +0 | +1.406 | -0.5 |
| 4 | 150 | KB | G2 | 3 | 103 | 124.8 | B | no | +0 | +1.110 | +1 |
| 5 | 200 | W | G2 | 4 | 150 | 181.7 | B | no | +0 | +1.534 | -0.5 |
| 6 | 200 | W | G2 | 5 | 161 | 195.1 | B | no | -1.5 | +1.878 | +1 |
| 7 | 120 | AB | G3 | 6 | 101 | 122.4 | B | no | +0 | +1.906 | -0.5 |
| 8 | 60 | AB | G3 | 7 | 67 | 81.17 | B | no | +0 | +0.579 | +1 |
| 9 | 120 | AB | G3 | 8 | 101 | 122.4 | B | no | +0 | +1.906 | +1 |
| 10 | 60 | AB | G3 | 9 | 101 | 122.4 | B | no | +0 | -1.350 | +1 |
| 11 | 400 | W | G3 | deleción | — | — | — | — | — | — | — |
| 12 | 40 | W | G3 | 10 | 41 | 49.67 | B | sí | +3 | +1.005 | +1 |
| 13 | 240 | AB | G4 | deleción | — | — | — | — | — | — | — |
| 14 | 40 | W | G4 | 11 | 34 | 41.19 | G0 | no | +0 | +1.865 | +1 |
| 15 | 40 | W | G4 | 12 | 37 | 44.83 | G0 | no | +0 | +1.477 | +1 |
| 16 | 40 | W | G4 | 13 | 22 | 26.65 | G0 | no | +0 | +0.135 | +1 |
| 17 | 60 | W | G4 | 14 | 36 | 43.61 | G0 | no | +0 | +0.501 | +1 |
| 18 | 40 | AB | G4 | deleción | — | — | — | — | — | — | — |
| 19 | 40 | W | G4 | deleción | — | — | — | — | — | — | — |
| 20 | 40 | W | G4 | 15 | 41 | 49.67 | G0 | no | +0 | +1.005 | +1 |
| 21 | 40 | W | G4 | 16 | — | — | G0 | no | -1.5 | +0.000 | +1 |
| 22 | 68 | BL | G5 | 17 | 72 | 87.23 | G0 | no | +0 | +0.823 | -0.5 |
| 23 | 40 | GG | G5 | 18 | 20 | 24.23 | G0 | no | +0 | -0.303 | -0.5 |
| 24 | 40 | GG | G5 | 19 | 30 | 36.35 | G0 | no | -1.5 | +1.560 | +1 |
| 25 | 500 | W | G6 | 20 | 108 | 130.8 | G0 | sí | +3 | -2.000 | -0.5 |
| 26 | 500 | W:KB | G7 | 21 | 1320 | 1599 | LB | no | -1.5 | -2.000 | +1 |

## Comparación entre el quinto y el sexto

Con menos de seis elegibles, la comparación usa el quinto y sexto del ranking descriptivo de quipus distintos por E.

| Ficha | Puesto por E | E | q BH Gumbel | p_senuelo | Cobertura Q | Cobertura de valores | S* | S*/S_max | Unidad implícita | E (unidad ≥ 3) | S_inv/S* |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| QU0492 / KH0507 | 5 | 0.2728 | 0.05456 | 0.02 | 80.8% | 76.2% | 19.83 | 20.0% | 104.4 | 0.2728 | 0.721 |
| QU0506 / KH0521 (borde inferior) | 6 | 0.3387 | 0.05645 | 0.2 | 96.2% | 88.0% | 25.2 | 25.5% | 1 | 12.82 | 0.723 |

- QU0492 alinea 21 cuerdas, 16 con valor, y 6 fines de grupo. El aporte numérico neto es +10.33 y se estimó el E para una ficha de 162 cuerdas.
- QU0506 alinea 25 cuerdas, 22 con valor, y 4 fines de grupo. El aporte numérico neto es +17.70 y se estimó el E para una ficha de 183 cuerdas.

La cola Gumbel ajustada al nulo de cada ficha es 0.000548 en QU0492 y 0.00068 en QU0506.
