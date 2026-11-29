# try-7 · Sensibilidad a la Redondez: Modelo Nulo N3 (*Jitter* Redondo)

> **Hipótesis de confusión por redondez:** En el corpus real, el detector **D4** muestra que el **46,4 % de las fichas evaluables** ($215/463$) están significativamente redondeadas a múltiplos de una unidad base $u^* \in \{5, 10, 20, 40, 50, 100\}$. El modelo nulo **N2** (*jitter* uniforme en $[\text{round}(0{,}8v), \text{round}(1{,}2v)]$) destruye al mismo tiempo la aritmética exacta y la redondez decimal. Para separar la verdadera contabilidad de las coincidencias por redondez, definimos el nulo **N3 (*jitter* redondo)**: cada múltiplo de $u^*$ se perturba como $v' = v + u^* \cdot k$ dentro de $[\text{round}(0{,}8v), \text{round}(1{,}2v)]$ (y las cuerdas no divisibles por $u^*$ caen a N2). N3 se aplica a **D1a, D2 y D7** (no a D4, pues D4 mide la redondez misma).

## 1. Tabla de Veredictos por Conclusión (N2 frente a N3)

| # | Conclusión evaluada | Resultado bajo N2 (*jitter* continuo) | Resultado bajo N3 (*jitter* redondo en $u^*$) | Veredicto |
| --- | --- | --- | --- | --- |
| **1** | **Exceso global de D1a (cuerdas suma)** | 23/490 (4.69%, p_binom=0.651) | 22/490 (4.49%, p_binom=7.266e-01) | **NO SOBREVIVE (ya era nulo en N2)** |
| **2** | **Exceso global de D2 (subtotales y cierres repetidos)** | 44/480 (9.17%, p_binom=1.02e-04, q≤0.10: 10) | N3: 23/480 (4.79%, p=6.12e-01, q≤0.10: 6) · Informativas: 16/385 (4.16%) · Bajo N1 (grupos): 39/480 (8.13%, p=0.0023, q≤0.05: 11) | **NO SOBREVIVE como aritmética exacta; SOBREVIVE como estructura de grupos bajo N1** |
| **3** | **D2 en el perfil de QU1001 (Huánuco)** | obs=2.0, p_N2=0.0040 (en perfil: ['D2', 'D4', 'D5', 'D6']) | obs=2.0, p_N3=0.0140, frac_deg=0.46 (en perfil: ['D2', 'D4', 'D5', 'D6']) | **SOBREVIVE** |
| **4** | **D2 en el Top 5 y estabilidad del Top 5** | 4/5 candidatos con D2 p_N2≤0.05; Top 5 = ['QU0184', 'QU0450', 'QU0125', 'QU0485', 'QU0413'] | 2/5 con D2 p_N3≤0.05 (0/5 con q_N3≤0.10); solapamiento 3/5 con Top 5 G_N3 ['QU0413', 'QU0163', 'QU0125', 'QU0501', 'QU0485'] | **DEBILITADA** |
| **5** | **Red D7 de enlaces entre fichas (q <= 0,05)** | N2 (R=20): 149 pares (65 con λ_N2=0) · N2 suavizado (R=100): 66 pares | N3: 28 pares (32 nodos; 14 con B=QU0168) · N2∩N3: 27 · N3 val. distintos: 13 (11 trigramas, 2 sumas) | **DEBILITADA** |
| **6** | **Enriquecimiento por procedencia en D7** | N2: 17/74 (fold=2.54×, p=0.0121) · N2 suav.: 11/38 (fold=3.21×, p=0.0080) | N3: 7/14 (fold=5.54×, p=0.0011) · Val. distintos: 5/7 (fold=7.90×, p=0.0003) | **SOBREVIVE** |
| **7** | **Enriquecimiento por museo en D7 (total y sin Berlín)** | Total: 41/136 (fold=3.14×, p=0.0003) · Sin Berlín: 3/27 (fold=2.21×, p=0.1570) | Total N3: 11/23 (fold=4.97×, p=0.0002) · Sin Berlín N3: 3/5 (fold=12.59×, p=0.0011) | **SOBREVIVE (con y sin Berlín)** |
| **8** | **Control positivo Puruchuco/Huaquerones (23 quipus QU0284..QU0306)** | 6 controles publicados: 2 pares con enlace, 1/5 relaciones publicadas · Complejo (23 quipus): 20 pares ordenados (19 no ord.), 3/20 con p_N2≤0.05 | Complejo (23 quipus): 2/20 mantienen p_N3≤0.05 nominal (0/20 con q_BH_N3≤0.05) | **NO SOBREVIVE (a nivel global FDR; vínculos locales débiles)** |

## 2. Perfil de la Referencia `QU1001` (Huánuco) bajo N3

- Unidad ganadora de `QU1001` en D4: **`u* = 40`** · `frac_n3_degenerada` $= 0.4615$ (12/26 cuerdas con $k \in \{0\}$, correspondientes a las diez cuerdas de valor 40 y las dos de valor 120).
- **D1a en `QU1001`:** `obs = 1`, $p_{\text{N2}} = 0.7050$, $p_{\text{N1}} = 0.7050$, **$p_{\text{N3}} = 0.6450$** (no significativo).
- **D2 en `QU1001`:** `obs = 2` ($G_1 = G_3 = 800$ y cierre `#25 = #26 = 500`), $p_{\text{N2}} = 0.0040$, $p_{\text{N1}} = 0.2770$, **$p_{\text{N3}} = 0.0140$** ($\le 0{,}05 \implies$ **D2 sigue en el perfil del género bajo N3: `['D2', 'D4', 'D5', 'D6']`**).
  - *Por qué sobrevive D2 en QU1001 bajo N3:* En $G_1$ (`400 + 400`), ambas cuerdas son múltiplos de $u^*=40$ con $k \in \{-2,-1,0,1,2\}$, por lo que la suma de $G_1$ varía entre $640$ y $960$ en pasos de $40$; en $G_3$ (`120+60+120+60+400+40`), las dos cuerdas de `60` no son múltiplos de $40$ y caen a N2, haciendo que $G_1 = G_3$ ocurra rara vez. Además, las dos cuerdas de cierre (`500` y `500`) tampoco son múltiplos de $40$ ($500 = 12 \times 40 + 20$) y caen a N2 en $[400..600]$.

## 3. Test Global por Detector (D1a y D2) bajo N2 frente a N3

- **Límite honesto de N3 (`frac_n3_degenerada`):** En las 587 fichas del corpus, la media de `frac_n3_degenerada` es **0.290** (mediana **0.242**). Un total de **106/587 fichas (18.1%)** tienen `frac_n3_degenerada > 0,5` (*N3 poco informativo*, porque $u^*$ es grande respecto a valores pequeños $v < 5u^*$, donde el único múltiplo de $u^*$ dentro de $\pm 20\,\%$ es el propio $v$).

| Detector y variante de nulo | Fichas eval. | Fichas con $p \le 0{,}05$ | Tasa $p \le 0{,}05$ (vs 5%) | $p_{\text{binomial}}$ global | Fichas con $q \le 0{,}05$ | Fichas con $q \le 0{,}10$ |
| --- | --- | --- | --- | --- | --- | --- |
| D1a bajo $p = \max(p_{\text{N1}}, p_{\text{N2}})$ (reportado) | 490 | 23 | **4.69%** | `6.511e-01` | 0 | 7 |
| D1a bajo $p_{\text{N1}}$ (permutación) | 490 | 46 | **9.39%** | `4.104e-05` | 0 | 13 |
| D1a bajo $p_{\text{N3}}$ (*jitter* redondo) | 490 | 22 | **4.49%** | `7.266e-01` | 0 | 8 |
| D1a bajo $p_{\text{N3}}$ (solo fichas con `frac_deg <= 0,5`) | 415 | 21 | **5.06%** | `5.089e-01` | 0 | 8 |
| D2 bajo $p_{\text{N2}}$ (*jitter* continuo) | 480 | 44 | **9.17%** | `1.021e-04` | 0 | 10 |
| D2 bajo $p_{\text{N1}}$ (permutación, solo grupos) | 480 | 39 | **8.13%** | `2.316e-03` | 11 | 17 |
| D2 bajo $p_{\text{N3}}$ (*jitter* redondo) | 480 | 23 | **4.79%** | `6.123e-01` | 0 | 6 |
| D2 bajo $p_{\text{N3}}$ (solo fichas con `frac_deg <= 0,5`) | 385 | 16 | **4.16%** | `8.077e-01` | 0 | 0 |

## 4. Control Negativo Redondo (587 Pseudo-Fichas N3)

Generamos una pseudo-ficha N3 por cada ficha real (conservando longitud, `NULL`, grupos, colores y redondez en $u^*$, pero reemplazando cada valor por una extracción de N3) y la evaluamos con el pipeline completo:

- **D1a en pseudo-fichas redondas:** Evaluado con $p = \max(p_{\text{N1}}, p_{\text{N2}})$ marca **10/493 (2.03%)** (y con $p_{\text{N2}}$ puro sin N1 marca **22/493 = 4.46%**, $p_{\text{binom}} = 7.37e-01$).
- **D2 en pseudo-fichas redondas:** Evaluado con $p_{\text{N2}}$ normal marca **13/480 (2.71%)** en todas las pseudo-fichas ($p_{\text{binom}} = 9.95e-01$), y **5/385 (1.30%)** en las pseudo-fichas informativas (`frac_deg <= 0,5`). Evaluado con $p_{\text{N3}}$ cae a **4/480 (0.83%)**.
- **Distribución de $G$ en las 482 pseudo-fichas redondas evaluables:** media $= 0.553$, mediana $= 0.575$, $P_{90} = 1.034$, $P_{95} = 1.187$, $P_{99} = 1.419$, máx $= 1.956$ (y para $G_{\text{N3}}$: media $= 0.531$, $P_{95} = 1.151$, $P_{99} = 1.345$, máx $= 1.680$).

## 5. Comparación del Top 5 bajo $G$ (N2) frente a $G_{\text{N3}}$ (N3)

- **Solapamiento entre Top 5 ($G$) y Top 5 ($G_{\text{N3}}$):** **3/5 quipus coinciden** (`['QU0125', 'QU0485', 'QU0413']`).
- **Lectura honesta de D2 a nivel de ficha y del Top 5 $G_{\text{N3}}$:** A nivel de ficha **no hay evidencia aritmética de D2 tras N3 y corrección BH en ninguna ficha del corpus** (tasa global con $p_{\text{N3}} \le 0{,}05$: **23/480 = 4.79%**, exactamente el $5\,\%$ esperado por azar $\approx 24/480$, con $0$ fichas con $q_{\text{BH,N3}} \le 0{,}05$ y $0$ en las fichas con N3 informativo a $q \le 0{,}10$). En `QU0485` ($p_{\text{N3}}=0{,}0140$, $q_{\text{BH,N3}}=0{,}4200$) y `QU0125` ($p_{\text{N3}}=0{,}0400$, $q_{\text{BH,N3}}=0{,}8348$), esos dos $p$-valores son nominales y compatibles con azar tras controlar multiplicidad. Por consiguiente, el **Top 5 bajo $G_{\text{N3}}$ (`QU0413`, `QU0163`, `QU0125`, `QU0501`, `QU0485`) es un ranking por D4 (redondez) + D5 (alternancia de color) + D6 (pares contiguos), no por aritmética exacta**; es más defendible que la lista N2 porque no depende de D2 inflado por redondez, pero su contenido contable aritmético es débil.

### 5.1. Candidatos del Top 5 original ($G$ bajo N2) evaluados bajo N3 y Control Redondo

| Puesto N2 | `quipu_id` (`okr_id`) | `u*` | `frac_n3_deg` | `D2_p` (N2) | `D2_p_N3` (`D2_q_N3`) | `G` (N2) | `q_emp_redondo` ($G$) | `G_N3` | Puesto en $G_{\text{N3}}$ | `q_emp_redondo` ($G_{\text{N3}}$) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **#1** | **QU0184** (`KH0189`) | 100 | 0.129 | 0.0010 | **0.4350** (1.0000) | 2.2500 | **0.0000** | **1.5904** | #13 | 0.0041 |
| **#2** | **QU0450** (`KH0465`) | 10 | 0.659 | 0.0010 | **0.9470** (1.0000) | 2.0753 | **0.0000** | **1.3312** | #33 | 0.0145 |
| **#3** | **QU0125** (`KH0128`) | 10 | 0.248 | 0.0120 | **0.0400** (0.8348) | 1.9802 | **0.0000** | **1.8495** | #3 | 0.0000 |
| **#4** | **QU0485** (`KH0500`) | 10 | 0.324 | 0.0030 | **0.0140** (0.4200) | 1.9526 | **0.0021** | **1.7853** | #5 | 0.0000 |
| **#5** | **QU0413** (`KH0428`) | 5 | 0.638 | 0.9950 | **0.7370** (1.0000) | 1.9367 | **0.0021** | **1.9693** | #1 | 0.0000 |

### 5.2. Top 5 bajo $G_{\text{N3}}$ (N3)

| Puesto N3 | `quipu_id` (`okr_id`) | Procedencia | `u*` | `frac_n3_deg` | `D2_p_N3` (`D2_q_N3`) | `D4_p` | `D5_p` | `D6_p` | `G_N3` | Puesto en N2 | `q_emp_redondo` ($G_{\text{N3}}$) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **#1** | **QU0413** (`KH0428`) | Huaca Perez, Lima (a.k.a Hda. Infantas and Tambo Inca) | 5 | 0.638 | 0.7370 (1.0000) | 0.0010 | 0.0180 | 0.0010 | **1.9693** | #5 | **0.0000** |
| **#2** | **QU0163** (`KH0167`) | Pachacamac | 5 | 0.611 | 0.0840 (1.0000) | 0.0680 | 0.0010 | 0.0060 | **1.8663** | #9 | **0.0000** |
| **#3** | **QU0125** (`KH0128`) | Between Ica and Pisco | 10 | 0.248 | 0.0400 (0.8348) | 0.0010 | 1.0000 | 0.0010 | **1.8495** | #3 | **0.0000** |
| **#4** | **QU0501** (`KH0516`) | Incahuasi | 20 | 0.129 | 0.5300 (1.0000) | 0.0030 | 0.0020 | 0.0210 | **1.7938** | #10 | **0.0000** |
| **#5** | **QU0485** (`KH0500`) | Incahuasi | 10 | 0.324 | 0.0140 (0.4200) | 0.0010 | 0.0150 | 0.3440 | **1.7853** | #4 | **0.0000** |

## 6. Red D7 y Enriquecimiento por Procedencia y Museo (N2, N2 Suavizado y N3)

- **Diagnóstico de $\hat{\lambda}_{\text{N2}} = 0$ y descomposición de la caída $149 \to 28$:** De los **149 pares significativos bajo N2**, **65 pares (43.6%)** tienen $\hat{\lambda}_{\text{N2}} = 0$ exacto en $R = 20$ réplicas, dependiendo del prior analítico y del piso $10^{-4}$. Al evaluar N2 con el mismo estimador suavizado y presupuesto que N3 ($R = 100$, $\lambda_{\text{N2,suav}} = (\text{hits}+1)/(100+1)$), la red pasa de **149 a 66 pares significativos** (efecto de resolución de $\lambda$), y al pasar de `N2_suavizado` a `N3` cae de **66 a 28 pares** (efecto puro de la redondez compartida).
- **Anatomía de los 28 pares N3 y de los 13 pares con valores distintos:** (i) De los 28 pares significativos bajo N3, **14 tienen $B = \text{QU0168}$** (un nodo central con 9 grupos de suma 70 y otros subtotales repetidos cuya multiplicidad infla `enlaces_suma_grupo`) y desaparecen al exigir valores distintos. (ii) De los **13 pares significativos bajo N3 con valores distintos**, **11 pares ordenados son secuencias compartidas de trigramas** (10 a 22 trigramas idénticos, p. ej. `QU0094` París vs `QU0571` Lima $= 22$; `QU0048` Lima vs `QU0346` Gotemburgo $= 10$; `QU0137` vs `QU0468` Pachacamac $= 10$) y solo **2 pares ordenados (`QU0487 -> QU0502` y `QU0499 -> QU0502`, ambos de Incahuasi)** son sumas de grupo que igualan cuerdas de otra ficha. (iii) Las secuencias largas idénticas son compatibles con **quipus gemelos, copias o registros duplicados del catálogo**; por tanto, representan **relaciones numéricas exactas entre fichas, robustas a la redondez, cuya interpretación (contabilidad, copia o duplicado de catálogo) queda abierta**. (iv) El enriquecimiento por procedencia bajo N3 se apoya en **14 aristas con etiqueta (7 del mismo sitio; y 5/7 con valores distintos)**.

| Red evaluada ($q \le 0{,}05$) | Pares signif. | Nodos | Comp. | Procedencia: obs/aristas (azar) | Fold proc. ($p_{\text{perm}}$) | Museo total: obs/aristas (azar) | Fold museo ($p_{\text{perm}}$) | Museo SIN Berlín: obs/aristas (azar) | Fold sin Berlín ($p_{\text{perm}}$) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **Red N2 original ($R=20$, piso $10^{-4}$)** | **149** | 122 | 14 | 17/74 (6.71) | **2.54×** (`0.0121`) | 41/136 (13.05) | **3.14×** (`0.0003`) | 3/27 (1.36) | **2.21×** (`0.1570`) |
| **Red N2 suavizado ($R=100$, $(\text{hits}+1)/101$)** | **66** | 62 | 11 | 11/38 (3.43) | **3.21×** (`0.0080`) | 27/58 (5.54) | **4.87×** (`0.0001`) | 4/9 (0.44) | **9.15×** (`0.0008`) |
| **Red N3 (*jitter* redondo, $R=100$)** | **28** | 32 | 9 | 7/14 (1.26) | **5.54×** (`0.0011`) | 11/23 (2.21) | **4.97×** (`0.0002`) | 3/5 (0.24) | **12.59×** (`0.0011`) |
| **Intersección N2 $\cap$ N3** | **27** | 30 | 8 | 7/14 (1.26) | **5.54×** (`0.0011`) | 10/22 (2.12) | **4.72×** (`0.0012`) | 2/4 (0.19) | **10.39×** (`0.0148`) |
| **Red N3 (valores distintos)** | **13** | 15 | 7 | 5/7 (0.63) | **7.90×** (`0.0003`) | 6/8 (0.77) | **7.79×** (`0.0002`) | 2/4 (0.19) | **10.39×** (`0.0148`) |

- **Control positivo Puruchuco/Huaquerones (23 quipus `QU0284..QU0306`):** Se observan **20 pares ordenados (19 pares no ordenados)** con al menos un enlace. De ellos, **3/20** tenían $p_{\text{N2}} \le 0{,}05$ y **2/20** mantienen $p_{\text{N3}} \le 0{,}05$ (p-valores nominales sobre 20 pruebas, donde $\approx 1$ se espera por puro azar; **0/20** con $q_{\text{BH,N3}} \le 0{,}05$). Nota: `QU0290` (`KH0303`) y `QU0291` (`KH0304`) son **casi gemelos** y comparten casi toda una secuencia cuerda a cuerda (órdenes 17–19: `19, 4, 3`; 21–27: `22, 3, 9, 2, 156, 13, 12`; 29–30: `2904, 133`; 32: `40`), pero el detector D7 solo contabilizó el trigrama `(156, 13, 12)` porque exige que los 3 valores del trigrama sean $\ge 10$.

## 7. Verificación de Ronda 3: Tres Análisis Aditivos (A, B y C)

### 7.1. Análisis A · D2 bajo N1 (estructura de asignación a grupos vs redondez)

El nulo **N1** conserva el multiconjunto exacto de valores de la ficha (y por tanto toda su redondez) y baraja qué cuerda cae en qué grupo OKR (el término de pares en el top 10 % es invariante bajo N1). Para verificar si el exceso global de `D2_p_N1` depende o no de la redondez, particionamos las 480 fichas evaluables en D2:

| Subconjunto de fichas evaluables en D2 | Fichas eval. | Fichas con $p_{\text{N1}} \le 0{,}05$ | Tasa $p_{\text{N1}} \le 0{,}05$ | $p_{\text{binomial}}$ (vs 5%) | Fichas con $q_{\text{N1,global}} \le 0{,}05$ ($\le 0{,}10$) |
| --- | --- | --- | --- | --- | --- |
| **Total evaluables en D2** | 480 | 39 | **8.13%** | `0.0023` | 11 (17) |
| **Fichas redondas (`D4_p <= 0,05`)** | 206 | 17 | **8.25%** | `0.0305` | 4 (6) |
| **Fichas no redondas (`D4_p > 0,05` o D4 no eval.)** | 274 | 22 | **8.03%** | `0.0206` | 7 (11) |
| **N3 informativo (`frac_n3_degenerada <= 0,5`)** | 385 | 30 | **7.79%** | `0.0118` | 10 (15) |
| **N3 poco informativo (`frac_n3_degenerada > 0,5`)** | 95 | 9 | **9.47%** | `0.0484` | 1 (2) |

- **Lectura honesta:** La tasa de `D2_p_N1 <= 0,05` es prácticamente idéntica en fichas redondas y no redondas. Esto es consistente con que el exceso bajo N1 refleja **estructura de asignación de cuerdas a grupos OKR** (p. ej. grupos que repiten la misma composición o valores ordenados por grupo) y **no depende de la redondez**; pero tampoco demuestra aritmética exacta de suma, ya que N3 (que conserva las posiciones y perturba los múltiplos de $u^*$) no distingue las sumas de grupo de la redondez.

### 7.2. Análisis B · D7 con N2 suavizado ($R = 100$, $\lambda = (\text{hits}+1)/101$) frente a N3

- **Separación entre resolución de $\lambda$ y redondez:** Con N2 original ($R=20$, piso $10^{-4}$) hay **149 pares significativos** (65 de ellos con $\hat{\lambda}_{\text{N2}} = 0$). Al usar el estimador suavizado con $R=100$ réplicas bajo N2 (`N2_suavizado`), quedan **66 pares significativos** (caída de **83 pares** atribuible a la resolución de $\lambda$ y eliminación de ceros). Al cambiar de `N2_suavizado` a `N3` con el mismo $R=100$ y el mismo suavizado, los pares bajan de **66 a 28** (caída adicional de **38 pares** atribuible específicamente a la redondez compartida).

### 7.3. Análisis C · Existencia de ventana D5 (6 series alternantes) bajo N1 vs barajado de rachas

- En las **516 fichas** con $\ge 8$ cuerdas de color conocido, se observan **96 fichas (18.60%)** con $\ge 1$ ventana de 6 series alternantes `X Y X Y X Y` ($\ge 8$ cuerdas).
- **Nulo A (barajando cuerdas individuales, N1, 300 réplicas del corpus):** se esperan **139.7 $\pm$ 5.9 fichas (27.07%)**, porque barajar cuerdas rompe las rachas monocromas largas y crea más alternancias cortas.
- **Nulo B (barajando las rachas completas de color de cada ficha conservando sus longitudes, 300 réplicas):** se esperan **58.3 $\pm$ 4.9 fichas (11.30%)** (observado: 96 vs $\approx 58.3$, razón **1.65×**, $p = 0.0033$).
- **Conclusión metodológica sobre D5 y el control negativo redondo:** La mera existencia de una ventana de 6 series alternantes **no supera al barajado de cuerdas N1** (96 observadas frente a $\approx 139$ esperadas bajo N1) y supera de forma real pero moderada al barajado de rachas (96 frente a $\approx 58$). Lo que produce el exceso global de D5 en el test del detector ($39/516 = 7{,}56\,\%$ con $p_{\text{N1}} \le 0{,}05$ en la calidad $Q$) son **los bonus de calidad $Q$** (múltiplos de unidad común, motivos de proporción o pares contiguos y alineación con fronteras de grupo OKR). Asimismo, dado que el **control negativo redondo (pseudo-fichas N3)** conserva intactos los colores y las fronteras de grupo de cada ficha real, **no calibra D5 ni D6** (solo calibra D1a, D2 y D4).

