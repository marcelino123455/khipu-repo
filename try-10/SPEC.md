# try-10 · Formato + composición (con los añadidos de Urton 2025)

Lee antes `AGENTS.md` (sobre todo «Reglas para trabajar con los datos» y «Errores ya corregidos»), **`docs/lecturas.md`** (§1b, §2, §3, §5, §7 y **§8**, que es la base de lo nuevo), `docs/hallazgos.md` (§2, §5, §8) y `docs/datos.md`. No hace falta leer los PDF de `docs/books/`.

**Por qué este intento.** try-9 mide la composición (totales que se parten en partes iguales o proporcionales) y recupera Puruchuco, pero no mide el **formato de 6 unidades locales**. try-5, try-6, try-1-m y try-2-m miden ese formato, pero sin un nulo calibrado (try-1-m y try-2-m no barajan a propósito). try-10 une las dos cosas, y añade lo que aporta Urton (2025): QU0131 como control intra-ficha publicado, el formato proporcional 1:2 en el **número de cuerdas** de los grupos, la regla de Locke, la razón 5:1 y la procedencia como factor de confusión.

## 0. Reglas comunes (los dos módulos)

- **Dos módulos, dos implementadores.** Cada uno escribe **solo** sus archivos:
  - **Módulo A (formato y composición):** `try-10/formato.py`, `try-10/out/formato/`, `try-10/FORMATO.md`.
  - **Módulo B (posición, Locke y sumas internas):** `try-10/posicion.py`, `try-10/out/posicion/`, `try-10/POSICION.md`.
  - No toques nada más: ni `data/`, ni `docs/`, ni otros `try-*`, ni `AGENTS.md`, ni `README.md`, ni el módulo del otro. No hagas commits. No hay red: no instales nada.
- Usa solo `.venv/bin/python` (numpy 2.5, pandas 3.1, scipy 1.18, numba 0.68, matplotlib). Se corre desde la raíz: `.venv/bin/python try-10/<modulo>.py` (completo, **≤ 15 min**) y `--quick` (**≤ 2 min**, menos iteraciones). Rutas relativas a `Path(__file__)`. La máquina tiene 20 núcleos pero **solo ~3 GB de RAM libres**, y el otro módulo corre a la vez: no pases de ~1,5 GB.
- **Datos:** `data/medium/quipus.sqlite`, tabla `cord` (`cord_id, quipu_id, record_index, recorded_order, total_value, color_pattern, value_status, color_status, okr_level, parent_cord_id, okr_classification, okr_group_id, group_spacing_cm`) y tabla `quipu` (`quipu_id, alias, museum, provenance, okr_ids`).
  - **Ficha** = (`quipu_id`, `record_index`). Solo cuerdas de nivel 1 (`okr_level = 1`), ordenadas por `recorded_order, cord_id`. Hay 587 fichas.
  - **Valor** = `total_value` si `value_status = 'available'`; si no, **NULL** (NaN). **Nunca se imputa 0.** Una suma que toca un NULL es desconocida.
  - **Grupo** = cuerdas consecutivas con el mismo `okr_group_id` (NULL o ≤ 0 = desconocido). **Hueco** de un grupo = `group_spacing_cm` de sus cuerdas (es el espacio **después** del grupo; léelo una vez por grupo). Un 0 registrado es 0; un vacío no se estima.
  - **Color** = `color_pattern` (códigos Ascher; vacío = desconocido). Dos cuerdas tienen el mismo color si el código es idéntico.
- **QU1001** (Huánuco) está en `data/huanuco/quipus.sqlite`. Sus grupos salen de `model_group_spacing` (G1 = 1–2, G2 = 3–6, G3 = 7–12, G4 = 13–21, G5 = 22–24, G6 = 25, G7 = 26), con sus cm. **Referencia = QU1001 depurado: solo G1–G4 (cuerdas 1–21), sin subsidiarias.** G5, G6 y G7 no entran nunca (`AGENTS.md`, errores 1 y 2). QU1001 nunca entra en un ranking.
- **Región** (columna `region`, la usan los dos módulos; decisión del equipo, documéntala): mapea `quipu.provenance` por cadena exacta.
  - `costa_central`: Pachacamac; Peru, Fundort: Pachacmac; Huaquerones; Puruchuco; Armatambo, Huaca San Pedro; Huaca San Pedro, Armatambo; Armatambo, Lima, Central Coast; near Lima; Lima; Pueblo Libre, Lima, Peru; Huaca Perez, Lima (a.k.a Hda. Infantas and Tambo Inca); Chuquitanta; Cajamarquilla; Cieneguilla, Valle de Lurin; Maranga, Huaca 1; La Molina; Marquez; Chancay, Central Coast; Huando, Chancay, Peru (Gaffron Collection); Hda. Huando, Chancay; Huacho; Costa Central, Huacho; Huaura Valley, near Lima, on Santa Rosalia Hacienda; probably Central Coast Late Period.
  - `costa_sur` (de Cañete a Acarí): Incahuasi; Ica; Valle de Ica Hacienda Callango Ocucaje; Between Ica and Pisco; Paracas; Hacienda Ullujalla y Callengo; Atarco; Ocucaje; Pisco; Ica/Pisco; Ullujaya, Ocucaje, Ica; Rancho San Juan, Ica Valley; Ica Valley, near Callango; Costa Sur; Valle de Pisco; La puntilla, between Paracas and Pisco; Tambo Colorado; Nazca; Santa Clara, Nazca; Monte de Cacatilla, Valle de Nazca; Hacienda Copara, Nazca; Acari.
  - `costa_norte`: Santa. `extremo_sur`: Playa Miller #6, Arica, Chile; Lluta Valley; Región Sur, Quillagua, Valle de Loa. `sierra`: Leymebamba; Cuzco.
  - `desconocido`: vacío o NULL, Peru, Aankoop, Donation from the collection Belli, Mollepampa, foothills of Cerro Solar, y **cualquier cadena no listada** (imprímelas).
- **Nulos estratificados:** todos los nulos son **dentro de la ficha**, así que ya conservan la procedencia. Los tests globales se reportan **también por región** (suma real frente a suma nula dentro de cada región, con p por región).
- **Controles marcados, no excluidos:** las fichas de control del corpus (QU0287, QU0297, QU0288, QU0292, QU0290, QU0291, QU0131, QU0067) entran en las tablas con `control = True`.
- **Semilla 2026** (`numpy.random.default_rng` o `SeedSequence` si hay paralelismo). Documenta iteraciones y tiempos.
- **`CONFIG` al principio del script**, con todos los parámetros fijados antes de correr el corpus. Si un control falla, **no ajustes parámetros en silencio para que pase**: repórtalo y explícalo.
- **NULL ≠ 0 en los nulos:** las posiciones NULL quedan fijas en toda permutación; solo se mueven valores conocidos.
- **Informe en español, ≤ 200 líneas.** Siempre: qué se evaluó, qué coincidió y **qué no se pudo evaluar** (con cuántas fichas). Coincidencias = "estructura compatible", nunca "traducción". La palabra "traducción" solo puede aparecer para negarla.
- CSV de salida con `quipu_id`, `record_index`, `alias`, `museum`, `provenance`, `region`, `control`.
- **No copies resultados de otros intentos a mano**: léelos de sus salidas (`AGENTS.md`, error 5).

---

## Módulo A · `formato.py`: 6 unidades locales + composición (implementa codex)

### Hipótesis
Según Rojas (charla, `docs/fuentes/yt-vid/README.md` §1 y §5), lo que debería sobrevivir en un quipu local de la costa es el **formato de 6 unidades seguidas** (6 grupos separados por espacio, **o** 6 tramos que alternan 2 colores cualesquiera dentro de 1 o 2 grupos) y, **dentro** de ese formato, la **composición** de Huánuco: pares iguales, razones 2:1 y 10:1, series del mismo valor y múltiplos de una unidad propia, en cualquier escala. Sin cierre 500/500.

### A1. Bloques de formato (dependen solo de la estructura, no de los valores)
- **F-COL (6 tramos de 2 colores alternos):** una ventana de **1 grupo** o de **2 grupos consecutivos** completos (empieza en el inicio de un grupo y acaba al final de un grupo). Sus tramos de color son las rachas máximas del mismo código **dentro de la ventana** (una racha puede cruzar la frontera entre los dos grupos). Es bloque si hay **exactamente 6 tramos**, que usan **exactamente 2 colores** en alternancia A B A B A B. Si alguna cuerda de la ventana no tiene color, la ventana no es evaluable. **Control:** QU1001 G3+G4 (cuerdas 7–21) da AB(4) W(2) AB(1) W(4) AB(1) W(3) y **tiene** que salir.
- **F-ESP (6 unidades por espaciado jerárquico):** para cada umbral t entre los valores distintos de hueco de la ficha, las **unidades** son las rachas máximas de grupos cuyos huecos internos son < t (se corta en cada hueco ≥ t). Un bloque es una racha de **exactamente 6 unidades consecutivas** tal que los dos huecos que lo limitan (el anterior a la primera unidad y el posterior a la última; el inicio y el fin de la ficha cuentan como límite infinito) son **estrictamente mayores** que todos los huecos que separan sus unidades. Un hueco desconocido corta la búsqueda: ningún bloque lo contiene ni se apoya en él. Deduplica bloques idénticos (misma partición) que salen de umbrales distintos. **Control:** QU0287 (UR063) tiene grupos 20, 15, 3, 3, 15, 20, 20, 15 con huecos 1,0 · 0,5 · 1,0 · 0,5 · 1,0 · 1,5 · 2,0 · 27,0; con t = 1,0 deben salir las 6 columnas publicadas **20, 18, 18, 20, 20, 15** (Urton y Brezine 2007, `lecturas.md` §3). Reporta si sale.
- **Marcas de cada bloque** (informativas, no puntúan): `tamaños` (cuerdas por unidad o por tramo), `tamaños_iguales` (todas las unidades del mismo tamaño: posible tabla), `repetido` (la misma secuencia de tamaños aparece ≥ 2 veces en la ficha: posible tabla o duplicado de control), `es_2mas4` (F-COL con 2 tramos en el primer grupo y 4 en el segundo, el caso de try-6), `n_conocidos`, `faltantes`, `espacio_mayor_antes` (el hueco anterior al bloque es mayor que todos sus huecos internos y que la mediana de huecos de la ficha: la "parte estatal" opcional de la charla). El cierre 500/500 **no se calcula**.
- **Nulo de formato** (pregunta 3: ¿hay más bloques de formato de lo esperado?), B = 199 por ficha (19 en `--quick`):
  - **N-hueco** (para F-ESP): permuta los valores de hueco conocidos entre los grupos de la ficha; grupos y huecos desconocidos quedan en su sitio.
  - **N-tramo** (para F-COL): parte la ficha en tramos de color (rachas máximas en toda la ficha) y permuta el orden de los tramos (cada uno conserva su longitud y su color); vuelve a fusionar tramos vecinos del mismo color. Las fronteras de grupo quedan en sus posiciones de cuerda.
  - Estadístico: número de bloques de cada tipo (y número de fichas con ≥ 1 bloque). Reporta real frente a media e IC 95 % del nulo, p global y por región. **Es esperable un resultado negativo** (try-5 y try-7 vieron menos alternancias reales que barajadas): repórtalo tal cual.

### A2. Composición dentro de los bloques (pregunta 3 sobre la composición)
Para cada bloque (F-COL o F-ESP) se usan los valores de sus cuerdas en orden. Un bloque es **evaluable** si tiene ≥ 6 valores conocidos ≥ 1 y ≥ 4 pares adyacentes con los dos valores conocidos ≥ 1.
- **S_ADJ** = número de pares adyacentes (i, i+1) del bloque, con los dos valores conocidos y ≥ 1, tales que max = r · min con **r ∈ {1, 2, 10}** exactamente (par igual, 2:1, 10:1). Cuenta también los pares que cruzan una frontera de unidad o tramo dentro del bloque. Las series del mismo valor quedan contadas como pares iguales consecutivos.
- **S_UNI** = máximo, sobre u ∈ {3, …, 100} \ {5, 10, 50, 100}, de la fracción de valores conocidos ≥ 1 del bloque que son múltiplos de u, exigiendo al menos 4 múltiplos. (Para QU1001 G3+G4 sale u = 20 con fracción 1,0, y u = 40 con 0,8.) Reporta el u que lo alcanza (el mayor si hay empate).
- **Nulos de composición** (la estructura —bloques, NULL, colores, grupos— queda fija; los bloques **no** se recalculan):
  - **N1v:** permuta los valores conocidos entre las posiciones conocidas de **toda la ficha**. Pregunta: ¿la composición del bloque supera lo que da la distribución de valores de la ficha?
  - **N3c** (conserva el redondeo de cada cuerda, igual que try-9): para v ≥ 1, r(v) = max{r ∈ [1000, 500, 100, 50, 10, 5] : v mod r = 0}, o 1; candidatos = {m · r(v) : m ≥ 1 entero, m · r(v) ∈ [0,75 v; 1,25 v]}, muestreo uniforme. Un valor con un solo candidato es **inmóvil**; si más de la mitad de los valores de un bloque son inmóviles, marca el bloque `N3c_poco_informativo` y no calcules su p de N3c. Pregunta: ¿la composición supera lo que explica el redondeo?
  - B = 999 por ficha (99 en `--quick`).
- **Varios bloques por ficha (max-T de Westfall-Young):** para cada combinación (estadístico, nulo), z_b = (S_b − media_nula_b) / de_nula_b para cada bloque evaluable (excluye los bloques con de = 0). T_ficha = max_b z_b; p = (1 + #{réplicas con max_b z_b^(r) ≥ T_ficha}) / (B + 1), usando la **misma réplica** de la ficha para todos sus bloques.
- **Perfil del género, fijado antes del ranking:** corre todo sobre QU1001 depurado (ficha = cuerdas 1–21, grupos G1–G4). **Solo entran en el ranking las combinaciones (estadístico, nulo) en las que QU1001 tenga p ≤ 0,05.** Si no pasa ninguna, **dilo** y no armes ranking. Si QU1001 no sale como bloque F-COL en 7–21, es un fallo de A1: repórtalo antes de seguir.
- **Ranking:** fichas con ≥ 1 bloque evaluable. `score` = media de −log10 p sobre las combinaciones del perfil que se pudieron evaluar; columna `n_combos` (cuántas). BH entre fichas por combinación (`q_*`). **Candidato fuerte** = q ≤ 0,10 en al menos una combinación del perfil **y** p ≤ 0,05 en todas las del perfil que se evaluaron. Top 10 con el detalle del mejor bloque (tipo, cuerdas, tamaños, valores en texto con `·` como separador y `?` para NULL, colores, marcas, u de S_UNI, pares que cuentan).
- **Test global y calibración:** número de fichas con p ≤ 0,05 por combinación frente a lo esperado (binomial con 5 %), en total y por región. Calibración: toma 100 réplicas N1v de fichas reales al azar como si fueran observadas y calcula su p con réplicas nuevas (B = 199): la tasa de p ≤ 0,05 debería rondar el 5 %. Tabla.

### A3. Potencia con Huánuco sintético (control positivo con ruido, como en try-8)
- Toma el bloque local de QU1001 (cuerdas 7–21: valores 120 60 120 60 400 40 | 240 40 40 40 60 40 40 40 40, colores AB/W) y **insértalo** como 2 grupos nuevos (6 + 9 cuerdas) en una frontera de grupo elegida al azar de una ficha anfitriona. Colores: los dos colores más frecuentes de la anfitriona (AB → el 1.º, W → el 2.º). Huecos de los dos grupos insertados = mediana de huecos de la anfitriona.
- **Escalas** f ∈ {1, 1/10, 1/20, 5} (los valores salen enteros). **Ruido** η ∈ {0; 0,2}: cada valor insertado se reemplaza, con probabilidad η, por un valor conocido al azar de la anfitriona.
- **Señuelo:** la misma inserción con los 15 valores barajados dentro del bloque. Sirve para ver que la prueba responde al **orden** de la composición y no solo al conjunto de valores.
- 100 anfitrionas al azar entre las fichas con ≥ 10 cuerdas de nivel 1 (semilla fija), B = 199 en los nulos de composición.
- Reporta por (f, η, real/señuelo): tasa de detección del formato (sale un bloque F-COL que cubre ≥ 80 % del insertado), tasa de p ≤ 0,05 en cada combinación del perfil, y la tasa de falsos positivos en las mismas anfitrionas **sin** inserción.

### A4. Sensibilidad (reporta cuántos del top 10 se mantienen)
- r ∈ {1, 2, 5, 10} (añade el **5:1** de la escalera decimal de Urton 2025, p. 138; `lecturas.md` §8.2, punto 5).
- Ventana de N3c ±20 % y ±30 %.
- F-COL solo en 1 grupo frente a 1 o 2 grupos.

### A5. Controles y comparación
- **Tabla de controles en `controles.md`:** QU1001 (bloque F-COL en 7–21 y p de cada combinación); QU0287 (¿salen las 6 columnas publicadas con F-ESP?); QU0297 (UR073, roto: se espera que no salga); Santa QU0310–QU0315 (contraste descriptivo: censo, no asignación).
- **Comparación** (leyendo sus salidas): `try-1-m/out/hallazgos.csv` (filtro de 6 unidades), `try-2-m/out/puntajes.csv` (composición sin barajado), `try-6/out/hallazgos.csv` (2 + 4), `try-3/out/ranking.csv` (q_bh ≤ 0,10), `try-9/out/totales/perfiles.csv` (p_U ≤ 0,10) y los hits de `try-9/out/bloques/hits_*.csv` (p_hit ≤ 0,05). Tabla: cuántos de nuestro top 10 y de nuestros candidatos fuertes aparecen en cada uno, y cuáles.
- **Duplicados contados una vez:** marca en el ranking la columna `duplicado_de` con las parejas de `try-9/out/bloques/hits_dup.csv` con p_hit ≤ 0,05 (por ejemplo QU0269 ↔ QU0434). No las excluyas, pero en el test global por región cuenta cada pareja una sola vez (la de menor p) y dilo.

### Salidas (en `try-10/out/formato/`)
`bloques_formato.csv` (todos los bloques reales con sus marcas), `perfiles.csv` (todas las fichas: n de bloques por tipo, evaluable, S_ADJ, S_UNI, p y q de cada combinación, `score`, `n_combos`, `candidato_fuerte`, `N3c_poco_informativo`, `duplicado_de`, metadatos), `formato_nulo.csv` (real frente a nulo, total y por región), `global.csv`, `calibracion.csv`, `potencia.csv`, `sensibilidad.csv`, `top10.md`, `controles.md`, y figuras: real frente a nulo del formato, distribución nula de S_ADJ de QU1001 con la línea real, y la curva de potencia. `try-10/FORMATO.md` (≤ 200 líneas): método en 15 líneas, controles, nulo del formato, perfil de QU1001, potencia, test global y calibración, top 10, sensibilidad, comparación, **qué no se pudo evaluar** y límites (entre ellos: el orden fijo de las 6 categorías no se puede comprobar sin conocer el contenido; un décimo del corpus podría no ser cuantitativo, Urton 2025 p. 215).

---

## Módulo B · `posicion.py`: posición proporcional, regla de Locke y sumas internas (implementa agy)

### B1. Formato proporcional 1:2 en el número de cuerdas (Urton 2025, cap. IV; `lecturas.md` §8.2 punto 2)
- **Grupos efectivos** de una ficha: los grupos de nivel 1 en orden, **quitando** los grupos formados solo por cuerdas marcador (`okr_classification = 'M'`). En QU0067 la secuencia (13, M, 7, 14, M, 7, …) queda 13, 7, 14, 7, … Grupos de id desconocido cortan la secuencia.
- **Par 1:2** = dos grupos efectivos consecutivos (a, b), en cualquier orden, con min(a, b) ≥ 4 y |max(a, b) − 2 · min(a, b)| ≤ 1.
- **S_12** = número de pares 1:2 de la ficha. Evaluable si tiene ≥ 6 grupos efectivos.
- **Nulo N-grupos:** permuta el orden de los grupos efectivos dentro de la ficha (cada segmento entre cortes por separado), B = 999 (99 en `--quick`). p por ficha, BH. Test global (suma de S_12 real frente a nula) total y **por región**, porque Urton dice que el tamaño de grupo es una convención regional (pp. 84, 141).
- **Control positivo:** QU0067 (Ica, AS057, quipu «real» de Urton, pp. 118–121) debe salir con p ≤ 0,01 y en el n.º 1 o cerca. Reporta también QU0235 (UR006, Leymebamba: 9 + 21 según Urton, pp. 123–125; aquí sus grupos de nivel 1 miden 20–22 y la parte "9" podría estar en el nivel 2: dilo, no lo fuerces).
- Recuerda en el informe: es una lectura de la **posición** (número de cuerdas), no la razón 2:1 en **valores** de Julien y Rojas. Urton aclara que los valores de los dos lados no guardan esa razón (p. 123).

### B2. Regla de Locke (cuerda superior = suma de las colgantes que ata; Urton 2025, p. 80; `lecturas.md` §8.3)
- Usa las cuerdas con `okr_classification = 'T'` **de nivel 1** (están en la secuencia de colgantes). Las T de nivel −1 no tienen posición en la secuencia: cuéntalas y repórtalas como **no evaluables**.
- Para cada T con valor conocido: **bloque anterior** = las colgantes no T desde la T previa (o el inicio) hasta la T; **bloque posterior** = desde la T hasta la siguiente T (o el final). Cada bloque es evaluable si tiene ≥ 2 cuerdas y todas con valor conocido. Coincidencia = T igual a la suma del bloque (exacta), y aparte "cercana" (≤ 1 %, con T ≥ 20).
- **Nulo N1v:** permuta los valores conocidos de las cuerdas **no T** entre las posiciones conocidas no T de la ficha (las T conservan su valor y su sitio). B = 999. p por ficha (número de coincidencias exactas) y global (total de coincidencias exactas real frente a nulo).
- Control: QU0001 (el ejemplo de la guía oficial), la T n.º 7 = 101 = suma de las cuerdas 1–6.
- El OKR no dice qué colgantes ata cada T: el bloque se infiere por la posición. Dilo.

### B3. Totales que se dividen en partes, dentro de la ficha (control positivo QU0131; Urton 2025, fig. 32 y 34, pp. 68–70)
- **Bloques** = rachas de grupos completos consecutivos, de longitud L ∈ [4, 40] cuerdas.
- **Hit de suma interna:** un bloque total X y k ∈ {2, …, 5} bloques parte de la **misma longitud L**, todos sin solaparse entre sí, en la misma ficha, y las partes **consecutivas entre sí** (pueden estar antes o después de X, no necesariamente pegadas a X). Suma posición por posición de las partes (posición conocida solo si los k valores lo son). Por posición: igual, cercana (a, b ≥ 20 y |a − b| ≤ 1 % del mayor), distinta o no evaluable. Hit si n_eval ≥ 5, (iguales + cercanas) / n_eval ≥ 0,8, al menos 3 coincidencias con valor ≥ 10, y al menos 2 partes aportan un valor no nulo en ≥ 3 posiciones que coinciden.
- **Reparto proporcional:** en cada hit, la parte j se lleva la fracción s_ij = parte_ij / total_i en cada posición i con todo conocido y total ≥ 10. Reporta la media y el coeficiente de variación de s_j por parte. "Reparto constante" si el CV de todas las partes es ≤ 0,05. (Para QU0131 try-9 midió 33,9 / 42,6 / 23,5 %; compruébalo, pero no lo codifiques.)
- **Nulo N1v** (valores permutados entre las posiciones conocidas de la ficha; grupos fijos), B = 999. p_ficha = (1 + #{réplicas con algún hit de puntaje ≥ el real}) / (B + 1), con puntaje = número de coincidencias no triviales del mejor hit.
- **Controles positivos:** QU0131 (G2 + G3 + G4 = G1, 8 posiciones; debe salir por la búsqueda genérica, sin codificar la ficha, con p ≤ 0,01; esperado 7 de 8 exactas y una por 1) y QU0048 (try-9: cuerdas 1–18 = 19–36 + 37–54; reporta si sale).
- No dupliques try-9 entre fichas: aquí solo dentro de la ficha. Compara tus hits con los intra-ficha de `try-9/out/bloques/hits_suma.csv` y `hits_prop.csv` (leyendo el CSV).

### Salidas (en `try-10/out/posicion/`)
`proporcional.csv` (por ficha: secuencia de tamaños efectivos, S_12, pares, p, q, region), `proporcional_global.csv` (total y por región), `locke.csv` (una fila por T de nivel 1 con valor: valores, sumas de los dos bloques, coincidencia), `locke_global.csv`, `sumas_internas.csv` (hits con posiciones, valores alineados en texto, conteos, fracciones, CV, p), `controles.md`, y una figura por análisis (real frente a nulo). `try-10/POSICION.md` (≤ 200 líneas): método, controles, tests globales (total y por región), top 10 de cada análisis, comparación con try-9, qué no se pudo evaluar y límites.

---

## Qué no hay que afirmar
- Que un quipu "es" un quipu de Huánuco o de 6 categorías: es **estructura compatible**.
- Que un formato de 6 unidades implica las mismas categorías o el mismo orden de servicios: el contenido no se puede evaluar.
- Que el 1:2 en número de cuerdas es la razón 2:1 en valores.
- Que una T igual a la suma del bloque vecino prueba qué colgantes ata.
- Que QU0131 es un hallazgo nuestro: la suma está publicada (Ascher; Urton 2025 con análisis de Kononenko). Lo nuestro es reproducirla con una búsqueda genérica con nulo y, si sale, la proporción constante.
