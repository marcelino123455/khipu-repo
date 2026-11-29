# Top 10 · Firma de la asignación decimal (Análisis principal (`NULL != 0`))

## 1. Perfil del género fijado con `QU1001` (Huánuco)

- **Estadísticos que pasan $p \le 0,05$ en `QU1001` (entran al ranking):** `['S_U']`
- **`S_G` (totales de grupo redondos):** `3/5` (exactos: `3`), `$p_G = 0.4430$` bajo N3c (`$p_{G,\text{N2}} = 0.0430$` bajo N2) → **no entra** ($p_G > 0,05$).
- **`S_R` (mínima distancia decimal entre tramos R):** `$S_R = 0.0000$` entre `21` tramos evaluables, `$p_R = 1.0000$` bajo N3c (`$p_{R,\text{N2}} = 0.1590$` bajo N2) → **no entra** ($p_R > 0,05$).
- **`S_U` (múltiplos de la unidad del 1 %, $u_1 = T^*/100$):** tramo máximo `$T = 4028$`, `$T^* = 4000$`, `$u_1 = 40$` (`discriminante = True`), `$S_U = 0.6923$` (`18/26 = 69,23 %`), **`$p_U = 0.0010 \le 0,05$`** bajo N3c (`$p_{U,\text{N2}} = 0.0010$` bajo N2) → **entra al perfil**.
- **Fracción de valores inmóviles en `QU1001` bajo N3c:** `0.2308` (`6/26`: dos `150` y dos `200` en G2, dos `500` en G6–G7).

## 2. Tabla resumen del Top 10 del corpus

Fichas elegibles para el ranking (`evaluable = True`, `N3c_poco_informativo = False`, `S_U_discriminante = True`): **137** de 587.

| Rango | Ficha | Alias | Procedencia | Museo | $T_{\max(R)}$ | $T^*$ | $u_1$ | $S_U$ (múlt. / $L_R$) | $p_U$ (N3c) | $q_U$ (BH) | $p_U$ (N2) | $n_G$ ($S_G$) | $S_R$ | Inmóviles | Score $-\log_{10} p$ |
| :---: | :---: | :--- | :--- | :--- | ---: | ---: | ---: | :---: | ---: | ---: | ---: | :---: | ---: | ---: | ---: |
| **1** | `QU0136` (rec 1) | `UR1124DETAIL1;AS124DETAIL1` | Marquez | Ethnologisches Museum, Berlin, Germany | 19585 | 20000 | **200** | `0.261` (6/23) | **`0.0160`** | `1.0000` | `0.0010` | 4 (1) | `0.0128` | `0.217` | `1.7959` |
| **2** | `QU0007` (rec 1) | `AS007` | *(sin dato)* | National Museum of the American Indian, New York, NY; Washington D.C., USA | 759 | 800 | **8** | `0.333` (5/15) | **`0.0390`** | `1.0000` | `0.0610` | 8 (1) | `0.0017` | `0.359` | `1.4089` |
| **3** | `QU0516` (rec 1) | `UR293` | Armatambo, Huaca San Pedro | Museo Nacional de Arqueología, Antropología e Historia del Perú, Lima, Peru | 568 | 600 | **6** | `0.750` (3/4) | **`0.0420`** | `1.0000` | `0.0280` | 1 (0) | `0.0563` | `0.000` | `1.3768` |
| **4** | `QU0080` (rec 1) | `AS070;UR035` | Mollepampa | Percy Dauelsberg, Arica, Chile | 1284 | 1300 | **13** | `0.400` (2/5) | **`0.0640`** | `1.0000` | `0.0630` | 0 (0) | `0.0125` | `0.000` | `1.1938` |
| **5** | `QU0492` (rec 1) | `UR270` | Incahuasi | Complejo arqueológico Inkawasi, Cañete, Lima, Peru | 4034 | 4000 | **40** | `0.296` (8/27) | **`0.0710`** | `1.0000` | `0.0010` | 13 (4) | `0.0084` | `0.240` | `1.1487` |
| **6** | `QU0333` (rec 1) | `UR113` | Nazca | Världskulturmuseet, Gothenburg, Sweden | 641 | 600 | **6** | `0.385` (5/13) | **`0.0750`** | `1.0000` | `0.0610` | 5 (3) | `0.0196` | `0.232` | `1.1249` |
| **7** | `QU0426` (rec 1) | `UR203` | *(sin dato)* | Ethnologisches Museum, Berlin, Germany | 1307 | 1300 | **13** | `0.083` (6/72) | **`0.1350`** | `1.0000` | `0.2500` | 6 (0) | `0.0000` | `0.167` | `0.8697` |
| **8** | `QU0150` (rec 1) | `UR1138;AS138` | Ica | Ethnologisches Museum, Berlin, Germany | 4354 | 4500 | **45** | `0.171` (6/35) | **`0.1550`** | `1.0000` | `0.0020` | 5 (2) | `0.0058` | `0.114` | `0.8097` |
| **9** | `QU0368` (rec 1) | `UR144` | Valle de Pisco | Museo Regional de Ica Adolfo Bermúdez Jenkins, Ica, Peru | 826 | 800 | **8** | `0.135` (13/96) | **`0.1660`** | `1.0000` | `0.2750` | 0 (0) | `0.0315` | `0.115` | `0.7799` |
| **10** | `QU0286` (rec 1) | `UR062` | Huaquerones | Museo de Sitio Arturo Jiménez Borja – Puruchuco, Lima, Peru | 1985 | 2000 | **20** | `0.250` (2/8) | **`0.2160`** | `1.0000` | `0.0580` | 3 (1) | `0.0076` | `0.000` | `0.6655` |

## 3. Detalle bloque por bloque del Top 10

### #1 · `QU0136` (rec 1, `UR1124DETAIL1;AS124DETAIL1`, Marquez)
- **Metadatos:** OKR `KH0139` · Museo: Ethnologisches Museum, Berlin, Germany · Cuerdas nivel 1: `23` (`23` conocidas, `0` NULL) · `frac_inmoviles = 0.217`.
- **Tramo (R) de mayor total:** cuerdas `#1..#23` (`23` cuerdas) · **$T = 19585$**, $U(T) = 1000$, **$T^* = 20000$** ($d = 2.12\%$), **$u_1 = 200$**.
- **Múltiplos de $u_1 = 200$ en el tramo:** `6/23` (`S_U = 26.09 %`, $p_U = 0.0160$, $q_U = 1.0000$) → valores múltiplos: `[2800, 400, 600, 1200, 4800, 2000]`.
- **Valores del tramo (R):** `[120, 106, 50, 73, 189, 320, 379, 972, 471, 1610, 100, 980, 838, 2800, 400, 530, 447, 300, 600, 1200, 300, 4800, 2000]`.
- **Grupos (G) evaluables (`1/4` redondos, $p_G = 0.6140$):** G1(#1..#11, n=11): T=4390→T*=4500 (d=2.51%) · G2(#12..#13, n=2): T=1818→T*=1800 (d=0.99%★) · G3(#14..#21, n=8): T=6577→T*=7000 (d=6.43%) · G4(#22..#23, n=2): T=6800→T*=7000 (d=2.94%)

### #2 · `QU0007` (rec 1, `AS007`, sin procedencia)
- **Metadatos:** OKR `KH0008` · Museo: National Museum of the American Indian, New York, NY; Washington D.C., USA · Cuerdas nivel 1: `146` (`136` conocidas, `10` NULL) · `frac_inmoviles = 0.359`.
- **Tramo (R) de mayor total:** cuerdas `#74..#88` (`15` cuerdas) · **$T = 759$**, $U(T) = 100$, **$T^* = 800$** ($d = 5.40\%$), **$u_1 = 8$**.
- **Múltiplos de $u_1 = 8$ en el tramo:** `5/15` (`S_U = 33.33 %`, $p_U = 0.0390$, $q_U = 1.0000$) → valores múltiplos: `[160, 48, 24, 8, 152]`.
- **Valores del tramo (R):** `[160, 18, 13, 48, 15, 47, 6, 147, 14, 19, 44, 24, 8, 44, 152]`.
- **Grupos (G) evaluables (`1/8` redondos, $p_G = 0.8100$):** G1(#1..#5, n=5): T=105→T*=110 (d=4.76%) · G2(#7..#12, n=6): T=69→T*=70 (d=1.45%) · G3(#14..#19, n=6): T=131→T*=130 (d=0.76%★) · G7(#38..#41, n=4): T=59→T*=60 (d=1.69%) · G8(#51..#56, n=6): T=82→T*=80 (d=2.44%) · G9(#75..#80, n=6): T=147→T*=150 (d=2.04%) · G10(#82..#87, n=6): T=153→T*=150 (d=1.96%) · G11(#97..#102, n=6): T=84→T*=80 (d=4.76%)

### #3 · `QU0516` (rec 1, `UR293`, Armatambo, Huaca San Pedro)
- **Metadatos:** OKR `KH0531` · Museo: Museo Nacional de Arqueología, Antropología e Historia del Perú, Lima, Peru · Cuerdas nivel 1: `4` (`4` conocidas, `0` NULL) · `frac_inmoviles = 0.000`.
- **Tramo (R) de mayor total:** cuerdas `#1..#4` (`4` cuerdas) · **$T = 568$**, $U(T) = 100$, **$T^* = 600$** ($d = 5.63\%$), **$u_1 = 6$**.
- **Múltiplos de $u_1 = 6$ en el tramo:** `3/4` (`S_U = 75.00 %`, $p_U = 0.0420$, $q_U = 1.0000$) → valores múltiplos: `[36, 60, 246]`.
- **Valores del tramo (R):** `[36, 60, 226, 246]`.
- **Grupos (G) evaluables (`0/1` redondos, $p_G = 1.0000$):** G1(#1..#4, n=4): T=568→T*=600 (d=5.63%)

### #4 · `QU0080` (rec 1, `AS070;UR035`, Mollepampa)
- **Metadatos:** OKR `KH0083` · Museo: Percy Dauelsberg, Arica, Chile · Cuerdas nivel 1: `88` (`32` conocidas, `56` NULL) · `frac_inmoviles = 0.000`.
- **Tramo (R) de mayor total:** cuerdas `#46..#50` (`5` cuerdas) · **$T = 1284$**, $U(T) = 100$, **$T^* = 1300$** ($d = 1.25\%$), **$u_1 = 13$**.
- **Múltiplos de $u_1 = 13$ en el tramo:** `2/5` (`S_U = 40.00 %`, $p_U = 0.0640$, $q_U = 1.0000$) → valores múltiplos: `[611, 130]`.
- **Valores del tramo (R):** `[611, 404, 130, 116, 23]`.
- **Grupos (G) evaluables:** ninguno ($n_G = 0$).

### #5 · `QU0492` (rec 1, `UR270`, Incahuasi)
- **Metadatos:** OKR `KH0507` · Museo: Complejo arqueológico Inkawasi, Cañete, Lima, Peru · Cuerdas nivel 1: `162` (`144` conocidas, `18` NULL) · `frac_inmoviles = 0.240`.
- **Tramo (R) de mayor total:** cuerdas `#18..#44` (`27` cuerdas) · **$T = 4034$**, $U(T) = 500$, **$T^* = 4000$** ($d = 0.84\%$), **$u_1 = 40$**.
- **Múltiplos de $u_1 = 40$ en el tramo:** `8/27` (`S_U = 29.63 %`, $p_U = 0.0710$, $q_U = 1.0000$) → valores múltiplos: `[120, 80, 240, 240, 200, 200, 200, 200]`.
- **Valores del tramo (R):** `[215, 175, 150, 186, 151, 130, 120, 80, 125, 178, 176, 124, 145, 145, 240, 240, 30, 124, 200, 200, 100, 100, 100, 200, 200, 100, 100]`.
- **Grupos (G) evaluables (`4/13` redondos, $p_G = 0.5170$):** G1(#1..#9, n=9): T=1200→T*=1200 (d=0.00%★) · G2(#10..#13, n=4): T=630→T*=600 (d=4.76%) · G3(#14..#16, n=3): T=329→T*=350 (d=6.38%) · G4(#18..#26, n=9): T=1332→T*=1300 (d=2.40%) · G5(#27..#35, n=9): T=1402→T*=1400 (d=0.14%★) · G6(#36..#44, n=9): T=1300→T*=1300 (d=0.00%★) · G7(#46..#54, n=9): T=1575→T*=1600 (d=1.59%) · G8(#55..#63, n=9): T=1256→T*=1300 (d=3.50%) · G9(#85..#90, n=6): T=724→T*=700 (d=3.31%) · G10(#91..#93, n=3): T=335→T*=350 (d=4.48%) · … (+3 grupos)

### #6 · `QU0333` (rec 1, `UR113`, Nazca)
- **Metadatos:** OKR `KH0349` · Museo: Världskulturmuseet, Gothenburg, Sweden · Cuerdas nivel 1: `332` (`268` conocidas, `64` NULL) · `frac_inmoviles = 0.232`.
- **Tramo (R) de mayor total:** cuerdas `#320..#332` (`13` cuerdas) · **$T = 641$**, $U(T) = 100$, **$T^* = 600$** ($d = 6.40\%$), **$u_1 = 6$**.
- **Múltiplos de $u_1 = 6$ en el tramo:** `5/13` (`S_U = 38.46 %`, $p_U = 0.0750$, $q_U = 1.0000$) → valores múltiplos: `[78, 6, 6, 6, 150]`.
- **Valores del tramo (R):** `[40, 85, 76, 85, 78, 89, 4, 6, 5, 11, 6, 6, 150]`.
- **Grupos (G) evaluables (`3/5` redondos, $p_G = 0.0490$):** G1(#20..#24, n=5): T=208→T*=210 (d=0.96%★) · G2(#145..#149, n=5): T=112→T*=110 (d=1.79%) · G3(#150..#161, n=12): T=500→T*=500 (d=0.00%★) · G6(#228..#245, n=18): T=524→T*=500 (d=4.58%) · G7(#320..#325, n=6): T=453→T*=450 (d=0.66%★)

### #7 · `QU0426` (rec 1, `UR203`, sin procedencia)
- **Metadatos:** OKR `KH0441` · Museo: Ethnologisches Museum, Berlin, Germany · Cuerdas nivel 1: `113` (`101` conocidas, `12` NULL) · `frac_inmoviles = 0.167`.
- **Tramo (R) de mayor total:** cuerdas `#21..#92` (`72` cuerdas) · **$T = 1307$**, $U(T) = 100$, **$T^* = 1300$** ($d = 0.54\%$), **$u_1 = 13$**.
- **Múltiplos de $u_1 = 13$ en el tramo:** `6/72` (`S_U = 8.33 %`, $p_U = 0.1350$, $q_U = 1.0000$) → valores múltiplos: `[39, 13, 13, 13, 26, 39]`.
- **Valores del tramo (R):** `[25, 9, 22, 12, 42, 8, 19, 24, 29, 18, 8, 39, 8, 10, 22, 20, 14, 31, 30, 14, 12, 15, 19, 4, 25, 13, 24, 18, 13, 27, … (+42 cuerdas)]`.
- **Grupos (G) evaluables (`0/6` redondos, $p_G = 1.0000$):** G1(#1..#6, n=6): T=124→T*=120 (d=3.23%) · G3(#24..#30, n=7): T=152→T*=150 (d=1.32%) · G4(#31..#45, n=15): T=271→T*=250 (d=7.75%) · G5(#47..#60, n=14): T=327→T*=350 (d=7.03%) · G6(#61..#83, n=23): T=412→T*=400 (d=2.91%) · G7(#85..#92, n=8): T=73→T*=70 (d=4.11%)

### #8 · `QU0150` (rec 1, `UR1138;AS138`, Ica)
- **Metadatos:** OKR `KH0154` · Museo: Ethnologisches Museum, Berlin, Germany · Cuerdas nivel 1: `35` (`35` conocidas, `0` NULL) · `frac_inmoviles = 0.114`.
- **Tramo (R) de mayor total:** cuerdas `#1..#35` (`35` cuerdas) · **$T = 4354$**, $U(T) = 500$, **$T^* = 4500$** ($d = 3.35\%$), **$u_1 = 45$**.
- **Múltiplos de $u_1 = 45$ en el tramo:** `6/35` (`S_U = 17.14 %`, $p_U = 0.1550$, $q_U = 1.0000$) → valores múltiplos: `[90, 90, 450, 450, 450, 45]`.
- **Valores del tramo (R):** `[60, 60, 60, 40, 33, 160, 160, 90, 90, 80, 60, 450, 220, 220, 50, 50, 60, 40, 220, 120, 120, 450, 450, 40, 30, 25, 110, 110, 75, 76, … (+5 cuerdas)]`.
- **Grupos (G) evaluables (`2/5` redondos, $p_G = 0.2430$):** G1(#1..#7, n=7): T=573→T*=600 (d=4.71%) · G2(#8..#14, n=7): T=1210→T*=1200 (d=0.83%★) · G3(#15..#21, n=7): T=660→T*=700 (d=6.06%) · G4(#22..#28, n=7): T=1215→T*=1200 (d=1.23%) · G5(#29..#35, n=7): T=696→T*=700 (d=0.57%★)

### #9 · `QU0368` (rec 1, `UR144`, Valle de Pisco)
- **Metadatos:** OKR `KH0384` · Museo: Museo Regional de Ica Adolfo Bermúdez Jenkins, Ica, Peru · Cuerdas nivel 1: `96` (`96` conocidas, `0` NULL) · `frac_inmoviles = 0.115`.
- **Tramo (R) de mayor total:** cuerdas `#1..#96` (`96` cuerdas) · **$T = 826$**, $U(T) = 100$, **$T^* = 800$** ($d = 3.15\%$), **$u_1 = 8$**.
- **Múltiplos de $u_1 = 8$ en el tramo:** `13/96` (`S_U = 13.54 %`, $p_U = 0.1660$, $q_U = 1.0000$) → valores múltiplos: `[8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8]`.
- **Valores del tramo (R):** `[4, 4, 7, 7, 5, 7, 4, 4, 7, 4, 11, 8, 9, 8, 7, 8, 8, 8, 9, 7, 8, 9, 10, 8, 10, 6, 10, 9, 4, 4, … (+66 cuerdas)]`.
- **Grupos (G) evaluables:** ninguno ($n_G = 0$).

### #10 · `QU0286` (rec 1, `UR062`, Huaquerones)
- **Metadatos:** OKR `KH0299` · Museo: Museo de Sitio Arturo Jiménez Borja – Puruchuco, Lima, Peru · Cuerdas nivel 1: `22` (`21` conocidas, `1` NULL) · `frac_inmoviles = 0.000`.
- **Tramo (R) de mayor total:** cuerdas `#1..#8` (`8` cuerdas) · **$T = 1985$**, $U(T) = 100$, **$T^* = 2000$** ($d = 0.76\%$), **$u_1 = 20$**.
- **Múltiplos de $u_1 = 20$ en el tramo:** `2/8` (`S_U = 25.00 %`, $p_U = 0.2160$, $q_U = 1.0000$) → valores múltiplos: `[120, 620]`.
- **Valores del tramo (R):** `[181, 120, 125, 203, 203, 620, 423, 110]`.
- **Grupos (G) evaluables (`1/3` redondos, $p_G = 0.4140$):** G1(#1..#2, n=2): T=301→T*=300 (d=0.33%★) · G2(#3..#4, n=2): T=328→T*=350 (d=6.71%) · G3(#6..#7, n=2): T=1043→T*=1000 (d=4.12%)

