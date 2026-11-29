# try-12 · Sumas de Ascher con el Khipu Field Guide como control externo

> **Pregunta 3 (evidencia):** ¿las sumas colgante-colgante que detectamos en el corpus son una regularidad verificable o coincidencias explicables por el azar y la estructura local?

Este intento incorpora tres apoyos externos e independientes:
1. **El Khipu Field Guide (KFG, Ashok Khosla)** como **control externo** para nuestro detector: publica 6.956 sumas colgante-colgante (*pendant-pendant sums*) con criterios explícitos ([Ascher Sums Overview](https://www.khipufieldguide.com/notebook/analyses/ascher_sums_overview.html), [Pendant-Pendant Sum Relation DB](https://www.khipufieldguide.com/notebook/fieldmarks/analyses/database/pendant_pendant_sum_relation.html) y [Ascher Sum Browser](https://www.khipufieldguide.com/notebook/fieldmarks/index.html), además de las tablas de [Top Cord Sums](https://www.khipufieldguide.com/notebook/fieldmarks/analyses/database/sum_top_cords_relation.html), [Group-Group Sums](https://www.khipufieldguide.com/notebook/fieldmarks/analyses/database/group_group_sum_relation.html) y [Group Sum Bands](https://www.khipufieldguide.com/notebook/fieldmarks/analyses/database/group_sum_bands_relation.html)).
2. **La advertencia del propio KFG (Apéndice 3 de `ascher_sums_overview.html`):** los khipus aleatorios también producen sumas (≈ 1,8 por cuerda colgante), con reparto 50/50 entre derecha e izquierda frente a ≈ 60/40 en los reales. Contar sumas sin un modelo nulo no prueba contabilidad.
3. **Las respuestas de mentoría (`docs/fuentes/mentoria.md`):** el **orden mayor** (de los grupos completos) es el más determinante (M6) y «sin nudos = 0» (M10), operacionalizado mediante el **cero verificado** (R2) y una variante estricta que descarta cuerdas rotas (R3).

## 1. Reproducción

Desde la raíz del repositorio (usa la caché local en `try-12/kfg_cache/`, sin red, semilla `2026`):

```bash
.venv/bin/python try-12/sumas.py --quick   # B = 19 réplicas (~13 s)
.venv/bin/python try-12/sumas.py           # B = 199 réplicas (~79 s)
```

## 2. Cruce de identificadores y reglas de valor

- **Cruce con el KFG (`out/kfg_cruce.csv`):** el identificador `kfg_id` (`KH0134`, `KH0300`…) corresponde a `source_record.okr_id`. De los **591** registros en `source_record` (excluyendo la referencia moderna `QU1001`), **588** cruzan con los 711 khipus del Ascher Sum Browser (`KH0085`/`QU0082`, `KH0109`/`QU0106` y `KH0483`/`QU0468` no figuran en el Browser). De las **587** fichas con cuerdas de nivel 1, **585** están en el Browser y **349** tienen sumas en `db_pps.html` (que suman **5.583** de las 6.956 sumas PP del KFG).
- **Corrección del Browser:** en `notebook_fieldmarks_index.html` las columnas `num_group_sums` y `num_group_sum_bands` están rotuladas al revés respecto a sus enlaces e imágenes; `kfg.py` las intercambia al parsear.
- **Reglas de valor sobre cuerdas de nivel 1 (`recorded_order, cord_id`):**
  - **`R0` (NULL ≠ 0):** solo valores con `total_value IS NOT NULL`.
  - **`R2` (cero verificado, principal):** `no_knots` con terminación entera (`okr_cord.TERMINATION IN ('K','U','D')` en `data/large`) vale `0`; terminaciones rotas o sin dato siguen siendo `NULL`.
  - **`R3` (estricta):** parte de `R2`, pero anula (`NULL`) toda cuerda con terminación rota o deshilachada (`B` o `R`), cuyos valores pueden estar truncados (`AGENTS.md`, error 11).

## 3. Detector y validación externa contra el KFG

Siguiendo `ascher_sums_overview.html`, una cuerda con valor $\ge 11$ es un **total** si existe un tramo **contiguo** de cuerdas a su derecha (`handedness > 0`) o a su izquierda (`handedness < 0`), dentro de una ventana de $\le 250$ cuerdas, sin `NULL` intermedios, saltando cuerdas de valor `0`, con **$\ge 2$ sumandos $> 0$** (sensibilidad: $\ge 3$) cuya suma sea **exactamente** igual al total. Si hay varios tramos en una dirección, se aplica la navaja de Occam (menor número de sumandos $> 0$, tramo más corto y más cercano).

| Regla | Fichas Browser | Spearman $r$ ($p$) | Conteos exactos | Nuestras ($\ge 2$ / $\ge 3$) | KFG en corpus | Recuperadas (`[g,i]` + *fallback*) | Fallos mapeo `[g,i]` | Recall global (sobre mapeadas) | Precisión global |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **R0** | 585 | 0,8787 ($2,4\cdot 10^{-189}$) | 260 / 585 | 7.632 / 4.730 | 5.583 | 4.015 (3.561 + 454) | 1.339 | 71,9 % (83,9 %) | 52,6 % |
| **R2** | 585 | **0,8909** ($5,4\cdot 10^{-202}$) | **262 / 585** | 8.358 / 5.487 | 5.583 | **4.387** (3.840 + 547) | 1.339 | **78,6 % (90,5 %)** | 52,5 % |
| **R3** | 585 | 0,8195 ($4,2\cdot 10^{-143}$) | 261 / 585 | 6.498 / 4.283 | 5.583 | 3.441 (2.992 + 449) | 1.339 | 61,6 % (70,5 %) | 53,0 % |

- **Por qué R2 reproduce mejor al KFG:** el KFG convierte las cuerdas sin nudos en `0` (`DatabaseBuild.html` §4.14), permitiendo que un tramo de sumandos salte ceros intermedios. Con `R0`, toda cuerda `no_knots` es `NULL` y corta el tramo; con `R2` (cero verificado), las cuerdas enteras sin nudos valen `0` y el recall sobre sumas mapeadas sube del **83,9 % al 90,5 %** (Spearman $r = 0,8909$).
- **Diferencias restantes:** (1) en 1.339 sumas del KFG el índice `[grupo, posición]` no coincide directamente con nuestro `okr_group_id` porque el KFG re-indexa o invierte algunos khipus (p. ej. `KH0001`/`QU0399`) o agrupa distinto las cuerdas `T`/marcadores; (2) el 9,5 % no recuperado entre las mapeadas corresponde a tramos donde el KFG trató como `0` cuerdas rotas (`TERMINATION = 'B'`) o de `as1_as9` sin terminación registrada que `R2` mantiene como `NULL`.

## 4. ¿Regularidad o coincidencia? Tests globales por nulo y *handedness*

En los tests globales (`out/global.csv`, $B = 199$) cada familia de duplicados físicos (`QU0118↔QU0458` y `QU0269↔QU0434`) se cuenta **una sola vez** (menor `quipu_id`, $N = 585$ fichas). Las posiciones `NULL` quedan fijas en los tres nulos:
- **`N_orden_mayor` (M6):** permuta el orden de los grupos completos conservando sus cuerdas internas.
- **`N1g` (orden menor):** permuta los valores conocidos dentro de cada grupo.
- **`N1v` (toda la ficha):** permuta los valores conocidos entre toda la ficha.

| Regla | Nulo | Sumas reales | Media nula $\pm$ DE | Sumas destruidas (%) | $z$ global | $p$ global | Fichas $p \le 0,05$ (esp. 29,25) | Fichas $q \le 0,10$ | $f_{\text{der}}$ real | $f_{\text{der}}$ nula $\pm$ DE ($p$) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **R0** | `N_orden_mayor` | 7.592 | 7.735,9 $\pm$ 64,8 | $-143,9$ ($-1,9\%$) | $-2,22$ | 0,990 | 8 | 0 | 0,5457 | 0,4991 $\pm$ 0,0066 (0,005) |
| **R0** | `N1g` | 7.592 | 7.555,1 $\pm$ 77,6 | $+36,9$ ($+0,5\%$) | $+0,48$ | 0,305 | 16 | 0 | 0,5457 | 0,5340 $\pm$ 0,0044 (0,005) |
| **R0** | `N1v` | 7.592 | 7.360,0 $\pm$ 81,7 | $+232,1$ ($+3,1\%$) | $+2,84$ | **0,005** | 32 | 0 | 0,5457 | 0,4940 $\pm$ 0,0061 (0,005) |
| **R2** | `N_orden_mayor` | 8.318 | 8.378,6 $\pm$ 61,2 | $-60,6$ ($-0,7\%$) | $-0,99$ | 0,840 | 8 | 0 | **0,5483** | **0,5025 $\pm$ 0,0061 (0,005)** |
| **R2** | `N1g` | 8.318 | 8.300,1 $\pm$ 69,7 | $+17,9$ ($+0,2\%$) | $+0,26$ | 0,375 | 14 | 0 | **0,5483** | **0,5356 $\pm$ 0,0038 (0,005)** |
| **R2** | `N1v` | 8.318 | 7.939,7 $\pm$ 90,7 | $+378,3$ ($+4,5\%$) | $+4,17$ | **0,005** | 39 | 0 | **0,5483** | **0,4978 $\pm$ 0,0052 (0,005)** |
| **R3** | `N_orden_mayor` | 6.473 | 6.432,1 $\pm$ 64,1 | $+40,9$ ($+0,6\%$) | $+0,64$ | 0,235 | 8 | 0 | 0,5436 | 0,5006 $\pm$ 0,0070 (0,005) |
| **R3** | `N1g` | 6.473 | 6.380,1 $\pm$ 63,2 | $+92,9$ ($+1,4\%$) | $+1,47$ | 0,075 | 18 | 0 | 0,5436 | 0,5322 $\pm$ 0,0045 (0,010) |
| **R3** | `N1v` | 6.473 | 6.122,7 $\pm$ 77,7 | $+350,3$ ($+5,4\%$) | $+4,51$ | **0,005** | 40 | 0 | 0,5436 | 0,4977 $\pm$ 0,0067 (0,005) |

- **Respuesta a la pregunta del mentor (M6) sobre el número de sumas (`n_sumas`):** ni `N_orden_mayor` ($z = -0,99$ en R2, $+0,64$ en R3) ni `N1g` ($z = +0,26$ en R2, $+1,47$ en R3) destruyen un exceso global significativo de sumas colgante-colgante; **ninguna ficha pasa Benjamini-Hochberg ($q \le 0,10$) con ninguno de los tres nulos**. Solo `N1v` (barajar toda la ficha rompiendo la autocorrelación de magnitudes entre grupos) destruye un 4,5 %–5,4 % de las sumas ($z = +4,17$ en R2, $+4,51$ en R3, $p = 0,005$), concentrado en **valle medio (Cañete / Incahuasi)** ($z = +5,48$, donde 3 fichas pasan $q \le 0,10$ bajo `N1v`) y **sierra** ($z = +2,82$).
- **Dónde sí manda el orden mayor (`handedness`, $f_{\text{der}}$):** tal como observa el Apéndice 3 del KFG, en el corpus real las sumas hacia la derecha (total a la izquierda de sus sumandos) dominan con **$f_{\text{der}} = 54,83\%$** frente al 45,17 % hacia la izquierda (en Cañete llega al **68,79 %**). Al aplicar **`N_orden_mayor`** (permutar el orden de los grupos completos) o `N1v`, esa asimetría direccional **colapsa exactamente al 50/50 del azar** ($0,5025 \pm 0,0061$ y $0,4978 \pm 0,0052$, $p = 0,005$). En cambio, `N1g` (barajar solo dentro del grupo) **conserva casi toda la asimetría** ($0,5356$), probando que la direccionalidad derecha/izquierda reside en el **orden mayor entre grupos** (los grupos con valores grandes preceden a los grupos con valores pequeños).

## 5. Controles, potencia y formato de 6 unidades

- **Controles (`out/controles.csv`):**
  - **`QU0131` (`KH0134`):** 0 sumas PP en el KFG y 0 en nuestro detector (`R0/R2/R3`). Su relación publicada ($G_1 = G_2 + G_3 + G_4$ posición por posición, Urton 2025) no es un tramo contiguo colgante-colgante: el KFG la clasifica como **7 sumas *indexed*** y 5 *colored*, y nosotros la recuperamos con el detector matricial B3 de `try-10` ($p = 0,0001$).
  - **`QU0001` (`KH0002`):** la cuerda superior $T$ n.º 7 vale 101 (suma de las cuerdas 1–6, regla de Locke). El KFG no la cuenta en `db_pps` (0 PP, pero registra 2 en `db_sum_top_cords` y 1 *colored*); nuestro detector de nivel 1 la ve (1 suma, $p = 1,0$) porque en `data/medium` esa cuerda `T` está en `okr_level = 1`.
  - **`QU0287` (`KH0300`, Puruchuco UR063):** el KFG da 7 sumas PP; nosotros detectamos 10 (`R0`) y 11 (`R2`/`R3`, o 7 si se elige una sola dirección por cuerda), con $p_{\text{N1v}} = 0,070$ y $p_{\text{OM}} = 0,205$.
  - **`QU0290`/`QU0291` (`KH0303`/`KH0304`, UR066/UR067):** el KFG da 1 y 0 sumas PP; nosotros damos 1 y 1 ($p \ge 0,80$). Su contabilidad es **entre fichas** (la suma de `QU0292`/UR068, `try-9`).
  - **`QU0048` (`KH0049`):** 5 sumas PP en el KFG y 5 en nuestro detector ($p_{\text{N1v}} = 0,020$), además de 15 *indexed* en el KFG.
- **Potencia (`out/potencia.csv`):** al insertar 1, 2 o 3 bloques sintéticos «total + 3–6 sumandos contiguos» en 100 fichas anfitrionas reales, el número medio de sumas detectadas sube en $+3,38$, $+7,41$ y $+11,09$, pero la proporción de fichas que alcanzan $p \le 0,05$ bajo `N_orden_mayor` solo pasa del **0,0 % base al 9,0 %, 8,0 % y 22,0 %**. Esto confirma cuantitativamente la tesis del KFG: el fondo combinatorio de sumas fortuitas ($\approx 14$ sumas de media por ficha) enmascara sumas contiguas aisladas.
- **Formato de Huánuco y sumas (`out/formato_sumas.csv`):** `QU1001` depurado (`G1–G4`) **no tiene cuerdas-suma explícitas** (0 sumas en `R2`; sus subtotales 800, 700, 800 y 580 son implícitos). En las 126 zonas de 6 unidades del corpus (`comun.zonas`), 42 zonas acoplan con alguna suma (102 acoples reales frente a 106,36 de media bajo `N_orden_mayor`, $p = 0,670$): las zonas de 6 unidades no concentran cuerdas-suma por encima del azar.

## 6. Auditoría de candidatos (`out/auditoria.csv`)

Revisión de los 31 quipus con $\ge 2$ apoyos en `docs/consenso_metodos.csv` más el top 10 de este intento por `p_N_orden_mayor` en R2 (40 quipus únicos; aquí los de $\ge 3$ apoyos y los mejores de `try-12` sin colapso en R3):

| Quipu | Origen (apoyos) | KFG ID | Región | Rotas (`frac_rotas`) | Sumas R2 ($p_{\text{OM}}$ / $p_{\text{N1g}}$ / $p_{\text{N1v}}$) | Sumas R3 ($p_{\text{OM}}$ / $p_{\text{N1g}}$ / $p_{\text{N1v}}$) | KFG (PP / idx / col / top / gg) | Hueco medido | Advertencias |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **QU0076** | consenso (4) | KH0079 | desconocida | 10/146 (6,8 %) | 132 (0,330 / 0,875 / 0,205) | 129 (0,265 / 0,590 / 0,115) | 40 / 45 / 76 / 14 / 6 | Sí | — |
| **QU0094** | consenso (3) | KH0097 | desconocida | 52/297 (17,5 %) | 175 (0,435 / 0,520 / 0,665) | 158 (0,385 / 0,280 / 0,410) | 47 / 23 / 12 / 0 / 2 | Sí | — |
| **QU0101** | consenso (3) | KH0104 | desconocida | 24/88 (27,3 %) | 17 (1,000 / 1,000 / 1,000) | 13 (0,900 / 0,860 / 0,980) | 17 / 4 / 14 / 0 / 0 | Sí | — |
| **QU0118** | consenso (3) | KH0121 | costa | 1/29 (3,4 %) | 7 (0,945 / 0,135 / 0,180) | 7 (0,740 / 0,070 / 0,120) | 4 / 0 / 0 / 0 / 0 | Sí | Duplicado invertido de `QU0458` (`KH0473`) |
| **QU0136** | consenso (3) | KH0139 | costa | **19/23 (82,6 %)** | 0 (1,000 / 1,000 / 1,000) | 0 (1,000 / 1,000 / 1,000) | 0 / 0 / 0 / 0 / 0 | Sí | **19/23 cuerdas rotas: valores posiblemente truncados** |
| **QU0191** | consenso (3) | KH0196 | costa | 4/27 (14,8 %) | 1 (0,990 / 1,000 / 0,340) | 1 (0,860 / 1,000 / 0,305) | 1 / 0 / 0 / 0 / 0 | Sí | — |
| **QU0269** | consenso (3) | KH0277 | costa | 1/43 (2,3 %) | 0 (1,000 / 1,000 / 1,000) | 0 (1,000 / 1,000 / 1,000) | 0 / 0 / 3 / 3 / 1 | Sí | Duplicado físico de `QU0434` |
| **QU0413** | consenso (3) | KH0428 | costa | 70/392 (17,9 %) | 211 (0,765 / 0,080 / 0,625) | 130 (0,490 / **0,015** / 0,560) | 65 / 11 / 140 / 0 / 0 | Sí | — |
| **QU0434** | consenso (3) | KH0449 | costa | 10/95 (10,5 %) | 32 (0,990 / 0,980 / 0,990) | 20 (0,925 / 0,985 / 1,000) | 5 / 2 / 0 / 0 / 0 | Sí | Duplicado físico de `QU0269` (excluido en global) |
| **QU0492** | consenso (3) | KH0507 | valle medio | 22/162 (13,6 %) | 46 (0,490 / 0,420 / 0,210) | 29 (0,915 / 0,310 / 0,115) | 28 / 3 / 3 / 0 / 0 | Sí | — |
| **QU0506** | consenso (3) | KH0521 | costa | 23/183 (12,6 %) | 89 (0,475 / **0,050** / **0,015**) | 66 (0,265 / **0,045** / **0,005**) | 27 / 8 / 30 / 0 / 1 | Sí | Robusto a R3 en `N1g` y `N1v` |
| **QU0184** | consenso (2) + top10 (#10) | KH0189 | costa | 1/32 (3,1 %) | 12 (0,065 / 0,090 / **0,005**) | 11 (**0,015** / 0,080 / **0,005**) | 7 / 2 / 3 / 0 / 0 | Sí | Tamaño Huánuco (32 cuerdas), mejora en R3 |
| **QU0079** | top10 (#1) | KH0082 | costa | 2/1650 (0,1 %) | 254 (**0,005** / **0,015** / **0,005**) | 254 (**0,005** / **0,010** / **0,005**) | 226 / 111 / 283 / 0 / 12 | Sí | Gran formato (1.650 cuerdas), pasa los 3 nulos |
| **QU0551** | top10 (#4) | KH0566 | costa | 3/82 (3,7 %) | 12 (**0,030** / 0,075 / **0,005**) | 12 (**0,050** / 0,055 / **0,005**) | 9 / 0 / 0 / 0 / 0 | Sí | Estable en R3 |

La regla estricta `R3` desvela falsos positivos por rotura en el top 10 de R2: `QU0190` (66 % rotas, cae de 11 a 0 sumas), `QU0451` (42 % rotas, de 84 a 11) y `QU0501` (41 % rotas, de 105 a 37), así como en `QU0491` del consenso (56 % rotas, de 37 a 4). En cambio, **`QU0506`** (Armatambo), **`QU0184`** (Pachacamac, 32 cuerdas), **`QU0079`** y **`QU0551`** (Ocucaje) conservan su señal bajo `R3`.

## 7. Qué se evaluó, qué coincidió y qué no se pudo evaluar

- **Qué se evaluó:** las 587 fichas con cuerdas de nivel 1 frente a las 6.956 sumas PP y los 711 registros del Browser del KFG, bajo tres reglas de valor (`R0`, `R2`, `R3`) y tres modelos nulos (`N_orden_mayor`, `N1g`, `N1v`).
- **Qué coincidió (estructura compatible, nunca traducción):** (1) nuestro detector con el cero verificado (`R2`) reproduce el conteo del KFG con Spearman $r = 0,8909$ y recupera el 90,5 % de las sumas PP mapeadas; (2) el conteo bruto de sumas PP por ficha no supera al azar bajo permutación de grupos (`N_orden_mayor`) ni dentro de grupos (`N1g`), validando la cautela del Apéndice 3 del KFG; (3) la asimetría direccional ($f_{\text{der}} = 54,8\%$ global y $68,8\%$ en Cañete frente al $50,3\%$ nulo, $p = 0,005$) sí depende estrictamente del **orden mayor entre grupos** (M6).
- **Qué no se pudo evaluar:** (1) la terminación física en las fichas de fuente `as1_as9` (como `QU0006` y `QU0007`), que no tienen filas en `okr_cord` ni huecos medidos en `okr_cord_cluster`; (2) las 155 cuerdas superiores `T` de nivel $-1$ (sin posición en la secuencia de nivel 1); (3) las sumas de subsidiarias y las sumas *indexed* o por color del KFG (que operan entre grupos alineados y se evalúan en `try-9` y `try-10`, no como tramos contiguos PP); (4) el cerca de 1/10 del corpus cuyos números serían identificadores y no cantidades (Urton 2025, p. 215).
