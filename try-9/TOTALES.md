# try-9 · Módulo 2 (`totales.py`): la firma de la asignación decimal

## 1. Método en 10 líneas

1. **Hipótesis (Julien 1988; Helmer 1955–56; Urton y Brezine 2007):** el quipu de Huánuco (`QU1001`) registra una **asignación** donde cada partida se calcula como porcentaje de un presupuesto ideal decimal ($4.000 = 4\text{ waranqas}$) y la unidad base es el $1\,\%$ del total ideal ($u_1 = T^*/100 = 40$).
2. **Pregunta central:** tras comprobar en `try-7` que el redondeo individual de las cuerdas explica el exceso de subtotales repetidos, evaluamos si **los totales de grupo, los tramos multicuadra y la unidad del $1\,\%$ son más redondos de lo que permite el redondeo de las propias cuerdas**.
3. **Datos y regla `NULL ≠ 0`:** usamos las **587 fichas** (`quipu_id`, `record_index`) con cuerdas de nivel 1 (`okr_level = 1`) de `data/medium/quipus.sqlite` (excluyendo la referencia `QU1001`). Solo `value_status = 'available'` cuenta como valor conocido; todo otro estado es `NULL` y jamás se imputa cero en el análisis principal.
4. **Redondez decimal:** para las unidades $D = [10, 50, 100, 500, 1.000, 5.000, 10.000]$ y cualquier total $T \ge 50$, definimos $U(T) = \max\{u \in D : 5u \le T\}$, el objetivo decimal $T^* = U \cdot \text{round}(T/U)$ y la distancia relativa $d(T) = |T - T^*|/T$. Un total es **redondo** si $d(T) \le \delta = 0{,}01$ (y **exacto** si $d(T) = 0$).
5. **Bloques evaluados por ficha:** **(G)** cada grupo (`okr_group_id > 0`) con $\ge 2$ cuerdas, todas conocidas y $T \ge 50$; **(R)** cada tramo contiguo de $\ge 2$ grupos completos con $T \ge 500$, incluida la ficha entera si está completa. Cualquier bloque que toca un `NULL` queda incompleto y no se evalúa.
6. **Tres estadísticos por ficha:** $S_G$ = número de totales de grupo (G) redondos entre los $n_G$ evaluables; $S_R = \min d(T)$ entre los tramos (R); $S_U$ = fracción de cuerdas del tramo (R) de mayor $T$ que son múltiplos de $u_1 = T^*/100$ (si $u_1 \in \{1, 5, 10, 50, 100, 500, 1.000, 5.000, 10.000\}$ o no es entero, se marca `S_U_discriminante = False` porque el nulo ya conserva esa unidad).
7. **Nulo N3c (conserva el redondeo de cada cuerda):** para cada cuerda conocida $v \ge 1$, sea $r(v) = \max\{r \in [1.000, 500, 100, 50, 10, 5] : r \mid v\}$ (o $1$ si ninguno la divide). Se muestrea uniformemente entre $\{m \cdot r(v) : m \in \mathbb{Z}_{\ge 1},\; m\cdot r(v) \in [0{,}75v;\; 1{,}25v]\}$. Un valor con un único candidato ($v/r(v) \in \{1, 2, 3\}$) es **inmóvil**; si la fracción de inmóviles en los bloques evaluados supera $0{,}50$, se marca `N3c_poco_informativo = True`.
8. **Contraste con N2 y significación:** en cada ficha se simulan $B = 999$ réplicas (`SEED = 2026`, `B = 99` en `--quick`) bajo **N3c** y bajo **N2** (*jitter* entero continuo en $[\text{round}(0{,}8v), \text{round}(1{,}2v)]$, que destruye el redondeo), recalculando $U, T^*$ y $u_1$ en cada réplica con el mismo procedimiento, $p = (1 + \#\{\text{nulo tan extremo}\})/(B+1)$ y corrección FDR de Benjamini-Hochberg ($q$) entre fichas.
9. **Fijación del perfil antes del ranking:** se evalúa `QU1001` con el mismo código (usando `model_group_spacing`) y **solo entran al ranking los estadísticos donde `QU1001` alcanza $p \le 0{,}05$ bajo N3c**.
10. **Ranking:** sobre las fichas evaluables ($n_G \ge 2$ o $n_R \ge 1$) informativas (`frac_inmoviles <= 0,50`) y discriminantes en el perfil, se ordena por la media de $-\log_{10}(p)$ de los estadísticos del perfil.

---

## 2. Reproducción y tiempos de ejecución

```bash
.venv/bin/python try-9/totales.py --quick          # B = 99,  n_cal = 50  (~7,4 s)
.venv/bin/python try-9/totales.py                  # B = 999, n_cal = 200 (~13,7 s)
.venv/bin/python try-9/totales.py --no-knots-cero  # Sensibilidad etiquetada (~6,2 s)
```

---

## 3. Perfil del género fijado con `QU1001` (Huánuco)

Evaluada con sus 26 cuerdas de nivel 1 y los 7 grupos de `model_group_spacing`, `QU1001` tiene `frac_inmoviles = 6/26 = 0,2308` (`N3c_poco_informativo = False`; son inmóviles bajo N3c las dos cuerdas de `150` y dos de `200` en $G_2$, y las dos de `500` en $G_6$ y $G_7$):

| Bloque en `QU1001` | Cuerdas | Valores | Total $T$ | $U(T)$ | $T^*$ | $d(T)$ | Evaluación |
| --- | :---: | :--- | ---: | ---: | ---: | ---: | :--- |
| **$G_1$** (G evaluable) | `#1..#2` (2) | `400, 400` | **800** | 100 | 800 | `0,00 %` | Redondo exacto (en N3c suma `{600..1000}`, siempre $d=0$) |
| **$G_2$** (G evaluable) | `#3..#6` (4) | `150, 150, 200, 200` | **700** | 100 | 700 | `0,00 %` | Redondo exacto (**100 % inmóvil** bajo N3c) |
| **$G_3$** (G evaluable) | `#7..#12` (6) | `120, 60, 120, 60, 400, 40` | **800** | 100 | 800 | `0,00 %` | Redondo exacto (móvil en N3c) |
| **$G_4$** (G evaluable) | `#13..#21` (9) | `240, 40, 40, 40, 60, 40, 40, 40, 40` | **580** | 100 | 600 | `3,45 %` | No redondo ($d > 1\,\%$) |
| **$G_5$** (G evaluable) | `#22..#24` (3) | `68, 40, 40` | **148** | 10 | 150 | `1,35 %` | No redondo (la cuerda `#22 = 68` absorbe el resto) |
| **$G_6, G_7$** (1 cuerda c/u) | `#25`, `#26` | `500`, `500` | 500 c/u | — | — | — | No entran en (G) por tener $< 2$ cuerdas; sí en tramos (R) |
| **Tramo (R) máximo ($G_1..G_7$)** | `#1..#26` (26) | Ficha entera completa | **4.028** | 500 | **4.000** | `0,70 %` | **$u_1 = T^*/100 = 40$** (`discriminante = True`), **$S_U = 18/26 = 69{,}23\,\%$** |

| Estadístico | Valor observado en `QU1001` | $p$ bajo **N3c** (cuerdas redondas) | $p$ bajo **N2** (jitter continuo) | ¿Entra al perfil ($p_{\text{N3c}} \le 0{,}05$)? |
| --- | :---: | :---: | :---: | :---: |
| **`S_G`** (totales de grupo redondos) | **`3 / 5`** (3 exactos) | `0,4430` | **`0,0430`** | **NO** ($G_1$ y $G_2$ siempre dan $d=0$ bajo N3c) |
| **`S_R`** ($\min d$ entre 21 tramos R) | **`0,0000`** ($G_1..G_2 = 1.500$, $G_6..G_7 = 1.000$) | `1,0000` | `0,1590` | **NO** ($G_1+G_2$ y $G_6+G_7$ son invariablemente múltiplos de 100) |
| **`S_U`** (fracción de múltiplos de $u_1 = 40$) | **`0,6923`** (`18 / 26` cuerdas) | **`0,0010`** | **`0,0010`** | **SÍ (`perfil = ['S_U']`)** |

> **Conclusión del perfil de `QU1001`:** Bajo N2 (que destruye el redondeo), $S_G = 3/5$ parece significativo ($p_{\text{N2}} = 0{,}0430$), pero bajo N3c cae a $p_{\text{N3c}} = 0{,}4430$ porque la redondez individual de las cuerdas de $G_1$ (`400+400`) y la inmovilidad de $G_2$ (`150, 150, 200, 200`) ya garantizan al menos 2 grupos redondos en toda réplica nula. En cambio, **`S_U` supera con holgura a N3c ($p_U = 0{,}0010$)** porque bajo N3c los múltiplos de 10 como `40, 60, 120, 240` fluctúan entre múltiplos de 10 (`30, 40, 50`, etc.) y destruyen la divisibilidad específica por $u_1 = 40$. **Solo `S_U` entra al ranking.**

---

## 4. Uso del corpus y tests globales: N3c frente a N2 (Pregunta 3)

De las **587 fichas** de nivel 1 del corpus Medium:
- **Evaluadas en (G):** 346 fichas contienen un total de **1.383 grupos completos** ($\ge 2$ cuerdas, $T \ge 50$). En 241 fichas no hay ningún grupo (G) evaluable ($n_G = 0$).
- **Evaluadas en (R) y (U):** 170 fichas tienen $\ge 1$ tramo contiguo de $\ge 2$ grupos completos (o ficha entera completa) con $T \ge 500$; de ellas, **150 fichas** tienen unidad $u_1 = T^*/100$ **discriminante** ($u_1 \notin \{1, 5, 10, 50, 100, 500, 1.000, \dots\}$), y 20 tienen $u_1$ trivial no discriminante.
- **Filtro de informatividad N3c:** 282 fichas tienen `N3c_poco_informativo = True` (sin bloques evaluables o con `frac_inmoviles > 0,50`). Quedan **214 fichas evaluables e informativas** ($n_G \ge 2$ o $n_R \ge 1$, `frac_inmoviles <= 0,50`), de las cuales **137 fichas** son además discriminantes en $S_U$ y elegibles para el ranking.

| Test global sobre el corpus ($B = 999$) | Ámbito ($N$) | Valor real | Media ± DE (**N3c**) | IC 95 % (**N3c**) | $p_{\text{emp}}$ (**N3c**) | Media ± DE (**N2**) | IC 95 % (**N2**) | $p_{\text{emp}}$ (**N2**) | Lectura N3c vs N2 |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **1a. Total de grupos redondos ($\sum S_G$, $d \le 0{,}01$)** | 1.383 grupos | **371** (`26,8 %`) | `358,8 ± 14,2` | `[332, 388]` | `0,2060` | `286,5 ± 14,5` | `[258, 315]` | **`0,0010`** | **Explicado por redondeo de cuerda:** el gran exceso frente a N2 (+84,5 grupos) desaparece bajo N3c (+12,2; no signif.). |
| **1b. Total de grupos exactos ($\sum S_{G,\text{ex}}$, $d = 0$)** | 1.383 grupos | **159** (`11,5 %`) | `154,3 ± 7,3` | `[141, 170]` | `0,2830` | `65,4 ± 7,7` | `[51, 81]` | **`0,0010`** | **Explicado por redondeo de cuerda:** N3c reproduce el `11,2 %` de exactos; N2 solo da `4,7 %`. |
| **2a. Fichas con tramo redondo ($S_R \le 0{,}01$)** | 170 fichas | **113** (`66,5 %`) | `103,5 ± 4,6` | `[94, 112]` | **`0,0240`** | `103,6 ± 4,6` | `[95, 113]` | **`0,0290`** | **Exceso moderado (+9,5 fichas):** sobrevive de forma marginal ($p \approx 0{,}024$) tanto en N3c como en N2. |
| **2b. Fichas con tramo exacto ($S_R = 0$)** | 170 fichas | **22** (`12,9 %`) | `17,0 ± 3,0` | `[11, 23]` | `0,0750` | `13,8 ± 3,0` | `[8, 20]` | **`0,0070`** | Significativo bajo N2 ($p=0{,}007$), pero marginal/no significativo bajo N3c ($p=0{,}075$). |
| **3a. Fichas discriminantes con $p_U \le 0{,}05$** | 150 fichas | **3** (N3c) / **7** (N2) | `3,5 ± 1,8` | `[0, 7]` | `0,7030` ($p_{\text{bin}}=0{,}982$) | `3,0 ± 1,7` | `[0, 7]` | **`0,0330`** ($p_{\text{bin}}=0{,}627$) | **Sin exceso global en el corpus:** 3 de 150 fichas (`2,0 %`) bajo N3c es igual al azar discreto esperado (`3,5`). |
| **3b. Discriminantes informativas con $p_U \le 0{,}05$** | 137 fichas | **3** (N3c) / **7** (N2) | `3,1 ± 1,7` | `[0, 7]` | `0,6320` ($p_{\text{bin}}=0{,}970$) | `2,7 ± 1,6` | `[0, 6]` | **`0,0220`** ($p_{\text{bin}}=0{,}531$) | Igual: 3 de 137 fichas (`2,19 %`) bajo N3c; **0 fichas alcanzan $q_U \le 0{,}05$ tras BH**. |

---

## 5. Calibración de N3c (200 réplicas nulas tomadas como fichas observadas)

Tomando 200 réplicas nulas N3c de fichas evaluables como si fueran fichas observadas y calculando sus $p$-valores con $B = 999$ réplicas nulas nuevas (`out/totales/calibracion.csv`):

| Estadístico | Método de re-muestreo nulo | Réplicas evaluables | Con $p \le 0{,}05$ | Tasa $p \le 0{,}05$ | Con $p \le 0{,}10$ | Tasa $p \le 0{,}10$ | Media de $p$ | Mediana de $p$ |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`S_G`** | Recalculado como observada (*plug-in*) | 196 | 0 | **`0,00 %`** | 5 | `2,55 %` | `0,7226` | `0,8140` |
| **`S_R`** | Recalculado como observada (*plug-in*) | 146 | 6 | **`4,11 %`** | 8 | `5,48 %` | `0,5317` | `0,5460` |
| **`S_U`** | Recalculado como observada (*plug-in*) | 129 | 1 | **`0,78 %`** | 2 | `1,55 %` | `0,7507` | `0,8750` |
| **`S_G`** | Mismo nulo de la ficha origen | 196 | 1 | **`0,51 %`** | 8 | `4,08 %` | `0,7036` | `0,7730` |
| **`S_R`** | Mismo nulo de la ficha origen | 146 | 4 | **`2,74 %`** | 5 | `3,42 %` | `0,5300` | `0,5185` |
| **`S_U`** | Mismo nulo de la ficha origen | 129 | 0 | **`0,00 %`** | 2 | `1,55 %` | `0,7353` | `0,8890` |

En todas las filas de `calibracion.csv`, la tasa de $p \le 0{,}05$ queda entre **`0,00 %` y `4,11 %`** ($\le 5\,\%$ nominal: el test no produce falsos positivos de más). Mientras que el estadístico continuo $S_R$ se acerca al nivel nominal (`4,11 %` en *plug-in* y `2,74 %` bajo el mismo nulo origen), $S_G$ (`0,00 %` y `0,51 %`) y $S_U$ (`0,78 %` y `0,00 %`) son conservadores, probablemente porque son estadísticos discretos de conteo con muchos empates (en especial en $S_G = 0$ y $S_U = 0$, donde $p = 1{,}0$).

---

## 6. Top 10 del corpus bajo el perfil `['S_U']`

Aunque ninguna ficha supera la corrección por pruebas múltiples de Benjamini-Hochberg ($q_U = 1{,}0000$ en las 137 elegibles), presentamos las 10 fichas con mayor evidencia nominal $-\log_{10}(p_U)$ (`out/totales/top10.md`):

| # | Ficha (`okr_id`) | Alias | Procedencia | Museo | Tramo (R) máx. | $T$ | $T^*$ ($d$) | $u_1$ | $S_U$ (múlt./$L_R$) | $p_U$ (N3c) | $p_U$ (N2) | $S_G / n_G$ ($p_G$) | $S_R$ | Inmóv. |
| :-: | :---: | :--- | :--- | :--- | :---: | ---: | ---: | :-: | :---: | ---: | ---: | :---: | ---: | ---: |
| **1** | `QU0136` (`KH0139`) | `AS124DETAIL1` | Marquez | Ethnologisches Museum, Berlín | `#1..#23` (23, ficha) | 19.585 | 20.000 (`2,12 %`) | **200** | `0,261` (6/23) | **`0,0160`** | `0,0010` | 1/4 (`0,614`) | `0,0128` | `0,217` |
| **2** | `QU0007` (`KH0008`) | `AS007` | *(sin dato)* | NMAI, Nueva York / Washington | `#74..#88` (15, 5 gr.) | 759 | 800 (`5,40 %`) | **8** | `0,333` (5/15) | **`0,0390`** | `0,0610` | 1/8 (`0,810`) | `0,0017` | `0,359` |
| **3** | `QU0516` (`KH0531`) | `UR293` | Armatambo | MNAAHP, Lima | `#1..#4` (4, ficha) | 568 | 600 (`5,63 %`) | **6** | `0,750` (3/4) | **`0,0420`** | `0,0280` | 0/1 (`1,000`) | `0,0563` | `0,000` |
| **4** | `QU0080` (`KH0083`) | `AS070;UR035` | Mollepampa | Percy Dauelsberg, Arica | `#46..#50` (5, 2 gr.) | 1.284 | 1.300 (`1,25 %`) | **13** | `0,400` (2/5) | `0,0640` | `0,0630` | 0/0 (—) | `0,0125` | `0,000` |
| **5** | `QU0492` (`KH0507`) | `UR270` | **Incahuasi** | Complejo Inkawasi, Cañete | `#18..#44` (27, 3 gr.) | **4.034** | **4.000 (`0,84 %`)** | **40** | `0,296` (8/27) | `0,0710` | **`0,0010`** | 4/13 (`0,517`) | `0,0084` | `0,240` |
| **6** | `QU0333` (`KH0349`) | `UR113` | Nazca | Världskulturmuseet, Gotemburgo | `#320..#332` (13, 3 gr.) | 641 | 600 (`6,40 %`) | **6** | `0,385` (5/13) | `0,0750` | `0,0610` | 3/5 (`0,049`) | `0,0196` | `0,232` |
| **7** | `QU0426` (`KH0441`) | `UR203` | *(sin dato)* | Ethnologisches Museum, Berlín | `#21..#92` (72, 6 gr.) | 1.307 | 1.300 (`0,54 %`) | **13** | `0,083` (6/72) | `0,1350` | `0,2500` | 0/6 (`1,000`) | `0,0000` | `0,167` |
| **8** | `QU0150` (`KH0154`) | `AS138` | **Ica** | Ethnologisches Museum, Berlín | `#1..#35` (35, ficha) | **4.354** | **4.500 (`3,35 %`)** | **45** | `0,171` (6/35) | `0,1550` | **`0,0020`** | 2/5 (`0,243`) | `0,0058` | `0,114` |
| **9** | `QU0368` (`KH0384`) | `UR144` | Valle de Pisco | Museo Regional de Ica | `#1..#96` (96, ficha) | 826 | 800 (`3,15 %`) | **8** | `0,135` (13/96) | `0,1660` | `0,2750` | 0/0 (—) | `0,0315` | `0,115` |
| **10** | `QU0286` (`KH0299`) | `UR062` | **Huaquerones** | Museo Puruchuco, Lima | `#1..#8` (8, 4 gr.) | **1.985** | **2.000 (`0,76 %`)** | **20** | `0,250` (2/8) | `0,2160` | `0,0580` | 1/3 (`0,414`) | `0,0076` | `0,000` |

- **Qué muestra el detalle de bloques:** Los tres primeros (`QU0136` con múltiplos de `200`: `[2800, 400, 600, 1200, 4800, 2000]`; `QU0007` con múltiplos de `8`; `QU0516` con 4 cuerdas `[36, 60, 226, 246]` y $u_1 = 6$) tienen $p_U \le 0{,}05$ nominal, pero en `QU0007` y `QU0516` el total del tramo no es redondo ($d > 5\,\%$). En cambio, **`QU0492` (#5, Incahuasi)** presenta un tramo de 3 grupos completos de 9 cuerdas (`#18..#44`, sumas `1.332 + 1.402 + 1.300 = 4.034`) con **$T^* = 4.000$ ($d = 0{,}84\,\% \le 1\,\%$) y $u_1 = 40$** (la misma escala que `QU1001`), con 8 múltiplos de 40 (`120, 80, 240, 240, 200×4`), significativo bajo N2 ($p_{\text{N2}} = 0{,}0010$) pero marginal bajo N3c ($p_{\text{N3c}} = 0{,}0710$) porque cuatro de esos ocho múltiplos son cuerdas de `200` (inmóviles bajo N3c). De forma similar, **`QU0150` (#8, Ica)** suma $T = 4.354 \to T^* = 4.500, u_1 = 45$ en sus 5 grupos de 7 cuerdas (`573, 1210, 660, 1215, 696`), y **`QU0286` (#10, Huaquerones)** suma $T = 1.985 \to T^* = 2.000$ ($d = 0{,}76\,\%$), $u_1 = 20$.

---

## 7. Controles: `UR068` (`QU0292`) y contraste descriptivo con el valle de Santa (`QU0310`–`QU0315`)

- **Control `UR068` (`QU0292`, Puruchuco):**
  - **En el análisis principal (`NULL ≠ 0`):** tiene 73 cuerdas de nivel 1 (51 con valor disponible y **22 con `value_status = 'no_knots'`**). Como las tres subdivisiones A (`#14..#33`), B (`#34..#53`) y C (`#54..#73`) contienen cuerdas `no_knots`, **ni el total publicado $3.498$ ni las columnas A, B y C son evaluables en el análisis principal** (solo se evalúan 6 grupos sueltos con $T \ge 50$ y 4 subtramos cortos con $T_{\max} = 1.421$, $S_U = 0$, $p_U = 1{,}0000$).
  - **En la sensibilidad etiquetada `--no-knots-cero`:** al tratar `no_knots = 0`, se recupera exactamente la estructura publicada por Urton y Brezine (2007): el segmento introductorio `#1..#13` suma `3`; el cuerpo principal A+B+C (`#14..#73`) suma **$T = 3.498 \to T^* = 3.500$ ($d = 0{,}057\,\%$)** y la ficha entera `#1..#73` suma **$T = 3.501 \to T^* = 3.500$ ($d = 0{,}029\,\%$)**; las tres columnas suman **$A = 1.430$ (`40,88 %` $\approx 2/5$), $B = 1.447$ (`41,37 %` $\approx 2/5$) y $C = 621$ (`17,75 %` $\approx 1/5$)**; y los 5 juegos de 4 cuerdas de C suman exactamente **`[1, 5, 10, 50, 555]`**. Sin embargo, como ficha completa en `--no-knots-cero` tiene `frac_inmoviles = 0,712 > 0,50` (`N3c_poco_informativo = True`, debido a las 22 cuerdas en 0 y cuerdas pequeñas) y $p_U = 1{,}0000$ para $u_1 = 35$. **Advertencia obligatoria (`docs/lecturas.md` §3):** en el control empírico de Puruchuco, el supuesto `no_knots = 0` **falla 2 de 4 veces** (acierta en dos posiciones donde $1+1+\emptyset=2$ y $\emptyset+1+\emptyset=1$, pero falla en `QU0291 #28` donde falta un `5` en una cuerda rota y en `QU0290 #31` donde falta un `161`), por lo que nunca debe usarse en el análisis principal.
- **Contraste de género con los 6 quipus censales del valle de Santa (`QU0310`–`QU0315`, censo de 1670 según Medrano y Urton 2018):**
  - `QU0310` (306 cuerdas, 40 NULL), `QU0311` (54 cuerdas, 7 NULL) y `QU0315` (60 cuerdas, 11 NULL): **0 grupos (G) y 0 tramos (R) evaluables** por presencia de NULLs en cada grupo o totales $< 50$.
  - `QU0312` (`n_G = 3, S_G = 0, p_G = 1,000, n_R = 0`) y `QU0313` (`n_G = 2, S_G = 0, p_G = 1,000, n_R = 0`): ningún total de grupo redondo ni tramo (R) $\ge 500$.
  - `QU0314` (`n_G = 2, S_G = 1, p_G = 0,469; n_R = 1` con $T = 852 \to T^* = 900, d = 5{,}63\,\%, u_1 = 9, S_U = 1/54 = 1{,}85\,\%, p_U = 0{,}8740$, rango #48): valores interdecimales típicos de conteo censal (`4, 3, 2, 47, 5, 12, 52...`). En ninguno de los 6 se observa la firma, pero solo `QU0314` es evaluable en R; es una comparación descriptiva, no una prueba.

---

## 8. Análisis de sensibilidad y comparación con `try-3`, `try-7` y `try-8`

| Escenario de sensibilidad ($B = 999$) | `QU1001` $p_G$ | `QU1001` $p_R$ | `QU1001` $p_U$ | Inmóv. `QU1001` | Perfil fijado | Elegibles | Global $\sum S_G$ (real vs N3c, $p$) | Global $S_R \le \delta$ (real vs N3c, $p$) | Global $p_U \le 0{,}05$ (N3c) | Solapamiento Top 10 |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Base: $\delta = 0{,}010$, ventana $\pm 25\,\%$, `NULL ≠ 0`** | `0,443` | `1,000` | **`0,001`** | `0,231` | **`['S_U']`** | 137 | `371 vs 358,8` (`0,206`) | `113 vs 103,5` (**`0,024`**) | 3 | **10 / 10** (referencia) |
| **$\delta = 0{,}005$, ventana $\pm 25\,\%$, `NULL ≠ 0`** | `0,266` | `1,000` | **`0,001`** | `0,231` | **`['S_U']`** | 137 | `242 vs 235,7` (`0,275`) | `89 vs 79,2` (**`0,028`**) | 3 | **10 / 10** (`100 %`) |
| **$\delta = 0{,}020$, ventana $\pm 25\,\%$, `NULL ≠ 0`** | `0,337` | `1,000` | **`0,001`** | `0,231` | **`['S_U']`** | 137 | `640 vs 634,2` (`0,386`) | `139 vs 127,9` (**`0,002`**) | 3 | **10 / 10** (`100 %`) |
| **Ventana $\pm 20\,\%$, $\delta = 0{,}010$, `NULL ≠ 0`** | `0,504` | `1,000` | **`0,027`** | **`0,731`** | **`['S_U']`** | 132 | `371 vs 358,3` (`0,192`) | `113 vs 103,6` (**`0,035`**) | 2 | **8 / 10** (entran `QU0110, QU0226`) |
| **Ventana $\pm 30\,\%$, $\delta = 0{,}010$, `NULL ≠ 0`** | `0,441` | `1,000` | **`0,001`** | `0,231` | **`['S_U']`** | 137 | `371 vs 359,7` (`0,227`) | `113 vs 103,5` (**`0,032`**) | 4 | **10 / 10** (`100 %`) |
| **Sensibilidad `--no-knots-cero` ($\delta = 0{,}010, \pm 25\,\%$)** | `0,443` | `1,000` | **`0,001`** | `0,231` | **`['S_U']`** | 156 | `742 vs 713,2` (`0,073`) | `234 vs 233,4` (`0,471`) | 8 | **6 / 10** (entran `QU0285, QU0446, QU0094, QU0452`) |

- **Por qué la ventana $\pm 25\,\%$ es crítica frente a $\pm 20\,\%$:** con tolerancia $\pm 20\,\%$, todo valor $v = 4\cdot r(v)$ (como `40` y `400` en `QU1001`) tiene $[0{,}8\times 4;\; 1{,}2\times 4] = [3{,}2;\; 4{,}8]$ y queda **inmóvil** ($m = 4$ único), elevando la fracción de inmóviles de `QU1001` a `19/26 = 73,1 % > 50 %`. Con $\pm 25\,\%$ y $\pm 30\,\%$, `40` y `400` se mueven entre `{3, 4, 5}·r(v)` y el Top 10 se mantiene **10/10 invariante**.
- **Comparación con los candidatos de `try-3`, `try-7` y `try-8` (`out/totales/comparacion_otros_intentos.csv`, `record_index = 1`):**
  - **Criterio de evaluabilidad y elegibilidad:** una ficha es **evaluable** (`evaluable = True`) si tiene al menos 2 grupos (G) completos con $T \ge 50$ o al menos 1 tramo (R) completo con $T \ge 500$ (`n_G >= 2` o `n_R >= 1`) y además `N3c_poco_informativo = False` (`frac_inmoviles <= 0,50`). Es **no evaluable** (`evaluable = False`) si no alcanza `n_G >= 2` ni `n_R >= 1` (por `NULL` que rompen los grupos o porque sus sumas quedan bajo los umbrales $50$ y $500$) o si tiene `frac_inmoviles > 0,50`. Para entrar al **ranking del perfil `['S_U']`** (`rango_perfil` entre 1 y 137) debe ser además evaluable en (R) (`n_R >= 1`) y tener unidad $u_1 = T^*/100$ **discriminante** (`discriminante = True`, es decir, $u_1 \notin \{1, 5, 10, 50, 100, 500, 1.000, 5.000, 10.000\}$).
  - **`try-3` (oficial, árbol de sumas: `QU0329, QU0051, QU0502, QU0150, QU0420`):** solape de **1/5 en el Top 10**, **`QU0150` (rango #8**, 35 cuerdas, 0 NULL, `n_G = 5, S_G = 2, p_G = 0,243, n_R = 10`, $T_{\max(R)} = 4.354 \to T^* = 4.500, u_1 = 45, S_U = 0{,}1714$ [`6/35`], $p_U = 0{,}1550, p_{U,\text{N2}} = 0{,}0020$, `frac_inmoviles = 0,114`). De los otros cuatro: tres son evaluables y discriminantes pero tienen **$S_U = 0$** ($p_U = 1{,}000, p_{U,\text{N2}} = 1{,}000$): **`QU0502`** (298 cuerdas, 30 NULL, `n_G = 29, S_G = 9, p_G = 0,391, n_R = 75`, $T_{\max(R)} = 23.999 \to T^* = 24.000, u_1 = 240, S_U = 0$, `frac_inmoviles = 0,012`, **rango #78**), **`QU0420`** (216 cuerdas, 59 NULL, `n_G = 2, S_G = 0, p_G = 1,000, n_R = 6`, $T_{\max(R)} = 14.819 \to T^* = 15.000, u_1 = 150, S_U = 0$, `frac_inmoviles = 0,167`, **rango #89**) y **`QU0051`** (32 cuerdas, 2 NULL, `n_G = 8, S_G = 2, p_G = 0,562, n_R = 15`, $T_{\max(R)} = 1.706 \to T^* = 1.700, u_1 = 17, S_U = 0$, `frac_inmoviles = 0,357`, **rango #125**). El quinto, **`QU0329`** (25 cuerdas, 0 NULL, todas conocidas con suma total `288 < 500`), es **no evaluable** (`evaluable = False, N3c_poco_informativo = True`) porque ningún grupo de $\ge 2$ cuerdas alcanza $T \ge 50$ (`n_G = 0`) y ningún tramo alcanza $T \ge 500$ (`n_R = 0`).
  - **`try-7` (contabilidad jerárquica: `QU0413, QU0163, QU0125, QU0501, QU0485`):** **0/5 en el Top 10** de `totales.py`. Dos son evaluables y discriminantes: **`QU0485`** (211 cuerdas, 63 NULL, `n_G = 11, S_G = 2, p_G = 0,706, n_R = 3`, $T_{\max(R)} = 751 \to T^* = 800, u_1 = 8, S_U = 0{,}125$ [`2/16`], $p_U = 0{,}597, p_{U,\text{N2}} = 0{,}593$, `frac_inmoviles = 0,396`, **rango #34**) y **`QU0501`** (150 cuerdas, 26 NULL, `n_G = 10, S_G = 5, p_G = 0,137, n_R = 24`, $T_{\max(R)} = 3.851 \to T^* = 4.000, u_1 = 40, S_U = 0$ [`0/55`], $p_U = 1{,}000, p_{U,\text{N2}} = 1{,}000$, `frac_inmoviles = 0,193`, **rango #113**). Los otros tres son **no evaluables** (`evaluable = False, n_R = 0, N3c_poco_informativo = True`): **`QU0125`** (339 cuerdas, 182 NULL, 0 grupos completos sin NULL, `n_G = 0, n_R = 0`), **`QU0413`** (395 cuerdas, 55 NULL, `n_G = 3, S_G = 1, p_G = 1,000, n_R = 0`, `frac_inmoviles = 0,730 > 0,50`) y **`QU0163`** (23 cuerdas, 5 NULL, `n_G = 1 < 2, S_G = 0, p_G = 1,000, n_R = 0`, `frac_inmoviles = 0,667 > 0,50`).
  - **`try-8` (QuipuBLAST: `QU0333, QU0110, QU0193, QU0492, QU0191`):** coinciden **2/5 en el Top 10 principal** —**`QU0492` (rango #5**, 162 cuerdas, 18 NULL, `n_G = 13, S_G = 4, p_G = 0,517, n_R = 9`, $T_{\max(R)} = 4.034 \to T^* = 4.000, u_1 = 40, S_U = 0{,}296$ [`8/27`], $p_U = 0{,}071, p_{U,\text{N2}} = 0{,}001$, `frac_inmoviles = 0,240`) y **`QU0333` (rango #6**, 332 cuerdas, 64 NULL, `n_G = 5, S_G = 3, p_G = 0,049, n_R = 3`, $T_{\max(R)} = 641 \to T^* = 600, u_1 = 6, S_U = 0{,}385$ [`5/13`], $p_U = 0{,}075, p_{U,\text{N2}} = 0{,}061$, `frac_inmoviles = 0,232`)—. De los otros tres: **`QU0110`** (66 cuerdas, 4 NULL, `n_G = 2, S_G = 0, p_G = 1,000, n_R = 2`, $T_{\max(R)} = 604 \to T^* = 600, u_1 = 6, S_U = 0{,}250$ [`4/16`], $p_U = 0{,}293, p_{U,\text{N2}} = 0{,}399$, `frac_inmoviles = 0,125`) ocupa el **rango #15** en principal (y sube al **#7** en la ventana $\pm 20\,\%$); **`QU0191`** (27 cuerdas, 6 NULL, `n_G = 5, S_G = 1, p_G = 0,558, n_R = 10`, $T_{\max(R)} = 22.146 \to T^* = 22.000, u_1 = 220$, `discriminante = True`, $S_U = 0$ [`0/13`], $p_U = 1{,}000, p_{U,\text{N2}} = 1{,}000$, `frac_inmoviles = 0,000`) queda en el **rango #81**; y **`QU0193`** (41 cuerdas, 4 NULL, `n_G = 8, S_G = 2, p_G = 0,606, n_R = 13`, $T_{\max(R)} = 4.954 \to T^* = 5.000, u_1 = 50, S_U = 0{,}100$ [`1/10`], `frac_inmoviles = 0,000`) es **evaluable** (`evaluable = True`), pero **no discriminante en $S_U$** (`discriminante = False`, sin `rango_perfil`) porque $u_1 = 50$ es una unidad decimal trivial preservada por N3c.

---

## 9. Límites y problemas abiertos

1. **En `QU1001`, la firma frente a N3c está en la unidad de las cuerdas ($S_U$), no en la redondez de los subtotales ($S_G, S_R$):** una vez fijado el redondeo de cada cuerda mediante N3c, los subtotales redondos de `QU1001` ($800, 700, 800$) dejan de ser estadísticamente improbables ($p_G = 0{,}443$). Lo que distingue a `QU1001` bajo N3c es que el $69{,}2\,\%$ de sus cuerdas son múltiplos del $1\,\%$ de su total ideal ($u_1 = 40$, $p_U = 0{,}001$).
2. **Ausencia de significación individual tras BH en el corpus:** ninguna ficha del corpus alcanza $q_U \le 0{,}05$ bajo N3c (el mínimo es $p_U = 0{,}0160$ en `QU0136`, con 3 fichas $\le 0{,}05$ entre 150 discriminantes, idéntico a lo esperado por azar). Las coincidencias reportadas son estructuras numéricas compatibles a nivel nominal o bajo N2 (como el tramo de $4.034 \approx 4.000$ con $u_1 = 40$ en `QU0492`), nunca una demostración de traducción ni de equivalencia funcional probada tras FDR.
3. **Inmovilidad de múltiplos pequeños ($m_0 \le 3$) y ceguera de $S_U$ cuando $u_1$ cae en una unidad decimal estándar:** bajo N3c, cuerdas como `100, 150, 200, 300, 500` tienen un solo candidato y restan potencia cuando abundan (`282/587` fichas quedan marcadas como `N3c_poco_informativo = True`, incluyendo las que carecen de bloques completos). Asimismo, en las **20 fichas** del corpus cuyo tramo (R) máximo tiene un total ideal $T^* \in \{500, 1.000, 5.000, 10.000, 50.000\}$ ($u_1 \in \{5, 10, 50, 100, 500\}$, `discriminante = False` en `perfiles.csv` —por ejemplo `QU0193` del top 5 de `try-8` con $T = 4.954 \to T^* = 5.000, u_1 = 50$, `QU0057` con $T = 992 \to T^* = 1.000, u_1 = 10$, o `QU0164` con $T = 9.770 \to T^* = 10.000, u_1 = 100$—), la unidad del $1\,\%$ coincide con un divisor que N3c preserva por construcción, haciendo que $S_U$ no tenga potencia discriminante en esas escalas.
