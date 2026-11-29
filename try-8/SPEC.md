# try-3 · QuipuBLAST: alineamiento de QU1001 contra el corpus, con E-values

> Este método se desarrolló como «try-3a» y el 28-nov se movió a `try-5/`, porque el try-3 oficial es el árbol de sumas. `SPEC.md`, `VERIFICACION.md` y `logs/` conservan las rutas antiguas (`try-3/`).

> Especificación para el agente que implementa (codex). Supervisa un subagente de Claude.
> Enfoque **arriesgado** a propósito: tratar el quipu como una secuencia biológica y buscar a Huánuco con la lógica de BLAST.

## 0. Contexto mínimo (léelo antes de programar)
- `AGENTS.md` (reglas obligatorias), `docs/huanuco.md` (modelo QU1001), `docs/datos.md` (esquema), `docs/fuentes/facebook-vid/README.md` §3–§4 (posición > valor > color).
- Hay dos intentos previos que **no** debes tocar ni copiar: `try-1/` (reglas del motivo + permutaciones) y `try-2/` (features + KMeans). Sus top 5 sirven solo para la comparación final:
  - try-1: QU0055, QU0226, QU0298, QU0458, QU0219
  - try-2: QU0300, QU0263, QU0175, QU0329, QU0375

## 1. Restricciones de trabajo
- Python: `.venv/bin/python` (numpy, pandas, scipy, matplotlib, scikit-learn y **numba** ya instalados). **No hay red y no instales nada.**
- Escribe **solo** dentro de `try-3/`. No modifiques `data/`, `docs/`, `try-1/`, `try-2/` ni `AGENTS.md`. No hagas commits.
- Un único comando desde la raíz del repo: `.venv/bin/python try-3/quipublast.py` (completo, ≤ 20 min) y `--quick` (≤ 3 min, con menos permutaciones). Rutas relativas al propio script (`Path(__file__)`).
- Código en español o inglés, pero los comentarios, el README y los reportes **en español**. El código debe ser legible: el equipo tiene que poder explicar cada función.

## 2. Reglas de datos (obligatorias, de AGENTS.md)
1. **NULL ≠ 0.** Nunca imputes cero. En Medium no hay ningún `total_value = 0`: los 12.628 `no_knots` y los 95 `invalid_contribution` de nivel 1 son NULL y cuentan como **desconocidos**, no como cero.
2. Unidad = ficha (`quipu_id`, `record_index`) de `data/medium/quipus.sqlite`, cuerdas `okr_level = 1`, orden `recorded_order, cord_id`.
3. `okr_group_id` define grupos; `okr_group_id <= 0` (103 cuerdas) = sin grupo → frontera **desconocida**. `group_spacing_cm` se lee una vez por grupo.
4. QU1001 (`data/huanuco/quipus.sqlite`) es la **consulta**, nunca un candidato. Sus grupos salen de la vista `model_group_spacing` (G1 1–2, G2 3–6, G3 7–12, G4 13–21, G5 22–24, G6 25, G7 26); su espaciado es ilustrativo, así que **no uses magnitudes de espaciado de QU1001**, solo las fronteras.
5. Semillas fijas (`SEED = 2026`) y número de iteraciones documentado.
6. Reporta siempre qué se evaluó, qué coincidió y **qué no se pudo evaluar**. Una coincidencia es "estructura compatible", nunca "traducción".
7. **Pre-registro:** fija pesos, tolerancias y umbrales en un bloque `CONFIG` al inicio del script *antes* de mirar resultados del corpus. Si después cambias algo, déjalo escrito en el README como "v2" con el motivo.

## 3. Representación (tokens)
Cada cuerda de nivel 1 → `(v, color, fin_grupo, jaspeado, igual_anterior)`:
- `v`: entero ≥ 1 o `None`.
- `color`: código Ascher completo (`W`, `AB`, `W:KB`, …) o `None` si falta.
- `fin_grupo`: `True` si es la última cuerda de su grupo en el orden, `False` si no, `None` si el grupo es desconocido.
- `jaspeado`: el color contiene `:`.
- `igual_anterior`: el color es igual al de la cuerda previa (`None` si falta alguno). Esto codifica las **series de color** (en QU1001: tríos W, AB×4, etc.) sin dar significado a los colores.

## 4. Puntuación del alineamiento
Alineamiento **glocal**: la consulta (26 cuerdas de QU1001) se alinea de punta a punta, con deleciones permitidas; en la ficha objetivo el tramo es local. Es decir, se busca el modelo completo dentro de cualquier tramo de la ficha. Además, como diagnóstico, corre un alineamiento **local** (Smith–Waterman) para encontrar coincidencias parciales, por ejemplo solo el bloque local.

Puntuación de alinear la cuerda `q` de la consulta con la cuerda `t` del objetivo, a escala `s`:
- **Posición** (peso `w_p = 3`): ambas son fin de grupo → `+w_p`; una sí y la otra no → `−w_p/2`; ninguna lo es → `0`; desconocido → `0`.
- **Valor** (peso `w_v = 2`): si los dos valores existen, `d = |log10(v_t) − log10(s·v_q)|` y `S_v = w_v·(1 − d/τ_eff)` recortado a `[−w_v, +w_v]`, con `τ = log10(1.5)` y `τ_eff = τ + log10(1 + 1/(s·v_q))` (los números pequeños son poco precisos). Si `v_t` es NULL → `0` y la cuerda cuenta como "no evaluada".
- **Color estructural** (peso `w_c = 1`): `igual_anterior` coincide → `+w_c`; no coincide → `−w_c/2`; desconocido → `0`; las dos jaspeadas → `+w_c/2` extra.
- **Huecos afines**: apertura `3`, extensión `1`, tanto para inserciones en el objetivo ("cuerdas residuales", como las que dijo Alejo Rojas que hay que quitar) como para deleciones en la consulta.
- **Escala**: rejilla de `log10 s` de `log10(1/40)` a `log10(10)` en pasos de `1/12`. El límite inferior `1/40` garantiza que la cuerda más pequeña de la consulta (40) no baje de 1, lo que evita encajes triviales con valores 1–2 (el problema de QU0298 en try-1). El estadístico de la ficha es `S* = máx_s S(s)`; guarda `s*` y la "unidad implícita" `40·s*`.
- Los pesos siguen el orden de Alejo Rojas (posición > valor > color). Son **a priori**: no los ajustes mirando el corpus.

Implementa el DP con numba (o vectorizado sobre la dimensión de la escala y las permutaciones). Las fichas llegan a 1.650 cuerdas, así que cuida el tiempo.

### Diagnósticos del mejor alineamiento (se reportan, no puntúan)
- **Biyección de colores:** sobre los pares alineados, la biyección óptima (Hungarian, `scipy.optimize.linear_sum_assignment`) entre los códigos de la consulta y los del objetivo, y la fracción de pares que concuerdan con ella. Calcula lo mismo en las permutaciones para darle su propio p-valor.
- **Bloques del modelo:** proyecta los bloques sobre las cuerdas alineadas del objetivo: Estatal = Q1–6 + Q25, Local = Q7–21 + Q26 y relleno = Q22–24. Calcula la suma de cada bloque en el objetivo (si hay algún NULL, el bloque queda **incompleto** y lo dices), la razón Estatal/Local (frente a 2000/1880 = 1,064) y si las cuerdas alineadas con Q25 y Q26 tienen valores iguales (500/500).
- **Cobertura:** cuántas de las 26 cuerdas de la consulta quedaron alineadas (no deleciones) y qué fracción de ellas tiene valor conocido en el objetivo.

## 5. Validación (pregunta 3)
1. **Permutaciones por ficha:** `B = 500` (en `--quick`, `B = 50`). Se mezclan las tuplas `(v, color, jaspeado)` dentro de la ficha y las **fronteras de grupo quedan fijas en su posición**; `igual_anterior` se recalcula después de mezclar. A cada mezcla se le aplica el mismo DP y el mismo máximo sobre la escala. p empírico = `(1 + #{S_perm ≥ S*}) / (B + 1)`.
2. **E-value tipo Karlin–Altschul:** ajusta una Gumbel a los máximos nulos de todo el corpus, con localización dependiente de la longitud (`μ(n) = a + b·log n`, escala `β` común), por máxima verosimilitud. `E = N_fichas · P(S ≥ S*)`. Así hay p-valores menores que `1/(B+1)`. Incluye un QQ-plot de calibración.
3. **Benjamini–Hochberg** sobre los p de todas las fichas evaluables.
4. **Test global:** cuántas fichas tienen `p ≤ 0,05` con el orden real frente a la distribución de ese conteo en 200 "corpus nulos" (una permutación de cada ficha por corpus).
5. **Controles positivos (sensibilidad, el gancho del pitch):** genera variantes de QU1001 y mételas dentro de fichas reales del corpus elegidas al azar (en posiciones al azar), o solas:
   - escalada ×0,1, ×0,5 y ×3 (con redondeo);
   - ruido multiplicativo lognormal con σ = 0,1 y 0,25;
   - 3 y 6 cuerdas residuales insertadas (valores y colores tomados del corpus);
   - 2 pares de cuerdas fuera de lugar (por ejemplo Q7↔Q9 y Q8↔Q13, como el oro y la plata de Alejo Rojas);
   - 20 % y 40 % de valores puestos a NULL;
   - colores remapeados con una biyección aleatoria (no debería afectar, porque el color es estructural).
   Reporta el *recall* con E < 0,05 de cada variante (al menos 50 réplicas por variante, con semilla).
6. **Control negativo:** 300 fichas sintéticas con cuerdas muestreadas i.i.d. del corpus y longitudes con la distribución real. La tasa de E < 0,05 debería ser ≈ 5 % o menos. Repórtala.
7. **Sensibilidad de pesos:** repite el ranking con `(w_p, w_v, w_c) = (2,2,2)` y `(1,3,1)` y reporta el solapamiento del top 10 y la τ de Kendall frente al principal `(3,2,1)`.

## 6. Ranking y top 5 (preguntas 1 y 2)
- **Pregunta 1:** tabla completa `out/hits.csv`, una fila por ficha: `quipu_id, okr_id, record_index, n_cuerdas, S*, s*, unidad_implicita, p, q_BH, E, cobertura_consulta, cobertura_valores, tramo_objetivo (orden ini–fin), estatal_suma, local_suma, razon, bloques_incompletos, cierre_q25_q26, color_biyeccion, p_color, evaluable, motivo_no_evaluable`. Una ficha es no evaluable si tiene < 8 cuerdas o < 4 valores conocidos. Lístalas con su motivo.
- **Pregunta 2:** el top 5 es el mejor hit por `quipu_id` con `E ≤ 0,05` (o `q ≤ 0,10`), `cobertura_consulta ≥ 0,5` y `cobertura_valores ≥ 0,5`, ordenado por E. En `out/top5.md`, para cada candidato: la tabla del alineamiento cuerda a cuerda (Q orden, valor, color, grupo | T orden, valor, valor/s, color, fin de grupo | aporte de posición, valor y color), lo que coincidió, lo que no y lo que no se pudo evaluar. Incluye también la comparación entre el 5.º y el 6.º.
- Compara con los top 5 de try-1 y try-2: solapamiento, y la posición y el E de esos candidatos en tu ranking.

## 7. Figuras (`out/`)
- `alineamientos_top5.png`: la consulta arriba y el objetivo abajo, con líneas entre las cuerdas alineadas coloreadas según su aporte. Marca las fronteras de grupo.
- `nulo_vs_real.png`: el test global (histograma del conteo nulo y una línea con el valor real).
- `calibracion_qq.png`: los p del control negativo frente a la uniforme.
- `sensibilidad_controles.png`: barras con el *recall* de cada variante de control positivo.

## 8. README (`try-3/README.md`, en español)
Pregunta principal y secundarias (cómo responde a 1, 2 y 3), método en lenguaje llano ("BLAST para quipus"), cómo correrlo, resultados **con los números reales de la corrida**, controles, sensibilidad, qué no se pudo evaluar, límites y riesgos (muchos parámetros; alineamientos espurios en fichas largas, que se compensan con E-values que crecen con la longitud), y la comparación con try-1 y try-2. Si el resultado es negativo (no hay hits significativos), **dilo así**: un negativo bien controlado también es evidencia.

## 9. Mensaje final
Al terminar, responde con un resumen breve: estado, comando y tiempo de corrida, top 5 con E, test global, *recall* de los controles positivos, FPR del control negativo y problemas conocidos.
