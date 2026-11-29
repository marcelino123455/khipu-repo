# Verificación independiente de QuipuBLAST v2 (try-3)

> Este método se desarrolló como «try-3a» y el 28-nov se movió a `try-5/`, porque el try-3 oficial es el árbol de sumas. `SPEC.md`, `VERIFICACION.md` y `logs/` conservan las rutas antiguas (`try-3/`).

Verificador: agente de Claude, 28-nov, entre las 12:10 y las 12:35 (Lima). No reimplementa el pipeline: comprueba la v2 de codex con un DP en Python puro escrito aparte, con consultas directas a SQLite y con nulos de semillas distintas. Los scripts de verificación viven fuera del repo (scratchpad), no se versionan.

Cada comprobación va marcada **OK**, **PROBLEMA** o **NO VERIFICABLE**.

## Resumen

| # | Comprobación | Estado |
| --- | --- | --- |
| 1 | `--quick` y corrida completa sin errores; `hits.csv` reproducible | OK |
| 2 | NULL ≠ 0 | OK |
| 3 | Ficha = `quipu_id` + `record_index`, nivel 1, orden; QU1001 fuera | OK |
| 4 | Autocontrol 26/26, s* = 1 | OK |
| 5 | Nulo con el mismo procedimiento; p = (1+k)/(B+1); señuelos justos | OK |
| 6 | Artefactos de borde de escala | PROBLEMA (QU0333); documentado en la ronda 2, el hallazgo sigue en pie |
| 7 | QU0333 y QU0110 frente a SQLite | OK |
| 8 | Números del README frente a `out/` | OK |
| 9 | `git status` solo en `try-3/` y `try-4/` | OK |

## Detalle y evidencia

### 1. Ejecución y reproducibilidad (OK)
- `--quick`: 7,0 s en pared (el propio script informa 5,98 s). Salidas en `out/quick/`, sin tocar `out/`.
- Corrida completa: 58,4 s y 58,75 s en dos corridas mías (codex informó 56,99 s y 64,60 s). Límite de la especificación: 20 min.
- `sha256sum out/hits.csv` antes de mi corrida (la de codex): `2f49779683321625d98337b65274fdd13da0495014cbd34e137b9a95e853237d`. Después de mi corrida 1 y de mi corrida 2: el mismo hash. Las cinco figuras y `top5.md` también son idénticos byte a byte. El README solo difiere en la línea del tiempo de ejecución.

### 2. NULL ≠ 0 (OK)
- `grep` de `fillna`, `nan_to_num`, `isnan`, `nansum`, `or 0`: la única aparición es `(row["cobertura_valores"] or 0) >= 0.5` en `qualifies`, que es un umbral de cobertura y no un valor de datos.
- Los valores NULL se codifican con el índice 0 del diccionario, y su aporte de valor es neutro (0), como pide la especificación. No se crea ningún valor 0.
- `block_diagnostics`: la suma de un bloque es `None` si falta alguna cuerda por NULL o deleción, y el bloque se lista como incompleto. En `hits.csv`, 495/498 fichas tienen algún bloque incompleto y solo 3/498 (QU0296, QU0316, QU0567) tienen estatal y local completos; ninguna con E < 7.

### 3. Identificación de la ficha y exclusión de QU1001 (OK)
- `read_records` une `quipu` con `json_each(okr_ids)`, usa `record_index = key + 1` y ordena por `recorded_order, cord_id`, solo con `okr_level = 1`. Salen 605 fichas de 600 quipus (las 5 con varias fichas separadas).
- La frontera de grupo es la última aparición del `okr_group_id` en la ficha. Con `okr_group_id` nulo o ≤ 0 la frontera queda desconocida (-1).
- QU1001 se excluye de la consulta SQL del corpus. `hits.csv` tiene 0 filas de QU1001. En `top5.md` aparece solo como referencia textual ("frente a 1,064 en QU1001").

### 4. Autocontrol (OK)
- La corrida imprime `autocontrol 26/26, s*=1, S*=99`, y el código lanza `AssertionError` si falla la traza, la escala o el máximo teórico.
- Mi DP en Python puro da 99,0 a s = 1 (21 de posición + 52 de valor + 26 de color). La rejilla tiene 33 escalas, con 1/40, 1 y 10 exactos.

### 5. Nulo y señuelos (OK)
- El código aplica a cada permutación el mismo `states` (recalcula `igual_anterior`) y el mismo `max_scores` sobre todas las escalas. Las fronteras quedan fijas por posición. p = (1 + #{S_perm ≥ S*}) / (B + 1). Semillas desde `SeedSequence(2026)`.
- Verificación independiente: para QU0110, QU0333 y QU0191, 4 mezclas cada una. Mi DP de Python puro, con las mismas mezclas, reproduce la puntuación del nulo de codex hasta 6 decimales en las 12 mezclas.
- Otras semillas (11) con B = 500: 95 fichas con p ≤ 0,05 (codex, 93), media nula 24,67, p global 0,00498; invertida 84 (igual que codex); tres barajadas 35, 27 y 36. Las cifras de codex se reproducen.
- `p_senuelo`: compara, en la misma ficha, el S* de la consulta real con el de 199 consultas con valor y color barajados juntos, fronteras fijas, mismo DP y misma rejilla. Es una comparación justa. Con tres semillas mías (K = 199): QU0333 0,005; QU0110 0,005; QU0492 0,005; QU0193 0,03–0,035; QU0191 0,025–0,055. QU0191 está en el límite del filtro. Es un filtro adicional sin corrección por multiplicidad.
- Observación: 105 de 498 fichas pasan `p_senuelo ≤ 0,05` (se esperarían ≈ 25 por azar), así que el filtro sí selecciona.

### 6. Artefactos de escala (PROBLEMA, ahora documentado)
- 121/498 fichas tocan el borde inferior (s* = 1/40) y 15 el superior; 217/498 tienen unidad implícita < 3.
- Top 5 por unidad implícita: QU0333 **1,0 (borde inferior)**; QU0110 3,3; QU0193 104; QU0492 104; QU0191 7,1.
- **QU0333**, el único con E ≤ 0,05, es un hit de borde. Los valores de su tramo son casi todos 1–2 y el alineamiento depende de la tolerancia ancha para valores pequeños. Con la rejilla de unidad ≥ 3, mi nulo da E = 0,43 (puesto 6). Con otra semilla, E = 0,049 (umbral 0,05). La consulta invertida casi lo iguala (S_invertida 26,6 frente a S* 28,9).
- QU0110 es el candidato más sólido: unidad 3,3, S_invertida 16,6 frente a S* 31,75 y E(unidad ≥ 3) = 0,034 en mi nulo.
- Antes de la ronda 2, codex solo marcaba el borde en el cuerpo de `top5.md`. El README, la tabla y la figura no lo decían, y la tabla de sensibilidad con "8/10" ocultaba el cambio de E. Se pidió una ronda de transparencia (sin cambiar pesos, rejilla ni selección). Ver la sección "Ronda 2".

### 7. Comparación directa con SQLite (OK)
- QU0333 / KH0349: `json_each(okr_ids)` y `record_index = 1`, cuerdas 244–270. Valores (8, 15, 10, 6, 2, 4, 2, 1, 1, 1, 1, NULL, NULL, 1, …), colores (AB, RB, W, W, W, W, RB, RB, RB, RB, 0L, …) y fines de grupo (245, 257, 269) coinciden con `top5.md` en todas las filas. Los NULL son `no_knots`.
- QU0110 / KH0113: cuerdas 6–29, mismas coincidencias; fines de grupo 7, 16 y 26.

### 8. Números del README frente a `out/` (OK)
- 93 fichas con p ≤ 0,05; 1 con E ≤ 0,05; 23 con q BH empírico ≤ 0,10; 17 con q BH Gumbel ≤ 0,10; 121 en el borde inferior, 15 en el superior (136 con `escala_en_borde`); 19 de las 93 en el borde inferior; p común ≤ 0,05 en 16/498; 11 elegibles y top 5 (recalculados desde `hits.csv`); 107 no evaluables (80 por < 8 cuerdas). Todo coincide.
- La media de las 20 barajadas (28,45) coincide con su tabla. Las cifras de controles y FPR no están en un archivo de datos: salen de la misma corrida determinista, que se repite idéntica.
- No hay `resumen.json`: las cifras de los controles solo viven en el README y en las figuras.

### 9. Estado de git (OK)
`git status --porcelain` muestra solo `?? try-3/` y `?? try-4/`.

## Lo que no se pudo comprobar
- La cola Gumbel por debajo de la resolución empírica (p < 1/501) se extrapola. La calibración con permutaciones retenidas da 0,427 % observado a 1 % nominal y 0,013 % a 0,1 %: es conservadora, no anticonservadora.
- La pertinencia arqueológica de los alineamientos no se evalúa: son estructura compatible, nunca traducción.

## Ronda 2 (una ronda de corrección a codex)
Se pidió solo transparencia, sin tocar pesos, rejilla, selección ni CONFIG. Codex añadió:
- `hits.csv`: columnas `E_unidad3` y `S_invertida_sobre_S` al final (49 columnas). Las 47 anteriores conservan orden y valores en las 605 filas (comparado con una copia previa).
- `top5.md` y tabla del README: `Unidad implícita`, `E (unidad ≥ 3)` y `S_inv/S*`, con "(borde inferior)" junto a QU0333. El título de su panel en `alineamientos_top5.png` dice "borde inferior, unidad 1".
- README, punto 6 de "Qué demuestra y qué no", más la aclaración de que el 8/10 mide el orden y no los valores de E, el número de fichas con E ≤ 0,05 por escenario (1, 1, 3 y 1), el mínimo de p global 1/201 y que `p_senuelo` (resolución 0,005) no está corregido por multiplicidad.

Cifras de codex tras la ronda 2 (sus semillas):

| Quipu | E | E (unidad ≥ 3) | S_inv/S* | Unidad |
| --- | ---: | ---: | ---: | ---: |
| QU0333 | 0,04708 | 0,466 | 0,922 | 1 (borde) |
| QU0110 | 0,09429 | 0,0333 | 0,524 | 3,3 |
| QU0193 | 0,1165 | 0,0895 | 0,416 | 104 |
| QU0492 | 0,6598 | 0,6598 | 0,721 | 104 |
| QU0191 | 0,8793 | 0,9144 | 0,073 | 7,1 |

Re-verificación de lo que cambió:
- `hits.csv` tras la ronda 2: `6d327a11fdaeb91c14e66a518a25ff8b54c86595bacaa61281fe1fc1f9397cab`. Es el mismo hash en la segunda corrida de codex, en mi corrida completa (57,8 s) y en mi corrida `--quick` (que no escribe en `out/`; 7,0 s en pared). La reproducibilidad se mantiene. El resto de la lógica (DP, nulos, selección de los 11 elegibles y del top 5) no cambió, y el `diff` del código solo toca columnas y textos.
- Mis cifras con otras semillas coinciden en lo esencial: E(unidad ≥ 3) de QU0333 = 0,43 (codex 0,466) y de QU0110 = 0,034 (codex 0,0333).
- `git status --porcelain`: solo `try-3/` y `try-4/`.

## Problemas que siguen abiertos
1. El único E ≤ 0,05 de la rejilla principal (QU0333, E = 0,047) es un hit de borde de escala con unidad 1. No es defendible como evidencia fuerte. Con unidad ≥ 3 solo QU0110 queda bajo 0,05 (E ≈ 0,033), pero esa rejilla es una sensibilidad, no la preregistrada.
2. El test global (93 frente a 24,5 en los nulos, p = 0,00498, que es el mínimo alcanzable) demuestra que **el orden de las cuerdas importa**, no que la estructura sea de Huánuco: la consulta invertida da 84 y la correlación entre S* real y S* invertido por ficha es 0,87.
3. Ningún candidato se parece a una copia: el mejor S* es el 32 % de S_max, frente a 76 % de la mediana de la variante de control más degradada.
4. El ranking no es robusto a los pesos: 5/10 con (2,2,2) y 4/10 con (1,3,1) del top 10.
5. 495/498 fichas tienen algún bloque incompleto: la dualidad 2.000/1.880 casi no se pudo evaluar.
6. QU0191 está en el límite de `p_senuelo` (0,025–0,055 según la semilla) y su pertenencia al top 5 depende de la semilla.
7. Las cifras de los controles (recall, FPR) solo están en el README y en las figuras. No hay un `resumen.json`.
