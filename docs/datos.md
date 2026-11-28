# Datos del reto: corpus Open Quipu

> Fuentes: `/#recursos`, `/bases#empezar`, el [README de open-quipu/quipus](fuentes/open-quipu-README.md) y la [guía para reconstruir un quipu](fuentes/guia-reconstruir-un-quipu.pdf). Estadísticas calculadas en local.
> Commit fijado por la organización: `00f56d77fd021ead55177dd046c34340638c2609` del repo [open-quipu/quipus](https://github.com/open-quipu/quipus).
> Base: [Open Khipu Repository (OKR) 2.1.0](https://doi.org/10.5281/zenodo.18025748), con selección curatorial de Alejo Rojas. Licencia de Open Quipu: MIT. ⚠️ Las bases del evento prohíben redistribuir el dataset (ver [bases-resumen.md §8](bases-resumen.md#8-propiedad-intelectual-datos-y-apertura)).

## Archivos locales (`data/`, no versionado)

Para volver a descargarlos y verificar los SHA-256: `bash scripts/descargar_recursos.sh`.

| Ruta | Qué es | Tamaño |
| --- | --- | --- |
| `data/small/quipus.sqlite`, `cords.csv`, `quipus.csv` | Edición **Small** | 6.4 MB |
| `data/medium/quipus.sqlite`, `cords.csv`, `quipus.csv` | Edición **Medium** | 12 MB |
| `data/large/quipus.sqlite` | Edición **Large** (los CSV por tabla están en GitHub: `large/csv/`) | 50 MB |
| `data/huanuco/*` | Ficha del modelo QU1001 (ver [huanuco.md](huanuco.md)) | 36 KB |
| `data/SHA256SUMS` | Checksums oficiales del repo | — |

Los CSV vienen en **UTF-8 con BOM** (en pandas: `encoding="utf-8-sig"`). Una celda vacía en un CSV puede ser `NULL` o una cadena vacía; si necesitas distinguirlos, usa SQLite.

## Ediciones

| Edición | Para qué | Contenido |
| --- | --- | --- |
| **Small** | Primeras consultas, hojas de cálculo, búsqueda de patrones | **37.526 cuerdas de nivel 1** de 582 quipus (587 fichas QU+KH) en una tabla plana: orden, valor, color, grupo y espaciado. `quipu` tiene una sola columna |
| **Medium** | Reconstrucción y relaciones entre cuerdas | **600 fichas de inventario** (583 con cuerdas) y **52.706 cuerdas** de todos los niveles, con subsidiarias (`parent_cord_id`), estados y clasificación |
| **Large** | Auditar medidas y fuentes originales | Medium más las 32 tablas originales del OKR (`okr_*`: 25 de `khipu.db`; `as1_as9_*`: 7 de `AS1-AS9.db`), el registro KH (702 entradas), `accepted_knot`, `accepted_color`, `source_record` y `source_manifest` |

## Identificadores

- `quipu_id`: clave primaria con el formato `QU` + 4 dígitos (`QU0001`). QU1001 es Huánuco, que no forma parte del corpus.
- `okr_id` / `okr_ids`: códigos OKR `KH####`, usados para citar la fuente. **Un QU puede tener varias fichas KH**: hay 5 casos (QU0073, QU0075, QU0174, QU0194 y QU0229).
- `alias`: código original, por ejemplo `AS001` para Ascher o `UR####` para Urton.
- En Small, **filtra siempre por `quipu_id` Y `okr_id`** para no mezclar fichas. En Medium usa `record_index`, que es el índice desde 1 dentro de `okr_ids`.

## Esquema

### Small
```sql
quipu(quipu_id TEXT PK)
cord(cord_id TEXT PK, quipu_id, okr_id, recorded_order INT, total_value INT,
     color_pattern TEXT, okr_group_id INT, group_spacing_cm REAL)
```

### Medium (y las tablas `quipu`/`cord` de Large y Huánuco)
```sql
quipu(quipu_id PK, alias, museum, provenance, okr_ids JSON array, image_url)
cord(cord_id PK, quipu_id FK, record_index INT>0, recorded_order INT, total_value INT,
     color_pattern TEXT, value_status, color_status, okr_level INT<>0,
     parent_cord_id FK->cord, okr_classification, okr_group_id INT, group_spacing_cm REAL)
```
El esquema SQL oficial está en [quipus-processing/schema.sql](https://github.com/open-quipu/quipus-processing/blob/main/schema.sql).

### Semántica de los campos de `cord`

| Campo | Significado y cuidados |
| --- | --- |
| `recorded_order` | Ordinal de la fuente. En las subsidiarias, el orden es **local** entre las cuerdas que comparten padre. El ordinal no es una distancia física |
| `okr_level`, `parent_cord_id` | Nivel de la cuerda (1 = colgante de la principal, 2 = subsidiaria, …) y su padre. En Medium: nivel 1 = 37.526, 2 = 13.168, 3 = 1.498, 4 = 228, 5 = 22, 6 = 3, y también hay niveles negativos (−1: 155, −2: 82, −3: 24) |
| `total_value` | Suma derivada de los nudos aceptados. **NULL ≠ 0**. En Small, 12.724 de 37.526 cuerdas (34 %) no tienen valor |
| `value_status` | `available` (35.761) · `no_knots` (16.811) · `invalid_contribution` (133) · `omitted_knots` (1) |
| `color_pattern` | Expresión de color con códigos Ascher. La barra vertical (`\|`) separa expresiones distintas. Operadores: `:` = jaspeado (*mottled*), `-` = *barber pole* (dos colores torcidos), `*`, `**`, `*_` = especiales, `%` = "con elemento" |
| `color_status` | `complete` (51.357) · `absent` (1.272) · `partial` (77) |
| `okr_classification` | Clasificación OKR. Valores: vacío (51.500), `M`, `T` (*top cord*, que sale hacia arriba), `K`, `C`, `A`, `B`, `PA`… |
| `okr_group_id`, `group_spacing_cm` | `CLUSTER_ID` y `SPACING` del grupo OKR, en cm. **Es un atributo del grupo repetido en cada cuerda: léelo una vez por grupo.** Un vacío no se estima; un 0 registrado sí es 0 |

### Colores más frecuentes (Medium)
W 12.150 · AB 6.708 · MB 5.134 · B 2.012 · KB 1.654 · YB 1.570 · (vacío) 1.305 · AB:W 1.229 · LB 1.155 · NB 912 · MB:W 859 · KB:W 787 · HB 621 · GG 580 · DB 553

### Diccionario de colores Ascher (`okr_ascher_color_dc`, en Large)

Formato: código = descripción ISCC-NBS. La familia va entre corchetes: A blanco, B marrón, G verde, H azul, L oliva, M gris, N naranja, R rojo, Y amarillo, Z negro.

| | | |
| --- | --- | --- |
| W = white [A] | AB = light brown [B] | B = moderate yellowish brown [B] |
| BB = dark yellowish brown [B] | BD = dark grayish yellowish brown [B] | BS = strong brown [B] |
| BY = light grayish yellowish brown [B] | CB = dark grayish brown [B] | DB = deep brown [B] |
| EB = grayish yellowish brown [B] | FR = strong reddish brown [B] | GB = light grayish reddish brown [B] |
| HB = grayish brown [B] | KB = dark brown [B] | LB = deep yellowish brown [B] |
| MB = moderate brown [B] | NB = strong yellowish brown [B] | PR = deep reddish brown [B] |
| RB = moderate reddish brown [B] | RD = grayish reddish brown [B] | RL = light reddish brown [B] |
| YB = light yellowish brown [B] | 0B = moderate olive brown [B] | BL = pale blue [H] |
| BG = grayish blue [H] | GL = moderate greenish blue [H] | LC = dark grayish blue [H] |
| PB = deep blue [H] | TG = dark bluish green [H] | VB = vivid dark greenish blue [H] |
| GG = grayish green [G] | GR = dark green [G] | DG = dark olive green [G] |
| PG = pale green [G] | VG = vivid dark green [G] | YG = dark grayish green [G] |
| 0D = dark grayish olive green [G] | G = grayish olive green [L] | G0 = grayish olive [L] |
| 0G = light grayish olive [L] | 0L = dark grayish olive [L] | D0 = dark olive [L] |
| GA = brownish gray [M] | GY = olive gray [M] | KG = dark greenish gray [M] |
| LA = bluish gray [M] | LD = dark bluish gray [M] | LG = light greenish gray [M] |
| MG = medium gray [M] | RG = greenish gray [M] | 0R = deep orange [N] |
| R = dark reddish orange [N] | R0 = gray reddish orange [N] | SB = brownish orange [N] |
| RM = moderate red [R] | SR = strong red [R] | VR = vivid deep red [R] |
| PK = unknown Urton color [R] | 0Y = dark orange yellow [Y] | SY = strong yellow [Y] |
| YY = pale yellow [Y] | 0K = olive black [Z] | FB = brownish black [Z] |
| LK = black [Z] | | |

La tabla también trae RGB (`R_DEC`, `G_DEC`, `B_DEC`, de 0 a 1) e intensidad, útiles para pintar las cuerdas.

## Contexto del corpus (Medium, `quipu`)

- **Procedencias más frecuentes:** sin dato (225), Pachacamac (90), Ica (48), Incahuasi (29), Leymebamba (22), Huaquerones (19), Nazca (12), Armatambo/Huaca San Pedro (11).
- **Museos:** Ethnologisches Museum de Berlín (151), MNAAHP Lima (49), AMNH Nueva York (33), Museo de Sitio de Pachacamac (32), Museo Regional de Ica (32), Inkawasi-Cañete (29).
- **Tamaño de las fichas (cuerdas de nivel 1 por QU+KH):** <10 → 91 · 10–30 → 196 · 31–60 → 115 · >60 → 185. La más grande es QU0079/KH0082, con 1.650 cuerdas.
- `image_url` apunta a imágenes de Khipu Field Guide, que no se distribuyen con el corpus.

## Consultas de ejemplo (verificadas en local)

### 1. Primera consulta, Small (Puruchuco, QU0291 / KH0304)
```sql
-- sqlite3 data/small/quipus.sqlite
SELECT recorded_order, color_pattern, total_value, okr_group_id, group_spacing_cm
FROM cord
WHERE quipu_id = 'QU0291' AND okr_id = 'KH0304'
ORDER BY recorded_order, cord_id
LIMIT 8;
```
La primera cuerda vale 1 y **la segunda está vacía: no la cuentes como cero**. Esta ficha sirve para aprender a leer los datos; **no se presenta como coincidencia con Huánuco**.

### 2. Cuerdas de nivel 1 de una ficha KH, Medium
```sql
-- sqlite3 data/medium/quipus.sqlite
SELECT c.recorded_order, c.total_value, c.color_pattern
FROM quipu AS q
JOIN json_each(q.okr_ids) AS kh
JOIN cord AS c ON c.quipu_id = q.quipu_id
             AND c.record_index = CAST(kh.key AS INTEGER) + 1
WHERE kh.value = 'KH0002' AND c.okr_level = 1
ORDER BY c.recorded_order, c.cord_id;
```
Sin el filtro de nivel salen las 31 cuerdas de KH0002 (14 de nivel 1, 16 de nivel 2 y 1 de nivel 3). Las ramas se siguen con `parent_cord_id`.

### 3. Reconstruir el árbol de una ficha (guía PDF, QU0001 / KH0002)
```sql
SELECT c.cord_id, c.parent_cord_id, c.okr_level, c.recorded_order, c.total_value,
       c.color_pattern, c.okr_classification, c.okr_group_id, c.group_spacing_cm
FROM quipu AS q
JOIN json_each(q.okr_ids) AS kh
JOIN cord AS c ON c.quipu_id = q.quipu_id AND c.record_index = CAST(kh.key AS INTEGER) + 1
WHERE q.quipu_id = 'QU0001' AND kh.value = 'KH0002'
ORDER BY c.okr_level, c.parent_cord_id, c.recorded_order, c.cord_id;
```
Pasos para dibujarlo:
1. Traza la cuerda principal.
2. Coloca las cuerdas de nivel 1 por `recorded_order`.
3. Une las subsidiarias por `parent_cord_id` y ordénalas entre hermanas.
4. Las cuerdas con clasificación `T` (en KH0002, la #7 y la #14) salen hacia arriba.
5. Etiqueta cada cuerda con su valor y su color.

Ejemplo: la cuerda #2 vale 39 (MB) y tiene dos hijas, #1 = 2 (LB) y #2 = 1 (W). Antes de dibujar una unión, comprueba que cada subsidiaria tenga padre.

### 4. Grupos de una ficha (una fila por grupo)
```sql
SELECT okr_group_id, MIN(recorded_order) AS first_cord, MAX(recorded_order) AS last_cord, group_spacing_cm
FROM cord
WHERE quipu_id = 'QU0001' AND record_index = 1 AND okr_level = 1 AND okr_group_id > 0
GROUP BY okr_group_id, group_spacing_cm
ORDER BY first_cord;
```
Resultado en KH0002: grupo 1019850 = #1–#6 (0 cm) · 1019851 = #7 (6,5 cm) · 1019852 = #8–#13 (0 cm) · 1019853 = #14 (40 cm, sin grupo posterior).

### 5. Medidas originales, Large
```sql
-- sqlite3 data/large/quipus.sqlite   (KH0002 está en el suplemento as1_as9)
SELECT CORD_ID, CORD_LEVEL, CORD_LENGTH, ATTACH_POS
FROM as1_as9_cord WHERE quipu_id = 'QU0001'
ORDER BY CORD_LEVEL, CORD_ORDINAL, CORD_ID;
```
Para longitudes y posiciones de nudos se usa Large (`okr_cord`, `okr_knot`, `okr_cord_cluster`, …). Hay que distinguir las medidas ausentes de los valores registrados.

### 6. Resumen por ficha, Small (útil para filtrar candidatos)
```sql
SELECT quipu_id, okr_id, COUNT(*) AS n_cords, SUM(total_value IS NULL) AS n_null,
       COUNT(DISTINCT okr_group_id) AS n_groups
FROM cord GROUP BY quipu_id, okr_id ORDER BY n_cords DESC;
```

## Reglas de oro con los datos

1. **Vacío ≠ 0.** Un bloque con valores faltantes está *incompleto*: hay que reportarlo, no sumarlo como cero.
2. **Conserva el orden** dentro de cada ficha KH y no mezcles fichas que comparten QU.
3. **El espaciado se lee una vez por grupo.** Un 0 registrado es 0 y un vacío no se estima.
4. Small solo tiene el nivel 1. Para las subsidiarias usa Medium y para las medidas físicas, Large.
5. Para citar: repo Open Quipu + edición + commit `00f56d7…` + DOI del OKR 10.5281/zenodo.18025748.

## Referencias complementarias

Sirven para consultar o contrastar una ficha, no son datos oficiales del reto.

- [Khipu Field Guide](https://www.khipufieldguide.com/databook/excel_khipus/): fichas en Excel por quipu e imágenes.
- [Ascher Databooks (Cornell)](https://courses.cit.cornell.edu/quipu/): descripciones originales, códigos y fotografías.
- [Khipu Database Project (Harvard, archivo)](https://web.archive.org/web/20200205073605/http:/khipukamayuq.fas.harvard.edu/Khipu-Data-Tables.html): fichas de Urton y colaboradores.
- [Open Khipu Repository, issue #1](https://github.com/khipulab/open-khipu-repository/issues/1): discusión sobre registros recuperados y mediciones alternativas. No es otra versión de los datos.
- [open-quipu/quipus-processing](https://github.com/open-quipu/quipus-processing): código para regenerar las ediciones.
