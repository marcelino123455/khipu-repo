# Verificación independiente del Módulo 1 (bloques)

Hecha por el supervisor tras la implementación de codex (28-nov). Ninguna comprobación obligó a una segunda ronda de codex.

## Comprobaciones

| # | Comprobación | Estado | Evidencia |
| --- | --- | --- | --- |
| 1 | Solo archivos permitidos | OK | Fuera de `try-6/` no cambió nada por culpa de codex. `docs/lecturas.md` se modificó a las 17:48, tres minutos después de terminar codex (su log solo lo lee y solo parchea `try-6/bloques.py`); lo tocó otro actor. En `try-6/` solo hay `bloques.py`, `BLOQUES.md`, `out/bloques/` y `logs/codex_bloques.log` (`totales.py`, `out/totales/` y `logs/agy_*` son del otro módulo). |
| 2 | Tiempos | OK | `--quick` 14,3 s (límite 120). Completa 54–56 s (límite 900), tres corridas (con flag, sin flag, con flag). |
| 3 | Reproducibilidad (semilla 2026) | OK | `sha256sum` de `hits_suma.csv`, `hits_dup.csv` y `hits_prop.csv` idénticos en las tres corridas y frente a la de codex, con o sin `--no-knots-cero`. `nulos.csv` solo difiere en la columna `segundos`. |
| 4 | NULL ≠ 0 | OK | `value` solo es `total_value` si `value_status = 'available'` (`load_fichas`, l. 133). Sin `fillna`, `nan_to_num`, `nansum` ni `or 0` sobre valores. El único 0 imputado está en `diagnostic_values(..., sensitivity=True)` (solo `no_knots`). Las sumas propagan NaN. Cuadran los conteos: 24.802 disponibles + 12.724 NULL = 37.526 cuerdas. |
| 5 | P1 sin codificar | OK | `Search`/`find_seeded` no mencionan ninguna ficha. Los QU de Puruchuco solo están en `CONFIG` (exclusión del ranking) y en `published_search` (búsqueda posterior del hit publicado). P1 aparece en `hits_suma.csv` (filas 3 y 4, puestos 3 y 4) y P2 en `hits_dup.csv` (puesto 6). |
| 6 | Cifras de P1 | OK | Consulta SQLite propia (`value_status='available'`): contra QU0291 11 iguales + 2 cercanas (2908/2904, 162/161) + 7 NULL; contra QU0290 13 + 1 (2908/2904) + 6 NULL. Coincide con `hits_suma.csv` y con `lecturas.md` §3. |
| 7 | Nulo | OK | `main`: `rng.permutation` sobre las posiciones finitas de cada ficha; NULL, colores y grupos fijos; R = 20 (3 en quick); `corpus.run(shuffled)` es la misma búsqueda. p de conteo = (1 + #{nulo ≥ real})/(R+1) y p_hit = (1 + #réplicas con hit del tipo e I ≥ I_hit)/(R+1). Recalculados desde `nulos.csv`: medias 1,75 / 19,55 / 1,30, p = 0,0476 en los tres tipos. |
| 8 | Cifras de BLOQUES.md | OK | Recalculé desde los CSV: 15 / 103 / 20 hits; intervalos 95 %; 7 / 5 / 10 hits con p_hit mínimo; tabla «mismo sitio/museo» (2/6, 11/29, 19/20 en Medium; 2/2, 10/27, 19/20 fuera de Puruchuco); la suma iguales+cercanas+distintas+NULL = L en todos los hits. 192 líneas, en español, sin la palabra «traducción». |
| 9 | Qué no se evaluó | OK | Está en «Qué se evaluó» y «Límites»: R-PROP entre fichas, fuentes que cruzan un grupo desconocido, hits con menos de 2 semillas exactas, duplicados con huecos, P5–P7 NULL en el análisis principal. |
| 10 | Comparación con try-3/4/5 | OK | Recalculada: try-3 solo QU0420 (R-DUP, #16, p_hit 1,0); try-4 QU0413 (R-SUMA #14, p 0,71) y QU0125 (R-DUP #8, p 0,24); try-5 solo QU0333 (R-DUP #48, p 1,0). Coincide con la tabla del informe. |

## Pruebas de recall e implementación independiente (no estaban en la lista)

- **Particiones R-SUMA:** enumeración propia en Python puro (grupos completos, k de 2 a 6, L de 4 a 40, color medio ≥ 0,5): 14.010, igual que el informe.
- **R-SUMA por fuerza bruta** (numba, todas las particiones × todas las ventanas): 18 hits frente a 15. Los 3 extra (QU0078 117–, QU0120 154–, QU0120 164–) tienen 0 o 1 semilla exacta ≥ 10 (coinciden por cercanas), así que la regla de ≥ 2 votos de la spec los excluye. La regla literal de la spec («2 bloques con ≥ 3 aportes cada uno») no añade ningún hit frente a la del código («≥ 3 posiciones con ≥ 2 aportes»).
- **R-DUP por diagonales** (sin exigir alineamiento a grupos): 176 pares frente a 103. Los 73 extra incumplen todos el alineamiento a grupo en X e Y, así que el recall por pares es completo. Los 103 están contenidos.
- **R-PROP**, reimplementado desde cero: 20 hits, idénticos a los 20 del CSV (misma ficha, inicio, fin y L).
- **P5:** la sensibilidad reproduce las sumas discrepantes del artículo (9, 2, 4, 1.247, 44 y 6). El análisis principal deja 15 de 20 casillas en NULL, lo que es coherente con NULL ≠ 0.

## Problemas abiertos (ninguno invalida el resultado)

1. La primera tabla de controles que imprime el script (y que usa de puerta) corre la búsqueda sobre las seis fichas publicadas; sus puestos (#1/#2) no son los del corpus (#3, #4, #6). El informe sí usa los del corpus. Es una puerta de calidad, no una búsqueda codificada, pero conviene saberlo.
2. `check_p7` calcula siempre la columna «Sensibilidad», con o sin `--no-knots-cero`. Está etiquetada, y el flag solo controla P5/P6. La corrida «completa» que documenta BLOQUES.md usa `--no-knots-cero`.
3. La métrica «coincidencias con el ranking puntuado completo de try-3» (6 / 28 / 5 QU) es floja: try-3 solo puntúa 132 de 587 fichas y no hay línea base por azar. La comparación útil es la de los top 5.
4. QU1001 da 0 particiones y 0 pares R-PROP: sus bloques 120:60 tienen L = 2 < 4, así que el detector no puede verlos. QU1001 no es control positivo de R-PROP.
5. P3 (QU0287↔QU0297) sin hit, como permite la spec: UR073 está roto y no se admiten huecos.
6. Con R = 20, el p mínimo es 0,0476. Los hits cuya I no supera el máximo nulo (rango 5,7–7,6 en R-SUMA; 12,7–30,9 en R-DUP; 7,3–11,0 en R-PROP) no se distinguen del azar.

## Corrida con R = 200 (Claude, 28-nov)
- Se subió `CONFIG["replicas"]` de 20 a 200 para que el p mínimo baje de 0,048 a 0,005. Ningún otro parámetro cambió.
- Los hits (`hits_suma`, `hits_dup` y `hits_prop`) son idénticos a los de R = 20. Solo cambian las columnas del nulo y los p.
- Por tipo, el p del conteo queda en R-SUMA 0,010, R-DUP 0,005 y R-PROP 0,015.
- Por hit, p_hit = 0,005 en P1 (QU0292 → QU0291/QU0290), en QU0048 (suma y duplicado con QU0346), en QU0131 (suma y reparto), en QU0137↔QU0468 y en QU0269↔QU0434. P2 (QU0290↔QU0291) da 0,045.
- La corrida tardó 766 s, compartiendo CPU con el módulo de totales. Está dentro del límite de 15 minutos.
- Las salidas con R = 20 se conservan fuera del repo, en el scratchpad de la sesión.
