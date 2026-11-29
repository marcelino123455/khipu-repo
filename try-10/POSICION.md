# Módulo B · Posición proporcional 1:2, regla de Locke y sumas internas

Corrida completa: réplicas **B1 = 99999**, **B2 = 9999**, **B3 = 9999** (mismo B para todas las fichas de cada análisis), semilla `2026`, tiempo **76.45 s** (`.venv/bin/python try-10/posicion.py`). · Corrida `--quick` previa: **4.48 s**. Todas las coincidencias reportadas representan **estructura compatible**, nunca una traducción.

## 1. Método y qué se evaluó / qué no se pudo evaluar

Se analizaron las **587 fichas** de Open Quipu Medium (`okr_level = 1`, excluyendo la referencia QU1001, que se evalúa aparte en su versión depurada G1–G4). `NULL ≠ 0` en todo cálculo y nulo.
- **B1 (Formato proporcional 1:2 en tamaño de grupos, Urton 2025 cap. IV):** grupos de nivel 1 quitando los grupos formados solo por marcadores (`okr_classification = 'M'`); `okr_group_id <= 0` corta la secuencia. Se cuentan pares consecutivos (a, b) con min(a, b) >= 4 y |max(a, b) - 2*min(a, b)| <= 1. **Evaluables:** 318 fichas con >= 6 grupos efectivos (todas con B = 99999 permutaciones N-grupos); **no evaluables:** 269 fichas (< 6 grupos efectivos). Es una medida de **posición** (número de cuerdas), no la razón 2:1 en **valores** de Julien y Rojas; Urton (2025, p. 123) aclara que los valores de ambos lados no guardan esa razón.
- **B2 (Regla de Locke, Urton 2025 p. 80):** cuerdas superiores `T` de nivel 1 comparadas con la suma de las colgantes no-T anteriores y posteriores (bloque evaluable si tiene >= 2 cuerdas y 0 `NULL`; B = 9999 réplicas N1v). En nivel 1 hay 116 cuerdas `T`: **85 con valor conocido** (en 15 fichas; 58 con al menos un bloque vecino evaluable y 27 sin bloque vecino evaluable por `NULL` o < 2 cuerdas) y **31 no evaluables por valor `NULL`**. Además, quedan **no evaluables 155 cuerdas `T` de nivel −1** porque el OKR no registra su posición en la secuencia de colgantes (nivel -1 (`available`): 110 cuerdas en 20 fichas, nivel -1 (`no_knots`): 45 cuerdas en 12 fichas). El OKR tampoco registra qué colgantes ata físicamente cada `T`: los bloques anterior y posterior se infieren por posición.
- **B3 (Sumas internas y reparto proporcional, Urton 2025 pp. 68–70):** bloques de grupos completos consecutivos (L en [4, 40]), donde k en [2, 5] bloques parte consecutivos suman posición por posición un bloque total X disjunto en la misma ficha (>= 5 posiciones evaluables, >= 80 % iguales o cercanas <= 1 % desde 20, >= 3 coincidencias >= 10, y >= 2 partes con aporte no nulo en >= 3 coincidencias; B = 9999 réplicas N1v). **Evaluables por estructura:** 292 fichas (19407 particiones y 906542 cruces parte–total); **no evaluables:** 295 fichas sin suficientes grupos completos de igual longitud. Se marca `debil = True` si `iguales < 3` o si todas las coincidencias repiten el mismo par de valores.

## 2. Controles positivos y referencia (búsqueda genérica)

| Control | Estado | Resultado |
| --- | --- | --- |
| B1 · QU0067 (UR1057;AS057, Ica) | PASA | Puesto #1 de 318 evaluables: 53 grupos efectivos (de 92 brutos, quitando 39 grupos marcador 'M'), S_12 = 42 (media nula 21.8426), p = 0.00001, q = 0.00318. |
| B1 · QU0235 (UR006, Leymebamba) | REPORTADO | En nivel 1 tiene 56 grupos efectivos (de 62 grupos brutos: 24 de tamaño 20–22 y grupos pequeños/unitarios intercalados), S_12 = 0, p = 1.0000. Inventario por niveles (nivel -2: 9, nivel -1: 1, nivel 1: 570, nivel 2: 276, nivel 3: 18; total 874 cuerdas). Subsidiarias de nivel 2 que cuelgan de cada grupo de nivel 1 (sobre los 62 grupos): mín = 0, mediana = 3, máx = 11, con 22 grupos que tienen exactamente 9 subsidiarias (en los 24 grupos de 20–22 cuerdas: mín = 0, mediana = 2, máx = 11, y 1 tiene 9; en cambio, de los 32 grupos unitarios intercalados, 21 tienen 9 subsidiarias y 3 tienen 8). Compatible con el 9 + 21 de Urton (2025, pp. 123–125), no comprobado. |
| B2 · QU0001 (AS001, guía) | PASA | T #7 = 101 coincide exactamente con la suma de las cuerdas 1–6 (suma = 101; p_ficha = 0.0345). La segunda cuerda superior T #14 = 93 frente a cuerdas 8–13 (suma nivel 1 = 83, no coincidente). |
| B3 · QU0131 (UR1120;AS120, Ica) | PASA | Puesto #2: 9–16 + 17–24 + 25–32 → 1–8 (L=8, k=3). 7 exactas y 1 cercana (1897 vs 1896 en pos. 4; pos. 8: 14701+18475+10196 = 43372). p_ficha = 0.0001, debil = False. Reparto proporcional constante = True: medias 34.0% / 42.9% / 23.1% (CV = 0.0062 / 0.0259 / 0.0482; máx CV = 0.0482 ≤ 0,05). |
| B3 · QU0048 (AS038;PE036, Costa Sur) | PASA | Puesto #1: 19–36 + 37–54 → 1–18 (L=18, k=2). 14 exactas, 1 cercana (27478 vs 27475), 0 distintas, 3 NULL. p_ficha = 0.0001, debil = False. Fracciones medias 60.9% / 39.1% (CV = 0.1077 / 0.1681, no constante). |
| Ref · QU1001 depurado (G1–G4) | REFERENCIA | QU1001 depurado (G1–G4, cuerdas 1–21): 4 grupos efectivos de tamaños [2, 4, 6, 9] (G1:G2 = 2:4, pero min < 4; G3:G4 = 6:9, razón 2:3). No es evaluable en B1 (< 6 grupos), no tiene cuerdas T (B2) y tiene < 12 cuerdas en bloques equivalentes para B3. |

## 3. Tests globales (total y estratificados por región)

### B1 · Formato proporcional 1:2 (`proporcional_global.csv`, nulo N-grupos)

| Región | Fichas | Eval. | S_12 real | Media nula (IC 95 %) | p global | p <= 0,05 | q <= 0,10 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| total | 587 | 318 | 196 | 190.10 (170.0–210.0) | 0.2962 | 1 | 1 |
| costa_central | 174 | 93 | 33 | 39.89 (31.0–49.0) | 0.9499 | 0 | 0 |
| costa_sur | 154 | 82 | 43 | 42.76 (33.0–53.0) | 0.5178 | 0 | 0 |
| costa_norte | 6 | 2 | 2 | 1.45 (0.0–2.0) | 0.5239 | 0 | 0 |
| extremo_sur | 10 | 8 | 6 | 7.95 (4.0–12.0) | 0.9095 | 0 | 0 |
| sierra | 23 | 19 | 15 | 14.94 (9.0–22.0) | 0.5432 | 0 | 0 |
| desconocido | 220 | 114 | 97 | 83.11 (70.0–96.0) | 0.0222 | 1 | 1 |

Nota sobre la región `desconocido` en B1: QU0067 (UR1057;AS057) no tiene procedencia registrada en Medium (ni en `okr_khipu_main` de Large), aunque Urton (2025, pp. 118–121) lo documenta como procedente de Ica. Siguiendo la regla de mapeo exacto, queda en `desconocido`, y su exceso individual (S_12 = 42 frente a media nula 21,84) arrastra por completo el test global de la región `desconocido` (p = 0,0222; sin QU0067 esa región tiene 55 pares reales frente a 61,27 de media nula).

### B2 · Regla de Locke (`locke_global.csv`, nulo N1v en cuerdas no-T)

| Región | T con valor | T eval. | Bloques ant/post | Exactas ant | Exactas post | Exactas total | Media nula (IC 95 %) | p global |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| total | 85 | 58 | 44 / 39 | 10 (+3 ce) | 4 (+0 ce) | 14 | 1.64 (1.0–4.0) | 0.0001 |
| costa_central | 28 | 13 | 8 / 8 | 1 (+0 ce) | 0 (+0 ce) | 1 | 0.02 (0.0–0.0) | 0.0208 |
| costa_sur | 23 | 15 | 12 / 11 | 0 (+2 ce) | 4 (+0 ce) | 4 | 0.05 (0.0–1.0) | 0.0001 |
| costa_norte | 9 | 9 | 7 / 6 | 1 (+0 ce) | 0 (+0 ce) | 1 | 0.39 (0.0–2.0) | 0.3005 |
| extremo_sur | 0 | 0 | 0 / 0 | 0 (+0 ce) | 0 (+0 ce) | 0 | 0.00 (0.0–0.0) | 1.0000 |
| sierra | 0 | 0 | 0 / 0 | 0 (+0 ce) | 0 (+0 ce) | 0 | 0.00 (0.0–0.0) | 1.0000 |
| desconocido | 25 | 21 | 17 / 14 | 8 (+1 ce) | 0 (+0 ce) | 8 | 1.18 (1.0–2.0) | 0.0001 |

### B3 · Sumas internas (`sumas_internas.csv`, nulo N1v intra-ficha)

| Región | Fichas | Eval. estruct. | Cruces cand. | Hits real | Fichas con hit | Media nula (IC 95 %) | p global |
| --- | --- | --- | --- | --- | --- | --- | --- |
| total | 587 | 292 | 906542 | 6 | 6 | 0.02 (0.0–0.0) | 0.0001 |
| costa_central | 174 | 86 | 132003 | 0 | 0 | 0.00 (0.0–0.0) | 1.0000 |
| costa_sur | 154 | 81 | 117868 | 6 | 6 | 0.01 (0.0–0.0) | 0.0001 |
| costa_norte | 6 | 2 | 3861 | 0 | 0 | 0.00 (0.0–0.0) | 1.0000 |
| extremo_sur | 10 | 5 | 595814 | 0 | 0 | 0.00 (0.0–0.0) | 1.0000 |
| sierra | 23 | 13 | 5358 | 0 | 0 | 0.00 (0.0–0.0) | 1.0000 |
| desconocido | 220 | 105 | 51638 | 0 | 0 | 0.01 (0.0–0.0) | 1.0000 |

## 4. Top 10 de cada análisis

### Top 10 · B1 (Posición proporcional 1:2)

| # | quipu_id | Alias | Procedencia | Región | Gr. ef. | S_12 | Media nula | p | q (BH) | Pares detectados (muestra) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | QU0067 | UR1057;AS057 | s/d | desconocido | 53 | 42 | 21.84 | 0.00001 | 0.00318 | G1:G2(13:7) G2:G3(7:14) G3:G4(14:7) G4:G5(… |
| 2 | QU0421 | UR198 | Santa Clara, Nazca | costa_sur | 40 | 7 | 3.90 | 0.05751 | 1.00000 | G16:G17(4:9) G18:G19(6:12) G19:G20(12:6) G… |
| 3 | QU0325 | UR102 | s/d | desconocido | 12 | 7 | 5.33 | 0.21306 | 1.00000 | G1:G2(7:4) G2:G3(4:8) G3:G4(8:4) G6:G7(4:8… |
| 4 | QU0233 | UR004 | Leymebamba | sierra | 43 | 5 | 5.29 | 0.63744 | 1.00000 | G21:G22(7:13) G22:G23(13:6) G25:G26(5:9) G… |
| 5 | QU0309 | UR086 | s/d | desconocido | 23 | 5 | 5.83 | 0.78371 | 1.00000 | G1:G2(7:4) G2:G3(4:9) G3:G4(9:4) G16:G17(4… |
| 6 | QU0501 | UR277 | Incahuasi | costa_sur | 19 | 4 | 2.42 | 0.18670 | 1.00000 | G6:G7(10:5) G8:G9(6:12) G12:G13(10:5) G17:… |
| 7 | QU0484 | UR263 | Incahuasi | costa_sur | 60 | 4 | 2.93 | 0.32994 | 1.00000 | G50:G51(4:7) G55:G56(4:7) G56:G57(7:15) G5… |
| 8 | QU0485 | UR264 | Incahuasi | costa_sur | 42 | 4 | 2.96 | 0.33882 | 1.00000 | G15:G16(5:11) G17:G18(10:5) G18:G19(5:10) … |
| 9 | QU0422 | UR199 | Pachacamac | costa_central | 28 | 3 | 1.57 | 0.16966 | 1.00000 | G19:G20(5:10) G20:G21(10:5) G22:G23(8:4) |
| 10 | QU0499 | UR275 | Incahuasi | costa_sur | 26 | 3 | 1.84 | 0.25852 | 1.00000 | G8:G9(7:4) G12:G13(4:7) G15:G16(7:4) |

### Top 10 · B2 (Regla de Locke en cuerdas T de nivel 1)

| # | quipu_id | Alias | Región | T (valor) | Bloque anterior | Bloque posterior | Coincidencia | p ficha |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | QU0343 | UR119 | costa_sur | #73 (481) | 67–72 (suma=406) | 74–79 (suma=481) | posterior(exacta) | 0.0001 |
| 2 | QU0343 | UR119 | costa_sur | #52 (416) | 46–51 (suma=860) | 53–58 (suma=416) | posterior(exacta) | 0.0001 |
| 3 | QU0343 | UR119 | costa_sur | #66 (406) | 60–65 (suma=390) | 67–72 (suma=406) | posterior(exacta) | 0.0001 |
| 4 | QU0343 | UR119 | costa_sur | #59 (390) | 53–58 (suma=416) | 60–65 (suma=390) | posterior(exacta) | 0.0001 |
| 5 | QU0006 | AS006 | desconocido | #28 (138) | 22–27 (suma=138) | 29–34 (suma=140) | anterior(exacta) | 0.0001 |
| 6 | QU0006 | AS006 | desconocido | #14 (120) | 8–13 (suma=120) | 15–20 (suma=118) | anterior(exacta) | 0.0001 |
| 7 | QU0006 | AS006 | desconocido | #7 (105) | 1–6 (suma=105) | 8–13 (suma=120) | anterior(exacta) | 0.0001 |
| 8 | QU0004 | AS004 | desconocido | #7 (312) | 1–6 (suma=312) | 8–19 (suma=4061) | anterior(exacta) | 0.0002 |
| 9 | QU0007 | AS007 | desconocido | #81 (147) | 75–80 (suma=147) | 82–87 (suma=153) | anterior(exacta) | 0.0006 |
| 10 | QU0007 | AS007 | desconocido | #20 (131) | 14–19 (suma=131) | 21–56 (no eval.) | anterior(exacta) | 0.0006 |

### Hits detectados · B3 (Sumas internas y reparto proporcional)

| # | quipu_id | Alias | Región | L, k | Partes → Total | IG/CE/DI/NULL | Puntaje | Débil | Fracciones medias | CV máx | Constante (<=0,05) | p ficha |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | QU0048 | AS038;PE036 | costa_sur | L=18, k=2 | 19–36 + 37–54 → 1–18 | 14/1/0/3 | 15 | No | 60.9% / 39.1% | 0.1681 | No | 0.0001 |
| 2 | QU0131 | UR1120;AS120 | costa_sur | L=8, k=3 | 9–16 + 17–24 + 25–32 → 1–8 | 7/1/0/0 | 8 | No | 34.0% / 42.9% / 23.1% | 0.0482 | Sí | 0.0001 |
| 3 | QU0373 | UR149 | costa_sur | L=9, k=2 | 120–128 + 129–137 → 111–119 | 7/0/1/1 | 6 | No | 60.1% / 33.4% | 0.3845 | No | 0.0001 |
| 4 | QU0120 | UR1109;AS109 | costa_sur | L=20, k=2 | 164–183 + 184–203 → 265–284 | 0/5/0/15 | 5 | Sí | 49.5% / 49.5% | 0.0 | Sí | 0.0001 |
| 5 | QU0434 | UR211 | costa_sur | L=7, k=3 | 67–73 + 74–80 + 81–87 → 88–94 | 4/0/1/2 | 4 | Sí | 31.7% / 31.7% / 31.7% | 0.1177 | No | 0.0004 |
| 6 | QU0078 | AS068;UR281 | costa_sur | L=6, k=5 | 117–122 + 123–128 + 129–134 + 135–140 + 141–146 → 111–116 | 1/3/1/1 | 4 | Sí | 31.2% / 24.0% / 16.9% / 18.4% / 15.2% | 0.5857 | No | 0.0001 |

De los 6 hits de B3, **3 son fuertes (`debil = False`)** —**QU0048** (AS038;PE036, 14 exactas y 1 cercana), **QU0131** (UR1120;AS120, 7 exactas y 1 cercana) y **QU0373** (UR149, 7 exactas)— y **3 son débiles (`debil = True`)**: **QU0120** (UR1109;AS109, 0 exactas, 5 cercanas que repiten siempre 100 + 100 ≈ 202 y 15 NULL, por lo que su CV = 0 es trivial), **QU0434** (UR211, 4 exactas que repiten todas el mismo par 10 + 10 + 10 = 30) y **QU0078** (AS068;UR281, solo 1 igualdad exacta y 3 cercanas).

## 5. Comparación con try-9 y límites

- **Cruce con `try-9/out/bloques/` (leído de sus CSV):** try-9 exigía alineamiento cromático (>= 0,5) y dos semillas exactas >= 10, encontrando **2 hits intra-ficha en `hits_suma.csv`**: QU0048 (19–36 + 37–54→1–18), QU0131 (9–16 + 17–24 + 25–32→1–8). B3 recupera **ambos** (QU0131 con p = 0.0001 y QU0048 con p = 0.0001) y, al no exigir filtro de color entre partes ni semillas exactas previas, detecta 4 hits adicionales en el corpus (1 no débil: QU0373; y 3 débiles: QU0120, QU0434 y QU0078).
- **Reparto proporcional frente a `hits_prop.csv` de try-9:** try-9 detectó 20 pares R-PROP intra-ficha en 7 quipus (QU0076, QU0131, QU0155, QU0168, QU0346, QU0434, QU0491), incluyendo las tres partes de QU0131 con factores medianos 33,9 %, 42,6 % y 23,5 %. En B3 medimos la media y el CV de s_ij = parte_ij / total_i directamente sobre la suma: en **QU0131** las medias son **34,0 % / 42,9 % / 23,1 %** con CV de **0,0062 / 0,0259 / 0,0482** (todos <= 0,05, confirmando reparto constante genuino). La suma 4x8 de QU0131 está publicada (Ascher AS120; Urton 2025, fig. 32 y 34, pp. 68–70, con análisis de Kononenko); nuestro aporte es recuperarla con búsqueda genérica calibrada contra N1v y verificar su proporción constante.
- **Límites:** (1) que un grupo mida el doble de cuerdas que su vecino no implica razón 2:1 en valores ni dualidad estatal/local; (2) que una cuerda `T` coincida con la suma del bloque vecino no prueba físicamente qué colgantes ata; (3) las 155 cuerdas `T` de nivel −1 y los bloques con `NULL` no son evaluables sin violar `NULL ≠ 0`; (4) según Urton (2025, p. 215), ~1/10 del corpus podría registrar identificadores no cuantitativos.
