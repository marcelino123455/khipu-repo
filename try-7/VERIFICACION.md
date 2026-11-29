# Verificación independiente de try-4

Verificador: Claude (sesión distinta de la que implementó). Fecha: 28-nov-2026. Método: lectura selectiva del código, consultas SQL directas sobre `data/medium/quipus.sqlite`, reimplementación independiente de N3 y de D7-N3 con las funciones Numba originales, y reejecución de la corrida completa. Los scripts del verificador están fuera del repo (scratchpad). Estado final: **verificado tras 3 rondas con agy** (la última corrida completa, de 78–87 s, se reprodujo idéntica por el verificador).

## Comprobaciones

| # | Comprobación | Estado | Evidencia |
| --- | --- | --- | --- |
| 1 | `--quick` corre sin errores; existen las salidas §6–§8 | **OK** | 14,7 s en la versión original, 30,7 s tras añadir N3; la corrida completa tarda 75–83 s (límite de la especificación: 20 min). Existen `perfiles.csv`, `top5.md`, `relaciones_suma.csv`, `enlaces_entre_fichas.csv`, `seis_categorias.csv` y las 4 figuras |
| 2 | NULL ≠ 0 | **OK** | Los NULL se guardan como `vals = -1` con `valid_val = 0`; D1a usa prefijos de NULL (`pref_inv`) y rompe el tramo si hay un NULL; grupos solo si `g_valid == g_size`; D1b exige padre y subsidiarias conocidos; D7 usa `total_valid == n`. `grep` de `fillna(0`, `nan_to_num`, `nansum`, `np.where(np.isnan`, `or 0`: sin resultados. N2 y N3 dejan los NULL como NULL. Observación menor: N2 convierte un valor conocido 0 en 1 (el mínimo es 1), pero Medium no tiene ceros |
| 3 | Unidad = ficha; orden; QU1001 fuera del ranking | **OK** | `ORDER BY quipu_id, record_index, okr_level, recorded_order, cord_id`; nivel 1 para los detectores y nivel 2 solo en D1b (por `parent_cord_id`). `perfiles.csv` tiene 587 filas sin duplicados de (`quipu_id`, `record_index`) y ninguna es QU1001; en `top5.md` QU1001 solo aparece como referencia. QU1001 sí figura en `relaciones_suma.csv` y `seis_categorias.csv` marcado `es_referencia=True` |
| 4 | Control QU1001 | **OK** | D5: cuerdas `#7..#21` con `ABx4·Wx2·ABx1·Wx4·ABx1·Wx3`. D2: `G1 = G3 = 800` y `#25 = #26 = 500`. D6: `120,60,120,60` en `#7..#10` y pares `400/400`, `150/150`, `200/200`. Perfil `[D2, D4, D5, D6]` (p = 0,004; 0,001; 0,001; 0,002) |
| 5 | Nulos bien construidos | **OK, con matices** | N1 mezcla tuplas (valor, color, validez) con fronteras de grupo fijas; N2 usa `[round(0,8v), round(1,2v)]` y deja los NULL; mismo detector (misma función Numba) en el real y en el nulo; p = (1+k)/(B+1); semillas fijas por ficha. Matices en la sección siguiente |
| 6 | SQL directo | **OK** | Ver "SQL" más abajo |
| 7 | Números del README = JSON/CSV | **OK tras corregir** | Ronda 1: dos errores (ver "Problemas corregidos"). Tras la ronda 2 los números de las tablas coinciden con `resumen_corrida.json`, `perfiles.csv` y `sensibilidad_n3.md` |
| 8 | `git status` | **OK** | Solo `?? try-3/` y `?? try-4/`; no se tocó nada más |

### Qué nulo determina el p de cada detector (verificado en el código)

| Detector | Nulo del p | Observación |
| --- | --- | --- |
| D1a | `max(p_N1, p_N2)` | exige superar los dos (se añadió además `D1a_p_N3`) |
| D1b | N2 | jitter también en las subsidiarias |
| D2 | **solo N2** | la especificación pedía N1 y N2; N1 se calcula pero no entraba. N1 conserva el multiconjunto de valores, así que no puede probar pares como 500/500. Ahora se reporta `D2_p_N1` y `D2_p_N3` |
| D3 | N2 | |
| D4 | N2 (estadístico bruto; el "exceso" centrado es solo de presentación) | D4 es el detector de redondez |
| D5 | N1 | ver el matiz sobre D5 en "Problemas abiertos" |
| D6 | N1 | |
| D7 | Poisson con λ = (R·λ̂_N2 + λ_analítico)/(R+1), piso 1e-4, R = 20 réplicas N2 sobre B; BH sobre 222.749 pares ordenados | 65 de los 149 pares significativos tienen λ̂_N2 = 0; ver ronda 2 |
| N1+N2 combinados | **no se combinan** salvo en D1a (máximo) | |

### SQL (comprobación 6)

- **QU0184 (KH0189, Pachacamac, Ethnologisches Museum Berlin)**, ficha 1, nivel 1, orden `recorded_order`: `#10 = 1000` y `#11 = 1000` son contiguas (grupo 1004766) y el grupo 1004763 (`#3 = 400`, `#4 = 600`, contiguas) suma 1000: **confirmado**. `#3 = 400` y `#13 = 400` (grupos 1004763 y 1004766) igualan la suma del grupo 1004768 (`#19 = 200`, `#20 = 200`): **confirmado**. Todos los valores de esos grupos están disponibles (sin NULL). Casi todo el resto de la ficha son múltiplos de 10 (`u* = 100` cubre solo el 39 % de las cuerdas, el resto son múltiplos de 10 como 820, 620, 920).
- **QU0485 (KH0500, Incahuasi)**, tramo D5 `#201..#211`: colores AB, AB, W, AB, AB, AB, W, W, AB, W, W = 6 series AB/W alternantes: **confirmado**. Pero solo 5 de las 11 cuerdas tienen valor (3, 2, 8, 7, 4) y 6 son NULL: la señal es solo de color.
- **Puruchuco**: `QU0284..QU0306` (UR060..UR082) = **23** quipus, todos con museo "Museo de Sitio Arturo Jiménez Borja – Puruchuco, Lima, Peru"; 4 con procedencia `Puruchuco` (QU0287, QU0292, QU0297, QU0301) y **19** con `Huaquerones`. El README original decía "24" y se corrigió a 23. Los 20 enlaces internos son 20 pares ordenados (19 no ordenados). QU0286↔QU0293: los grupos 1006473 (7+44+63+140+100 = 354) y 1006474 (1+5+8+28+22 = 64) de QU0293 igualan `#16 = 354` y `#17 = 64` de QU0286: confirmado. QU0290 y QU0291 comparten mucho más que el trigrama reportado (órdenes 17–19, 21–27, 29–30 y 32): son casi gemelos.

## Problemas encontrados en la ronda 1 y su estado

| Problema | Gravedad | Estado |
| --- | --- | --- |
| **Confusión por redondez** (D1a, D2 y D7 se juzgaban con N2, que destruye la redondez) | Alta | Confirmado con N3; ver ronda 2 |
| README decía 24 quipus en el complejo Puruchuco; son 23 | Baja | Corregido |
| README decía D4 sin jitter = 50,9 %; el JSON dice 59,43 % | Baja | Corregido |
| "Correlación sólida r = 0,67" | Baja | Corregido ("moderada") |
| D2 usaba solo N2 y el README decía que se reportaba también N1 (no estaba en `perfiles.csv`) | Media | Corregido (`D2_p_N1`) |
| `q_combinado` supone p independientes y uniformes; D4 tiene 46 % de p ≤ 0,05 | Media | Documentado como puntaje de orden, no como FDR |
| El control negativo i.i.d. aplica jitter N2 y luego prueba con N2: es casi circular para D1a/D2 y destruye la redondez de cada ficha | Media | Documentado; añadido el control redondo |
| D5 acepta ventanas de 6 series dentro de alternancias más largas (QU1001 misma tiene 7) | Baja | Documentado |
| 65 de 149 pares D7-N2 con λ̂_N2 = 0 (R = 20 no resuelve λ < 0,05) | Alta | Documentado; rehecho con R = 100 y suavizado |

## Ronda 2 (N3 jitter redondo): resultado verificado

N3: `v → v + u*·k` con k entero uniforme en `[round(0,8v), round(1,2v)]`, u* = unidad ganadora de D4 de la ficha; si u* no divide a v, cae a N2. Estado PRNG separado: **las columnas N1/N2 existentes, el top 5 N2 y los 149 pares D7-N2 salieron idénticos bit a bit** (comparación de `perfiles.csv` y `enlaces_entre_fichas.csv` contra la corrida original; la reejecución completa del verificador también es idéntica a la de agy).

Reimplementación independiente del verificador (B = 499, semilla propia) frente a los resultados de agy (B = 999):

| Conclusión | Bajo N2 | Bajo N3 (agy / verificador) | Veredicto |
| --- | --- | --- | --- |
| D1a, exceso global | 23/490 (4,7 %, p = 0,65) | 22 / 23 de 490 (4,5–4,7 %) | No hay exceso (ya no lo había) |
| **D2, exceso global** | 44/480 (**9,2 %**, p = 1e-4) | **23 / 24 de 480 (4,8–5,0 %, p = 0,6)** | **NO SOBREVIVE**: era redondez |
| D2 en el perfil de QU1001 | p = 0,004 | p = 0,014 (verificador 0,010) | Sobrevive |
| D2 en el top 5 N2 | 4/5 con p ≤ 0,05 | QU0184: 0,435; QU0450: 0,947; QU0125: 0,040; QU0485: 0,014; QU0413: 0,737 | Debilitada (QU0184 y QU0450 caen) |
| Red D7 | 149 pares (R = 20) | 28 pares (R = 100; verificador 29, 28 en común); 13 con valores distintos | Debilitada |
| Enriquecimiento por procedencia | 17/74, fold 2,54, p = 0,012 | 7/14, fold 5,5, p = 0,001 (verificador idéntico) | Sobrevive, pero con 14 aristas |
| Enriquecimiento por museo | 41/136, fold 3,14 (38 de Berlín) | 11/23, fold 5,0, p = 0,0002 (verificador idéntico) | Sobrevive |
| Puruchuco | 0/20 con q ≤ 0,05 | 0/20 con q ≤ 0,05 | No sobrevive a escala FDR global |

Hallazgos adicionales del verificador que **no estaban** en el informe de agy y se pidieron en la ronda 3 (ver más abajo): la tasa de D2 en fichas redondas y no redondas es 14,1 % frente a 5,5 % bajo N2, que es lo que predecía la sospecha; bajo N1 (que conserva la redondez) D2 sí tiene un exceso residual (8 %) que no depende de la redondez; en la red D7-N3 la mitad de los pares (14 de 28) tienen como B a QU0168, y de los 13 pares con valores distintos 11 son secuencias compartidas de trigramas.


## Ronda 3 (correcciones de sobre-afirmaciones y tres análisis nuevos): resultado verificado

Todo fue aditivo: las 64 columnas de `perfiles.csv` y las 33 de `enlaces_entre_fichas.csv` de la ronda 2, `relaciones_suma.csv`, `seis_categorias.csv` y el top 5 salieron idénticos; la corrida completa del verificador reproduce byte a byte `perfiles.csv`, `enlaces_entre_fichas.csv`, `top5.md` y `sensibilidad_n3.md`. `--quick` corre en 24 s.

| Análisis | Resultado de agy | Verificación independiente |
| --- | --- | --- |
| A. D2 bajo N1 | 39/480 (8,13 %, p = 0,0023; 11 fichas con q ≤ 0,05); 8,25 % en fichas redondas y 8,03 % en no redondas | 38/480 (7,9 %, p = 0,004); 8,3 % y 7,7 %. Coincide. Es el único residuo de D2: estructura de asignación a grupos, no aritmética exacta |
| B. D7 con N2 suavizado (R = 100) | 66 pares (procedencia 11/38, fold 3,2; museo 27/58). La caída 149 → 28 se descompone en −83 por resolución de λ y −38 por redondez | 76 pares y procedencia 10/41, fold 2,7, p = 0,025 (semilla propia). Coincide en orden de magnitud |
| C. D5 | 96 fichas con ventana de 6 series; esperadas 139,7 bajo barajado de cuerdas (N1) y 58,3 bajo barajado de tramos de color | 96, 139,4 y 58,0. Coincide |

Los tres textos (`README.md`, `out/top5.md`, `out/sensibilidad_n3.md`) ya no afirman que "sobreviven quipus específicos con subtotales repetidos" (D2_q_N3 = 0,42 para QU0485 y 0,83 para QU0125; tasa global bajo N3 = 4,79 %, el azar), ni que D7 "confirma relaciones contables reales". Quedaron advertencias sobre QU0168 (14 de 28 pares), QU0290/QU0291 (casi gemelos) y la igualdad trivial de D1b en QU0125.

## Resultado final

- **Top 5 por G (nulo N2)**: QU0184 (G = 2,250), QU0450 (2,075), QU0125 (1,980), QU0485 (1,953), QU0413 (1,937). `q_combinado = 0,0004` en los cinco, pero **no es una FDR** (supone p independientes y uniformes).
- **Top 5 por G_N3 (descontando redondez)**: QU0413 (1,969), QU0163 (1,866), QU0125 (1,849), QU0501 (1,794), QU0485 (1,785). `q_empirico_redondo_N3 = 0,0000` frente a 482 pseudo-fichas, con la salvedad de que esas pseudo-fichas conservan color y grupos, así que no calibran D5 ni D6. Solapan 3 de 5. El contenido de este top 5 es D4 + D5 + D6 (redondez, alternancia de color, pares contiguos), no aritmética.
- **Qué nulo manda**: ver la tabla de la sección de comprobaciones.

## Problemas que siguen abiertos

1. **D5**: la existencia de una ventana de 6 series alternantes (96 fichas) **no** excede al nulo N1 (esperado 139,7) y excede solo moderadamente al barajado de tramos (58,3; razón 1,65). El exceso global de D5 (7,56 %) viene del puntaje de calidad Q (bonos de unidad, proporción y bordes alineados con grupos). El tramo D5 de QU0485 tiene 6 de 11 cuerdas NULL: evidencia solo cromática.
2. **D7**: las 13 relaciones robustas con valores distintos son sobre todo secuencias compartidas de 10–22 trigramas (11 de 13); eso es compatible con quipus gemelos, copias o registros duplicados del corpus, y no se descartó. El enriquecimiento por procedencia se apoya en 14 aristas con etiqueta (7 del mismo sitio). Solo QU0487→QU0502 y QU0499→QU0502 (Incahuasi) son sumas de grupo que igualan cuerdas.
3. **Puruchuco como control positivo**: 0 enlaces entre las 4 fichas etiquetadas "Puruchuco"; en el complejo de 23 quipus hay 20 pares ordenados y ninguno pasa BH. El control positivo del enfoque **no** se recupera a escala global.
4. **N3 es conservador donde u* es grande frente a los valores** (106 de 587 fichas con más de la mitad de las cuerdas inmóviles), y para fichas con u* grueso (QU0184, u* = 100) manda a N2 las cuerdas que son múltiplos de 10 pero no de 100. No se probó una variante con unidad más fina.
5. **El perfil de género se define con una sola ficha** (QU1001), y la corrobora D2 con p_N3 = 0,014 con el 46 % de sus cuerdas inmóviles bajo N3.
6. **D2 con N1 sí tiene un exceso (8,1 %)** independiente de la redondez; N3 no lo distingue de estructura de agrupamiento. No debe leerse ni como "D2 no existe" ni como "hay contabilidad".
7. **Control negativo i.i.d. original** aplica jitter N2 y luego prueba con N2 (casi circular para D1a/D2).

## Opinión del verificador

**Se puede defender**: (i) el método (nulos explícitos, perfil calculado con el mismo código sobre QU1001, controles negativos y sensibilidad), y en particular el **hallazgo negativo**: el exceso aparente de "subtotales repetidos y cuerdas suma" en el corpus (9,2 %) es redondez decimal (4,8 % bajo un nulo que la conserva); (ii) que casi la mitad de las fichas están redondeadas a una unidad base (D4), y que hay más pares contiguos iguales y motivos 2:1 de lo esperado bajo barajado (D6, 10,4 %); (iii) que entre fichas del mismo sitio existen coincidencias numéricas exactas que sobreviven a la redondez (con la salvedad de gemelos o duplicados).

**No se puede defender**: que QU0184 y QU0450 son "contabilidad jerárquica" (su evidencia de D2 se cae bajo N3); `q = 0,0004` como tasa de falsos descubrimientos; que el top 5 contiene aritmética contable demostrada; que "6 categorías por color" es un exceso global (la alternancia en sí no supera al barajado); que D7 recupera la jerarquía de Puruchuco; y cualquier frase del tipo "traducción" o "relación contable real" entre quipus.
