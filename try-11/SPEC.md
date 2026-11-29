# try-11 · El orden como evidencia (enfoque final 1) — SPEC

> Escrita el 29-nov antes de correr el corpus. Operacionaliza las **respuestas del mentor**
> (`docs/fuentes/mentoria.md`, M1–M13): «lo que determina la función es el orden» (M5), «el orden mayor es más
> determinante» (M6), «orden sí es estándar; colores no» (M13), «la comparación es por categorías y por macro
> categorías» (M1) y «sin nudos = 0» (M10, con la regla del **cero verificado**).

Lee antes: `AGENTS.md` (reglas de datos y «Errores ya corregidos»), `docs/fuentes/mentoria.md` (entero),
`docs/lecturas.md` §3 (Puruchuco) y §8 (Urton 2025), `docs/huanuco.md`, `try-10/README.md`,
`try-5-m/comun.py` (zonas V1–V4; lo importas, no lo modifiques).

## 0. Reglas
- Escribe **solo** en `try-11/` (`orden.py`, `out/`, `README.md`). No toques otros directorios, no hagas
  commits, sin red. `.venv/bin/python try-11/orden.py` desde la raíz (completo **≤ 15 min**; `--quick` ≤ 2 min).
  Semilla 2026 (`numpy.random.default_rng`). ≤ 1,5 GB de RAM (hay otros procesos).
- **Ficha** = (`quipu_id`, `record_index`), nivel 1, orden `recorded_order, cord_id` (M7: «siempre desde la
  izquierda»). **Grupo** = cuerdas consecutivas con el mismo `okr_group_id`; hueco = `group_spacing_cm` del grupo
  (espacio después; uno por grupo; vacío no se estima).
- **Tres reglas de valor** (columna `regla` en todas las salidas):
  - `R0` NULL ≠ 0: valor solo si `value_status='available'` (la regla de los intentos anteriores).
  - `R1` todo `no_knots` = 0 (para mostrar por qué no basta).
  - **`R2` cero verificado (principal):** `no_knots` + terminación en {K, U, D} → 0; terminación B, R, C, vacía o
    sin dato → NULL; `invalid_contribution`/`omitted_knots` → NULL. Terminación: `data/large/quipus.sqlite`,
    `okr_cord.TERMINATION`, unión `okr_cord.CORD_ID = CAST(substr(cord.cord_id, instr(cord.cord_id,'cord:')+5) AS INT)`
    solo para `cord.cord_id LIKE 'okr:%'` (las `as1_as9:` no tienen terminación → NULL).
- **Hueco medido (nuevo, principal).** Comprobado el 29-nov: `group_spacing_cm` (= `okr_cord_cluster.SPACING`)
  **no significa lo mismo en todas las fichas**: en 178 de 368 quipus con ≥ 4 grupos anchos coincide con el hueco
  hasta el grupo siguiente, pero en 150 coincide con el **ancho del grupo** (`END_POSITION − START_POSITION`;
  p. ej. QU0552, QU0506, QU0048). Por eso el hueco principal es el **medido**:
  `hueco_g = START_POSITION(g+1) − END_POSITION(g)` en `data/large/quipus.sqlite`, tabla `okr_cord_cluster`
  (`CLUSTER_LEVEL = 1`, unión `okr_cord_cluster.CLUSTER_ID = cord.okr_group_id`; ordena por `ORDINAL`/posición).
  Vacío si falta una posición o si la ficha es `as1_as9:` (entonces usa `group_spacing_cm` y marca
  `hueco_fuente = 'SPACING'`). Un hueco negativo o absurdo (> 100 cm) → vacío. Sensibilidad: `group_spacing_cm`
  tal cual. Pasa el hueco medido como `sp` a `comun.zonas` (V2 compara huecos internos y externos).
- **Integridad física (nuevo).** Una cuerda **rota** (terminación B) pierde la parte baja, que es donde van las
  unidades: su valor puede estar truncado (infla los múltiplos de 10). Columna por ficha `frac_rotas` (cuerdas B /
  cuerdas con terminación) y regla de sensibilidad **`R3` estricta** = R2 pero con toda cuerda B o R → NULL.
  Reporta los candidatos con `frac_rotas > 0,5` (p. ej. QU0136: 19 de 23 rotas) y si siguen con R3.
- **QU1001** = referencia depurada: cuerdas 1–21, grupos G1–G4 (`try-5-m/comun.cargar_huanuco`). Nunca compite.
  El cierre 500/500 no entra en nada. Controles marcados `control=True`, no excluidos: QU0287, QU0297, QU0288,
  QU0292, QU0290, QU0291, QU0131, QU0067, QU0048.
- Región: reutiliza `comun.region`. Salidas CSV con `quipu_id, record_index, alias, museum, provenance, region,
  control, regla`.
- Informe `try-11/README.md` en español, ≤ 220 líneas: qué se evaluó, qué coincidió y **qué no se pudo evaluar**.
  «Estructura compatible», nunca «traducción». Incluye una tabla «Respuesta del mentor → cómo se operacionalizó →
  resultado».

## 1. Validar la regla del cero con Puruchuco (control publicado)
Relación publicada (Urton y Brezine 2007; `lecturas.md` §3): A + B + C de UR068 (QU0292, cuerdas 14–33, 34–53,
54–73) = UR067 (QU0291, cuerdas 13–32) y ≈ UR066 (QU0290, cuerdas 13–32), posición por posición.
- Para R0, R1 y R2: por posición, `igual`, `cercana` (|d| ≤ max(1; 0,2 %)), `distinta`, `no evaluable`.
  Las discrepancias publicadas son 2.904/2.908 y 161/162. Reporta la tabla por posición (con `value_status` y
  terminación de cada cuerda implicada) y el resumen por regla. Lo esperado: R1 mete errores en QU0291 #28 y
  QU0290 #31 (cuerdas rotas); R2 no.
- Resumen del corpus: cuántas cuerdas de nivel 1 pasan de NULL a 0 con R2 (total y por región), y cuántas fichas
  ganan al menos un grupo con suma conocida.

## 2. Orden de las 6 categorías (nivel «categorías», M1 + M6 + M13)
- Zonas = `comun.zonas(f)` (V1 2+4, V2 espacio, V3 alterna, V4 serie): la estructura no depende de los valores.
- Para cada zona: `tamaños` (cuerdas por unidad) y `sumas` por unidad con la regla vigente (NULL si una unidad
  tiene un NULL).
- Estadístico `S_tam` = máx. sobre referencias de `1 − ½·Σ|t/Σt − r/Σr|` con r ∈ {4-2-1-4-1-3 (ficha QU1001),
  2-2-1-4-1-3 (documento 1549 sin oro ni plata)}; `S_sum` igual con r ∈ {360:440:240:180:40:120,
  180:440:240:180:40:120}.
- **Nulo de orden mayor exacto:** las 720 permutaciones del orden de las 6 unidades (cada una conserva su
  contenido). `p = #{π : S(π) ≥ S(id)} / 720` (con la identidad). Guarda la pmf de cada zona para calcular
  esperados exactos.
- **Control negativo de orden:** las mismas pruebas con las referencias **invertidas** (3-1-4-1-2-4, etc.).
  Si el corpus da tantos aciertos con el orden invertido como con el canónico, la señal no es del orden de Huánuco.
- **Global:** observados con p ≤ 0,05 (y ≤ 0,01) frente a esperados = Σ_z P_nulo,z(p ≤ α) (exactos, discretos),
  con p de la Poisson-binomial (programación dinámica). Por variante, por región y por regla. Lo mismo invertido.
- **QU1001** (zona 7–21): p_tam y p_sum (debe dar ≈ 1/720 salvo empates).
- **Potencia** (200 anfitrionas reales con semilla; insertar en una frontera de grupo al azar): el bloque local de
  QU1001 (cuerdas 7–21 con sus grupos y tramos), con los colores **reasignados a la paleta de la anfitriona**
  (M13: el color es local), a escalas ×1, ×1/10 y ×5, con ruido (20 % de cuerdas con ±10 % y 10 % a NULL).
  Mide: ¿aparece la zona? ¿p_tam ≤ 0,05? ¿p_sum ≤ 0,05? **Señuelo:** el mismo bloque con las 6 unidades en orden
  barajado (debe dar ≈ 5 %).

## 3. Orden mayor en la ficha (nivel «grupos», M5 + M6) y contraste con el orden menor
Por ficha, con las sumas de grupo (R2; desconocida si el grupo tiene un NULL):
- `E_prop`: pares de grupos **vecinos** con sumas conocidas ≥ 10 en razón exacta 1:1, 2:1 o 10:1.
- `E_total`: grupos cuya suma = suma de los k grupos **siguientes** o **anteriores** (k = 2…6, todos conocidos),
  exacta o |d| ≤ max(1; 1 %) (total al principio o al final: *Textos andinos*, `lecturas.md` §4; QU0131).
  **Con R1/R2 hay ceros: un grupo de suma 0 no cuenta como sumando ni como total**, y se exigen ≥ 2 sumandos con
  suma > 0 (si no, el cero fabrica igualdades triviales x = x + 0). Igual en `E_prop` (sumas ≥ 10).
- `E_forma`: pares de grupos vecinos con el mismo número de cuerdas (≥ 2).
- **Nulo de orden mayor:** permutar el orden de los grupos (cada grupo conserva sus cuerdas, valores y NULL),
  B = 9.999 (199 en `--quick`). p por ficha y estadístico, BH entre fichas.
- **Orden menor (contraste):** `e_prop` = pares de **cuerdas** vecinas dentro del mismo grupo, valores conocidos
  ≥ 10, en razón 1:1, 2:1 o 10:1; nulo = permutar cuerdas dentro de cada grupo (N1g), B = 9.999.
- **Global:** para cada estadístico, suma del corpus real frente a la distribución de la suma nula (mismas réplicas),
  z, p; y fichas con p ≤ 0,05 frente a las esperadas por calibración. **Pregunta del mentor:** ¿qué orden tiene más
  estructura no casual, el mayor o el menor? Responde con los z globales comparables (y por región).
- Controles: QU0131 (G1 = G2 + G3 + G4 → `E_total`), QU0048, QU0287 (columnas de 20 → `E_forma`), QU0292, y QU1001
  (reporta lo que salga, aunque no tenga hits: sus grupos no están en razón exacta).

## 4. Macro categorías (M1, informativo)
Para cada ficha: en el hueco **mayor** (si es único y conocido), totales izquierda/derecha (R2) y razón
min/max. QU1001 depurado: 1.500 / 1.380 = 0,92. Columna `macro_balance`; cuántas fichas tienen razón ≥ 0,8 en su
hueco mayor frente a lo esperado si el hueco mayor estuviera en cualquier otra frontera (proporción entre las
fronteras de la ficha). Solo informa.

## 5. Candidatos
Ranking de fichas por Fisher de (mejor p de orden de categorías de la ficha × n.º de zonas, tope 1) y (mín. p de
orden mayor × 3 estadísticos, tope 1), con los que estén evaluados; `n_pruebas`. BH. Marca `robusto_R0` si también
sale con R0. Top 10 con diagrama (`comun.diagrama`) y detalle (zona, tamaños, sumas, p's, macro_balance).

## 6. Salidas en `try-11/out/`
`cero_puruchuco.csv`, `cero_resumen.csv`, `zonas_orden.csv`, `orden_global.csv`, `potencia.csv`,
`grupos_orden.csv` (por ficha), `orden_mayor_menor.csv` (global), `macro.csv`, `ranking.csv`, `controles.csv`,
`diagramas.txt`, y tres figuras PNG limpias (fondo blanco, sin título dentro, ejes legibles, 150 dpi):
`fig_cero.png` (Puruchuco: aciertos/errores/no evaluables por regla), `fig_orden.png` (observados vs esperados,
canónico vs invertido, por regla), `fig_mayor_menor.png` (z global del orden mayor frente al menor por
estadístico). Termina con un resumen en consola: tiempos, validación del cero, QU1001, global canónico vs
invertido, potencia, mayor vs menor, top 5.
