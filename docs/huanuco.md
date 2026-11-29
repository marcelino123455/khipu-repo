# Modelo de referencia: el Quipu de Huánuco (QU1001)

> Fuentes: `/bases#modelo` y `#ficha-huanuco`, y la presentación de Alejo Rojas ([PDF local](fuentes/huanuco-presentacion-alejo-rojas.pdf), [diagrama](fuentes/huanuco-diagrama.png)).
> Datos locales: `data/huanuco/` (SQLite, `cords.csv`, `quipus.csv` y `model_group_spacing.csv`).

## Contexto histórico (diapositivas 1–2 y 8)

- **1549:** una visita colonial a Huánuco, provincia inca habitada por el grupo étnico **chupaycho**, organizado en **4 huarangas** (*waranqas*). Registra "lo que daban al inca".
- Ante la pregunta de qué servicio prestaba la provincia de los chupachos al Inca, los testigos enumeran 23 servicios con su número de personas (diapositivas 3–4).
- Tesis de Rojas (diapositiva 8): es **un quipu de planificación estatal inca** con un *algoritmo constructivo* de 10 pasos, un *algoritmo lógico* (el protocolo), la **función de repartir servicios laborales** y una gestión de planificación y ejecución. Lo considera un "quipu clave".
- El **4.000** es una referencia administrativa: cuatro *waranqas* (agrupaciones nominales de mil unidades domésticas), dos a cada lado del río Huallaga. **Esa división geográfica no equivale a la separación entre servicios estatales y locales** de la reconstrucción.
- Lecturas: [extracto de la visita de 1549 (en inglés)](https://worldhistorycommons.org/report-general-inspection-chupaychu#doc-text) · [John V. Murra, sobre la mit'a y las waranqas (PDF)](https://www.chungara.cl/Vols/1983/Vol10/La_mit%27a_al_Tawaitinsuyu.pdf).

## La ficha QU1001

- Es una **reproducción moderna**, antes identificada como QU10001. Es una referencia **independiente del corpus arqueológico** y no tiene código KH.
- Usa el esquema de **Medium** y conserva los valores y los códigos de color Ascher, incluidas las subsidiarias 3.1 y 4.1.
- Tiene 28 cuerdas: 26 de nivel 1 y 2 subsidiarias de nivel 2.
- El **espaciado de 2 a 6 cm es ilustrativo**: la fuente muestra separaciones, pero no registra medidas. En `group_spacing_cm` el valor indica la distancia *después* del grupo y se repite en sus cuerdas de nivel 1.

### Cuerdas, servicio y grupo

El servicio sale de las diapositivas 3–5. Valor y color son los de la ficha. Colores Ascher: W = blanco, KB = marrón oscuro, AB = marrón claro, BL = azul pálido, GG = verde grisáceo; `W:KB` = jaspeado blanco/marrón oscuro.

| Orden | Valor | Color | Servicio (visita 1549) | Categoría (diap. 5) | Grupo | Bloque del modelo |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 400 | W | Albañiles: hacer paredes en el Cusco | Estatal | G1 | **Estatal** |
| 2 | 400 | W:KB | Agricultores: sembrar chácaras en el Cusco | Estatal | G1 | **Estatal** |
| 3 | 150 | KB | Yanaconas de Huayna Cápac | Estatal | G2 | **Estatal** |
| 3.1 | 10 | BL | Subsidiaria de la 3 (diap. 5: 10, "Yanaconas de Túpac Inca Yupanqui") | Estatal | — | fuera de las sumas |
| 4 | 150 | KB | Guarda del cuerpo de Túpac Inca Yupanqui | Estatal | G2 | **Estatal** |
| 4.1 | 20 | BL | Subsidiaria de la 4 (diap. 5: 20, "Yanaconas de Huayna Cápac") | Estatal | — | fuera de las sumas |
| 5 | 200 | W | Mitmas a Chachapoyas | Estatal | G2 | **Estatal** |
| 6 | 200 | W | Mitmas a Quito | Estatal | G2 | **Estatal** |
| 7 | 120 | AB | Mineros de oro | 1: Extractores | G3 | Local |
| 8 | 60 | AB | Mineros de plata | 1: Extractores | G3 | Local |
| 9 | 120 | AB | Recolectores de plumas | 1: Extractores | G3 | Local |
| 10 | 60 | AB | Recolectores de miel | 1: Extractores | G3 | Local |
| 11 | 400 | W | Tejedores (cumbicos) | 2: Tejedores | G3 | Local |
| 12 | 40 | W | Tintoreros | 2: Tejedores | G3 | Local |
| 13 | 240 | AB | Guardas de ganado | 3: Pastores | G4 | Local |
| 14 | 40 | W | Guardas de maíz | 4: Productores | G4 | Local |
| 15 | 40 | W | Guardas de ají | 4: Productores | G4 | Local |
| 16 | 40 | W | Sal | 4: Productores | G4 | Local |
| 17 | 60 | W | Coca | 4: Productores | G4 | Local |
| 18 | 40 | AB | Cazadores de venados | 5: Cazadores | G4 | Local |
| 19 | 40 | W | Zapateros (suelas) | 6: Artesanos | G4 | Local |
| 20 | 40 | W | Carpinteros | 6: Artesanos | G4 | Local |
| 21 | 40 | W | Alfareros | 6: Artesanos | G4 | Local |
| 22 | 68 | BL | Guardas de tambo | Local (otros) | G5 | fuera de las sumas |
| 23 | 40 | GG | Cargadores de tambo (la diap. 5 dice **80**, la ficha dice **40**) | Local (otros) | G5 | fuera de las sumas |
| 24 | 40 | GG | Guardas de las vírgenes del Inca | Local (otros) | G5 | fuera de las sumas |
| 25 | 500 | W | Soldados y hamaqueros: ir a la guerra con el Inca | Estatal | G6 | **Estatal** |
| 26 | 500 | W:KB | Agricultores y otros servicios "sin salir de sus tierras" | Local | G7 | Local |

Nota: el orden de las cuerdas sigue la tabla del protocolo (diapositiva 5) y no siempre coincide con la numeración del testimonio (diapositivas 3–4). La asignación de las subsidiarias 3.1 y 4.1 a cada tipo de yanacona es ambigua en la diapositiva 5. Cuando las fuentes difieran, toma los valores de la ficha.

### Grupos y espaciado (vista `model_group_spacing`)

| Grupo | Cuerdas | Suma | Espaciado después (cm, ilustrativo) |
| --- | --- | --- | --- |
| G1 | 1–2 | 800 | 2.0 |
| G2 | 3–6 | 700 | 4.0 |
| G3 | 7–12 | 800 | 2.0 |
| G4 | 13–21 | 580 | 3.0 |
| G5 | 22–24 | 148 | 6.0 |
| G6 | 25 | 500 | 2.0 |
| G7 | 26 | 500 | NULL (`not_applicable`) |

## La hipótesis numérica

```
Estatal = (G1 + G2) + G6 = (800 + 700) + 500 = 2.000   (cuerdas 1–6 y 25)
Local   = (G3 + G4) + G7 = (800 + 580) + 500 = 1.880   (cuerdas 7–21 y 26)
G5 (22–24) y las subsidiarias 3.1 y 4.1 se conservan en la ficha, pero NO entran en las sumas.
```

Comprobado con SQLite sobre `data/huanuco/quipus.sqlite`: estatal = 2000, local = 1880.

- La hipótesis espera **dos bloques de 2.000** (total 4.000). La ficha **no es simétrica**: G4 suma 580 donde se esperaría 700.
- Las diapositivas 5 y 7 presentan los subtotales 1.500 + 500 por lado. La web aclara que los valores reales de la ficha dan 2.000 y 1.880.
- **Firma estructural** de la ficha. **Ojo:** tras la charla de etnohistoria quedan **fuera** de lo que se busca en el corpus la cuerda grande final y el 500/500, que no se esperan en la costa, G5 (el 68 y las cuerdas azules y verdes) y las subsidiarias. La referencia para comparar es QU1001 depurado (G1–G4). Ver «Errores ya corregidos» en `AGENTS.md`.
  - dos bloques contiguos de tamaño parecido, cada uno de la forma *(subbloque A + subbloque B) + cuerda grande final*;
  - las cuerdas finales (25 y 26) tienen el mismo valor (500) y separan los tramos;
  - pares y series repetidas: 400/400, 150/150, 200/200; en el tramo local, 120/60/120/60 y una serie de 40;
  - **series de tres** en el color;
  - color "jaspeado" `W:KB` en la cuerda 2 y en la 26 (la segunda de cada tramo agrícola);
  - subsidiarias pequeñas (BL) colgando de cuerdas del bloque estatal.
- Advertencia oficial: "Busca estructuras comparables. **No fuerces los datos a coincidir.**" Una coincidencia indica una estructura compatible, no una traducción.

## Consultas útiles sobre la ficha

```sql
-- sqlite3 data/huanuco/quipus.sqlite
SELECT recorded_order, total_value, color_pattern, okr_level, parent_cord_id, group_spacing_cm
FROM cord ORDER BY okr_level, recorded_order;

SELECT * FROM model_group_spacing;   -- es una vista, con spacing_source = 'illustrative'
```
