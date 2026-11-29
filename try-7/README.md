# try-7 · Contabilidad jerárquica: buscar la lógica del género, no su silueta

> Este intento se desarrolló como `try-4/` en el repo anterior del equipo y se renombró a `try-7/` al migrar a este repo, porque aquí `try-4/` ya es otro intento (TDA). `SPEC.md`, `VERIFICACION.md` y `logs/` conservan las rutas antiguas, y los títulos de las figuras PNG de `out/` dirán «try-4» hasta que se vuelva a correr el script.

Enfoque experimental para la **Hackatón Global del Quipu 2026** (*"Descifrando el Quipu"*). En lugar de buscar quipus que tengan la **silueta física** de la ficha reconstruida de Huánuco (`QU1001`: 26 cuerdas en 7 grupos con dos bloques y dos cierres de 500, enfoque que ya cubren `try-1` y `try-2`), este módulo busca quipus arqueológicos del corpus **Open Quipu (edición Medium)** que ejecuten **las mismas operaciones contables** que un quipu administrativo de planificación, y evalúa estadísticamente si dichas operaciones superan a tres modelos nulos complementarios: **N1 (permutación posicional)**, **N2 (*jitter* continuo $\pm 20\,\%$)** y **N3 (*jitter* redondo sobre la unidad base $u^*$ de cada ficha)**.

---

## 1. Preguntas guía declaradas

- **Pregunta principal — Pregunta 3 (Evidencia) + Pregunta 1 (Patrones):** ¿Cómo evaluar mediante modelos nulos específicos (permutación posicional N1, *jitter* aritmético continuo N2 y *jitter* redondo N3) qué operaciones del modelo etnohistórico de Huánuco superan genuinamente al azar en el corpus y cuáles se explican como artefactos de la redondez decimal/centesimal de las fichas?
- **Pregunta secundaria — Pregunta 2 (Cinco quipus):** ¿Cuáles son los **5 quipus** del corpus que mejor representan el perfil funcional del modelo (bajo $G$ en N2 y bajo $G_{\text{N3}}$ en N3) y cuál es el alcance real de su evidencia?

---

## 2. Hipótesis: función frente a forma

El modelo etnohistórico de Huánuco (`QU1001`, visita colonial a los chupachos de 1549) representa un **quipu administrativo de planificación estatal y local**:
1. **Reparto jerárquico y subtotales repetidos:** un presupuesto laboral ($4\,\text{waranqas} = 4.000$ tributarios nominales; en la ficha, $2.000$ estatales y $1.880$ locales) organizado en grupos cuyos subtotales se repiten exactamente ($G_1 = G_3 = 800$) y se cierran con cuerdas simétricas ($G_6 = G_7 = 500$).
2. **Unidad base y redondeo decimal/centesimal:** uso de una unidad base $u^* = 40$ (el $1\,\%$ de $4.000$) y múltiplos de $10, 20, 40, 100$ y $1.000$ (*waranqa*).
3. **Seis categorías locales codificadas por alternancia cromática:** verificamos con nuestro código que el bloque local de `QU1001` (cuerdas `#7..#21`, grupos $G_3$ y $G_4$) forma **6 series contiguas de color que alternan entre `AB` (marrón claro) y `W` (blanco)**:
   $$\text{AB}\times 4\;(\#7..10) \;\cdot\; \text{W}\times 2\;(\#11..12) \;\cdot\; \text{AB}\times 1\;(\#13) \;\cdot\; \text{W}\times 4\;(\#14..17) \;\cdot\; \text{AB}\times 1\;(\#18) \;\cdot\; \text{W}\times 3\;(\#19..21)$$
   Estas 6 series cromáticas corresponden una a una con las **6 categorías tributarias locales** de la diapositiva 5 de Alejo Rojas (*1: Extractores, 2: Tejedores, 3: Pastores, 4: Productores, 5: Cazadores, 6: Artesanos*), tratando el color estrictamente como **código estructural de agrupamiento** y nunca como significado semántico.
4. **Motivos de proporción y pares contiguos:** aparición de proporciones exactas `a, b, a, b` en razón $2:1$ (`120, 60, 120, 60` en `#7..#10`) y pares contiguos repetidos (`400/400`, `150/150`, `200/200`, `40/40`, `500/500`).

---

## 3. Los 8 detectores y qué modelo nulo determina su $p$-valor

Respetando la regla obligatoria **`NULL ≠ 0`** (un valor ausente o `no_knots` jamás se imputa como cero; toda suma que toca un `NULL` se marca como **no evaluable**), implementamos 8 detectores:

| Detector | Qué operación contable busca | Nulo que determina `p` base (`perfiles.csv`) | Nulo de sensibilidad a la redondez (`N3`) |
| --- | --- | --- | --- |
| **D1a · Cuerdas suma** | Cuerdas con valor $\ge 10$ exactamente iguales a la suma de un tramo contiguo de $2..30$ cuerdas inmediatamente antes o después, o a la suma de otro grupo OKR completo (*sum cords* de Ascher). | **`D1a_p = max(N1, N2)`** (debe superar tanto la permutación posicional N1 como el *jitter* continuo N2; `D1a_p_N1` se reporta aparte). | **`D1a_p_N3 = N3`**: *jitter* redondo $v' = v + u^* k$ en $[\text{round}(0{,}8v), \text{round}(1{,}2v)]$ para múltiplos de $u^*$ (y N2 si $u^* \nmid v$). |
| **D1b · Colgante = Subsidiarias** | Cuerdas colgantes (nivel 1) cuyo valor coincide exactamente con la suma de sus subsidiarias directas (nivel 2), cuando padre e hijas tienen valor conocido. ⚠️ *Advertencia metodológica:* el detector evalúa todo colgante con $\ge 1$ subsidiaria de nivel 2 completa, por lo que incluye igualdades triviales de **1 solo sumando** (p. ej. en `QU0125`, `colgante #289 (10) = su única subsidiaria [10]`, $p_{\text{N2}} = 0{,}450$). | **`D1b_p = N2`** (*jitter* continuo $\pm 20\,\%$ en colgantes y subsidiarias). | No aplica (ya tiene tasa global $< 5\,\%$ bajo N2). |
| **D2 · Subtotales y cierres repetidos** | Sumas de grupos completos ($\ge 2$ cuerdas) que se repiten entre sí ($G_a = G_b$), o que igualan el valor de una cuerda individual en otro grupo, más valores distintos repetidos ($\ge 10$, máx. 3) en el decil superior (top $10\,\%$) de la ficha. | **`D2_p = N2`** (*jitter* continuo $\pm 20\,\%$). Nota: `D2_p_N1` se calcula y reporta en `perfiles.csv`; como N1 conserva intacto el multiconjunto de valores (y los pares del top $10\,\%$ son invariantes bajo N1), `D2_p_N1` mide específicamente la **estructura de asignación de cuerdas a grupos OKR** (ver §5.3.2). | **`D2_p_N3 = N3`** (*jitter* redondo sobre la grilla $u^*$ de la ficha real). |
| **D3 · Partición dual sin orden** | Existencia de dos subconjuntos disjuntos de grupos completos cuyas sumas difieran en $\le 6\,\%$ (como $2.000$ frente a $1.880$ en `QU1001`) y cubran $\ge 80\,\%$ del total conocido, resuelto con programación dinámica de *subset-sum*. Tiene peso bajo ($0{,}25$) por ser el detector más débil cuando hay muchos grupos. | **`D3_p = N2`** (*jitter* continuo $\pm 20\,\%$). | No aplica (ya es no significativo bajo N2). |
| **D4 · Unidad base y redondeo** | Para $u \in \{5, 10, 20, 40, 50, 100\}$, exceso estandarizado de múltiplos de $u$ (cuando al menos el $25\,\%$ de las cuerdas están en la escala $\ge u$) y exceso de sumas de grupo múltiplos de $100$ y $1.000$ (*waranqas*). Guarda la unidad ganadora `u*`. | **`D4_p = N2`** (*jitter* continuo $\pm 20\,\%$). | **No aplica a D4:** D4 es el detector de redondez mismo; su unidad ganadora $u^*$ define el paso de la grilla de N3. |
| **D5 · Seis categorías cromáticas** | Ventanas contiguas de $\ge 8$ cuerdas con color conocido que formen **6 series consecutivas alternando entre 2 códigos de color (`X Y X Y X Y`)**. Nota: evalúa cualquier ventana de 6 series alternantes dentro de una alternancia más larga (no prohíbe una 7.ª serie adyacente; la propia `QU1001` tiene 7 series alternas `W-AB-W-AB-W-AB-W` en `#5..#21`, de las cuales `#7..#21` maximiza la calidad $Q$ al coincidir con las fronteras de $G_3$ y $G_4$). Se repite por familia Ascher (`okr_ascher_color_dc`). | **`D5_p = N1`** (permutación de tuplas `(valor, color)` con fronteras de grupo OKR fijas). Ver en §5.3.3 la comparación entre N1 (barajado de cuerdas) y el barajado de rachas completas de color. | Sin cambio (depende del orden y las fronteras de grupo bajo N1). |
| **D6 · Proporciones y pares** | Motivos contiguos `a, b, a, b` con razón exacta $2:1, 3:1$ o $10:1$ (peso 2) y pares contiguos iguales `a, a` con $a \ge 10$ no solapados (peso 1). | **`D6_p = N1`** (permutación posicional). | Sin cambio (depende de la contigüidad posicional bajo N1). |
| **D7 · Enlaces entre fichas** | Para cada par ordenado de fichas $(A, B)$, cuenta las sumas de grupos completos (y total completo) de $B$ que coinciden con alguna cuerda $\ge 20$ de $A$, más los trigramas exactos de $\ge 3$ valores consecutivos ($\ge 10$) compartidos. | **`p_poisson = N2`**: $\lambda_{\text{comb}} = \max\left(\frac{R \hat{\lambda}_{\text{N2}} + \lambda_{\text{analítico}}}{R+1}, 10^{-4}\right)$ con $R=20$ réplicas N2 de $B$, más BH sobre los $222.749$ pares evaluados. Se reporta además **`N2_suavizado`** ($R=100$, $\lambda = (\text{hits}+1)/101$) para aislar el efecto de resolución de $\lambda$. | **`p_poisson_n3 = N3`**: $R_{\text{N3}}=100$ réplicas N3 de $B$ con suavizado aditivo $\lambda_{\text{N3}} = \frac{\text{hits}+1}{R_{\text{N3}}+1}$ (nunca 0), más versión deduplicada por **valores distintos**. |

### Nota sobre ajustes de pre-registro (v1 → v2) y rondas 2–3 (N3 y controles adicionales)
1. **Ajuste de escala v2 (en D2, D4 y D5):** En la primera exploración `--quick`, observamos que fichas con decenas de cuerdas de valor `1` o `2` y solo 4 cuerdas iguales a `70` (como `QU0393`) inflaban D4, D5(a) y el top $10\,\%$ de D2. Se fijó que: (i) en D4, la unidad $u^*$ debe cubrir al menos el $25\,\%$ de los valores conocidos (mínimo 5 en fichas con $\ge 12$ valores); (ii) en D5(a), el bono de unidad se divide entre la longitud total $L$ del tramo (exigiendo $\ge 50\,\%$ de valores conocidos $\ge u$); (iii) en D2, cada valor distinto repetido en el top $10\,\%$ suma $+1$ par (tope de 3).
2. **Rondas 2 y 3 — Sensibilidad a la redondez (N3) y descomposición de N1/N2/D5:** Se añadieron el nulo redondo N3 y los tres análisis de verificación de Ronda 3 (partición de `D2_p_N1` por redondez, `N2_suavizado` en D7 y barajado de rachas en D5) con estados PRNG completamente separados, verificando que todos los resultados de `perfiles.csv` y `enlaces_entre_fichas.csv` se conservan **idénticos bit a bit**.

---

## 4. Cómo reproducir los resultados

Desde la raíz del repositorio, usando únicamente `.venv/bin/python` (sin red ni instalaciones):

```bash
# Corrida rápida (B = 99, B_ctrl = 99, R_D7 = 5, R_D7_N3 = 20; ~31,9 segundos)
.venv/bin/python try-7/contabilidad.py --quick

# Corrida completa oficial (B = 999, B_ctrl = 199, R_D7 = 20, R_D7_N3 = 100; ~84,9 segundos)
.venv/bin/python try-7/contabilidad.py
```

### Archivos generados en `try-7/out/`
- [`perfiles.csv`](out/perfiles.csv): las 587 fichas con cuerdas de nivel 1 de Medium (excluyendo `QU1001`), con todas las columnas N1/N2 originales más `D1a_p_N1, D1a_p_N3, D1a_q_N3, D2_p_N1, D2_p_N3, D2_q_N3, frac_n3_degenerada, n3_poco_informativo, G_N3, rango_G_N3, q_empirico_redondo, q_empirico_redondo_N3`.
- [`sensibilidad_n3.md`](out/sensibilidad_n3.md): tabla de veredictos N2 vs N3, análisis de sensibilidad a la redondez y sección 7 con los tres análisis aditivos de la Ronda 3.
- [`top5.md`](out/top5.md): reporte detallado del Top 5, frontera entre el 5.º y el 6.º y comparación con `try-1` y `try-2`.
- [`relaciones_suma.csv`](out/relaciones_suma.csv), [`seis_categorias.csv`](out/seis_categorias.csv), [`enlaces_entre_fichas.csv`](out/enlaces_entre_fichas.csv) y [`resumen_corrida.json`](out/resumen_corrida.json) (incluyendo las claves `"sensibilidad_n3"` y `"verificacion_ronda3"`).
- Figuras: [`qq_pvalores.png`](out/qq_pvalores.png), [`detectores_nulo.png`](out/detectores_nulo.png), [`seis_categorias_top.png`](out/seis_categorias_top.png) y [`grafo_enlaces.png`](out/grafo_enlaces.png).

---

## 5. Resultados de la corrida completa (`B = 999`, `SEED = 2026`, `~84,9 s`)

### 5.1. Perfil del género en la referencia `QU1001` (Huánuco) bajo N2 y bajo N3

Evaluada con el mismo código que el corpus (`u* = 40`, `frac_n3_degenerada = 0,4615`, correspondiente a 12/26 cuerdas con $k \in \{0\}$: las 10 cuerdas de valor 40 y las 2 de valor 120), `QU1001` arroja:

| Detector | `obs` en `QU1001` | `n_eval` | `p` bajo N1/N2 | `p` bajo N3 | Resultado y lectura en `QU1001` |
| --- | --- | --- | --- | --- | --- |
| **D1a** | `1,000` | 26 | `0,7050` | `0,6450` | No significativo (una sola igualdad fortuita `#11 (400) = #12..#16`). |
| **D1b** | `0,000` | 2 | `1,0000` | `1,0000` | No significativo (`#3=150 ≠ 10` y `#4=150 ≠ 20`). |
| **D2** | `2,000` | 6 | **`0,0040`** | **`0,0140`** | **En perfil bajo N2 y N3:** subtotal repetido $G_1 = G_3 = 800$ y cierre `#25 = #26 = 500`. Sobrevive a N3 ($p_{\text{N3}}=0{,}014$) porque las cuerdas de `60` en $G_3$ y las de `500` en $G_6, G_7$ no son múltiplos de $u^*=40$. |
| **D3** | `1,770` | 7 | `0,9490` | `0,9490` | No significativo ($2.000$ vs $1.880$, pero con 7 grupos cualquier jitter produce particiones dentro del $\pm 6\,\%$). |
| **D4** | `4,732` | 26 | **`0,0010`** | *(define $u^*=40$)* | **En perfil:** unidad ganadora **`u* = 40`** ($18/26 = 69{,}2\,\%$ múltiplos de 40; $25/26 = 96{,}2\,\%$ múltiplos de 10; $5/7$ grupos múltiplos de 100). |
| **D5** | `3,860` | 26 | **`0,0010`** | *(usa N1)* | **En perfil:** cuerdas **`#7..#21`** ($15$ cuerdas, fronteras exactas de $G_3..G_4$), patrón **`ABx4 · Wx2 · ABx1 · Wx4 · ABx1 · Wx3`** ($Q = 3{,}86$). |
| **D6** | `10,000` | 25 | **`0,0020`** | *(usa N1)* | **En perfil:** motivo $2:1$ `(120, 60, 120, 60)` en `#7..#10` + 8 pares contiguos (`400/400`, `150/150`, `200/200`, `40/40`×4, `500/500`). |

> **Perfil del género resultante (§6.1):** **`['D2', 'D4', 'D5', 'D6']`** tanto bajo N2 como bajo N3.

### 5.2. Uso del corpus y test global por detector (N2, N3 y controles negativos)

De las **600 fichas** registradas en Medium (excluida `QU1001`), **587 fichas** tienen cuerdas de nivel 1 (y 18 entradas de inventario no tienen cuerdas de nivel 1). Aplicando el umbral pre-registrado (`< 8` cuerdas o `< 3` detectores del perfil evaluables), **482 fichas son evaluables** y **105 son no evaluables**.

| Detector | Fichas eval. | $p \le 0{,}05$ bajo N1/N2 | Tasa N1/N2 ($p_{\text{binomial}}$) | $q \le 0{,}05$ ($q \le 0{,}10$) N1/N2 | $p \le 0{,}05$ bajo **N3** | Tasa **N3** ($p_{\text{binomial}}$) | $q_{\text{N3}} \le 0{,}05$ ($q_{\text{N3}} \le 0{,}10$) | FPR Control Neg. i.i.d. (300 sint.) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **D1a** (Cuerdas suma) | 490 | 23 | `4,69 %` (`0,6511`) | **0** (7) | 22 | `4,49 %` (`0,7266`) | **0** (8) | `0,35 %` (1/289) |
| **D1b** (Colgante = subs.) | 349 | 13 | `3,72 %` (`0,8922`) | **0** (0) | — | — | — | `0,00 %` (0/171) |
| **D2** (Subtotales/cierres) | 480 | **44** | **`9,17 %` (`1,02e-04`)** | **0** (10) | **23** | **`4,79 %` (`0,6123`)** | **0** (6; **0** en info.) | `0,75 %` (2/265) |
| **D3** (Partición dual) | 187 | 6 | `3,21 %` (`0,9097`) | **0** (0) | — | — | — | `0,00 %` (0/22) |
| **D4** (Unidad base $u^*$) | 463 | **215** | **`46,44 %` (`1,65e-148`)** | **181** (210) | *(define $u^*$)* | — | — | `3,91 %` (11/281) |
| **D5** (6 series de color) | 516 | **39** | **`7,56 %` (`0,0076`)** | **0** (17) | *(usa N1)* | — | — | `0,33 %` (1/299) |
| **D6** (Proporciones/pares) | 521 | **54** | **`10,36 %` (`5,05e-07`)** | **15** (19) | *(usa N1)* | — | — | `1,77 %` (5/282) |

**Observaciones críticas a nivel de ficha y de control negativo:**
1. **Significancia individual tras Benjamini-Hochberg ($q \le 0{,}05$):** A nivel de ficha individual, tras corregir por pruebas múltiples con BH a $\alpha = 0{,}05$, **NINGUNA ficha ($0$) alcanza $q \le 0{,}05$ en D1a, D1b, D2, D3 ni D5** (solo **D4** con 181 fichas y **D6** con 15 fichas tienen $q \le 0{,}05$ individual). A nivel de ficha **no hay evidencia aritmética de D2 tras N3 y BH en ninguna ficha del corpus** ($0$ fichas con $q_{\text{BH,N3}} \le 0{,}05$, y $0$ con $q_{\text{BH,N3}} \le 0{,}10$ entre las 385 fichas con N3 informativo).
2. **El exceso global de D2 bajo N2 ($9{,}17\,\%$) NO sobrevive como aritmética exacta bajo N3 ($4{,}79\,\%$):** Bajo N2, D2 mostraba un exceso global de $44/480 = 9{,}17\,\%$ ($p = 1{,}02 \times 10^{-4}$). Sin embargo, al aplicar **N3** (manteniendo la redondez en múltiplos de $u^*$ de cada ficha), la tasa de $p_{\text{N3}} \le 0{,}05$ en D2 cae a **$23/480 = 4{,}79\,\%$ ($p_{\text{binomial}} = 0{,}6123$)** —exactamente el nivel de azar ($\approx 24$ fichas de $480$ esperadas sin ninguna contabilidad)—, y en las 385 fichas donde N3 es informativo (`frac_n3_degenerada <= 0,5`) cae a **$16/385 = 4{,}16\,\%$ ($p_{\text{binomial}} = 0{,}8077$)**. Esto es consistente con que el exceso global de subtotales y cierres repetidos frente a N2 proviene de la redondez decimal/centesimal de las fichas (mientras que bajo N1 sí sobrevive un exceso de estructura de asignación a grupos independiente de la redondez; ver §5.3.2).
3. **Qué prueba y qué NO prueba cada control negativo:**
   - Las 300 fichas sintéticas con cuerdas muestreadas i.i.d. del corpus y *jitter* N2 mantienen la FPR entre `0,00 %` y `3,91 %` (y sin *jitter* N2, D4 marca `59,43 %` —`fpr_d4_sin_jitter_marginal = 0.5943`— porque la divisibilidad por 10 es una propiedad marginal de las cuerdas del corpus), pero mezclar cuerdas i.i.d. destruye el $u^*$ propio de cada ficha.
   - El **control negativo redondo** (587 pseudo-fichas N3, una por cada ficha real) conserva la longitud, posiciones `NULL`, fronteras de grupo, colores y redondez $u^*$ de cada ficha. **Importante:** precisamente porque conserva intactos los colores y las fronteras de grupo de la ficha real, **el control negativo redondo NO calibra D5 ni D6 (solo calibra D1a, D2 y D4)**.

---

### 5.3. Sensibilidad a la redondez (N3) y los tres análisis de verificación de Ronda 3

#### 5.3.1. Tabla resumen de veredictos (N2 frente a N3)

En las 587 fichas del corpus, la media de `frac_n3_degenerada` (fracción de cuerdas conocidas donde el conjunto de desplazamientos posibles en la grilla $u^*$ dentro de $\pm 20\,\%$ es $k \in \{0\}$,es decir, valores múltiplos de $u^*$ con $v < 5u^*$) es **`0,2897`** (mediana **`0,2424`**), y **106 de 587 fichas (`18,06 %`)** tienen `frac_n3_degenerada > 0,5` (`n3_poco_informativo = True`).

| # | Conclusión evaluada | Bajo N2 (*jitter* continuo) | Bajo N3 (*jitter* redondo en $u^*$) y N1 | Veredicto |
| --- | --- | --- | --- | --- |
| **1** | **Exceso global de D1a (cuerdas suma)** | `23/490` (`4,69 %`, $p_{\text{binom}} = 0{,}6511$, $q \le 0{,}05$: 0) | `22/490` (`4,49 %`, $p_{\text{binom}} = 0{,}7266$, $q_{\text{N3}} \le 0{,}05$: 0) | **NO SOBREVIVE (ya era nulo en N2)** |
| **2** | **Exceso global de D2 (subtotales y cierres repetidos)** | `44/480` (**`9,17 %`**, $p_{\text{binom}} = 1{,}02 \times 10^{-4}$, $q \le 0{,}10$: 10) | **Bajo N3:** `23/480` (**`4,79 %`**, $p = 0{,}6123$, $q_{\text{N3}} \le 0{,}05$: 0) · Informativas (`frac_deg <= 0,5`): `16/385` (**`4,16 %`**, $p = 0{,}8077$, $q_{\text{N3}} \le 0{,}10$: 0) · **Bajo N1 (grupos):** `39/480` (**`8,13 %`**, $p = 0{,}0023$, $q_{\text{N1}} \le 0{,}05$: 11) | **NO SOBREVIVE como aritmética exacta; SOBREVIVE como estructura de grupos bajo N1** |
| **3** | **D2 en el perfil de `QU1001` (Huánuco)** | `obs = 2,0`, **$p_{\text{N2}} = 0{,}0040$** (perfil: `['D2','D4','D5','D6']`) | `obs = 2,0`, **$p_{\text{N3}} = 0{,}0140$**, `frac_deg = 0,4615` (perfil: `['D2','D4','D5','D6']`) | **SOBREVIVE** |
| **4** | **D2 en el Top 5 y estabilidad del Top 5** | 4/5 candidatos con `D2_p <= 0,05`; Top 5 N2 = `['QU0184', 'QU0450', 'QU0125', 'QU0485', 'QU0413']` | 2/5 del Top 5 N2 tienen `D2_p_N3 <= 0,05` nominal (`QU0125` $p_{\text{N3}}=0{,}040, q_{\text{N3}}=0{,}835$; `QU0485` $p_{\text{N3}}=0{,}014, q_{\text{N3}}=0{,}420$; **0/5 con $q_{\text{N3}} \le 0{,}10$**). Solapamiento **3/5** con Top 5 $G_{\text{N3}}$ = `['QU0413', 'QU0163', 'QU0125', 'QU0501', 'QU0485']` | **DEBILITADA** *(a nivel de ficha no hay evidencia aritmética de D2 tras N3 y BH; el Top 5 $G_{\text{N3}}$ es un ranking por D4+D5+D6)* |
| **5** | **Red D7 de enlaces entre fichas ($q \le 0{,}05$)** | **N2 ($R=20$): 149 pares** (65 con $\hat{\lambda}_{\text{N2}} = 0$), 122 nodos · **N2 suavizado ($R=100$): 66 pares**, 62 nodos | **Red N3 ($R=100$): 28 pares** (32 nodos; 14 con $B=\text{QU0168}$) · Intersección N2 $\cap$ N3: **27 pares** · **N3 valores distintos: 13 pares** (11 de trigramas, 2 de sumas de grupo) | **DEBILITADA** *(de $149 \to 28$: $-83$ pares por resolución de $\lambda$ y $-38$ por redondez; quedan 13 pares con valores distintos)* |
| **6** | **Enriquecimiento por procedencia en D7** *(sobre 14 aristas con etiqueta en N3: 7 del mismo sitio; y 5/7 con valores distintos)* | **N2:** `17/74` (`23,0 %` vs `6,71`, **fold $= 2{,}54\times$, $p = 0{,}0121$**) · **N2 suavizado:** `11/38` (`28,9 %` vs `3,43`, **fold $= 3{,}21\times$, $p = 0{,}0080$**) | **Red N3:** **`7/14` (`50,0 %` vs `1,26`, fold $= 5{,}54\times$, $p = 0{,}0011$)** · **N3 val. distintos:** **`5/7` (`71,4 %` vs `0,63`, fold $= 7{,}90\times$, $p = 0{,}0003$)** | **SOBREVIVE** *(se mantiene en N2 suavizado y en N3, apoyado en 14 aristas con etiqueta: 7 del mismo sitio y 5/7 con valores distintos)* |
| **7** | **Enriquecimiento por museo en D7 (total y sin Berlín)** | Total N2: `41/136` (**fold $= 3{,}14\times$, $p = 0{,}0003$**) · **Sin Berlín N2:** `3/27` (**fold $= 2{,}21\times$, $p = 0{,}1570$, NO signif.**) · Sin Berlín N2 suav.: `4/9` ($9{,}15\times, p=0{,}0008$) | Total N3: **`11/23` (fold $= 4{,}97\times$, $p = 0{,}0002$)** · **Sin Berlín N3:** `3/5` vs `0,24` (**fold $= 12{,}59\times$, $p = 0{,}0011$**) · Sin Berlín val. distintos: `2/4` ($10{,}39\times, p=0{,}0148$) | **DEBILITADA en N2 sin Berlín / SOBREVIVE en N3** *(fuera de Berlín se apoya en solo 4–5 aristas con etiqueta)* |
| **8** | **Control positivo Puruchuco/Huaquerones (23 quipus `QU0284..QU0306`)** | 6 controles publicados: **2 pares con enlace** (`QU0290 ↔ QU0291`), **1/5 relaciones publicadas** · Complejo de **23 quipus**: **20 pares ordenados (19 no ordenados)**, `3/20` con $p_{\text{N2}} \le 0{,}05$ nominal, **`0/20` con $q_{\text{BH}} \le 0{,}05$** | Complejo de **23 quipus**: **`2/20` mantienen $p_{\text{N3}} \le 0{,}05$ nominal** sobre 20 pruebas ($\approx 1$ esperado por azar), **`0/20` con $q_{\text{BH,N3}} \le 0{,}05$** | **NO SOBREVIVE** *(a nivel FDR global; `QU0290` y `QU0291` son casi gemelos)* |

#### 5.3.2. Análisis A (Ronda 3) · D2 bajo N1: el exceso de estructura de grupos que NO depende de la redondez

Mientras que el exceso de D2 bajo N2 ($9{,}17\,\%$) desaparece bajo N3 ($4{,}79\,\%$), bajo el nulo de permutación **N1** (`D2_p_N1`) se observan **$39/480$ fichas con $p_{\text{N1}} \le 0{,}05$ ($8{,}13\,\%$, $p_{\text{binom}} = 2{,}32 \times 10^{-3}$)** y **11 fichas con $q_{\text{BH,N1}} \le 0{,}05$** (17 con $q_{\text{BH,N1}} \le 0{,}10$). Al particionar las 480 fichas evaluables en D2 según si son o no redondas en D4 (`D4_p <= 0,05` vs `D4_p > 0,05`) y según `frac_n3_degenerada`:

| Subconjunto de fichas evaluables en D2 | Fichas eval. | Fichas con $p_{\text{N1}} \le 0{,}05$ | Tasa $p_{\text{N1}} \le 0{,}05$ | $p_{\text{binomial}}$ (vs $5\,\%$) | Fichas con $q_{\text{N1,global}} \le 0{,}05$ ($q \le 0{,}10$) |
| --- | --- | --- | --- | --- | --- |
| **Total evaluables en D2** | 480 | **39** | **`8,13 %`** | `0,0023` | **11** (17) |
| **Fichas redondas (`D4_p <= 0,05`)** | 206 | **17** | **`8,25 %`** | `0,0305` | **4** (6) |
| **Fichas no redondas (`D4_p > 0,05` o D4 no eval.)** | 274 | **22** | **`8,03 %`** | `0,0206` | **7** (11) |
| **N3 informativo (`frac_n3_degenerada <= 0,5`)** | 385 | **30** | **`7,79 %`** | `0,0118` | **10** (15) |
| **N3 poco informativo (`frac_n3_degenerada > 0,5`)** | 95 | **9** | **`9,47 %`** | `0,0484` | **1** (2) |

- **Lectura honesta de `D2_p_N1`:** N1 conserva intacto el multiconjunto de valores de la ficha (y por tanto toda su redondez, además de dejar invariante el término de pares del top $10\,\%$) y baraja únicamente **qué cuerda cae en qué grupo OKR**. Que la tasa sea prácticamente idéntica en fichas redondas ($8{,}25\,\%$) y en fichas no redondas ($8{,}03\,\%$) es consistente con una **estructura real de asignación de cuerdas a grupos** (por ejemplo, grupos contiguos que repiten la misma composición de valores o valores ordenados por magnitud entre grupos) que **no depende de la redondez**. Pero este exceso bajo N1 **no demuestra "aritmética exacta de suma"**, ya que N3 —que conserva las posiciones de grupo y perturba los múltiplos de $u^*$— no distingue esas sumas de grupo de la redondez. Es el único residuo de D2 que sobrevive a escala del corpus.

#### 5.3.3. Análisis C (Ronda 3) · Existencia de ventana D5 (6 series alternantes) bajo N1 vs barajado de rachas

En las **516 fichas** con $\ge 8$ cuerdas de color conocido, **96 fichas (`18,60 %`)** contienen al menos una ventana de 6 series alternantes `X Y X Y X Y` de $\ge 8$ cuerdas. Para distinguir qué parte del detector D5 proviene de la mera existencia de las 6 series alternantes y qué parte proviene de la función de calidad $Q$, simulamos **300 réplicas completas del corpus** (`SEED = 2026`) bajo dos modelos nulos de color:
1. **Nulo A (barajando cuerdas individuales, exactamente como N1):** se esperan **`139,7 ± 5,9` fichas (`27,07 %`)** con $\ge 1$ ventana de 6 series alternantes ($p_{\text{emp}} = 1{,}0000$), porque barajar cuerdas rompe las rachas monocromas largas de los quipus reales y genera más cambios de color.
2. **Nulo B (barajando las rachas completas de color de cada ficha, conservando la longitud de cada racha y fusionando rachas adyacentes del mismo color):** se esperan **`58,3 ± 4,9` fichas (`11,30 %`)** con $\ge 1$ ventana de 6 series alternantes (observado: **96 frente a `58,3`**, razón **`1,65×`**, $p_{\text{emp}} = 0{,}0033$).

- **Lectura honesta de D5:** La mera existencia de una ventana de 6 series alternantes **no supera al barajado de cuerdas N1** (96 observadas vs $\approx 139{,}7$ esperadas bajo N1) y supera de forma real pero moderada al barajado de rachas completas (96 vs $\approx 58{,}3$). Lo que produce el exceso global de D5 en el test del detector (**`39/516 = 7,56 %`** con $p_{\text{N1}} \le 0{,}05$ en $Q$, $p_{\text{binom}} = 0{,}0076$) son **los bonus de calidad $Q$** (valores múltiplos de una unidad común, presencia de motivos de proporción o pares contiguos y alineación de la ventana con las fronteras de grupo OKR).

#### 5.3.4. Calibración del puntaje $G$ con el Control Negativo Redondo (y su límite sobre D5/D6)
- **Por qué `q_combinado = 0,0004` NO es una FDR calibrada:** `p_combinado` y `q_combinado` asumen p-valores independientes y uniformes en $(0, 1]$, supuesto que no se cumple porque el $46{,}44\,\%$ del corpus tiene $p_{\text{D4}} \le 0{,}05$. Por tanto, `q_combinado` sirve solo para ordenar.
- **Qué calibra y qué NO calibra `q_empirico_redondo`:** En las 482 pseudo-fichas redondas N3 evaluables, $G$ tiene media $= 0{,}5526$, $P_{95} = 1{,}1868$, $P_{99} = 1{,}4193$, máx $= 1{,}9560$ (y $G_{\text{N3}}$ tiene media $= 0{,}5307$, $P_{95} = 1{,}1505$, $P_{99} = 1{,}3453$, máx $= 1{,}6803$). Los candidatos del Top 5 $G_{\text{N3}}$ tienen `q_empirico_redondo_N3 = 0,0000`, pero debe tenerse presente que **las pseudo-fichas N3 conservan intactos los colores y grupos de cada ficha real y por tanto solo calibran la contribución de D2 y D4 (no calibran D5 ni D6)**.

---

### 5.4. Top 5 de quipus candidatos: lista bajo $G$ (N2) frente a lista bajo $G_{\text{N3}}$ (N3)

Presentamos ambas listas lado a lado (ver desglose cuerda por cuerda en [`out/top5.md`](out/top5.md) y [`out/sensibilidad_n3.md`](out/sensibilidad_n3.md)):

#### A. Top 5 original ordenado por $G$ (usando N2 en D2)

| Puesto N2 | `quipu_id` (`okr_id`) | Procedencia / Museo | Cuerdas (cob. valor) | `u*` (`frac_deg`) | `G` (N2) | `D2_p` (N2) $\to$ **`D2_p_N3` (`D2_q_N3`)** | `G_N3` (Puesto N3) | Qué ocurre bajo N3 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **#1** | **`QU0184`** (`KH0189`, `AS172`) | **Pachacamac** / Ethnologisches Museum, Berlín | 32 (`96,9 %`) | `100` (`0,129`) | **`2,250`** | `0,0010` $\to$ **`0,4350` (`1,0000`)** | `1,590` (**#13**) | **Cae en N3:** Sus sumas de *waranqa* (`400+600=1000` en `#10,#11` y `200+200=400` en `#3,#13`) ocurren entre múltiplos de $u^*=100$, donde el *jitter* centesimal N3 reproduce igualdades similares en el $43{,}5\,\%$ de las réplicas (`D1a_p_N3 = 0,244`). Tampoco tiene tramo D5 ($p=1{,}0$). |
| **#2** | **`QU0450`** (`KH0465`, `UR228`) | **Pisco** / Ethnologisches Museum, Berlín | 75 (`58,7 %`) | `10` (`0,659`) | **`2,075`** | `0,0010` $\to$ **`0,9470` (`1,0000`)** | `1,331` (**#33**) | **Cae en N3:** Tiene $43/44$ cuerdas múltiplos de 10 y `frac_n3_degenerada = 0,659`, por lo que sus subtotales repetidos de grupos de 2 cuerdas (`100, 80, 70, 20`) se explican por redondez (`D2_p_N3 = 0,947`). |
| **#3** | **`QU0125`** (`KH0128`, `AS114`) | **Entre Ica y Pisco** / Ethnologisches Museum, Berlín | 339 (`46,3 %`) | `10` (`0,248`) | **`1,980`** | `0,0120` $\to$ **`0,0400` (`0,8348`)** | **`1,849` (#3)** | **Permanece #3 por D4 + D6:** Aunque sus cierres repetidos (`231/231, 223/223, 200/200`) dan un $p_{\text{N3}} = 0{,}0400$ nominal, su $q_{\text{BH,N3}} = 0{,}8348$ es compatible con azar. Su puntaje se sostiene en D4 ($p=0{,}001$) y D6 ($p=0{,}001$, 10 bloques de pares). *(En D1b, `#289 (10) = [10]` es una igualdad trivial de 1 sumando).* |
| **#4** | **`QU0485`** (`KH0500`, `UR264`) | **Incahuasi** / Complejo Arqueológico Inkawasi, Cañete | 211 (`70,1 %`) | `10` (`0,324`) | **`1,953`** | `0,0030` $\to$ **`0,0140` (`0,4200`)** | **`1,785` (#5)** | **Pasa al #5 en N3:** Su $p_{\text{N3}} = 0{,}0140$ en D2 es nominal y tiene $q_{\text{BH,N3}} = 0{,}4200$ (compatible con azar a escala del corpus). Combina D4 ($p=0{,}001$) y D5 ($p=0{,}015$, tramo `#201..#211` `AB/W`). ⚠️ *Cautela en D5:* en `#201..#211`, 6 de las 11 cuerdas tienen valor `NULL` y los 5 valores conocidos (`3, 2, 8, 7, 4`) no tienen redondeo común, por lo que su señal D5 es puramente cromática. |
| **#5** | **`QU0413`** (`KH0428`, `UR190`) | **Huaca Pérez / Tambo Inca, Lima** / Musée du quai Branly | 395 (`86,1 %`) | `5` (`0,638`) | **`1,937`** | `0,9950` $\to$ **`0,7370` (`1,0000`)** | **`1,969` (#1)** | **Sube al #1 en N3:** Su puntaje no depende de D2 ($p_{\text{N3}}=0{,}737$), sino de la combinación de **D4** ($p=0{,}001$), **D5** ($p=0{,}018$, 6 series `AB/MB` en `#301..#316` con 15/16 valores conocidos) y **D6** ($p=0{,}001$, **2 motivos exactos $2:1$** `10,5,10,5` y `10,20,10,20` + 34 bloques de pares). |

#### B. Top 5 ordenado por $G_{\text{N3}}$ (después de descontar la redondez en D2 con N3)

| Puesto N3 | `quipu_id` (`okr_id`) | Procedencia | `u*` (`frac_deg`) | `D2_p_N3` (`D2_q_N3`) | `D4_p` | `D5_p` | `D6_p` | `G_N3` | Puesto en N2 | Rasgos que impulsan su puntaje |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **#1** | **`QU0413`** (`KH0428`, `UR190`) | Huaca Pérez / Tambo Inca, Lima | `5` (`0,638`) | `0,7370` (`1,0000`) | **`0,0010`** | **`0,0180`** | **`0,0010`** | **`1,969`** | #5 | D4 + D5 (`AB/MB`, 16 cuerdas) + D6 (2 motivos $2:1$ y 34 pares). Sin señal en D2. |
| **#2** | **`QU0163`** (`KH0167`, `AS151`) | **Pachacamac** | `5` (`0,611`) | `0,0840` (`1,0000`) | `0,0680` | **`0,0010`** | **`0,0060`** | **`1,866`** | #9 | Impulsado por D5 (`#1..#19`, `LBx2 · Wx1 · LBx9 · Wx5 · LBx1 · Wx1`, $Q=2{,}68$, fronteras exactas de grupo) y D6 (pares `26/26, 13/13`), con D4 y D2 marginales ($p \approx 0{,}07$–$0{,}08$, $q_{\text{N3}}=1{,}0$). |
| **#3** | **`QU0125`** (`KH0128`, `AS114`) | Entre Ica y Pisco | `10` (`0,248`) | `0,0400` (`0,8348`) | **`0,0010`** | `1,0000` | **`0,0010`** | **`1,849`** | #3 | Impulsado por D4 ($u^*=10$) y D6 (10 bloques de pares); su $p_{\text{N3}}=0{,}040$ en D2 es nominal ($q_{\text{N3}}=0{,}835$) y no tiene D5. |
| **#4** | **`QU0501`** (`KH0516`, `UR279`) | **Incahuasi** | `20` (`0,129`) | `0,5300` (`1,0000`) | **`0,0030`** | **`0,0020`** | **`0,0210`** | **`1,794`** | #10 | Procedente de **Incahuasi** (`frac_deg = 0,129`): impulsado por D5 (`#1..#23`, 23 cuerdas **sin ningún `NULL`**, alternando **`AB` y `W`** `ABx3 · Wx4 · ABx8 · Wx5 · ABx1 · Wx2`, $Q=2{,}66$), D4 ($u^*=20$) y D6. Sin señal en D2. |
| **#5** | **`QU0485`** (`KH0500`, `UR264`) | **Incahuasi** | `10` (`0,324`) | `0,0140` (`0,4200`) | **`0,0010`** | **`0,0150`** | `0,3440` | **`1,785`** | #4 | Impulsado por D4 ($u^*=10$) y D5 cromático (`AB/W`), con un $p_{\text{N3}}=0{,}014$ nominal en D2 que no sobrevive a BH ($q_{\text{N3}}=0{,}420$). |

#### Evaluación honesta de las dos listas Top 5
- **A nivel de ficha no hay evidencia aritmética de D2 tras N3 y BH en ninguna ficha del corpus:** En `perfiles.csv`, los dos únicos candidatos del Top 5 $G_{\text{N3}}$ con $p_{\text{N3}} \le 0{,}05$ en D2 (`QU0485` con $p_{\text{N3}}=0{,}0140$ y `QU0125` con $p_{\text{N3}}=0{,}0400$) tienen **$q_{\text{BH,N3}} = 0{,}4200$ y $0{,}8348$**, y la tasa global de D2 bajo N3 es $23/480 = 4{,}79\,\%$ (idéntica al $5\,\%$ esperado por puro azar). Esos dos $p$-valores son nominales y compatibles con azar.
- **Qué representa realmente el Top 5 $G_{\text{N3}}$:** El Top 5 bajo $G_{\text{N3}}$ (`QU0413`, `QU0163`, `QU0125`, `QU0501`, `QU0485`) es **un ranking impulsado por D4 (redondez) + D5 (alternancia de color en 6 series) + D6 (pares contiguos y proporciones), no por aritmética exacta de sumas**. Es **más defendible que la lista N2** porque no depende de un D2 inflado por colisiones de múltiplos de 10 o de 100 (que habían colocado a `QU0184` y `QU0450` en los puestos #1 y #2), e incorpora tramos completos de 6 series alternantes `AB/W` o `LB/W` en quipus de **Incahuasi** (`QU0501`) y **Pachacamac** (`QU0163`), **pero debemos declarar abiertamente que su contenido contable aritmético es débil**.

---

### 5.5. Detector D7: Red de enlaces entre fichas, procedencia, museo y Puruchuco (N2, N2 suavizado y N3)

#### Análisis B (Ronda 3) · Separación entre resolución de $\lambda$ ($149 \to 66$) y redondez ($66 \to 28$)
- **Por qué N2 original ($R=20$, piso $10^{-4}$) daba 149 pares:** En la formulación N2 original, **65 de los 149 pares significativos ($43{,}6\,\%$) tenían $\hat{\lambda}_{\text{N2}} = 0$ exacto** ($0$ aciertos en $R=20$ réplicas), por lo que su significancia dependía del prior analítico y del piso $10^{-4}$.
- **Comparación justa con `N2_suavizado` ($R=100$, $\lambda_{\text{N2,suav}} = (\text{hits}+1)/101$):** Al correr N2 con exactamente el mismo presupuesto ($R=100$) y el mismo estimador suavizado de Laplace que N3:
  1. **Efecto de resolución de $\lambda$ ($149 \to 66$ pares, $-83$ pares):** Pasar de N2 original ($R=20$, piso $10^{-4}$) a `N2_suavizado` ($R=100$, $\lambda \ge 1/101$) reduce la red de **149 a 66 pares significativos** (62 nodos en 11 componentes).
  2. **Efecto puro de la redondez compartida ($66 \to 28$ pares, $-38$ pares):** Pasar de `N2_suavizado` a `N3` (con el mismo $R=100$ y el mismo suavizado $(\text{hits}+1)/101$) reduce la red de **66 a 28 pares significativos** (32 nodos en 9 componentes).

#### Anatomía de los 28 pares N3 y de los 13 pares con valores distintos
1. **Multiplicidad en el nodo central `QU0168` (14 de los 28 pares N3):** De los 28 pares significativos bajo N3, **14 pares tienen como ficha $B$ a `QU0168` (`KH0172`)**, un quipu con 9 grupos completos que suman `70` y otros subtotales repetidos. Como `enlaces_suma_grupo` cuenta multiplicidades de grupo, una sola cuerda de valor `70` en $A$ genera 9 enlaces con `QU0168`. Cuando se exige **`enlaces_valores_distintos`** (cada valor de suma o trigrama distinto cuenta una sola vez), **esos 14 pares con $B = \text{QU0168}$ desaparecen** y quedan **13 pares significativos bajo N3 con valores distintos**.
2. **Composición de los 13 pares N3 con valores distintos (11 de trigramas y 2 de sumas de grupo):**
   - **11 de los 13 pares ordenados son secuencias compartidas de trigramas** (entre **10 y 22 trigramas idénticos**, como `QU0094` París vs `QU0571` Lima con 22 trigramas; `QU0048` Lima vs `QU0346` Gotemburgo con 10 trigramas; `QU0137` vs `QU0468` ambos de Pachacamac con 10 trigramas; `QU0085 ↔ QU0086` entre Ica y Pisco con 15 trigramas; `QU0386 ↔ QU0387` del BCRP con 13 trigramas; `QU0430 ↔ QU0431` de Pachacamac con 11 trigramas; y `QU0532 ↔ QU0533` de Pachacamac con 12 trigramas).
   - **Solo 2 de los 13 pares ordenados (`QU0487 -> QU0502` y `QU0499 -> QU0502`, ambos de Incahuasi) son sumas de grupo que igualan cuerdas de otra ficha** (`enlaces_suma_grupo = 20` y `9`, con `6` y `7` valores de suma distintos respectivamente).
3. **Interpretación abierta (contabilidad, copia o duplicado de catálogo):** Las secuencias largas de 10 a 22 trigramas idénticos son compatibles con **quipus gemelos, copias coetáneas o registros duplicados en el catálogo del corpus** (especialmente cuando las dos fichas están en museos distintos, como `QU0094` en París y `QU0571` en Lima, o `QU0048` en Lima y `QU0346` en Gotemburgo), hipótesis que no se ha descartado y que no equivale automáticamente a "contabilidad entre quipus". Por ello, formulamos estos hallazgos como **relaciones numéricas exactas entre fichas, robustas a la redondez, cuya interpretación (contabilidad entre quipus, copia o duplicado de catálogo) queda abierta**.

#### Enriquecimiento por procedencia y por museo (con y sin Berlín) en las 5 redes

| Red evaluada ($q \le 0{,}05$) | Pares signif. (Nodos / Comp.) | Procedencia: misma / aristas con dato (esperado azar) | Fold Procedencia ($p_{\text{perm}}$) | Museo TOTAL: mismo / aristas con dato (esperado azar) | Fold Museo Total ($p_{\text{perm}}$) | Museo SIN Berlín: mismo / aristas (esperado azar) | Fold Museo SIN Berlín ($p_{\text{perm}}$) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Red N2 original ($R=20$, piso $10^{-4}$)** | **149** (122 / 14) | `17 / 74` (`23,0 %` vs `6,71`) | **`2,54×`** (`0,0121`) | `41 / 136` (`30,1 %` vs `13,05`) | **`3,14×`** (`0,0003`) | `3 / 27` (`11,1 %` vs `1,36`) | `2,21×` (**`0,1570`, NO signif.**) |
| **Red N2 suavizado ($R=100$, $(\text{hits}+1)/101$)** | **66** (62 / 11) | `11 / 38` (`28,9 %` vs `3,43`) | **`3,21×`** (`0,0080`) | `27 / 58` (`46,6 %` vs `5,54`) | **`4,87×`** (`0,0001`) | `4 / 9` (`44,4 %` vs `0,44`) | **`9,15×`** (`0,0008`) |
| **Red N3 (*jitter* redondo, $R=100$)** | **28** (32 / 9) | `7 / 14` (`50,0 %` vs `1,26`) | **`5,54×`** (**`0,0011`**) | `11 / 23` (`47,8 %` vs `2,21`) | **`4,97×`** (**`0,0002`**) | `3 / 5` (`60,0 %` vs `0,24`) | **`12,59×`** (**`0,0011`**) |
| **Intersección N2 $\cap$ N3** | **27** (30 / 8) | `7 / 14` (`50,0 %` vs `1,26`) | **`5,54×`** (**`0,0011`**) | `10 / 22` (`45,5 %` vs `2,12`) | **`4,72×`** (**`0,0012`**) | `2 / 4` (`50,0 %` vs `0,19`) | **`10,39×`** (**`0,0148`**) |
| **Red N3 (valores distintos)** | **13** (15 / 7) | `5 / 7` (`71,4 %` vs `0,63`) | **`7,90×`** (**`0,0003`**) | `6 / 8` (`75,0 %` vs `0,77`) | **`7,79×`** (**`0,0002`**) | `2 / 4` (`50,0 %` vs `0,19`) | **`10,39×`** (**`0,0148`**) |

- **Enriquecimiento por procedencia (apoyado en 14 aristas con etiqueta en N3: 7 del mismo sitio; y 5/7 con valores distintos):** El enriquecimiento por procedencia se mantiene significativo tanto en `N2_suavizado` (`11/38` aristas, fold $= 3{,}21\times$, $p = 0{,}0080$) como en `N3` (`7/14` aristas: 4 en Pachacamac, 2 en Incahuasi y 1 entre Ica y Pisco, fold $= 5{,}54\times$, $p = 0{,}0011$) y en `N3 con valores distintos` (`5/7` aristas: 3 en Pachacamac, 1 en Incahuasi y 1 entre Ica y Pisco, fold $= 7{,}90\times$, $p = 0{,}0003$), si bien en N3 descansa sobre una muestra pequeña de **14 aristas no dirigidas con etiqueta conocida (7 con valores distintos)**.
- **Enriquecimiento por museo (efecto Berlín):** En N2 original, 38 de las 41 aristas del mismo museo pertenecían a Berlín y al excluir Berlín caía a $3/27$ ($p = 0{,}1570$, no significativo). En `N2_suavizado` ($4/9$, $p=0{,}0008$) y en `N3` ($3/5$, $p=0{,}0011$; $2/4$ con valores distintos, $p=0{,}0148$) es estadísticamente significativo fuera de Berlín, pero se apoya únicamente en **2–3 aristas de Inkawasi y 1 del BCRP**.

#### Control positivo de Puruchuco (jerarquía publicada) y complejo Puruchuco/Huaquerones (23 quipus)
- **Corregido el 28-nov.** Hasta entonces el control eran los 4 quipus con `provenance = "Puruchuco"` (`QU0287/UR063`, `QU0292/UR068`, `QU0297/UR073` y `QU0301/UR077`), que dieron 0 enlaces. Ese no es el conjunto publicado: UR077 no forma parte de la jerarquía, y UR064, UR066 y UR067 figuran en el corpus como "Huaquerones".
- **Jerarquía publicada** (Urton y Brezine 2005, 2007; `docs/lecturas.md` §3): `QU0287/UR063` y `QU0297/UR073` (nivel I), `QU0288/UR064` y `QU0292/UR068` (nivel II), `QU0290/UR066` y `QU0291/UR067` (nivel III). Entre esos 6 hay **2 pares ordenados con enlace**, y los dos son `QU0290 ↔ QU0291`: un trigrama, con $p_{\text{N3}} = 0{,}0099$ en un sentido y $0{,}10$ en el otro. De las **5 relaciones publicadas**, D7 recupera **solo 1**, el duplicado UR066 ↔ UR067. No recupera ninguna de las sumas por posición (UR068 A + B + C = UR067 o UR066; UR063 ≈ UR068-B), porque D7 busca cuerdas que repiten la suma de un grupo y trigramas, no sumas posición por posición. Esas sumas las recupera `try-9` (p_hit = 0,005).
- **En el complejo Puruchuco/Huaquerones completo (23 quipus `QU0284..QU0306` = `UR060..UR082`):** Se observan **20 pares ordenados (19 pares no ordenados)** con algún enlace bruto. De esos 20 pares ordenados, **3 tenían $p_{\text{N2}} \le 0{,}05$ nominal** y **2 mantienen $p_{\text{N3}} \le 0{,}05$ nominal** (`QU0286 -> QU0293` con $p_{\text{N3}} = 0{,}0046$ por sumas de grupo `64` y `354`, y `QU0290 -> QU0291` con $p_{\text{N3}} = 0{,}0099$).
- **Dos aclaraciones esenciales sobre Puruchuco:**
  1. **`2/20` con $p_{\text{N3}} \le 0{,}05$ son p-valores nominales sobre 20 pruebas:** A un umbral nominal de $0{,}05$ sobre 20 pares evaluados se espera $\approx 1$ acierto por puro azar, y **`0/20` pares alcanzan $q_{\text{BH,N3}} \le 0{,}05$** a nivel del corpus.
  2. **`QU0290` (`KH0303`, `UR066`) y `QU0291` (`KH0304`, `UR067`) son casi gemelos:** Al inspeccionar sus cuerdas en SQLite por `recorded_order`, no comparten solo un trigrama, sino **casi toda una secuencia de 13 valores cuerda a cuerda**: órdenes `#17..#19`: `19, 4, 3`; órdenes `#21..#27`: `22, 3, 9, 2, 156, 13, 12`; órdenes `#29..#30`: `2904, 133`; y orden `#32`: `40`. El detector D7 solo contabilizó el trigrama `(156, 13, 12)` porque pre-filtra trigramas cuyos 3 valores sean $\ge 10$.

---

## 6. Qué no se pudo evaluar y límites metodológicos

1. **Fichas sin cuerdas o demasiado cortas:** 18 entradas de inventario en `quipu` no tienen cuerdas de nivel 1 y **105 de las 587 fichas con cuerdas** tienen $< 8$ cuerdas o $< 3$ detectores del perfil evaluables (quedan **482 fichas evaluables**).
2. **Grupos y subsidiarias truncados por `NULL` ($33{,}9\,\%$ de cuerdas nivel 1 sin valor):** Siguiendo `NULL ≠ 0`, todo grupo con algún `NULL` se excluyó de las sumas de grupo en D1a(ii), D2, D3, D4 y D7, y todo colgante con alguna subsidiaria `NULL` se excluyó de D1b.
3. **Degeneración del nulo redondo N3 cuando $v < 5 u^*$:** En el $18{,}06\,\%$ de las fichas (`106/587`), más de la mitad de las cuerdas conocidas son múltiplos pequeños de $u^*$ que N3 no puede desplazar sin salirse del $\pm 20\,\%$ (`frac_n3_degenerada > 0,5`).
4. **El control negativo redondo no calibra D5 ni D6:** Al preservar los colores y grupos de cada ficha real, las pseudo-fichas N3 calibran D1a, D2 y D4, pero mantienen intacta la señal de D5 y producen la misma tasa de pares contiguos en múltiplos pequeños degenerados en D6.

---

## 7. Comparación con `try-1` y `try-2` y conclusión final

| Origen | Candidato | Puesto N2 (`G`) | Puesto N3 (`G_N3`) | `D2_p` (N2 $\to$ N3, `q_N3`) | `D4_p` (`u*`) | `D5_p` | `D6_p` | Diagnóstico en `try-7` (N2 y N3) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **`try-1`** | **`QU0219`** (`KH0225`) | **#18** (`1,574`) | **#17** (`1,532`) | `0,169` $\to$ `0,247` (`1,00`) | **`0,001`** (`10`) | `1,000` | **`0,003`** | **Estable en el Top 20 (#17 en N3):** fuerte en D4 y D6 (`frac_deg = 0,257`). |
| **`try-1`** | **`QU0055`** (`KH0056`) | **#33** (`1,351`) | **#24** (`1,351`) | `1,000` $\to$ `1,000` (`1,00`) | **`0,001`** (`5`) | **`0,011`** | `0,360` | **Sube del #33 al #24 en N3:** combina redondeo D4 y 6 series cromáticas D5. |
| **`try-1`** | **`QU0458`** (`KH0473`) | #76 (`1,102`) | #88 (`1,002`) | `0,372` $\to$ `0,938` (`1,00`) | **`0,001`** (`10`) | `1,000` | `0,105` | Señal concentrada en redondeo D4. |
| **`try-1`** | `QU0298` (`KH0311`) | #215 (`0,575`) | #196 (`0,575`) | `0,005` $\to$ `0,005` (`0,30`) | `1,000` (`10`) | `1,000` | `1,000` | Del complejo Puruchuco/Huaquerones: $p_{\text{N3}}=0{,}005$ nominal en D2 ($q_{\text{N3}}=0{,}30$), sin D4, D5 ni D6. |
| **`try-1`** | `QU0226` (`KH0232`) | #390 (`0,016`) | #385 (`0,019`) | `0,866` $\to$ `0,838` (`1,00`) | `1,000` (`5`) | `1,000` | `1,000` | Solo coincide en silueta física; sin evidencia en D2, D4, D5 ni D6. |
| **`try-2`** | **`QU0375`** (`KH0391`) | #66 (`1,146`) | **#45** (`1,146`) | `1,000` $\to$ `1,000` (`1,00`) | **`0,001`** (`10`) | `1,000` | **`0,026`** | **Sube del #66 al #45 en N3:** significativo en D4 y D6. |
| **`try-2`** | `QU0263` (`KH0270`) | #93 (`0,993`) | #94 (`0,972`) | `0,002` $\to$ `0,003` (`0,24`) | `0,115` (`5`) | `1,000` | `0,463` | $p_{\text{N3}}=0{,}003$ nominal en D2 ($q_{\text{N3}}=0{,}24$), sin D4, D5 ni D6. |
| **`try-2`** | `QU0329` (`KH0343`) | #184 (`0,720`) | #180 (`0,664`) | `0,314` $\to$ `0,524` (`1,00`) | **`0,006`** (`5`) | `0,698` | `1,000` | Solo destaca en D4 ($u^*=5$). |
| **`try-2`** | `QU0175` (`KH0180`) | #245 (`0,452`) | #232 (`0,468`) | `0,026` $\to$ `0,022` (`0,48`) | `1,000` (`5`) | `0,597` | `1,000` | $p_{\text{N3}}=0{,}022$ nominal en D2 ($q_{\text{N3}}=0{,}48$); sin cierre ni redondeo. |
| **`try-2`** | `QU0300` (`KH0313`) | #337 (`0,171`) | #329 (`0,180`) | `0,622` $\to$ `0,572` (`1,00`) | `0,333` (`5`) | `1,000` | `1,000` | Sin evidencia contable bajo N2 ni N3. |

### Conclusión final (integrando la prueba de estrés N3 y la Ronda 3)
1. **Qué sobrevive a nivel del corpus y de `QU1001`:**
   - El **perfil de `QU1001` (`D2, D4, D5, D6`)** se mantiene bajo N3 ($p_{\text{N3}}(\text{D2}) = 0{,}0140$).
   - A escala del corpus, los tres patrones intraficha con exceso global genuino son **el redondeo a una unidad base $u^*$ (D4: $46{,}44\,\%$)**, **los pares contiguos y motivos de proporción $2:1$ (D6: $10{,}36\,\%$)** y **la calidad $Q$ de las ventanas de 6 series alternantes de 2 colores (D5: $7{,}56\,\%$, impulsado por los bonus de unidad, proporción/pares y fronteras de grupo, ya que la sola existencia de 6 series alternantes —96 fichas— supera al barajado de rachas $\approx 58{,}3$ pero no al barajado de cuerdas N1 $\approx 139{,}7$)**.
   - Además, en **D2 bajo N1** sobrevive un exceso global (**`39/480 = 8,13 %`**, $p_{\text{binom}} = 0{,}0023$, 11 fichas con $q_{\text{N1}} \le 0{,}05$) que es idéntico en fichas redondas ($8{,}25\,\%$) y no redondas ($8{,}03\,\%$); esto es consistente con una **estructura de asignación de cuerdas a grupos OKR** independiente de la redondez, aunque no con aritmética exacta de suma.
   - En **D7**, la caída de **149 a 28 pares** se descompone en **$-83$ pares por resolución de $\lambda$** ($149 \to 66$ en `N2_suavizado` con $R=100$) y **$-38$ pares por redondez compartida** ($66 \to 28$ en `N3`). De los 28 pares N3, 14 provienen de la multiplicidad de grupos de `QU0168` y desaparecen al exigir **valores distintos (`13` pares: 11 de secuencias de 10–22 trigramas idénticos y 2 de sumas de grupo en Incahuasi, `QU0487 -> QU0502` y `QU0499 -> QU0502`)**. El enriquecimiento por procedencia (**apoyado en 14 aristas con etiqueta en N3: 7 del mismo sitio, $5{,}54\times$, $p=0{,}0011$; y 5/7 con valores distintos, $7{,}90\times$, $p=0{,}0003$**) confirma **relaciones numéricas exactas entre fichas, robustas a la redondez, cuya interpretación (contabilidad entre quipus, copia o duplicado de catálogo) queda abierta**.
2. **Qué NO sobrevive (y debemos declararlo sin sobre-afirmaciones):**
   - **No hay evidencia de aritmética exacta en D2 tras N3 y BH ni a nivel global ($23/480 = 4{,}79\,\%$, azar) ni en ninguna ficha individual ($0$ fichas con $q_{\text{BH,N3}} \le 0{,}05$):** los $p_{\text{N3}}$ de `QU0485` ($0{,}014, q_{\text{N3}}=0{,}420$) y `QU0125` ($0{,}040, q_{\text{N3}}=0{,}835$) son nominales y compatibles con azar.
   - **El Top 5 bajo $G_{\text{N3}}$ (`QU0413`, `QU0163`, `QU0125`, `QU0501`, `QU0485`) es un ranking por D4 + D5 + D6, no por aritmética exacta:** es más defendible que la lista N2 porque no depende de un D2 inflado por redondez, pero su contenido contable aritmético es débil.
   - **El exceso global de D1a (cuerdas suma)** y **el control positivo de Puruchuco a escala FDR global** tampoco sobreviven (en Puruchuco/Huaquerones hay 20 pares ordenados / 19 no ordenados, con `2/20` con $p_{\text{N3}} \le 0{,}05$ nominal —$\approx 1$ esperado por azar— y `0/20` tras BH, destacando que `QU0290` y `QU0291` son casi gemelos cuerda a cuerda).
