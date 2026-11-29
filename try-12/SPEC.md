# try-12 · Sumas de Ascher con el Khipu Field Guide como control externo (enfoque final 2) — SPEC

> Escrita el 29-nov antes de correr el corpus. Pregunta 3: ¿las sumas que detectamos son una regularidad o
> coincidencias? Tres apoyos nuevos: (1) el **Khipu Field Guide** (KFG, Ashok Khosla) publica las 6.956 sumas
> colgante-colgante que su detector encontró, con criterios explícitos: es un **control externo** para nuestro
> detector; (2) el propio KFG (apéndice 3) muestra que **khipus aleatorios también dan sumas** (1,8 por cuerda), así
> que contar sumas no basta: hace falta un nulo; (3) las respuestas del mentor (`docs/fuentes/mentoria.md`): el
> orden mayor es lo más determinante (M6) y sin nudos = 0 (M10, con el **cero verificado**).

Lee antes: `AGENTS.md` (reglas de datos, sobre todo la 1 y los errores 10–12), `docs/fuentes/mentoria.md`,
`docs/lecturas.md` §3, §4 y §8, `try-10/README.md` (B2 Locke y B3 sumas internas) y `try-5-m/comun.py` (para
`zonas`, `region` y `cargar_huanuco`; impórtalo sin modificarlo).

## 0. Reglas
- Escribe **solo** en `try-12/` (`kfg.py`, `sumas.py`, `out/`, `README.md`). No toques otros directorios ni
  `try-12/kfg_cache/` salvo para leer. No hagas commits. Sin red (la caché ya está). `.venv/bin/python` desde la raíz:
  `try-12/sumas.py` (completo **≤ 15 min**) y `--quick` (≤ 2 min). Semilla 2026. Puedes usar **numba** (instalado)
  para el detector dentro de los nulos. ≤ 1,5 GB de RAM.
- **Ficha** = (`quipu_id`, `record_index`), nivel 1, `recorded_order, cord_id`. QU1001 no compite.
- **Reglas de valor** (columna `regla`): `R0` NULL ≠ 0 (solo `available`); **`R2` cero verificado (principal):**
  `no_knots` con terminación K/U/D → 0, el resto NULL (terminación en `data/large/quipus.sqlite`, `okr_cord.TERMINATION`,
  unión `okr_cord.CORD_ID = CAST(substr(cord.cord_id, instr(cord.cord_id,'cord:')+5) AS INT)` para `cord_id LIKE 'okr:%'`);
  `R3` estricta = R2 con toda cuerda de terminación B o R → NULL (una cuerda rota puede tener el valor truncado).
- Controles marcados, no excluidos: QU0287, QU0297, QU0288, QU0292, QU0290, QU0291, QU0131, QU0067, QU0048, QU0001.
- **Duplicados** (`AGENTS.md`, error 12): familias QU0118↔QU0458 (el mismo quipu leído al revés; el KFG también
  lo da: «KH0473 was identified by Winston Wright as a duplicate of KH0121») y QU0269↔QU0434. En los tests globales
  cuenta cada familia **una vez** (quédate con la de menor `quipu_id`) y repórtalo.
- Informe `try-12/README.md` en español, ≤ 220 líneas. Qué se evaluó, qué coincidió, **qué no se pudo evaluar**.
  «Estructura compatible», nunca «traducción». Cita el KFG con la URL de cada página que uses
  (`https://www.khipufieldguide.com/notebook/analyses/ascher_sums_overview.html` y las de §1).

## 1. `kfg.py`: datos públicos del KFG
- Parsea `try-12/kfg_cache/db_pps.html` (tabla de las 6.956 sumas colgante-colgante; fuente
  `https://www.khipufieldguide.com/notebook/fieldmarks/analyses/database/pendant_pendant_sum_relation.html`) y
  `notebook_fieldmarks_index.html` (Ascher Sum Browser, conteos por khipu; fuente
  `https://www.khipufieldguide.com/notebook/fieldmarks/index.html`). Los parsers de referencia están en
  `kfg_cache/parse_db.py` y `kfg_cache/parse_sums.py` (ojo: en el Browser las columnas `num_group_sums` y
  `num_group_sum_bands` están rotuladas al revés). Si falta la caché, `kfg.py` la descarga de esas URLs (no la
  versionamos).
- **Cruce de identificadores:** el `name`/`kfg_id` del KFG (KH0134, KH0300…) es el `okr_id` de nuestro corpus
  (`data/medium` `source_record.okr_id`, o `quipu.okr_ids`), p. ej. QU0131 → KH0134, QU0287 → KH0300. Reporta
  cuántas fichas cruzan.
- Columnas de la tabla PP: `name`, `sum_cord_name` (p. ej. `p24`), `sum_cord_index` (`[grupo, posición]`, base 0),
  `sum_cord_value`, `num_summand_cords`, `handedness` (entero con signo), y la cadena de sumandos
  `COLOR@[g, i]:valor + …` (última columna). Úsala para ubicar cada suma del KFG en nuestra ficha.

## 2. Nuestro detector de sumas colgante-colgante (criterios del KFG, `ascher_sums_overview.html`)
- Total = una cuerda de valor ≥ 11. Sumandos = un tramo **contiguo** de cuerdas a su derecha o a su izquierda (las
  de valor 0 dentro del tramo se saltan y no cuentan como sumandos), con **≥ 2 sumandos > 0** (sensibilidad: ≥ 3),
  ventana ≤ 250 cuerdas, coincidencia **exacta**, sin exigir mismo grupo ni color. Si hay varias, la de menos
  sumandos (navaja de Occam, como el KFG). Una cuerda NULL corta el tramo (no se sabe su valor).
- `handedness`: derecha = total a la izquierda de los sumandos.
- Por ficha: `n_sumas`, `n_derecha`, `n_izquierda`, posición relativa de las sumas grandes.

## 3. Validación externa (¿nuestro detector reproduce al del KFG?)
- Por ficha cruzada: Spearman entre nuestro `n_sumas` (R2) y el del KFG; y **recall/precisión por suma**: una suma
  del KFG se considera recuperada si encontramos una suma con el mismo total en la misma cuerda (mapea
  `[grupo, posición]` a nuestro orden; si el mapeo falla, intenta por valor del total y valores de los sumandos, y
  cuenta los fallos de mapeo aparte). Reporta R0 vs R2: el KFG trata el cero como valor (`DatabaseBuild.html` §4.14),
  así que R2 debería acercarse más. Explica las diferencias que queden (versiones del KFG, cuerdas T, subsidiarias).

## 4. ¿Regularidad o coincidencia? (nulos dentro de la ficha)
El KFG reconoce que el azar da sumas (apéndice 3: «1.8 sums exist for every pendant cord»; los aleatorios dan
menos sumandos, totales mayores y reparto 50/50 entre derecha e izquierda, frente a ≈ 60/40 en los reales).
- Nulos (las posiciones NULL quedan fijas; B = 199 por ficha, 19 en `--quick`):
  - **N-orden-mayor:** permutar el orden de los grupos (cada grupo conserva sus cuerdas) — M6.
  - **N1g:** permutar valores conocidos dentro de cada grupo — orden menor.
  - **N1v:** permutar valores conocidos en toda la ficha.
- Estadísticos: `n_sumas` y fracción derecha `f_der`. p por ficha (cola superior para `n_sumas`), BH entre fichas.
- Global (con duplicados una vez): suma real del corpus frente a la distribución nula de la suma (mismas réplicas),
  z y p; fichas con p ≤ 0,05 frente a las esperadas; `f_der` real frente a nula. Por región (`comun.region`) y
  por regla (R0, R2, R3). **Pregunta del mentor (M6):** ¿qué nulo destruye más sumas, el de orden mayor o el menor?
- **Controles:** QU0131 (G1 = G2 + G3 + G4; el KFG lo registra como 7 sumas *indexed*), QU0001 (T = 101), QU0287/UR063
  (el KFG le da 7 sumas PP), QU0290/QU0291 (el KFG da 1 y 0). Reporta lo que salga.
- **Potencia:** inserta en 100 fichas reales (semilla) un bloque «total + sumandos» sintético (un total igual a la
  suma de 3–6 cuerdas contiguas tomadas de la anfitriona) y mide si la ficha pasa a p ≤ 0,05 con N-orden-mayor.

## 5. Las sumas y el formato de Huánuco
- QU1001 depurado no tiene cuerdas-suma (sus totales son implícitos): dilo. Para cada ficha con zonas de 6 unidades
  (`comun.zonas`), ¿la zona contiene o limita con totales detectados (un total cuyo tramo de sumandos coincide con la
  zona o con 2+ de sus unidades)? Cuenta real frente a N-orden-mayor. Informativo.

## 6. Auditoría de candidatos (`out/auditoria.csv`, tabla en el README)
Para cada quipu con ≥ 2 apoyos en `docs/consenso_metodos.csv` (léelo; no copies la lista) más los 10 primeros de este
intento: `frac_rotas` (terminación B / con terminación), familia de duplicados, `n_sumas` y p (R2 y R3), conteos del
KFG (PP, indexed, colored, top cords, group-group del Browser), `tiene_hueco_medido`, región, y una columna
`advertencias` (p. ej. «19/23 cuerdas rotas: valores posiblemente truncados» para QU0136; «duplicado de …»).

## 7. Salidas en `try-12/out/`
`kfg_cruce.csv`, `validacion_externa.csv` (por ficha) y `validacion_resumen.csv`, `sumas.csv` (una fila por suma
detectada con R2), `fichas.csv` (por ficha y regla: n_sumas, f_der, p por nulo, q), `global.csv`, `controles.csv`,
`potencia.csv`, `formato_sumas.csv`, `auditoria.csv`, y figuras PNG limpias (fondo blanco, sin título dentro, 150 dpi):
`fig_validacion.png` (nuestro n_sumas frente al del KFG, escala log1p, con la diagonal), `fig_nulos.png` (suma real
del corpus frente a la nula para cada nulo y regla), `fig_handedness.png` (f_der real frente a nula).
Termina con un resumen en consola: tiempos, cruce, validación externa (Spearman, recall), global por nulo, f_der,
controles, potencia y auditoría.
