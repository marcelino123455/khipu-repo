# AGENTS.md: hack-quipu

Repositorio de nuestro equipo para la **Hackatón Global del Quipu 2026** ("Descifrando el Quipu"), que se celebra en Cusco y online del 27 al 29 de noviembre de 2026, en hora America/Lima (UTC-5).
Reto: usar el **modelo etnohistórico del Quipu de Huánuco** (Alejo Rojas) para encontrar, rankear o validar quipus arqueológicos del **corpus Open Quipu** con evidencia reproducible.

## ⏰ Fechas que no se mueven
- **Cierre de entregas: domingo 29-nov a las 09:15 (Lima).** A esa hora se congela el repo. Hay que entregar el repo público, el "uso del corpus" y las slides; los equipos remotos, además, un video de demo.
- Pitches desde las 10:00 del domingo. La duración no está clara: 3+2 o 5+3 minutos (ver `docs/cronograma.md`).
- Checkpoint de mentoría 3: sábado 18:00–20:00. Los checkpoints cuentan para la nota.

## Estructura del contenido

```
AGENTS.md                  ← este archivo: contexto y reglas para agentes
.gitignore                 ← excluye data/, los PDF/PNG de docs/fuentes, .venv/, __pycache__/, .env
scripts/
  descargar_recursos.sh    ← descarga los datos y materiales oficiales y verifica los SHA-256
docs/                      ← documentación de consulta (léela antes de trabajar)
  README.md                ← índice: qué hay en cada archivo y cuándo consultarlo
  evento.md                ← logística, equipos, premios, personas, FAQ, enlaces
  cronograma.md            ← agenda hora a hora + inconsistencias de las bases
  reto.md                  ← las 3 preguntas, el modelo resumido, qué buscar, método e ideas
  huanuco.md               ← modelo QU1001: 28 cuerdas, servicios, colores, grupos, sumas, firma
  datos.md                 ← corpus: ediciones, esquema, campos, colores Ascher, SQL de ejemplo
  bases-resumen.md         ← reglas: datos y licencias, IA, entregables, rúbrica, descalificación
  marca.md                 ← colores, tipografías y logos para slides y UI
  fuentes/                 ← originales
    bases-y-reglas.md      ← bases oficiales completas (el texto que manda)
    open-quipu-README.md   ← README del repo de datos open-quipu/quipus
    sitio-{inicio,bases,marca}.txt   ← texto plano del sitio oficial
    facebook-vid/          ← video de la inauguración (viernes 27-nov)
      README.md            ← guía destilada: variables prioritarias, pistas de Alejo Rojas, qué quiere el jurado
      transcripcion-limpia.md        ← transcripción en párrafos con marcas de tiempo
      𝗛𝗔𝗖𝗞𝗔𝗧𝗢́𝗡 … 𝟮𝟬𝟮𝟲.txt          ← transcripción automática en bruto (nombre con Unicode "negrita")
    *.pdf, *.png           ← NO versionados: guía para reconstruir un quipu, presentación y diagrama de Huánuco
try-1/                     ← intento 1: firma por reglas + permutaciones (ver "Estado del trabajo")
  README.md                ← método, cómo correrlo, resultados y límites
  firma.py                 ← carga de fichas y reglas del motivo [A][B](relleno)[c1][c2]
  run.py                   ← pipeline: score, permutaciones, BH, test global y top 5
  results/                 ← reporte.md, ranking.csv, resumen.json, top5.png, validacion.png
try-2/                     ← intento 2: features + clustering + árbol de reglas + distancia
  pipeline.py              ← todo el pipeline (el docstring explica los cambios de la v2)
  out/                     ← ranking.csv, no_evaluables.csv, permutaciones_top.csv, permutaciones.png, reglas_arbol.txt
data/                      ← NO versionado (ver §8 de las bases)
  small/  quipus.sqlite, cords.csv, quipus.csv   (37.526 cuerdas de nivel 1)
  medium/ quipus.sqlite, cords.csv, quipus.csv   (600 quipus, 52.706 cuerdas, con subsidiarias)
  large/  quipus.sqlite                          (Medium + tablas OKR originales, 50 MB)
  huanuco/ quipus.sqlite, cords.csv, quipus.csv, model_group_spacing.csv   (ficha QU1001)
  SHA256SUMS
```

Si falta `data/`, ejecuta `bash scripts/descargar_recursos.sh`.

**Todavía no existen** el `README.md` raíz de la entrega, el archivo `LICENSE` (MIT o Apache-2.0) ni un archivo de dependencias (`requirements.txt` o `pyproject.toml`). Hay que crearlos antes del cierre.

### Qué leer según la tarea
| Tarea | Lee |
| --- | --- |
| Escribir SQL o código sobre el corpus | `docs/datos.md` y luego `docs/huanuco.md` |
| Definir reglas de "compatibilidad con el modelo" | `docs/huanuco.md`, `docs/reto.md` y `docs/fuentes/facebook-vid/README.md` (§3–§4) |
| Saber qué valora el jurado o preparar el pitch | `docs/fuentes/facebook-vid/README.md` (§9–§10) |
| Continuar o comparar los análisis ya hechos | `try-1/README.md`, `try-1/results/reporte.md` y el docstring de `try-2/pipeline.py` |
| Preparar README, entrega o slides | `docs/bases-resumen.md` (§8, §9, §11, §13) y `docs/marca.md` |
| Dudas de horario o logística | `docs/cronograma.md` y `docs/evento.md` |
| Una duda de reglas no resuelta | `docs/fuentes/bases-y-reglas.md`, que es el texto oficial y prevalece sobre los resúmenes |
| Verificar una cita textual de la inauguración | `docs/fuentes/facebook-vid/transcripcion-limpia.md` |

## Las 3 preguntas guía (el equipo declara una como principal)
1. **Patrones:** ¿qué quipus del corpus tienen patrones estructurales, numéricos y cromáticos compatibles con el modelo?
2. **Cinco quipus:** ¿cuáles son los 5 quipus que mejor representan el género del modelo y con qué evidencia?
3. **Evidencia:** ¿cómo demostrar que las correspondencias son una regularidad verificable y no una coincidencia? (Por ejemplo, con permutaciones dentro de cada ficha.)

## El modelo en 4 líneas
- QU1001, una reconstrucción moderna con 26 cuerdas de nivel 1 y 2 subsidiarias, en 7 grupos: G1 = 1–2, G2 = 3–6, G3 = 7–12, G4 = 13–21, G5 = 22–24, G6 = 25, G7 = 26.
- **Estatal** = (G1 800 + G2 700) + G6 500 = **2.000**. **Local** = (G3 800 + G4 580) + G7 500 = **1.880**. G5 y las subsidiarias no suman.
- La hipótesis espera 2 × 2.000 (= 4 *waranqas*), pero la ficha es asimétrica (580 ≠ 700). **No hay que forzar coincidencias.**
- Pistas: bloques contiguos de tamaño parecido, una cuerda final grande que se repite (500/500), pares repetidos (400/400, 150/150, 200/200), series de tres en el color y el jaspeado `W:KB`.

### Lo que dijo Alejo Rojas en la inauguración (ver `docs/fuentes/facebook-vid/README.md`)
- Las variables van en este orden de importancia: **posición** (grupos y distancia entre grupos) > **valor** (el número ya calculado, no el tipo de nudo) > **color** (tratado como código estructural, nunca como significado). El anclaje es opcional, y si se usa hay que discutir si es constructivo o informativo.
- La pista que según él "resuelve medio problema": un patrón de **6 categorías tributarias locales** junto a la dualidad estatal/local. La unidad base es 40 (el 1 % de 4.000) y aparecen proporciones repetidas como 120 : 60.
- Propuso usar Puruchuco como **control positivo** y quitar los valores residuales y las cuerdas fuera de lugar antes de comparar.
- Estas pistas vienen de una charla oral. Si contradicen la ficha QU1001 (que tiene 7 grupos), **manda la ficha**, y la discrepancia se documenta.

## Reglas para trabajar con los datos (obligatorias)
1. **Vacío/NULL ≠ 0.** Nunca imputes cero. Marca los bloques con faltantes como incompletos y repórtalos.
2. **Conserva el orden** (`recorded_order`) dentro de cada ficha. En Small, filtra siempre por `quipu_id` **y** `okr_id`; en Medium, por `quipu_id` + `record_index`, o haz el join con `json_each(okr_ids)`.
3. **`group_spacing_cm` se lee una vez por grupo** (`okr_group_id`). Un 0 registrado es 0 y un vacío no se estima.
4. Subsidiarias: `okr_level` > 1 y `parent_cord_id`. Su `recorded_order` es local entre hermanas.
5. QU1001 (Huánuco) es la **referencia, no un candidato**. Exclúyelo de los rankings del corpus.
6. Los CSV llevan BOM: en pandas, `encoding="utf-8-sig"`. Para distinguir NULL de cadena vacía, usa SQLite.
7. Las coincidencias son "estructura compatible", nunca "traducción". Reporta siempre qué se evaluó, qué coincidió y **qué no se pudo evaluar**.
8. Fija las semillas aleatorias en las permutaciones y documenta cuántas iteraciones se hicieron.

## Reglas del repo y la entrega (de las bases)
- **No subas `data/` ni redistribuyas el corpus** (§8). El repo final debe ser **público** y tener **licencia abierta** (MIT o Apache-2.0).
- El README final debe incluir:
  - la pregunta principal (1, 2 o 3) y las secundarias;
  - las instrucciones de reproducción;
  - el **uso del corpus**: qué quipus, cómo se filtraron y qué evidencia se obtuvo;
  - la **declaración de uso de IA**: qué herramientas y en qué partes (obligatoria, §9).
- Todo el código debe crearse durante la hackatón. El equipo tiene que poder explicar cada módulo con sus propias palabras.
- Demo: una URL desplegada o una ejecución en vivo. Basta con una app pequeña o un notebook reproducible, siempre que muestre la evidencia.

## Estado del trabajo (28-nov)
Hay dos enfoques independientes. Los dos leen `data/medium` y `data/huanuco`, usan como unidad la ficha (`quipu_id` + `record_index`, solo cuerdas de nivel 1) y dejan fuera a QU1001.

| | `try-1/` | `try-2/` |
| --- | --- | --- |
| Pregunta | 2 principal (1 y 3 secundarias) | 1 + 3 (ranking y validación) |
| Método | Reglas del motivo `[A][B](relleno)[c1][c2]` (60 %) + rasgos secundarios (40 %) | 9 features → KMeans (k por silhouette) → árbol de decisión → distancia estandarizada a QU1001 |
| Faltantes | Si falta un bloque o cierre, la ficha es **no evaluable** (354 de 587) | Se rankea con ≥ 6 de 9 features (498 rankeables, 27 no evaluables) y se anotan las que faltan |
| Validación | 199 permutaciones por ficha, semilla 2026, BH y test global (p = 0,005) | 1.000 permutaciones en el top por distancia, semilla 42, BH α = 0,05 |
| Resultado | Top 5: QU0055, QU0226, QU0298, QU0458, QU0219 | Significativas tras BH: QU0300, QU0263, QU0175, QU0329, QU0375 |
| Dependencias | matplotlib (solo biblioteca estándar en lo demás) | numpy, pandas, matplotlib, scikit-learn |

- Los dos top 5 **no coinciden**. Hay que conciliarlos o elegir uno y justificarlo antes del checkpoint 3.
- En try-2, el árbol se apoya sobre todo en `cierre_grande` (0,64 de importancia). QU0175, que encabeza su ranking, no tiene ningún rasgo de cierre evaluable.
- Los comandos de los docstrings y de `try-1/README.md` usan rutas de Windows (`../../../.venv/Scripts/python`) de un entorno fuera del repo. En Linux o macOS basta con `python try-1/run.py` y `python try-2/pipeline.py` desde la raíz del repo, ya que los scripts encuentran `data/` por su propia ruta.

## Rúbrica (100 puntos)
Resultados y respuesta a la pregunta **35** (primer desempate) · Coherencia etnohistórica **25** (segundo desempate) · Solución computacional **25** · Validación, documentación, transparencia y presentación **15**.

## Comandos rápidos
```bash
bash scripts/descargar_recursos.sh                    # (re)descargar y verificar los datos
sqlite3 data/small/quipus.sqlite                      # consultas planas de nivel 1
sqlite3 data/medium/quipus.sqlite                     # estructura completa con subsidiarias
sqlite3 data/huanuco/quipus.sqlite "SELECT * FROM model_group_spacing;"
```

## Convenciones
- Documentación y comunicación en español (las slides pueden ir en inglés si conviene al pitch).
- Antes de escribir código nuevo, añade la información nueva del evento (cambios del canal oficial, respuestas de mentores) al archivo de `docs/` que corresponda.
