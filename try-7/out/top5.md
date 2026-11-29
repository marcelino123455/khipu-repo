# try-7 · Top 5 Candidatos por Contabilidad Jerárquica (`out/top5.md`)

> **Pregunta 2:** ¿Cuáles son los 5 quipus que mejor representan el género del modelo y con qué evidencia?
> **Criterio pre-registrado (§6.4):** Mejor puntaje de género $G$ por `quipu_id`, con $q_{\text{combinado}} \le 0.10$ y $\ge 3$ detectores del perfil evaluables. Las coincidencias representan **estructura contable compatible**, nunca una traducción.

## 1. Perfil del Género en la Referencia QU1001 (Huánuco)

- **Detectores significativos ($p \le 0.05$) en QU1001 que definen el perfil del género:** **D2, D4, D5, D6**

| Detector | Qué mide | `obs` en QU1001 | `n_eval` | `p` (vs nulo) | ¿Entra al perfil? |
| --- | --- | --- | --- | --- | --- |
| **D1a** | Cuerdas suma (tramo adyacente o grupo OKR) | 1.000 | 26 | 0.7050 | No |
| **D1b** | Jerarquía colgante = suma de subsidiarias | 0.000 | 2 | 1.0000 | No |
| **D2** | Subtotales de grupo repetidos y pares de cierre (top 10%) | 2.000 | 6 | 0.0040 | **Sí** |
| **D3** | Partición dual sin orden (±6%, cobertura ≥80%) | 1.770 | 7 | 0.9490 | No |
| **D4** | Unidad base (u*) y redondeo centesimal/waranqa | 4.732 | 26 | 0.0010 | **Sí** |
| **D5** | 6 categorías locales por series alternantes de 2 colores | 3.860 | 26 | 0.0010 | **Sí** |
| **D6** | Motivos de proporción (2:1, 3:1, 10:1) y pares contiguos | 10.000 | 25 | 0.0020 | **Sí** |

## 2. Tabla Resumen del Top 5 bajo N2 (y el 6.º candidato)

| Puesto | `quipu_id` | `okr_id` | Procedencia / Museo | Cuerdas (cob. valor) | `u*` | `G` (`G_N3`, rango N3) | `q_combinado` (`q_emp_redondo`) | `p_fisher` (`q_fisher`) | `D2_p` (`D2_p_N3`, `D2_q_N3`) | `frac_n3_deg` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **#1** | **QU0184** | `KH0189` | Pachacamac / Ethnologisches Museum, Berlin, Germany | 32 (96.9%) | 100 | **2.250** (1.590, #13) | 0.0004 (0.0000) | 1.72e-06 (0.0008) | 0.001 (0.435, q=1.00) | 0.13 |
| **#2** | **QU0450** | `KH0465` | Pisco / Ethnologisches Museum, Berlin, Germany | 75 (58.7%) | 10 | **2.075** (1.331, #33) | 0.0004 (0.0000) | 6.83e-06 (0.0016) | 0.001 (0.947, q=1.00) | 0.66 |
| **#3** | **QU0125** | `KH0128` | Between Ica and Pisco / Ethnologisches Museum, Berlin, Germany | 339 (46.3%) | 10 | **1.980** (1.849, #3) | 0.0004 (0.0000) | 1.44e-05 (0.0019) | 0.012 (0.040, q=0.83) | 0.25 |
| **#4** | **QU0485** | `KH0500` | Incahuasi / Complejo arqueológico Inkawasi, Cañete, Lima, Peru | 211 (70.1%) | 10 | **1.953** (1.785, #5) | 0.0004 (0.0021) | 1.78e-05 (0.0019) | 0.003 (0.014, q=0.42) | 0.32 |
| **#5** | **QU0413** | `KH0428` | Huaca Perez, Lima (a.k.a Hda. Infantas and Tambo Inca) / Musée du quai Branly - Jacques Chirac, Paris, France | 395 (86.1%) | 5 | **1.937** (1.969, #1) | 0.0004 (0.0021) | 2.01e-05 (0.0019) | 0.995 (0.737, q=1.00) | 0.64 |
| #6 (corte) | **QU0506** | `KH0521` | Huaca San Pedro, Armatambo / Museo Nacional de Arqueología, Antropología e Historia del Perú, Lima, Peru | 183 (94.0%) | 10 | **1.914** (1.601, #12) | 0.0004 (0.0021) | 2.39e-05 (0.0019) | 0.022 (0.396, q=1.00) | 0.44 |

> **Lectura honesta tras el nulo redondo N3:** A nivel de ficha **no hay evidencia aritmética de D2 tras N3 y corrección BH en ninguna ficha del corpus** (la tasa global de D2 con $p_{\text{N3}} \le 0{,}05$ es $23/480 = 4{,}79\,\%$, idéntica al $5\,\%$ esperado por azar $\approx 24/480$, con $0$ fichas con $q_{\text{BH,N3}} \le 0{,}05$; los valores $p_{\text{N3}} = 0{,}0140$ de `QU0485` y $p_{\text{N3}} = 0{,}0400$ de `QU0125` son nominales y tienen $q_{\text{BH,N3}} = 0{,}4200$ y $0{,}8348$, compatibles con azar). Por tanto, el **Top 5 bajo $G_{\text{N3}}$** (`QU0413`, `QU0163`, `QU0125`, `QU0501`, `QU0485`) es un ranking impulsado por **D4 (redondez) + D5 (alternancia cromática) + D6 (pares contiguos)**, no por aritmética exacta. Es más defendible que la lista N2 porque no depende de un D2 inflado por redondez, pero su contenido contable aritmético es débil.

## 3. Evidencia Detallada por Candidato del Top 5

### #1 · `QU0184` (Ficha `KH0189`, alias `AS172`)

- **Contexto:** Procedencia: *Pachacamac* · Museo: *Ethnologisches Museum, Berlin, Germany*
- **Puntaje de género:** $G = 2.2500$ ($p_{\text{comb}} = 5.0000e-06$, $q_{\text{comb}} = 0.0004$, $q_{\text{emp, redondo}} = 0.0000$) · Bajo nulo redondo N3: $G_{\text{N3}} = 1.5904$ (puesto N3: **#13**, `frac_n3_degenerada` $= 0.129$) · Robustez Fisher: $\chi^2 = 41.45$, $p_{\text{Fisher}} = 1.72e-06$, $q_{\text{Fisher}} = 0.0008$
- **Cuerdas de nivel 1:** 32 cuerdas en 12 grupos OKR · Cobertura de valor conocido: 31/32 (96.9%) · Cobertura de color conocido: 32/32 (100.0%)

| Detector | `obs` | `n_eval` | `p (N1/N2)` | `q (BH)` | `p_N1` | `p_N3` (`q_N3`) | En perfil QU1001 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **D1a** | 5.000 | 26 | 0.0020 | 0.1089 | 0.0020 | 0.2440 (1.0000) | No |
| **D1b** | 0.000 | 21 | 1.0000 | 1.0000 | — | — | No |
| **D2** | 2.000 | 10 | 0.0010 | 0.0686 | 0.0480 | 0.4350 (1.0000) | Sí |
| **D3** | 0.000 | 11 | 1.0000 | 1.0000 | — | — | No |
| **D4** | 3.559 | 29 | 0.0010 | 0.0039 | — | — | Sí |
| **D5** | 0.000 | 32 | 1.0000 | 1.0000 | (es N1) | — | Sí |
| **D6** | 6.000 | 29 | 0.0010 | 0.0347 | (es N1) | — | Sí |
| **D7** | 5.000 | 586 | 0.0001 | 0.0007 | — | — | No |

#### Relaciones contables concretas encontradas
- **D1a (Cuerdas suma, 5 encontradas):** cuerda #3 (400) = grupo G1004768 (#19..#20) [200+200]; cuerda #10 (1000) = grupo G1004763 (#3..#4) [400+600]; cuerda #11 (1000) = grupo G1004763 (#3..#4) [400+600]; cuerda #13 (400) = grupo G1004768 (#19..#20) [200+200]; cuerda #21 (20) = cuerdas #22..#23 (después) [10+10]
- **D1b (Colgante = subsidiarias):** 0 coincidencias (21 colgantes evaluables con subsidiarias completas).
- **D2 (Subtotales y cierres repetidos):** G1004763 (#3..#4) = 1000 = cuerda #10; G1004768 (#19..#20) = 400 = cuerda #3
- **D4 (Unidad base ganadora `u* = 100`):** 11/20 (55.0%) cuerdas $\ge 100$ son múltiplos de 100 (múltiplos de 10: 25/26 = 96.2%; múltiplos de 40: 10/20 = 50.0%). Grupos completos múltiplos de 100: 2/11 (G1004763=1000, G1004768=400).
- **D5 (Seis categorías por color exacto):** Ningún tramo de 6 series alternantes exactas.
- **D6 (Motivos de proporción y pares):** 0 motivos `a,b,a,b` (ninguno) y 6 bloques de pares contiguos $\ge 10$ (#8..#9: 820×2 (1 par(es)); #10..#11: 1000×2 (1 par(es)); #14..#15: 620×2 (1 par(es)); #17..#18: 500×2 (1 par(es)); #19..#20: 200×2 (1 par(es)); #22..#23: 10×2 (1 par(es))).
- **Qué falta y qué no se pudo evaluar:** 1 cuerdas sin valor (`NULL`, no imputadas como 0), 0 cuerdas sin color, 1/12 grupos OKR incompletos por contener algún `NULL`, y 1/22 colgantes con subsidiarias no evaluables en D1b por `NULL`. Detectores del perfil faltantes: `ninguno`.

### #2 · `QU0450` (Ficha `KH0465`, alias `UR228`)

- **Contexto:** Procedencia: *Pisco* · Museo: *Ethnologisches Museum, Berlin, Germany*
- **Puntaje de género:** $G = 2.0753$ ($p_{\text{comb}} = 5.0000e-06$, $q_{\text{comb}} = 0.0004$, $q_{\text{emp, redondo}} = 0.0000$) · Bajo nulo redondo N3: $G_{\text{N3}} = 1.3312$ (puesto N3: **#33**, `frac_n3_degenerada` $= 0.659$) · Robustez Fisher: $\chi^2 = 38.23$, $p_{\text{Fisher}} = 6.83e-06$, $q_{\text{Fisher}} = 0.0016$
- **Cuerdas de nivel 1:** 75 cuerdas en 39 grupos OKR · Cobertura de valor conocido: 44/75 (58.7%) · Cobertura de color conocido: 73/75 (97.3%)

| Detector | `obs` | `n_eval` | `p (N1/N2)` | `q (BH)` | `p_N1` | `p_N3` (`q_N3`) | En perfil QU1001 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **D1a** | 31.000 | 44 | 0.0390 | 0.9800 | 0.0390 | 0.6970 (1.0000) | No |
| **D1b** | 0.000 | 0 | 1.0000 | 1.0000 | — | — | No |
| **D2** | 19.000 | 19 | 0.0010 | 0.0686 | 0.0090 | 0.9470 (1.0000) | Sí |
| **D3** | 2.000 | 19 | 1.0000 | 1.0000 | — | — | No |
| **D4** | 2.848 | 44 | 0.0010 | 0.0039 | — | — | Sí |
| **D5** | 0.000 | 73 | 1.0000 | 1.0000 | (es N1) | — | Sí |
| **D6** | 8.000 | 36 | 0.0050 | 0.1240 | (es N1) | — | Sí |
| **D7** | 19.000 | 586 | 0.0000 | 0.0000 | — | — | No |

#### Relaciones contables concretas encontradas
- **D1a (Cuerdas suma, 31 encontradas):** cuerda #3 (70) = grupo G1017742 (#13..#14) [60+10]; cuerda #4 (20) = grupo G1017741 (#11..#12) [10+10]; cuerda #5 (70) = grupo G1017742 (#13..#14) [60+10]; cuerda #6 (60) = grupo G1017751 (#30..#31) [30+30]; cuerda #9 (90) = grupo G1017737 (#3..#4) [70+20]; cuerda #10 (90) = cuerdas #11..#14 (después) [10+10+60+10] ...
- **D1b (Colgante = subsidiarias):** 0 coincidencias (0 colgantes evaluables con subsidiarias completas).
- **D2 (Subtotales y cierres repetidos):** Subtotal repetido 100: G1017739(#7..#8) = G1017746(#21..#22); Subtotal repetido 80: G1017745(#19..#20) = G1017756(#41..#42); Subtotal repetido 70: G1017742(#13..#14) = G1017747(#23..#24) = G1017749(#26..#27) = G1017753(#35..#36) = G1017754(#37..#38); Subtotal repetido 20: G1017741(#11..#12) = G1017744(#17..#18); G1017737 (#3..#4) = 90 = cuerda #9; G1017741 (#11..#12) = 20 = cuerda #4; G1017742 (#13..#14) = 70 = cuerda #3; G1017744 (#17..#18) = 20 = cuerda #4 ...
- **D4 (Unidad base ganadora `u* = 10`):** 43/44 (97.7%) cuerdas $\ge 10$ son múltiplos de 10 (múltiplos de 10: 43/44 = 97.7%; múltiplos de 40: 6/21 = 28.6%). Grupos completos múltiplos de 100: 2/19 (G1017739=100, G1017746=100).
- **D5 (Seis categorías por color exacto):** Ningún tramo de 6 series alternantes exactas.
- **D5 sensibilidad (Familia Ascher):** Mejor tramo en #20..#34 (`Hx1 · B:Ax1 · Hx1 · B:Ax1 · Hx1 · B:Ax10`, $Q = 1.96$).
- **D6 (Motivos de proporción y pares):** 0 motivos `a,b,a,b` (ninguno) y 8 bloques de pares contiguos $\ge 10$ (#7..#8: 50×2 (1 par(es)); #9..#10: 90×2 (1 par(es)); #11..#12: 10×2 (1 par(es)); #15..#16: 60×2 (1 par(es)); #17..#18: 10×2 (1 par(es)); #19..#20: 40×2 (1 par(es))).
- **Qué falta y qué no se pudo evaluar:** 31 cuerdas sin valor (`NULL`, no imputadas como 0), 2 cuerdas sin color, 20/39 grupos OKR incompletos por contener algún `NULL`, y 0/0 colgantes con subsidiarias no evaluables en D1b por `NULL`. Detectores del perfil faltantes: `ninguno`.

### #3 · `QU0125` (Ficha `KH0128`, alias `UR1114;AS114`)

- **Contexto:** Procedencia: *Between Ica and Pisco* · Museo: *Ethnologisches Museum, Berlin, Germany*
- **Puntaje de género:** $G = 1.9802$ ($p_{\text{comb}} = 5.0000e-06$, $q_{\text{comb}} = 0.0004$, $q_{\text{emp, redondo}} = 0.0000$) · Bajo nulo redondo N3: $G_{\text{N3}} = 1.8495$ (puesto N3: **#3**, `frac_n3_degenerada` $= 0.248$) · Robustez Fisher: $\chi^2 = 36.48$, $p_{\text{Fisher}} = 1.44e-05$, $q_{\text{Fisher}} = 0.0019$
- **Cuerdas de nivel 1:** 339 cuerdas en 4 grupos OKR · Cobertura de valor conocido: 157/339 (46.3%) · Cobertura de color conocido: 339/339 (100.0%)

| Detector | `obs` | `n_eval` | `p (N1/N2)` | `q (BH)` | `p_N1` | `p_N3` (`q_N3`) | En perfil QU1001 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **D1a** | 3.000 | 107 | 0.2730 | 1.0000 | 0.0080 | 0.7730 (1.0000) | No |
| **D1b** | 1.000 | 17 | 0.4500 | 1.0000 | — | — | No |
| **D2** | 3.000 | 1 | 0.0120 | 0.3200 | 1.0000 | 0.0400 (0.8348) | Sí |
| **D3** | 0.000 | 0 | 1.0000 | 1.0000 | — | — | No |
| **D4** | 0.525 | 128 | 0.0010 | 0.0039 | — | — | Sí |
| **D5** | 0.000 | 339 | 1.0000 | 1.0000 | (es N1) | — | Sí |
| **D6** | 10.000 | 129 | 0.0010 | 0.0347 | (es N1) | — | Sí |
| **D7** | 14.000 | 586 | 0.0103 | 0.0497 | — | — | No |

#### Relaciones contables concretas encontradas
- **D1a (Cuerdas suma, 3 encontradas):** cuerda #129 (21) = cuerdas #126..#128 (antes) [4+6+11]; cuerda #152 (20) = cuerdas #153..#154 (después) [10+10]; cuerda #317 (20) = cuerdas #318..#319 (después) [10+10]
- **D1b (Colgante = subsidiarias, 1 encontradas):** colgante #289 (10) = suma de sus 1 subsidiarias [10] ⚠️ *Advertencia: incluye igualdad trivial de 1 sola subsidiaria (1 sumando).*
- **D2 (Subtotales y cierres repetidos):** Cuerdas grandes repetidas (top 10%): #66 y #68 = 231; Cuerdas grandes repetidas (top 10%): #161 y #162 = 223; Cuerdas grandes repetidas (top 10%): #321 y #324 = 200
- **D4 (Unidad base ganadora `u* = 10`):** 41/113 (36.3%) cuerdas $\ge 10$ son múltiplos de 10 (múltiplos de 10: 41/113 = 36.3%; múltiplos de 40: 8/55 = 14.5%). Grupos completos múltiplos de 100: 0/0 (ninguno).
- **D5 (Seis categorías por color exacto):** Ningún tramo de 6 series alternantes exactas.
- **D6 (Motivos de proporción y pares):** 0 motivos `a,b,a,b` (ninguno) y 10 bloques de pares contiguos $\ge 10$ (#87..#88: 20×2 (1 par(es)); #149..#150: 11×2 (1 par(es)); #153..#155: 10×3 (1 par(es)); #161..#162: 223×2 (1 par(es)); #166..#167: 113×2 (1 par(es)); #206..#207: 22×2 (1 par(es))).
- **Qué falta y qué no se pudo evaluar:** 182 cuerdas sin valor (`NULL`, no imputadas como 0), 0 cuerdas sin color, 4/4 grupos OKR incompletos por contener algún `NULL`, y 1/18 colgantes con subsidiarias no evaluables en D1b por `NULL`. Detectores del perfil faltantes: `ninguno`.

### #4 · `QU0485` (Ficha `KH0500`, alias `UR264`)

- **Contexto:** Procedencia: *Incahuasi* · Museo: *Complejo arqueológico Inkawasi, Cañete, Lima, Peru*
- **Puntaje de género:** $G = 1.9526$ ($p_{\text{comb}} = 5.0000e-06$, $q_{\text{comb}} = 0.0004$, $q_{\text{emp, redondo}} = 0.0021$) · Bajo nulo redondo N3: $G_{\text{N3}} = 1.7853$ (puesto N3: **#5**, `frac_n3_degenerada` $= 0.324$) · Robustez Fisher: $\chi^2 = 35.97$, $p_{\text{Fisher}} = 1.78e-05$, $q_{\text{Fisher}} = 0.0019$
- **Cuerdas de nivel 1:** 211 cuerdas en 43 grupos OKR · Cobertura de valor conocido: 148/211 (70.1%) · Cobertura de color conocido: 210/211 (99.5%)

| Detector | `obs` | `n_eval` | `p (N1/N2)` | `q (BH)` | `p_N1` | `p_N3` (`q_N3`) | En perfil QU1001 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **D1a** | 5.000 | 113 | 0.7630 | 1.0000 | 0.4170 | 0.5330 (1.0000) | No |
| **D1b** | 0.000 | 0 | 1.0000 | 1.0000 | — | — | No |
| **D2** | 7.000 | 13 | 0.0030 | 0.1309 | 0.0930 | 0.0140 (0.4200) | Sí |
| **D3** | 0.000 | 0 | 1.0000 | 1.0000 | — | — | No |
| **D4** | 0.651 | 125 | 0.0010 | 0.0039 | — | — | Sí |
| **D5** | 1.544 | 210 | 0.0150 | 0.2977 | (es N1) | — | Sí |
| **D6** | 3.000 | 114 | 0.3440 | 1.0000 | (es N1) | — | Sí |
| **D7** | 14.000 | 586 | 1.0000 | 1.0000 | — | — | No |

#### Relaciones contables concretas encontradas
- **D1a (Cuerdas suma, 5 encontradas):** cuerda #26 (74) = grupo G1019069 (#167..#172) [20+10+20+4+10+10]; cuerda #64 (51) = grupo G1019065 (#153..#155) [13+23+15]; cuerda #82 (61) = grupo G1019073 (#183..#186) [15+16+10+20]; cuerda #104 (40) = cuerdas #101..#103 (antes) [1+34+5]; cuerda #183 (15) = cuerdas #181..#182 (antes) [10+5]
- **D1b (Colgante = subsidiarias):** 0 coincidencias (0 colgantes evaluables con subsidiarias completas).
- **D2 (Subtotales y cierres repetidos):** Subtotal repetido 185: G1019066(#156..#159) = G1019067(#160..#163); G1019065 (#153..#155) = 51 = cuerda #64; G1019069 (#167..#172) = 74 = cuerda #26; G1019073 (#183..#186) = 61 = cuerda #82; Cuerdas grandes repetidas (top 10%): #55 y #60 = 180; Cuerdas grandes repetidas (top 10%): #68 y #108 = 112; Cuerdas grandes repetidas (top 10%): #32 y #148 = 90
- **D4 (Unidad base ganadora `u* = 10`):** 44/113 (38.9%) cuerdas $\ge 10$ son múltiplos de 10 (múltiplos de 10: 44/113 = 38.9%; múltiplos de 40: 4/35 = 11.4%). Grupos completos múltiplos de 100: 0/14 (ninguno).
- **D5 (Seis categorías por color exacto, 2 tramos):** Mejor tramo en cuerdas **#201..#211** (11 cuerdas, grupos G1019078..G1019081), alternando `AB` y `W`: `ABx2 · Wx1 · ABx3 · Wx2 · ABx1 · Wx2` · Valores: `AB[3,2] | W[NULL] | AB[NULL,NULL,8] | W[NULL,NULL] | AB[7] | W[4,NULL]` · Calidad $Q = 1.54$ (bonus unidad=0.00 [u=0], proporción=0.0, frontera grupo=0.5). ⚠️ **Nota de cautela:** en este tramo 6 de las 11 cuerdas tienen valor `NULL` y las 5 con valor conocido ([3, 2, 8, 7, 4]) no tienen redondeo común ni motivos de proporción, por lo que su evidencia en D5 es **estrictamente cromática**.
- **D5 sensibilidad (Familia Ascher):** Mejor tramo en #19..#36 (`Bx5 · H:Bx1 · Bx5 · H:Bx1 · Bx5 · H:Bx1`, $Q = 2.27$).
- **D6 (Motivos de proporción y pares):** 0 motivos `a,b,a,b` (ninguno) y 3 bloques de pares contiguos $\ge 10$ (#171..#172: 10×2 (1 par(es)); #189..#190: 20×2 (1 par(es)); #193..#194: 20×2 (1 par(es))).
- **Qué falta y qué no se pudo evaluar:** 63 cuerdas sin valor (`NULL`, no imputadas como 0), 1 cuerdas sin color, 29/43 grupos OKR incompletos por contener algún `NULL`, y 2/2 colgantes con subsidiarias no evaluables en D1b por `NULL`. Detectores del perfil faltantes: `ninguno`.

### #5 · `QU0413` (Ficha `KH0428`, alias `UR190`)

- **Contexto:** Procedencia: *Huaca Perez, Lima (a.k.a Hda. Infantas and Tambo Inca)* · Museo: *Musée du quai Branly - Jacques Chirac, Paris, France*
- **Puntaje de género:** $G = 1.9367$ ($p_{\text{comb}} = 5.0000e-06$, $q_{\text{comb}} = 0.0004$, $q_{\text{emp, redondo}} = 0.0021$) · Bajo nulo redondo N3: $G_{\text{N3}} = 1.9693$ (puesto N3: **#1**, `frac_n3_degenerada` $= 0.638$) · Robustez Fisher: $\chi^2 = 35.68$, $p_{\text{Fisher}} = 2.01e-05$, $q_{\text{Fisher}} = 0.0019$
- **Cuerdas de nivel 1:** 395 cuerdas en 22 grupos OKR · Cobertura de valor conocido: 340/395 (86.1%) · Cobertura de color conocido: 393/395 (99.5%)

| Detector | `obs` | `n_eval` | `p (N1/N2)` | `q (BH)` | `p_N1` | `p_N3` (`q_N3`) | En perfil QU1001 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **D1a** | 37.000 | 159 | 0.0820 | 1.0000 | 0.0120 | 0.3150 (1.0000) | No |
| **D1b** | 0.000 | 18 | 1.0000 | 1.0000 | — | — | No |
| **D2** | 6.000 | 8 | 0.9950 | 1.0000 | 0.0470 | 0.7370 (1.0000) | Sí |
| **D3** | 0.000 | 0 | 1.0000 | 1.0000 | — | — | No |
| **D4** | 0.601 | 220 | 0.0010 | 0.0039 | — | — | Sí |
| **D5** | 2.064 | 393 | 0.0180 | 0.3243 | (es N1) | — | Sí |
| **D6** | 44.000 | 314 | 0.0010 | 0.0347 | (es N1) | — | Sí |
| **D7** | 10.000 | 586 | 0.0000 | 0.0000 | — | — | No |

#### Relaciones contables concretas encontradas
- **D1a (Cuerdas suma, 37 encontradas):** cuerda #10 (10) = cuerdas #8..#9 (antes) [5+5]; cuerda #11 (10) = cuerdas #12..#13 (después) [5+5]; cuerda #27 (10) = cuerdas #28..#29 (después) [5+5]; cuerda #36 (15) = grupo G1016402 (#22..#25) [3+4+3+5]; cuerda #55 (10) = cuerdas #53..#54 (antes) [5+5]; cuerda #56 (10) = cuerdas #57..#58 (después) [5+5] ...
- **D1b (Colgante = subsidiarias):** 0 coincidencias (18 colgantes evaluables con subsidiarias completas).
- **D2 (Subtotales y cierres repetidos):** G1016398 (#1..#5) = 12 = cuerda #84; G1016400 (#10..#15) = 40 = cuerda #170; G1016402 (#22..#25) = 15 = cuerda #36; Cuerdas grandes repetidas (top 10%): #140 y #141 y #175 y #177 = 47; Cuerdas grandes repetidas (top 10%): #139 y #176 y #395 = 46; Cuerdas grandes repetidas (top 10%): #32 y #37 y #38 y #245 = 43; Cuerdas grandes repetidas (top 10%): #390 y #391 y #392 y #393 y #394 = 42; Cuerdas grandes repetidas (top 10%): #170 y #381 = 40 ...
- **D4 (Unidad base ganadora `u* = 5`):** 137/220 (62.3%) cuerdas $\ge 5$ son múltiplos de 5 (múltiplos de 10: 75/159 = 47.2%; múltiplos de 40: 2/19 = 10.5%). Grupos completos múltiplos de 100: 0/7 (ninguno).
- **D5 (Seis categorías por color exacto, 2 tramos):** Mejor tramo en cuerdas **#301..#316** (16 cuerdas, grupos G1016417..G1016417), alternando `AB` y `MB`: `ABx3 · MBx1 · ABx6 · MBx1 · ABx4 · MBx1` · Valores: `AB[5,6,5] | MB[1] | AB[1,1,1,1,5,5] | MB[33] | AB[33,14,15,15] | MB[NULL]` · Calidad $Q = 2.06$ (bonus unidad=0.00 [u=0], proporción=0.5, frontera grupo=0.5).
- **D5 sensibilidad (Familia Ascher):** Mejor tramo en #148..#172 (`Bx4 · B:Ax2 · Bx2 · B:Ax2 · Bx14 · B:Ax1`, $Q = 2.32$).
- **D6 (Motivos de proporción y pares):** 2 motivos `a,b,a,b` (cuerdas #128..#131: (10, 5, 10, 5) [razón 2:1]; cuerdas #162..#165: (10, 20, 10, 20) [razón 2:1]) y 34 bloques de pares contiguos $\ge 10$ (#10..#11: 10×2 (1 par(es)); #26..#27: 10×2 (1 par(es)); #37..#38: 43×2 (1 par(es)); #55..#56: 10×2 (1 par(es)); #77..#80: 10×4 (2 par(es)); #81..#82: 20×2 (1 par(es))).
- **Qué falta y qué no se pudo evaluar:** 55 cuerdas sin valor (`NULL`, no imputadas como 0), 2 cuerdas sin color, 15/22 grupos OKR incompletos por contener algún `NULL`, y 3/21 colgantes con subsidiarias no evaluables en D1b por `NULL`. Detectores del perfil faltantes: `ninguno`.

## 4. Comparación entre el 5.º y el 6.º Candidato (Frontera de Corte)

- **5.º lugar (`QU0413` / `KH0428`):** $G = 1.9367$, $q_{\text{comb}} = 0.0004$, $p_{\text{Fisher}} = 2.01e-05$ (D2 $p=0.995$, D4 $p=0.001$, D5 $p=0.018$, D6 $p=0.001$).
- **6.º lugar (`QU0506` / `KH0521`):** $G = 1.9144$, $q_{\text{comb}} = 0.0004$, $p_{\text{Fisher}} = 2.39e-05$ (D2 $p=0.022$, D4 $p=0.001$, D5 $p=1.000$, D6 $p=0.001$).
- **Motivo de la separación ($\Delta G = 0.0223$):** `QU0413` supera a `QU0506` por combinar evidencia simultánea más fuerte en los detectores del perfil de QU1001 sin depender de un único rasgo aislado.

## 5. Comparación con los Top 5 de `try-1` y `try-2`

Mientras que `try-1` (reglas posicionales del motivo `[A][B](relleno)[c1][c2]`) y `try-2` (clustering + distancia de silueta, dominada por `cierre_grande`) buscan quipus **con la forma física** de QU1001, `try-7` evalúa si la ficha ejecuta **operaciones contables que superan a los modelos nulos N1 y N2**:

| Enfoque previo | `quipu_id` | Puesto en `try-7` | `G` en `try-7` | `q_combinado` | `D2_p` | `D4_p` (`u*`) | `D5_p` | `D6_p` | Diagnóstico contable en `try-7` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `try-1` | **QU0055** (`KH0056`) | #33/482 | 1.351 | 0.014 | 1.000 | 0.001 (5) | 0.011 | 0.360 | D4 signif. (p=0.001), D5 signif. (p=0.011) |
| `try-1` | **QU0226** (`KH0232`) | #390/482 | 0.016 | 1.000 | 0.866 | 1.000 (5) | 1.000 | 1.000 | Ningún detector del perfil alcanza p≤0.05 |
| `try-1` | **QU0298** (`KH0311`) | #215/482 | 0.575 | 0.498 | 0.005 | 1.000 (10) | 1.000 | 1.000 | D2 signif. (p=0.005) |
| `try-1` | **QU0458** (`KH0473`) | #76/482 | 1.102 | 0.048 | 0.372 | 0.001 (10) | 1.000 | 0.105 | D4 signif. (p=0.001) |
| `try-1` | **QU0219** (`KH0225`) | #18/482 | 1.574 | 0.004 | 0.169 | 0.001 (10) | 1.000 | 0.003 | D4 signif. (p=0.001), D6 signif. (p=0.003) |
| `try-2` | **QU0300** (`KH0313`) | #337/482 | 0.171 | 1.000 | 0.622 | 0.333 (5) | 1.000 | 1.000 | Ningún detector del perfil alcanza p≤0.05 |
| `try-2` | **QU0263** (`KH0270`) | #93/482 | 0.993 | 0.088 | 0.002 | 0.115 (5) | 1.000 | 0.463 | D2 signif. (p=0.002) |
| `try-2` | **QU0175** (`KH0180`) | #245/482 | 0.452 | 0.785 | 0.026 | 1.000 (5) | 0.597 | 1.000 | D2 signif. (p=0.026) |
| `try-2` | **QU0329** (`KH0343`) | #184/482 | 0.720 | 0.266 | 0.314 | 0.006 (5) | 0.698 | 1.000 | D4 signif. (p=0.006) |
| `try-2` | **QU0375** (`KH0391`) | #66/482 | 1.146 | 0.038 | 1.000 | 0.001 (10) | 1.000 | 0.026 | D4 signif. (p=0.001), D6 signif. (p=0.026) |

