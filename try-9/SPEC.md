# try-6 · Contabilidad administrativa: bloques paralelos y totales decimales

Lee antes `AGENTS.md`, **`docs/lecturas.md`** (es la base de esta especificación) y `docs/datos.md`. No hace falta leer los PDF de `docs/books/`.

## 0. Reglas comunes (los dos módulos)

- Hay **dos módulos con dos implementadores distintos**. Cada uno escribe **solo** sus propios archivos:
  - **Módulo 1 (bloques):** `try-6/bloques.py`, `try-6/out/bloques/` y `try-6/BLOQUES.md`.
  - **Módulo 2 (totales):** `try-6/totales.py`, `try-6/out/totales/` y `try-6/TOTALES.md`.
  - No toques nada más: ni `data/`, ni `docs/`, ni los otros `try-*`, ni `AGENTS.md`, ni el archivo del otro módulo. No hagas commits. No hay red: no instales nada.
- Usa solo `.venv/bin/python`, que ya tiene numpy 2.5, pandas 3.1, scipy 1.18, numba 0.68 y matplotlib. Los comandos se lanzan desde la raíz del repo: `.venv/bin/python try-6/<modulo>.py` (completo, ≤ 15 min) y `--quick` (≤ 2 min, con menos iteraciones). Las rutas son relativas al script (`Path(__file__)`).
- **Datos:** `data/medium/quipus.sqlite`, tabla `cord` (`cord_id, quipu_id, record_index, recorded_order, total_value, color_pattern, value_status, color_status, okr_level, parent_cord_id, okr_group_id, group_spacing_cm`), y tabla `quipu` (`quipu_id, alias, museum, provenance, okr_ids`).
  - **Ficha** = (`quipu_id`, `record_index`). Usa solo cuerdas de nivel 1 (`okr_level = 1`), ordenadas por `recorded_order, cord_id`. Hay 587 fichas con cuerdas de nivel 1.
  - **Valor** = `total_value` si `value_status = 'available'`; en cualquier otro caso es **NULL** (NaN). **Nunca se imputa 0.** Cualquier suma que toque un NULL es desconocida, y el bloque se marca como incompleto.
  - **Grupo** = cuerdas consecutivas con el mismo `okr_group_id`. Si el id es NULL o ≤ 0, el grupo es desconocido. Hay frontera de grupo cuando el id cambia.
  - **Color** = `color_pattern` (códigos Ascher, `:` = jaspeado; vacío = desconocido).
- **QU1001** (Huánuco) está en `data/huanuco/quipus.sqlite`, con la misma tabla `cord`. Su `okr_group_id` está vacío: los grupos salen de la vista `model_group_spacing` (`first_order`..`last_order`: G1 = 1–2, G2 = 3–6, G3 = 7–12, G4 = 13–21, G5 = 22–24, G6 = 25, G7 = 26). **Es la referencia, nunca un candidato:** no entra en los rankings del corpus.
- **Sensibilidad `--no-knots-cero`** (opcional y siempre etiquetada): trata como 0 **solo** los `value_status = 'no_knots'`. Nunca entra en el análisis principal. En Puruchuco, ese supuesto falla 2 de 4 veces (`docs/lecturas.md` §3), y el informe tiene que decirlo.
- **Semilla 2026** (`numpy.random.default_rng`, o `SeedSequence` si hay paralelismo). Documenta el número de iteraciones y el tiempo de cada corrida.
- **Todos los parámetros van en un diccionario `CONFIG` al principio del script**, fijados antes de correr el corpus. Si un control positivo falla, **no ajustes los parámetros en silencio para que pase**: repórtalo y explícalo.
- **Informe en español, corto (≤ 200 líneas)**. Siempre dice qué se evaluó, qué coincidió y **qué no se pudo evaluar**. Las coincidencias son "estructura compatible", nunca "traducción". No fuerces coincidencias.
- Los CSV de salida incluyen `quipu_id`, `record_index`, `alias`, `museum` y `provenance`.
- Al final, compara con los candidatos de los otros intentos: `try-3/out/ranking.csv` (el oficial, árbol de sumas; top: QU0329, QU0051, QU0502, QU0150, QU0420), el top 5 de try-4 (QU0413, QU0163, QU0125, QU0501, QU0485) y el top 5 de try-5 (QU0333, QU0110, QU0193, QU0492, QU0191).

---

## Módulo 1 · `bloques.py`: relaciones entre bloques paralelos (implementa codex)

### Hipótesis
En Puruchuco (Urton y Brezine 2005, 2007), la contabilidad administrativa se ve en **bloques paralelos**: tramos de la misma longitud y la misma seriación de color, cuyos valores se **suman posición por posición** para dar un bloque de otro quipu, se **duplican** en otro quipu (control) o son **proporcionales** entre sí (el reparto de Lupaca, el 120:60 de Huánuco). Ninguno de nuestros detectores anteriores prueba sumas de vectores: todos prueban sumas escalares.

### Definiciones
- **Bloque fuente** = un tramo contiguo de **grupos completos**: empieza en una frontera de grupo y acaba en otra. Tiene longitud L (en cuerdas).
- **Partición paralela** (fuente de R-SUMA): k ∈ {2,…,6} bloques fuente **consecutivos** de la misma longitud L ∈ [4, 40] dentro de una ficha X, con una coincidencia media de color, posición a posición y entre cada par de bloques, ≥ 0,5. Esa coincidencia se calcula sobre las posiciones con color conocido en ambos bloques, comparando códigos idénticos.
- **Vector suma** S = suma posición por posición de los k bloques. La posición i es conocida **solo si los k valores son conocidos**.
- **Ventana objetivo** = cualquier tramo de L cuerdas consecutivas de cualquier ficha Y. Puede ser Y ≠ X, o la misma X sin solaparse con las fuentes. **No** tiene que estar alineada con los grupos: en UR066 el objetivo empieza en mitad de un grupo.
- **Comparación posición a posición** (solo en las posiciones conocidas en ambos lados):
  - igual: `a == b`;
  - cercana: `a ≥ 20`, `b ≥ 20` y `|a − b| ≤ 0,01 · max(a, b)`;
  - distinta: el resto;
  - no evaluable: hay un NULL en algún lado.
- **Criterio de hit:**
  - n_eval ≥ 5;
  - (iguales + cercanas) / n_eval ≥ 0,8;
  - al menos 3 coincidencias **no triviales** (iguales o cercanas con valor objetivo ≥ 10);
  - en R-SUMA, además, al menos 2 de los k bloques aportan un valor no nulo en ≥ 3 de las posiciones que coinciden. Así se evita que una "suma" sea en realidad la copia de un solo bloque.
- **Puntaje de información** I = Σ sobre las posiciones que coinciden de −log10 f(v) − 1 por cada posición distinta. f(v) es la frecuencia del valor v entre todos los valores conocidos de nivel 1 del corpus, con un mínimo de 1/N. Coincidir en 2.904 vale mucho; coincidir en 1 vale casi nada.
- **Búsqueda tipo BLAST:**
  1. Indexa todas las posiciones del corpus con valor ≥ 10 (valor → lista de (ficha, posición)).
  2. Para cada S, toma sus posiciones con valor ≥ 10 como semillas. Cada coincidencia exacta vota por (ficha Y, desplazamiento).
  3. Verifica por completo los candidatos con ≥ 2 votos.
  4. Usa numba o numpy donde haga falta para no pasarte del tiempo.

### Tres tipos de relación
1. **R-SUMA:** la partición paralela de X suma una ventana de Y.
2. **R-DUP** (quipus que coinciden o duplicados): un bloque fuente de X con L ≥ 8 coincide con una ventana de Y ≠ X. Exige al menos 4 coincidencias no triviales.
   - Junta los hits solapados de cada par de fichas en un alineamiento máximo y reporta el mejor por par.
   - Reporta la coincidencia de color en bruto y con la mejor correspondencia biyectiva de colores. UR066 y UR067 difieren en una sustitución (marrón oscuro → gris verdoso).
   - Marca "posible duplicado de catálogo" cuando la ventana cubre ≥ 90 % de la ficha más corta con coincidencia ≥ 0,95.
3. **R-PROP** (bloques proporcionales), **solo dentro de una misma ficha:**
   - Los dos bloques A y B son bloques fuente que no se solapan, tienen la misma longitud L ≥ 4 y una coincidencia de color ≥ 0,5.
   - Se usan las posiciones con ambos valores conocidos y ≥ 1. Se calcula c = mediana(Bᵢ/Aᵢ), y se exige |c − 1| ≥ 0,15 y c ∈ [1/20, 20].
   - Una posición es proporcional si |Bᵢ − c·Aᵢ| ≤ max(1, 0,05·c·Aᵢ). Admite redondeos como el 46/47 de Lupaca.
   - Hay hit si hay ≥ 4 posiciones con max(Aᵢ, Bᵢ) ≥ 10, ≥ 80 % de ellas son proporcionales y ≥ 4 son proporcionales con valores ≥ 10.
   - Reporta c y si es una razón simple (2, 3, 4, 5, 10, 1/2, 1/3, 1/4, 1/5, 1/10, 3/2 o 2/3, con un margen del 3 %).
   - Las R-PROP entre fichas distintas **no se evalúan**. Dilo en el informe.

### Nulo y significación
- **Nulo N1v:** R = 20 réplicas del corpus (3 en `--quick`). En cada ficha se permutan los valores entre las posiciones conocidas. Las posiciones NULL, los colores y los grupos quedan fijos, así que los bloques candidatos son los mismos y solo se rompe la aritmética.
- Corre **la misma búsqueda** sobre cada réplica.
- **Por tipo:** número de hits real frente a la media y el intervalo del 95 % del nulo, con p empírico = (1 + #{nulo ≥ real}) / (R + 1).
- **Por hit:** p_hit = (1 + #réplicas con algún hit del mismo tipo y I ≥ I_hit) / (R + 1). Es un control para todo el corpus.

### Controles positivos (se corren primero y se imprime una tabla)
- **P1 (obligatorio):** la búsqueda genérica, **sin nada codificado a mano**, debe encontrar la R-SUMA de QU0292 (UR068) a QU0291 (UR067) y a QU0290 (UR066).
  - Fuentes: cuerdas 14–33, 34–53 y 54–73 (k = 3, L = 20, alineadas con los grupos).
  - Objetivos: las cuerdas 13–32 de cada uno.
  - Esperado (`docs/lecturas.md` §3): contra UR067, 11 iguales y 2 cercanas (2.904/2.908 y 161/162) con 7 NULL; contra UR066, 13 iguales y 1 cercana con 6 NULL.
  - Reporta el puesto, I y p_hit.
- **P2 (obligatorio):** R-DUP entre QU0290 y QU0291.
- **P3:** R-DUP entre QU0287 (UR063) y QU0297 (UR073), que es un par publicado. UR073 está roto. Reporta si se encuentra.
- **P4:** QU0288 (UR064) frente a QU0292 (UR068), dos quipus del mismo nivel II. Reporta lo que salga.
- **P5** (comprobación específica, fuera de la búsqueda genérica): UR063 → UR068-B por alineamiento de casillas de color.
  - Las columnas a–f de QU0287 tienen 20, 18, 18, 20, 20 y 15 cuerdas: cuerdas 1–20, 21–38, 39–56, 57–76, 77–96 y 97–111.
  - Divide cada columna en juegos seriados: un juego nuevo empieza en cada cuerda W.
  - Alinea los juegos **desde abajo**, de modo que el último juego de cada columna cae con el último de UR068-B (cuerdas 34–53, 5 juegos × 4).
  - Asigna las casillas por color: W → 1; MB o AB → 2; GG → 3; jaspeado → 4.
  - Suma por (juego, casilla) y compara con UR068-B.
  - El artículo reporta discrepancias en varias posiciones (sus sumas entre paréntesis: 9, 6, 2, 4, 1, 1.247, 44 y 6), así que se espera una coincidencia cercana, no exacta. Reporta iguales, cercanas y distintas.
- **P6:** el control interno de UR063. En cada columna, compara la suma de cada juego con la suma de cada clase de color (en la columna f: 225 = 225, 6 = 6, 2 = 2). Tabla.
- **P7:** los totales de UR068. En el análisis principal son NaN si hay NULL. En la sensibilidad `--no-knots-cero`, compara con el total 3.498, A = 1.430, B = 1.447, C = 621, y con las sumas por juego de C: 1, 5, 10, 50 y 555.
- **Si P1 o P2 fallan, no reportes resultados del corpus como evidencia:** reporta el fallo y su causa.

### Salidas
- En `try-6/out/bloques/`:
  - `hits_suma.csv`, `hits_dup.csv` y `hits_prop.csv`, con los metadatos de las dos fichas, las posiciones, los valores alineados en texto, I, p_hit y los conteos de iguales, cercanas, distintas y NULL;
  - `nulos.csv` (los conteos por réplica);
  - `controles.md`;
  - figuras: real frente a nulo por tipo, y el alineamiento de P1 dibujado.
- `try-6/BLOQUES.md` debe tener:
  - las tablas de los controles;
  - los conteos frente al nulo;
  - los hits del corpus que no son de Puruchuco (los 15 mejores por tipo), con su procedencia y museo;
  - cuántos hits caen en fichas del mismo sitio o museo;
  - el solapamiento con try-3, try-4 y try-5;
  - los límites.

---

## Módulo 2 · `totales.py`: la firma de la asignación (implementa agy)

### Hipótesis
Según Julien (1988) y la visita de 1549 ("de cada cient yndios… tress"), el quipu de Huánuco es una **asignación**: cada valor es un porcentaje de un total ideal decimal (4.000), y la unidad es **el 1 % de ese total (40)**. Urton y Brezine (2007) esperan que las instrucciones del Estado tengan "valores decimales o porciones proporcionales estándar", y que los conteos locales sean interdecimales.

try-4 mostró que **el redondeo de cada cuerda** explica el exceso de subtotales repetidos. La pregunta nueva es otra: **¿los totales, y la unidad ligada al total, son más redondos de lo que permite el redondeo de las propias cuerdas?**

### Definiciones
- **Unidades decimales:** D = [10, 50, 100, 500, 1.000, 5.000, 10.000]. Para un total T ≥ 50:
  - U(T) = max{u ∈ D : 5u ≤ T};
  - T* = U · round(T / U);
  - d(T) = |T − T*| / T.
  - Ejemplos que deben salir así: 4.028 → T* = 4.000, d = 0,70 %; 3.498 → 3.500; 800 → 800; 580 → 600 (3,4 %); 1.880 → 1.900 (1,06 %); 148 → 150 (1,35 %); 2.000 → 2.000.
  - Un total es "redondo" si d ≤ δ = 0,01. Reporta también los exactos (d = 0).
- **Bloques evaluados por ficha** (análisis principal, NULL ≠ 0):
  - **(G)** cada grupo con ≥ 2 cuerdas, todas conocidas, y T ≥ 50;
  - **(R)** cada tramo contiguo de ≥ 2 grupos completos con T ≥ 500, incluida la ficha entera si está completa.
- **Tres estadísticos por ficha:**
  - **S_G** = número de totales de grupo redondos, de los n_G evaluables.
  - **S_R** = min d entre los tramos (R).
  - **S_U** ("unidad del 1 %"): para el tramo (R) con mayor T, u₁ = T* / 100 y S_U = fracción de sus valores que son múltiplos de u₁.
    - Si u₁ es a su vez una unidad decimal o un divisor trivial (1, 5, 10, 50, 100, 500, 1.000), o no es entero, marca `S_U_discriminante = False`: el nulo conserva esa unidad y la prueba no tiene potencia.
    - Para QU1001: T = 4.028, T* = 4.000, u₁ = 40 y es discriminante.
- **Nulo N3c (conserva el redondeo de cada cuerda):**
  - Para cada valor conocido v ≥ 1: r(v) = max{r ∈ [1.000, 500, 100, 50, 10, 5] : v mod r = 0}, o 1 si ninguno lo divide.
  - Candidatos = {m · r(v) : m entero ≥ 1, m·r(v) ∈ [0,75v; 1,25v]}. Muestreo uniforme.
  - Un valor con un solo candidato es **inmóvil**. Reporta la fracción de valores inmóviles de los bloques evaluados. Si pasa de 0,5, marca `N3c_poco_informativo`.
  - La estructura (NULL, grupos y colores) queda fija.
  - B = 999 réplicas por ficha (99 en `--quick`).
  - p = (1 + #{nulo tan extremo como lo observado}) / (B + 1), **recalculando T*, U y u₁ en cada réplica con el mismo procedimiento**.
  - BH entre fichas, por estadístico.
- **Contraste con N2** (jitter continuo de ±20 % redondeado a entero, que destruye el redondeo): calcula los mismos estadísticos globales para mostrar cuánto del exceso se debe solo al redondeo de cada cuerda.
- **Tests globales** (la pregunta 3):
  - total de totales de grupo redondos en el corpus, real frente a nulo: la réplica b usa la réplica b de cada ficha;
  - número de fichas con S_R ≤ δ;
  - número de fichas con p_U ≤ 0,05 entre las discriminantes.
  - Cada uno con N3c y con N2.
- **Calibración:** toma 200 réplicas nulas como si fueran fichas observadas y calcula su p con réplicas nulas nuevas. La tasa de p ≤ 0,05 debería rondar el 5 %. Reporta la tabla.
- **Perfil del género, fijado antes del ranking:** evalúa QU1001 con el mismo código, usando los grupos de `model_group_spacing`. **Solo entran en el ranking los estadísticos en los que QU1001 tenga p ≤ 0,05.**
  - Si QU1001 no pasa ninguno, **dilo claramente** y no armes un ranking como si lo hubiera. Es un resultado válido: significaría que la firma de Huánuco está en las cuerdas y no en los totales.
  - Expectativa honesta: G1 (400 + 400) y G2 (150, 150, 200, 200) son casi inmóviles bajo N3c, así que S_G tendrá poca potencia. S_U (múltiplos de 40) debería ser el más informativo.
- **Ranking:** combina los p de los estadísticos del perfil con la media de −log10(p). Usa las fichas evaluables (n_G ≥ 2, o un tramo R) que no estén marcadas como poco informativas, y muestra el top 10 con el detalle de los bloques: valores, totales, T* y u₁.

### Controles
- **Positivo:** QU1001. Reporta sus tres estadísticos, sus p y qué bloques los generan.
- **UR068 (QU0292), solo en la sensibilidad `--no-knots-cero`:** el total 3.498 ≈ 3.500 y las columnas A, B y C (cuerdas 14–33, 34–53 y 54–73) ≈ 2/5, 2/5 y 1/5. En el análisis principal no es evaluable: dilo.
- **Contraste de género (descriptivo):** los quipus censales del valle de Santa, QU0310–QU0315 (un censo de 1670 según Medrano y Urton 2018). Se espera que no muestren la firma de asignación. Es solo una comparación, no una prueba.

### Sensibilidad
- δ ∈ {0,005; 0,01; 0,02};
- ventana de N3c de ±20 %, ±25 % y ±30 %;
- `--no-knots-cero` (etiquetada).

Reporta cuántos del top 10 se mantienen en cada caso.

### Salidas
- En `try-6/out/totales/`:
  - `perfiles.csv` (todas las fichas, con n_G, S_G, p_G, q_G, S_R, T*, p_R, q_R, u₁, S_U, `discriminante`, p_U, q_U, la fracción de inmóviles, las marcas y los metadatos);
  - `top10.md`;
  - `global.csv` (N3c y N2);
  - `calibracion.csv`;
  - figuras: el histograma de d de los totales de grupo (real, N3c y N2), la distribución nula de los conteos globales con la línea del valor real, y el perfil de QU1001.
- `try-6/TOTALES.md`: método en 10 líneas, perfil de QU1001, tests globales, calibración, top 10, contraste con Santa, sensibilidad, comparación con try-3, try-4 y try-5, y límites.

---

## Qué no hay que afirmar
- Que un hit de suma, duplicado o proporción es "contabilidad" o "traducción". Son relaciones numéricas exactas, **compatibles** con una contabilidad administrativa. Las duplicaciones también pueden ser copias o registros repetidos en el catálogo.
- Que un número redondo demuestra el género de Huánuco. La firma son unos totales y una unidad **más redondos de lo que explica el redondeo de las partes**, y eso solo vale si QU1001 la muestra con el mismo código.
