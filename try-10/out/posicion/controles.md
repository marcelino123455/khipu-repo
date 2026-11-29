# Controles del Módulo B (`posicion.py`)

Búsqueda genérica sin codificar ninguna ficha de control (réplicas nulas: B1 = 99999, B2 = 9999, B3 = 9999; semilla 2026).

## 1. Controles positivos y diagnósticos de la especificación

| Control | Estado | Evidencia obtenida |
| --- | --- | --- |
| B1 · QU0067 (UR1057;AS057, Ica) | PASA | Puesto #1 de 318 evaluables: 53 grupos efectivos (de 92 brutos, quitando 39 grupos marcador 'M'), S_12 = 42 (media nula 21.8426), p = 0.00001, q = 0.00318. |
| B1 · QU0235 (UR006, Leymebamba) | REPORTADO | En nivel 1 tiene 56 grupos efectivos (de 62 grupos brutos: 24 de tamaño 20–22 y grupos pequeños/unitarios intercalados), S_12 = 0, p = 1.0000. Inventario por niveles (nivel -2: 9, nivel -1: 1, nivel 1: 570, nivel 2: 276, nivel 3: 18; total 874 cuerdas). Subsidiarias de nivel 2 que cuelgan de cada grupo de nivel 1 (sobre los 62 grupos): mín = 0, mediana = 3, máx = 11, con 22 grupos que tienen exactamente 9 subsidiarias (en los 24 grupos de 20–22 cuerdas: mín = 0, mediana = 2, máx = 11, y 1 tiene 9; en cambio, de los 32 grupos unitarios intercalados, 21 tienen 9 subsidiarias y 3 tienen 8). Compatible con el 9 + 21 de Urton (2025, pp. 123–125), no comprobado. |
| B2 · QU0001 (AS001, guía) | PASA | T #7 = 101 coincide exactamente con la suma de las cuerdas 1–6 (suma = 101; p_ficha = 0.0345). La segunda cuerda superior T #14 = 93 frente a cuerdas 8–13 (suma nivel 1 = 83, no coincidente). |
| B3 · QU0131 (UR1120;AS120, Ica) | PASA | Puesto #2: 9–16 + 17–24 + 25–32 → 1–8 (L=8, k=3). 7 exactas y 1 cercana (1897 vs 1896 en pos. 4; pos. 8: 14701+18475+10196 = 43372). p_ficha = 0.0001, debil = False. Reparto proporcional constante = True: medias 34.0% / 42.9% / 23.1% (CV = 0.0062 / 0.0259 / 0.0482; máx CV = 0.0482 ≤ 0,05). |
| B3 · QU0048 (AS038;PE036, Costa Sur) | PASA | Puesto #1: 19–36 + 37–54 → 1–18 (L=18, k=2). 14 exactas, 1 cercana (27478 vs 27475), 0 distintas, 3 NULL. p_ficha = 0.0001, debil = False. Fracciones medias 60.9% / 39.1% (CV = 0.1077 / 0.1681, no constante). |
| Ref · QU1001 depurado (G1–G4) | REFERENCIA | QU1001 depurado (G1–G4, cuerdas 1–21): 4 grupos efectivos de tamaños [2, 4, 6, 9] (G1:G2 = 2:4, pero min < 4; G3:G4 = 6:9, razón 2:3). No es evaluable en B1 (< 6 grupos), no tiene cuerdas T (B2) y tiene < 12 cuerdas en bloques equivalentes para B3. |

## 2. Presencia de las 8 fichas de control del corpus (`control = True`)

| quipu_id | Alias | Procedencia | Región | B1 (1:2 cuerdas) | B2 (Locke) | B3 (Sumas internas) |
| --- | --- | --- | --- | --- | --- | --- |
| QU0287 | UR063 | Puruchuco | costa_central | S_12=0 (p=1.00000, q=1.00000) | Sin T nivel 1 | 0 hits |
| QU0297 | UR073 | Puruchuco | costa_central | S_12=2 (p=0.06749, q=1.00000) | Sin T nivel 1 | 0 hits |
| QU0288 | UR064 | Huaquerones | costa_central | S_12=1 (p=0.28827, q=1.00000) | Sin T nivel 1 | 0 hits |
| QU0292 | UR068 | Puruchuco | costa_central | S_12=2 (p=0.77268, q=1.00000) | Sin T nivel 1 | 0 hits |
| QU0290 | UR066 | Huaquerones | costa_central | S_12=0 (p=1.00000, q=1.00000) | Sin T nivel 1 | 0 hits |
| QU0291 | UR067 | Huaquerones | costa_central | No eval. (4 gr.) | Sin T nivel 1 | 0 hits |
| QU0131 | UR1120;AS120 | Ica | costa_sur | No eval. (4 gr.) | Sin T nivel 1 | 1 hit(s), mejor p=0.0001 |
| QU0067 | UR1057;AS057 |  | desconocido | S_12=42 (p=0.00001, q=0.00318) | Sin T nivel 1 | 0 hits |
