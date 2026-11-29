# Controles de bloques

P1 y P2 pasan con la búsqueda genérica. Puestos de todo Medium, N1v con 200 réplicas. IG/CE/DI/NULL: iguales, cercanas, distintas y no evaluables.

| Control | Estado | Resultado |
| --- | --- | --- |
| P1 → QU0291 | Pasa | QU0292/1 14–33 + 34–53 + 54–73 → QU0291/1 13–32. Puesto #3, I=29.383, p_hit=0.0050. IG/CE/DI/NULL = 11/2/0/7. Esperado 11/2/0/7. |
| P1 → QU0290 | Pasa | QU0292/1 14–33 + 34–53 + 54–73 → QU0290/1 13–32. Puesto #4, I=29.165, p_hit=0.0050. IG/CE/DI/NULL = 13/1/0/6. Esperado 13/1/0/6. |
| P2 | Pasa | QU0290/1 1–32 → QU0291/1 1–32. Puesto #6, I=30.139, p_hit=0.0448. IG/CE/DI/NULL = 16/0/0/16. Color 31.2% → 65.6% (32 comparables; AB→MB AB:W→KB:W KB→GG KB:MB→GG:AB MB→AB W→W). |
| P3 | Sin hit | QU0287 y QU0297: sin R-DUP. UR073 está roto; la búsqueda conserva el orden sin introducir huecos. |
| P4 | Hallado | QU0288/1 1–37 → QU0292/1 1–37. Puesto #7, I=25.090, p_hit=0.1791. IG/CE/DI/NULL = 16/1/2/18. Color 56.8% → 78.4% (37 comparables; AB→AB CB:W→KB:W GG→GG W→W). |
| P5 | Parcial por NULL | IG/CE/DI/NULL = 3/1/1/15 en 20 casillas. Sensibilidad 14/1/5/0. |
| P6 | Parcial por NULL | Columna f, por juego NULL NULL NULL NULL, por color NULL NULL NULL NULL. En sensibilidad f recupera 225 6 2 0. |
| P7 | Parcial por NULL | A+B+C principal NULL, con sensibilidad 3498 frente a 3498 publicado. |

### P5 · UR063 → UR068-B por casillas

Cada juego empieza en W y se alinea desde abajo. Orden de casillas W / MB o AB / GG / jaspeado. Cuerdas con color sin casilla: 0. Las casillas estructuralmente ausentes aportan cero cuerdas al cálculo; cualquier cuerda asignada con valor NULL deja su suma desconocida. B se lee en el orden de sus 20 posiciones.

| Juego | Suma fuentes | UR068-B | Clasificación | Aportes registrados |
| --- | --- | --- | --- | --- |
| 1 | NULL NULL NULL NULL | 2 NULL 1 NULL | NULL NULL NULL NULL | 5 5 5 4 |
| 2 | NULL NULL NULL NULL | 8 1 1 NULL | NULL NULL NULL NULL | 6 6 6 6 |
| 3 | 8 NULL NULL NULL | 8 1 3 1 | IG NULL NULL NULL | 6 6 6 6 |
| 4 | 57 NULL NULL NULL | 57 5 6 2 | IG NULL NULL NULL | 6 5 6 6 |
| 5 | 1247 46 NULL 6 | 1236 46 59 10 | CE IG NULL DI | 6 6 6 3 |

Sumas discrepantes citadas en la especificación (sin casilla asignada en el resumen): 9, 6, 2, 4, 1, 1247, 44 y 6.

### P6 · UR063, control interno por columna

Las clases cromáticas son las cuatro casillas de P5. La última columna cuenta igualdades entre sumas conocidas, con multiplicidad.

| Col. | Cuerdas | Sumas por juego | Sumas por clase | Sumas iguales |
| --- | --- | --- | --- | --- |
| a | 1–20 | NULL NULL NULL NULL 149 | NULL NULL NULL NULL | — |
| b | 21–38 | NULL NULL NULL 14 248 | NULL NULL NULL NULL | — |
| c | 39–56 | NULL NULL NULL NULL 157 | NULL NULL NULL NULL | — |
| d | 57–76 | NULL NULL NULL NULL 385 | 385 NULL NULL NULL | 385 |
| e | 77–96 | NULL NULL NULL NULL 179 | NULL NULL NULL NULL | — |
| f | 97–111 | NULL NULL NULL NULL | NULL NULL NULL NULL | — |

### P7 · UR068, totales y juegos de C

El total publicado cubre A+B+C (14–73); las cuerdas introductorias quedan fuera de P7. La columna de sensibilidad aplica `--no-knots-cero` solo a este diagnóstico. En Puruchuco, ese supuesto falla en dos de las cuatro posiciones contrastables.

| Tramo | Cuerdas | Principal | NULL | Sensibilidad | Publicado | Diferencia |
| --- | --- | --- | --- | --- | --- | --- |
| A+B+C | 14–73 | NULL | 12 | 3498 | 3498 | 0 |
| A | 14–33 | NULL | 4 | 1430 | 1430 | 0 |
| B | 34–53 | NULL | 3 | 1447 | 1447 | 0 |
| C | 54–73 | NULL | 5 | 621 | 621 | 0 |
| C, juego 1 | 54–57 | NULL | 3 | 1 | 1 | 0 |
| C, juego 2 | 58–61 | NULL | 1 | 5 | 5 | 0 |
| C, juego 3 | 62–65 | NULL | 1 | 10 | 10 | 0 |
| C, juego 4 | 66–69 | 50 | 0 | 50 | 50 | 0 |
| C, juego 5 | 70–73 | 555 | 0 | 555 | 555 | 0 |

### Sensibilidad adicional `--no-knots-cero` para P5 y P6

| Juego P5 | Suma fuentes | UR068-B | Clasificación | Aportes |
| --- | --- | --- | --- | --- |
| 1 | 2 0 1 0 | 2 0 1 0 | IG IG IG IG | 5 5 5 4 |
| 2 | 9 1 1 0 | 8 1 1 0 | DI IG IG IG | 6 6 6 6 |
| 3 | 8 2 3 1 | 8 1 3 1 | IG DI IG IG | 6 6 6 6 |
| 4 | 57 5 4 2 | 57 5 6 2 | IG IG DI IG | 6 5 6 6 |
| 5 | 1247 46 44 6 | 1236 46 59 10 | CE IG DI DI | 6 6 6 3 |

| Col. P6 | Cuerdas | Sumas por juego | Sumas por clase | Sumas iguales |
| --- | --- | --- | --- | --- |
| a | 1–20 | 1 2 2 11 149 | 139 13 11 2 | 11 2 |
| b | 21–38 | 0 1 3 14 248 | 244 6 15 1 | 1 |
| c | 39–56 | 0 1 2 12 157 | 159 10 3 0 | 0 |
| d | 57–76 | 2 4 2 13 385 | 385 11 8 2 | 385 2 |
| e | 77–96 | 0 3 3 12 179 | 171 8 14 4 | — |
| f | 97–111 | 0 2 6 225 | 225 6 2 0 | 225 6 2 0 |
