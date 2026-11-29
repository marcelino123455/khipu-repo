# Verificación independiente de try-10

Supervisor: Claude (Claude Code, Opus 5.5), 29-nov. Implementaron codex (Módulo A, `formato.py`) y agy (Módulo B, `posicion.py`), cada uno en 2 rondas. Los scripts de verificación son propios, están fuera del repo y no importan los módulos. `data/` no se tocó.

## Módulo B (`posicion.py`, agy)

| # | Comprobación | Estado | Evidencia |
| --- | --- | --- | --- |
| 1 | Alcance de archivos | OK | `git status`: solo `try-10/` (más `docs/lecturas.md`, que editó el supervisor) |
| 2 | Reproducibilidad | OK | Segunda corrida completa del supervisor: `sha256sum` idéntico en los 6 CSV de `out/posicion/`. 77 s (límite 900) |
| 3 | B1, S_12 | OK | Reimplementación propia: 318 fichas evaluables, S_12 total = 196, QU0067 = 42 (p = 0,001 con B = 999 propio). Coincide |
| 4 | B1, piso del p | Corregido en la ronda 2 | En la ronda 1, QU0067 tenía p = 1/(B+1) y BH no lo dejaba pasar (q = 0,318). Con B = 99.999 para todas las fichas: p = 0,00001 y q = 0,003 (regla 4 de `AGENTS.md`) |
| 5 | B2, regla de Locke | OK | Reimplementación propia: 14 igualdades exactas en 8 fichas (QU0001, QU0003, QU0004, QU0006, QU0007, QU0310, QU0343, QU0389). Coincide con el script y con la exploración de `docs/lecturas.md` §8.3 |
| 6 | B2, QU0001 | Corregido en la ronda 2 | La ronda 1 atribuía la diferencia de 10 de la T n.º 14 (93 frente a 83) a las subsidiarias. Es falso: las de las cuerdas 8–13 suman 41 (26 + 5 + 7 + 3). Ahora se reporta como no coincidente, sin explicarla |
| 7 | B3, QU0131 | OK | Cálculo propio: G2 + G3 + G4 = G1 en 7 de 8 posiciones, y la cuarta difiere en 1 (1.897 frente a 1.896). Fracciones por posición casi constantes (≈ 0,34 / 0,43 / 0,23); la primera posición es la que más se aparta |
| 8 | B3, QU0373 (hit nuevo) | OK | Comprobado a mano: las cuerdas 120–128 + 129–137 dan las 111–119 en 7 de 8 posiciones evaluables (601 = 324 + 277); la distinta es 195 frente a 106, y hay 1 NULL |
| 9 | Alias | Corregido en la ronda 2 | QU0048 figuraba como «AS049»; su alias es AS038;PE036 (KH0049) |
| 10 | QU0235 | Corregido en la ronda 2 | La afirmación «el nivel 2 es la parte 9» ahora es una medida: 21 de los 32 grupos de una sola cuerda tienen exactamente 9 subsidiarias. Se reporta como «compatible con el 9 + 21 de Urton, no comprobado» |
| 11 | Hits débiles | Añadido en la ronda 2 | Columna `debil`: QU0120 (5 cercanas que repiten 100 + 100 ≈ 202), QU0434 (repite 10 + 10 + 10 = 30) y QU0078 (1 exacta) |

## Módulo A (`formato.py`, codex)

| # | Comprobación | Estado | Evidencia |
| --- | --- | --- | --- |
| 1 | F-COL | OK | Reimplementación propia: 32 bloques en 20 fichas del corpus, y QU1001 en las cuerdas 7–21 con tramos 4-2-1-4-1-3. Coincide |
| 2 | F-ESP | OK, con 1 caso límite | Propia: 347 bloques en 211 fichas; codex da 346 en 210. Solo difiere QU0515: su bloque termina junto a un grupo de id 0, y codex lo descarta (más conservador). QU0287 recupera las 6 columnas publicadas 20-18-18-20-20-15 con t = 1 cm en los dos códigos |
| 3 | S_ADJ por bloque | OK | 378 bloques, 0 discrepancias (usando los índices de posición; `cuerda_inicio` es el `recorded_order`, que no siempre coincide con la posición) |
| 4 | QU1001, p | OK | Propio con B = 9.999: S_ADJ con N1v p = 0,021 (codex 0,026) y con N3c p = 0,0005 (codex 0,001, el piso de B = 999) |
| 5 | p de S_ADJ con N1v en el corpus | OK | Propio con max-T y B = 999: correlación 0,997 con codex; 38 frente a 37 fichas con p ≤ 0,05 |
| 6 | **Autocorrelación local (problema de interpretación)** | Medido en la ronda 2 | N1v baraja en toda la ficha, así que grupos vecinos con magnitudes parecidas inflan S_ADJ. Con un nulo N1g propio (barajar dentro de cada grupo): 19/182 fichas con p ≤ 0,05 (frente a 9,1 esperadas; binomial p = 0,002), la mitad que con N1v, y **QU1001 no lo pasa (p = 0,19, B = 19.999)**. N1g no puede entrar en el perfil; queda como sensibilidad |
| 7 | **Nulo del formato F-COL** | Advertencia | Con un barajado de tramos dentro de cada grupo (propio, B = 199), F-COL sigue en exceso (32 frente a 14,2; p = 0,005). Pero barajar tramos fusiona vecinos del mismo color y baja el número de tramos: el nulo está sesgado a la baja. try-7 vio lo mismo (gana al barajado de tramos, pierde contra el de cuerdas). **El formato por sí solo no discrimina**; la evidencia está en la composición |
| 8 | Tamaño de los bloques | Medido en la ronda 2 | El top 10 de la ronda 1 lo dominaban bloques F-ESP enormes (QU0140: cuerdas 1–269, 139 sin valor). Se añadió la sensibilidad «bloques ≤ 40 cuerdas» (el tope de try-2-m) |
| 9 | Calibración | OK (conservadora) | 0/93 con p ≤ 0,05 en S_ADJ con N1v (2,2 % con p ≤ 0,10; media de p = 0,61): S_ADJ es entero y con muchos empates, así que el test es conservador. El exceso real frente al 5 % nominal es, por tanto, una cota inferior |
| 10 | Ronda 2: N1g y N-tramo-g en el script | OK | El script reproduce las cifras del supervisor: N1g 19/181 (propio 19/182), QU1001 p_N1g = 0,187 (propio 0,19), N-tramo-g 32 frente a 13,7 (propio 14,2). S_UNI no tiene p con N1g porque los bloques son grupos enteros y barajar dentro del grupo no cambia sus valores: es lo esperado |
| 11 | Ronda 2: reproducibilidad | OK | Segunda corrida completa del supervisor: `sha256sum` idéntico en los 8 CSV de `out/formato/`. 71 s (límite 900); pico de 498 MiB |
| 12 | Candidatos robustos | Revisado a mano | Ninguno cumple «fuerte + robusto a N1g + bloque ≤ 40 cuerdas». QU0212 (el fuerte más pequeño: 15 cuerdas) es una serie de 15 cuerdas blancas que valen todas 2: un falso positivo trivial de S_ADJ, que premia las series constantes. QU0552 (Huacho) tiene la composición más fuerte frente al redondeo entre los bloques ≤ 40 (p_S_ADJ_N3c = 0,0001), pero no es «fuerte» porque S_UNI no ve su unidad de 133 (u solo llega a 100) |

## Qué no cambió el supervisor

- El perfil, la definición de «candidato fuerte» y los umbrales están en la SPEC desde antes de correr el corpus; las rondas 2 solo añadieron sensibilidades y corrigieron textos.
- No se ajustó ningún parámetro para que pasara un control. Todos los controles obligatorios pasaron a la primera: QU1001 (F-COL en 7–21), QU0287 (las 6 columnas publicadas), QU0067, QU0001 y QU0131.
