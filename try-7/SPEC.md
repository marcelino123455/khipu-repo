# try-4 · Contabilidad jerárquica: buscar la lógica del género, no su silueta

> Especificación para el agente que implementa (Antigravity). Supervisa un subagente de Claude.
> Enfoque **arriesgado** a propósito: en lugar de buscar quipus *con la forma* de QU1001 (eso ya lo hacen try-1 y try-2), buscar quipus que hagan **las mismas operaciones contables** que un quipu de planificación, y demostrar que esas operaciones superan al azar.

## 0. Contexto mínimo (léelo antes de programar)
- `AGENTS.md` (reglas obligatorias), `docs/huanuco.md` (modelo QU1001), `docs/datos.md` (esquema), `docs/fuentes/facebook-vid/README.md` §3–§4 (posición > valor > color, unidad 40, proporciones 120:60, **6 categorías locales**, Puruchuco como control positivo).
- No toques ni copies `try-1/` ni `try-2/`. Sus top 5 sirven solo para la comparación final:
  - try-1: QU0055, QU0226, QU0298, QU0458, QU0219
  - try-2: QU0300, QU0263, QU0175, QU0329, QU0375

## 1. Hipótesis
El "género" del modelo de Huánuco es el de un **quipu administrativo de planificación**: un total que se reparte de forma jerárquica (total → dos mitades → sub-bloques → categorías → cuerdas), con unidad decimal y base 10/40, subtotales repetidos (G1 = G3 = 800, G6 = G7 = 500), pares repetidos (400/400, 150/150, 200/200), proporciones repetidas (120:60:120:60) y **6 categorías locales delimitadas por cambios de color**.

Hallazgo previo que debes verificar con tu código: en QU1001, el bloque local (cuerdas 7–21) forma **exactamente 6 series de color que alternan AB/W**: AB×4 (7–10), W×2 (11–12), AB×1 (13), W×4 (14–17), AB×1 (18) y W×3 (19–21). Esas 6 series coinciden una a una con las 6 categorías tributarias locales de la diapositiva 5 (extractores, tejedores, pastores, productores, cazadores, artesanos). Es la pista que según Alejo Rojas "resuelve medio problema", leída como **estructura de color**, no como significado.

Si un quipu arqueológico es del mismo género, debería mostrar esas operaciones **más allá del azar**, aunque su silueta no sea la de QU1001.

## 2. Restricciones de trabajo
- Python: `.venv/bin/python` (numpy, pandas, scipy, matplotlib, scikit-learn y numba ya instalados). **No hay red y no instales nada.**
- Escribe **solo** dentro de `try-4/`. No modifiques `data/`, `docs/`, `try-1/`, `try-2/`, `try-3/` ni `AGENTS.md`. No hagas commits.
- Un único comando desde la raíz del repo: `.venv/bin/python try-4/contabilidad.py` (completo, ≤ 20 min) y `--quick` (≤ 3 min). Rutas relativas al script (`Path(__file__)`).
- Comentarios, README y reportes **en español**. El código debe ser legible: el equipo tiene que poder explicar cada función.

## 3. Reglas de datos (obligatorias)
1. **NULL ≠ 0.** Nunca imputes cero, ni siquiera "para sumar lo conocido". En Medium no hay ningún `total_value = 0`: `no_knots` e `invalid_contribution` son NULL = **desconocido**. Una suma que incluye un NULL **no se evalúa** (se cuenta como no evaluable, no como falsa).
2. Unidad = ficha (`quipu_id`, `record_index`) de `data/medium/quipus.sqlite`, orden `recorded_order, cord_id`. Las cuerdas de nivel 1 son las colgantes. Las subsidiarias (`okr_level = 2`) se usan **solo** en el detector D1b y se unen con `parent_cord_id`.
3. `okr_group_id` define los grupos; `okr_group_id <= 0` es un grupo desconocido. Un grupo está **completo** si todas sus cuerdas tienen valor.
4. QU1001 (`data/huanuco/quipus.sqlite`, grupos en la vista `model_group_spacing`) es la **referencia** y el control positivo. Nunca entra en el ranking.
5. Semillas fijas (`SEED = 2026`) e iteraciones documentadas.
6. Reporta qué se evaluó, qué coincidió y **qué no se pudo evaluar**. Las coincidencias son "estructura compatible", no "traducción".
7. **Pre-registro:** fija umbrales y tolerancias en un bloque `CONFIG` al inicio, antes de mirar el corpus. Si cambias algo después, documéntalo como "v2" en el README con el motivo.

## 4. Detectores
Cada detector, en cada ficha, da: un estadístico observado, el número de casos evaluables, un p-valor contra su modelo nulo (§5) y la lista de relaciones concretas (cuerdas y valores) para el reporte.

- **D1a · Cuerdas suma.** Una cuerda `c` con valor ≥ 10 que es **exactamente** igual a la suma de un tramo contiguo de ≥ 2 cuerdas con valor conocido que (i) está inmediatamente antes o después de `c`, o (ii) es exactamente un grupo OKR distinto del de `c`. El estadístico es el número de cuerdas suma distintas. Usa sumas prefijo y limita los tramos a ≤ 30 cuerdas para que el cálculo no explote con las fichas de 1.650 cuerdas. (Son las *sum cords* de Ascher.)
- **D1b · Jerarquía colgante → subsidiarias.** Colgantes cuyo valor es igual a la suma de sus subsidiarias directas, todas con valor conocido. Cuenta los casos y cuántos fueron evaluables.
- **D2 · Subtotales repetidos.** Sumas de grupos completos que se repiten exactamente (como G1 = G3 = 800) o que son iguales al valor de una cuerda de otro grupo. Cuenta también los pares de "cuerdas de cierre" grandes que se repiten (como 500/500): dos cuerdas iguales que están entre el 10 % de las mayores de la ficha.
- **D3 · Partición dual (sin orden).** ¿Existen dos conjuntos disjuntos de grupos completos con sumas dentro del ±6 % (Huánuco tiene 2000 frente a 1880, un 6 %) que cubran ≥ 80 % del total conocido? Resuélvelo con programación dinámica de subset-sum sobre las sumas de grupo. Es el detector más débil, porque con muchos grupos casi siempre existe una partición; el nulo lo dirá. Ponle **peso bajo**.
- **D4 · Unidad base y redondeo decimal.** Para cada `u ∈ {5, 10, 20, 40, 50, 100}`: la fracción de valores ≥ u que son múltiplos de u, y la fracción de sumas de grupo completas que son múltiplos de 100 y de 1000 (las *waranqas*). El estadístico es el exceso sobre el nulo de *jitter* (§5). Guarda la `u*` ganadora.
- **D5 · Seis categorías (el detector estrella).** Busca tramos contiguos de ≥ 8 cuerdas con color conocido que formen **exactamente 6 series alternando entre exactamente 2 códigos de color** (patrón X Y X Y X Y). La calidad del tramo sube si: (a) sus valores son múltiplos de una unidad común, (b) contiene un motivo de proporción (D6) y (c) sus bordes coinciden con fronteras de grupo OKR. Como variante de **sensibilidad**, repítelo agrupando los colores por familia Ascher (la tabla `okr_ascher_color_dc` de `data/large/quipus.sqlite`, o la tabla de `docs/datos.md`). Reporta también, como descriptivo, si la ficha tiene "un bloque inicial + 6 grupos OKR + una cuerda de cierre" (la otra lectura de la pista de Alejo).
- **D6 · Motivos de proporción y pares.** Patrones contiguos `a, b, a, b` con `a/b ∈ {2, 3, 10}` exacto (como 120, 60, 120, 60) y pares contiguos iguales `a, a` con `a ≥ 10` (400/400, 150/150, 200/200).
- **D7 · Enlaces entre fichas (el más arriesgado).** Para cada par de fichas (A, B), cuenta los "enlaces suma": sumas de grupos completos de B (y el total de B si está completo) que son iguales al valor de alguna cuerda de A con valor ≥ 20, más las secuencias exactas de ≥ 3 valores consecutivos (≥ 10) que comparten. Calcula la sorpresa contra un λ esperado (el modelo nulo de §5) como `−log10 P(X ≥ obs | Poisson(λ))` y aplica BH a todos los pares. Usa hashing (conjuntos y diccionarios), no bucles O(n²) sobre cuerdas. Con ese resultado:
  - arma el grafo de enlaces significativos y sus componentes;
  - prueba el **enriquecimiento por procedencia o museo**: si los enlaces significativos se concentran dentro de una misma procedencia (Pachacamac, Incahuasi, Puruchuco…) mucho más que entre procedencias, es evidencia de contabilidad real de un archivo y no de azar. Haz un test de permutación de las etiquetas de procedencia;
  - **Puruchuco como control positivo**: QU0287 (UR063), QU0292 (UR068), QU0297 (UR073) y QU0301 (UR077). *(Nota del 28-nov: este conjunto era incorrecto. El control vigente es la jerarquía publicada; ver «Errores ya corregidos» en `AGENTS.md` y el README de try-7.)* Urton y Brezine (2005) describieron relaciones contables jerárquicas entre quipus de Puruchuco, pero no sabemos cuáles de esos quipus están en el corpus, así que **no afirmes relaciones concretas de memoria**. Reporta lo que encuentre tu código, y si no encuentra nada, dilo.

## 5. Modelos nulos
- **N1 · Permutación dentro de la ficha:** se mezclan las tuplas `(valor, color)` de nivel 1 y las fronteras de grupo quedan **fijas en su posición**. Se usa para los detectores que dependen del orden: D1a, D2, D5 y D6.
- **N2 · Jitter de valores:** cada valor conocido `v` se reemplaza por un entero uniforme en `[round(0,8·v), round(1,2·v)]` (mínimo 1) y los NULL siguen siendo NULL. Conserva la magnitud y destruye la aritmética exacta. Se usa para D1a, D1b, D2, D3, D4 y D7. **Es el nulo clave**: separa la "contabilidad" de la "coincidencia entre números pequeños". Para D1b, aplícalo también a las subsidiarias.
- Iteraciones: 999 por ficha y detector (en `--quick`, 99). p = `(1 + #{nulo ≥ obs}) / (B + 1)`.
- Para D7, el λ de cada par sale de 20 réplicas de N2 sobre B (y quick: 5). Puedes usar una aproximación analítica por frecuencias de valores si la validas contra esas réplicas en una muestra de pares.
- **BH** por detector sobre todas las fichas evaluables, y BH sobre el puntaje combinado.
- **Test global por detector:** número de fichas con p ≤ 0,05 frente al 5 % esperado (test binomial) y un QQ-plot de los p. Si el corpus contiene contabilidad real, los p se acumulan cerca de 0.
- **Control negativo:** 300 fichas sintéticas con cuerdas i.i.d. del corpus (longitudes con la distribución real y grupos con el tamaño real). La tasa de p ≤ 0,05 de cada detector debería ser ≈ 5 %. Repórtala.

## 6. Perfil de género y ranking (preguntas 1 y 2)
1. Calcula todos los detectores en **QU1001 con el mismo código**. Los detectores que salen significativos (o presentes, en los descriptivos) en QU1001 forman el **perfil del género**. Se espera que salten D2, D4, D5 y D6, y probablemente no D1a. Reporta el perfil tal cual salga, aunque contradiga lo esperado.
2. Puntaje de género por ficha: `G = Σ_{d ∈ perfil} min(−log10 p_d, 3)` sobre los detectores del perfil evaluables en la ficha, dividido entre el número de detectores evaluables. Guarda cuántos se evaluaron y cuáles faltaron. La combinación de Fisher se reporta aparte, como robustez.
3. **Pregunta 1:** `out/perfiles.csv`, una fila por ficha: `quipu_id, okr_id, record_index, n_cuerdas, cobertura_valor`, por cada detector `obs, n_eval, p, q`, y además `u_star, G, n_detectores_eval, faltan, evaluable, motivo_no_evaluable`. No evaluable = < 8 cuerdas, o < 3 detectores del perfil evaluables.
4. **Pregunta 2:** el top 5 es el mejor puntaje G por `quipu_id`, con q combinado ≤ 0,10 y ≥ 3 detectores del perfil evaluables. En `out/top5.md`, para cada candidato: las relaciones concretas (qué cuerdas suman qué, qué subtotales se repiten, el tramo de 6 series con sus colores y valores, la unidad `u*`, los motivos 2:1), lo que falta y lo que no se pudo evaluar. Incluye la comparación entre el 5.º y el 6.º y la comparación con los top 5 de try-1 y try-2.
5. `out/relaciones_suma.csv` (cada relación D1/D2 encontrada), `out/enlaces_entre_fichas.csv` (D7: pares, enlaces, λ, sorpresa, q, procedencias) y `out/seis_categorias.csv` (cada tramo D5 encontrado).

## 7. Figuras (`out/`)
- `qq_pvalores.png`: un QQ-plot por detector (real frente al control negativo).
- `detectores_nulo.png`: para el top 5, el valor observado de cada detector frente a su distribución nula.
- `seis_categorias_top.png`: el bloque local de QU1001 junto a los mejores tramos D5 del corpus, con cuerdas coloreadas por código y valores anotados.
- `grafo_enlaces.png`: el grafo D7 coloreado por procedencia, con Puruchuco resaltado.

## 8. README (`try-4/README.md`, en español)
Pregunta principal y secundarias, la hipótesis (función frente a forma), los detectores en lenguaje llano, cómo correrlo, resultados **con los números reales de la corrida**, el perfil de QU1001, los controles (QU1001, Puruchuco y el negativo), qué no se pudo evaluar, límites y riesgos (sumas casuales entre números pequeños; un perfil de género definido con una sola ficha de referencia; D3 débil) y la comparación con try-1 y try-2. Si el resultado es negativo, **dilo así**.

## 9. Mensaje final
Al terminar, responde con un resumen breve: estado, comando y tiempo de corrida, perfil de QU1001, top 5 con G y q, test global por detector, resultado de Puruchuco, enriquecimiento por procedencia, FPR del control negativo y problemas conocidos.
