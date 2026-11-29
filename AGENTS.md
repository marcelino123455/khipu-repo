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
README.md                  ← README de la entrega: pregunta, reproducción, estructura, uso del corpus, IA
LICENSE                    ← MIT
requirements.txt           ← dependencias de Python de todos los intentos
.gitignore                 ← excluye data/, *.sqlite, los PDF/PNG de docs/fuentes, docs/books/, *.log, .venv/, __pycache__/, .env
scripts/
  descargar_recursos.sh    ← descarga los datos y materiales oficiales y verifica los SHA-256
  consenso.py              ← cruza las salidas de try-1 … try-10 y escribe docs/consenso_metodos.csv (con línea base por azar)
docs/                      ← documentación de consulta (léela antes de trabajar)
  README.md                ← índice: qué hay en cada archivo y cuándo consultarlo
  evento.md                ← logística, equipos, premios, personas, FAQ, enlaces
  cronograma.md            ← agenda hora a hora + inconsistencias de las bases
  reto.md                  ← las 3 preguntas, el modelo resumido, qué buscar, método e ideas
  huanuco.md               ← modelo QU1001: 28 cuerdas, servicios, colores, grupos, sumas, firma
  datos.md                 ← corpus: ediciones, esquema, campos, colores Ascher, SQL de ejemplo
  bases-resumen.md         ← reglas: datos y licencias, IA, entregables, rúbrica, descalificación
  marca.md                 ← colores, tipografías y logos para slides y UI
  hallazgos.md             ← EMPIEZA AQUÍ para continuar: mejor método, hallazgos frente a las fuentes, candidatos y próximos pasos
  consenso_metodos.csv     ← qué quipus apoya cada intento (lo genera scripts/consenso.py)
  lecturas.md              ← fuentes etnohistóricas (visita de 1549, Julien, Urton y Brezine, Textos andinos, Urton 2025) y control Puruchuco; §8 = Urton 2025 (QU0131 como control intra-ficha, formato proporcional, duplicados, procedencia)
  img/                     ← huanuco-arbol-sumas.png (figura de docs/README.md)
  books/                   ← NO versionado: PDF de los artículos que resume lecturas.md (derechos de autor)
  fuentes/                 ← originales
    bases-y-reglas.md      ← bases oficiales completas (el texto que manda)
    open-quipu-README.md   ← README del repo de datos open-quipu/quipus
    sitio-{inicio,bases,marca}.txt   ← texto plano del sitio oficial
    facebook-vid/          ← video de la inauguración (viernes 27-nov)
      README.md            ← guía destilada: variables prioritarias, pistas de Alejo Rojas, qué quiere el jurado
      transcripcion-limpia.md        ← transcripción en párrafos con marcas de tiempo
      𝗛𝗔𝗖𝗞𝗔𝗧𝗢́𝗡 … 𝟮𝟬𝟮𝟲.txt          ← transcripción automática en bruto (nombre con Unicode "negrita")
    yt-vid/                ← charla "Etnohistoria del quipu de Huánuco" de Alejo Rojas
      README.md            ← guía: orden de las 6 categorías, espaciado frente a sumas, si buscar las mismas cifras
      transcripcion-limpia.md, trans-etohistoria-quipu-huanuco.txt   ← transcripción limpia y en bruto
    *.pdf, *.png           ← NO versionados: guía para reconstruir un quipu, presentación y diagrama de Huánuco
try-1/                     ← intento 1: firma por reglas + permutaciones (ver "Estado del trabajo")
  README.md                ← método, cómo correrlo, resultados y límites
  firma.py                 ← carga de fichas y reglas del motivo [A][B](relleno)[c1][c2]
  run.py                   ← pipeline: score, permutaciones, BH, test global y top 5
  results/                 ← reporte.md, ranking.csv, resumen.json, top5.png, validacion.png
try-2/                     ← intento 2: features + clustering + árbol de reglas + distancia
  pipeline.py              ← todo el pipeline (el docstring explica los cambios de la v2)
  tmp_6locales.py          ← prueba de la firma de las 6 categorías locales (color + proporciones)
  out/                     ← ranking.csv, no_evaluables.csv, permutaciones_top.csv, permutaciones.png, reglas_arbol.txt
try-3/                     ← intento 3 (el oficial): árbol de sumas, 3 reglas R1–R3 sobre grupos + permutaciones (el cierre R4 se reporta, pero no puntúa)
  arbol.py                 ← reglas, score, permutaciones (4999 por ficha, semilla 2026), BH, test global y control Puruchuco
  dibujar.py, explicar.py  ← dibujo de los quipus candidatos y lámina que explica las reglas
  docs/                    ← presentación (presentacion.tex y .pdf)
  out/                     ← ranking.csv, no_evaluables.csv y figuras
try-4/                     ← intento 4: análisis topológico (TDA) con homología persistente y distancia de Wasserstein
  README.md, tda.py
  out/                     ← ranking.csv, no_evaluables.csv, diagramas.png, mapa_tda.png
try-5/                     ← intento 5: grupos → tramos de color → valor (6 categorías locales, niveles N1–N4)
  README.md, grupos_color.py
  out/                     ← hallazgos.csv, resumen.csv, dos_mas_cuatro.csv, seis_tramos_libre.csv
try-6/                     ← intento 6: firma «2 + 4» (un grupo de 2 tramos de color seguido de uno de 4)
  README.md, dos_cuatro.py
  out/                     ← hallazgos.csv, resumen.csv, diagramas.txt
  docs/                    ← presentación (presentacion.tex, cuerpo.tex, generar_figuras.py, figs/)
try-7/                     ← intento 7 (antes try-4): contabilidad jerárquica, detectores D1–D7 con nulos N1/N2/N3
  README.md, SPEC.md, VERIFICACION.md, contabilidad.py
  out/                     ← top5.md, perfiles.csv, relaciones_suma.csv, seis_categorias.csv, enlaces_entre_fichas.csv y figuras
  logs/                    ← registros de los agentes implementadores (los *.log no se versionan)
try-8/                     ← intento 8 (antes try-5 y, antes aún, «try-3a»): QuipuBLAST, alineamiento de QU1001 con E-values
  README.md, SPEC.md, VERIFICACION.md, quipublast.py
  out/                     ← hits.csv, top5.md y figuras; quick/ con la corrida --quick
  logs/
try-9/                     ← intento 9 (antes try-6): bloques paralelos (control Puruchuco) y firma de la asignación
  README.md, SPEC.md, bloques.py, totales.py
  BLOQUES.md, TOTALES.md   ← informes completos de cada módulo
  VERIFICACION_BLOQUES.md, VERIFICACION_TOTALES.md
  out/bloques/, out/totales/
  logs/
try-10/                    ← intento 10 (29-nov): formato de 6 unidades + composición, y lo de Urton 2025
  README.md, SPEC.md, VERIFICACION.md
  formato.py, FORMATO.md   ← Módulo A (codex): F-COL / F-ESP + S_ADJ / S_UNI con N1v, N3c, N1g; potencia
  posicion.py, POSICION.md ← Módulo B (agy): 1:2 en cuerdas (QU0067), regla de Locke, sumas internas (QU0131)
  out/formato/, out/posicion/
  logs/
try-1-m/, try-2-m/, try-3-m/  ← compañero: filtro de 6 unidades (4 variantes), composición sin barajado, filtrado final y tipo de cuenta
try-4-m/                   ← línea -m: embudos A (posición > valor > color) y B (tipo primero), validación de cada paso con fuente
try-5-m/                   ← línea -m: formas C (Pareto) y D (evidencia contra el azar); comun.py, formas.py, SPEC.md
try-11/                    ← enfoque final 1: el orden como evidencia (mentor M1–M13, cero verificado, hueco medido); orden.py, SPEC.md
try-12/                    ← enfoque final 2: sumas de Ascher con el Khipu Field Guide como control externo; kfg.py, sumas.py, SPEC.md
                             (kfg_cache/ no se versiona: tablas públicas del KFG)
entrega/                   ← slides (beamer: 5 principales + respaldo), guion.md (guion del pitch), informe (LaTeX), figuras.py → figuras/; `make -C entrega todo`
web/                       ← demo estática (lee el corpus en vivo de open-quipu/quipus@00f56d7); desplegada en diegorandolp.github.io/hack-quipu-demo
scripts/top5.py            ← top 5 con la regla preregistrada de docs/hallazgos.md §9 → docs/top5_final.csv
scripts/exportar_web.py    ← resultados derivados para la demo → web/data/resultados.json
docs/fuentes/mentoria.md   ← respuestas del mentor (M1–M13) y la regla del cero verificado
data/                      ← NO versionado (ver §8 de las bases)
  small/  quipus.sqlite, cords.csv, quipus.csv   (37.526 cuerdas de nivel 1)
  medium/ quipus.sqlite, cords.csv, quipus.csv   (600 quipus, 52.706 cuerdas, con subsidiarias)
  large/  quipus.sqlite                          (Medium + tablas OKR originales, 50 MB)
  huanuco/ quipus.sqlite, cords.csv, quipus.csv, model_group_spacing.csv   (ficha QU1001)
  SHA256SUMS
```

Si falta `data/`, ejecuta `bash scripts/descargar_recursos.sh`.

En el `README.md` raíz ya está declarada la pregunta (principal 3, secundaria 1). La declaración de uso de IA está completa (29-nov): Claude Code, OpenAI Codex y Antigravity (Gemini); el compañero solo usó Claude. Si cambias algo, mantén el README, el informe (§8) y las slides de respaldo coherentes.

### Qué leer según la tarea
| Tarea | Lee |
| --- | --- |
| **Empezar un intento o método nuevo** | **«Errores ya corregidos» (más abajo en este archivo)**, que es obligatorio, y luego `docs/hallazgos.md` §8 |
| **Continuar la investigación o saber el estado actual** | **`docs/hallazgos.md`** (mejor método, hallazgos, candidatos, próximos pasos) y luego `docs/fuentes/yt-vid/README.md` |
| Escribir SQL o código sobre el corpus | `docs/datos.md` y luego `docs/huanuco.md` |
| Definir reglas de "compatibilidad con el modelo" | `docs/huanuco.md`, `docs/reto.md` y `docs/fuentes/facebook-vid/README.md` (§3–§4) |
| Argumentar la coherencia etnohistórica o usar Puruchuco como control positivo | `docs/lecturas.md` (resumen de las fuentes de `docs/books/`, que no se versionan) |
| Saber qué valora el jurado o preparar el pitch | `docs/fuentes/facebook-vid/README.md` (§9–§10) |
| Continuar o comparar los análisis ya hechos | La tabla de intentos del `README.md` raíz y luego el `README.md` de cada `try-*` (en try-1, también `results/reporte.md`; en try-2, el docstring de `pipeline.py`; en try-3, `docs/presentacion.tex`) |
| Preparar README, entrega o slides | `docs/bases-resumen.md` (§8, §9, §11, §13) y `docs/marca.md` |
| Dudas de horario o logística | `docs/cronograma.md` y `docs/evento.md` |
| Una duda de reglas no resuelta | `docs/fuentes/bases-y-reglas.md`, que es el texto oficial y prevalece sobre los resúmenes |
| Verificar una cita textual de la inauguración | `docs/fuentes/facebook-vid/transcripcion-limpia.md` |
| Verificar una cita textual de la charla de etnohistoria | `docs/fuentes/yt-vid/transcripcion-limpia.md` |

## Las 3 preguntas guía (el equipo declara una como principal)
1. **Patrones:** ¿qué quipus del corpus tienen patrones estructurales, numéricos y cromáticos compatibles con el modelo?
2. **Cinco quipus:** ¿cuáles son los 5 quipus que mejor representan el género del modelo y con qué evidencia?
3. **Evidencia:** ¿cómo demostrar que las correspondencias son una regularidad verificable y no una coincidencia? (Por ejemplo, con permutaciones dentro de cada ficha.)

## El modelo en 4 líneas
- QU1001, una reconstrucción moderna con 26 cuerdas de nivel 1 y 2 subsidiarias, en 7 grupos: G1 = 1–2, G2 = 3–6, G3 = 7–12, G4 = 13–21, G5 = 22–24, G6 = 25, G7 = 26.
- **Estatal** = (G1 800 + G2 700) + G6 500 = **2.000**. **Local** = (G3 800 + G4 580) + G7 500 = **1.880**. G5 y las subsidiarias no suman.
- La hipótesis espera 2 × 2.000 (= 4 *waranqas*), pero la ficha es asimétrica (580 ≠ 700). **No hay que forzar coincidencias.**
- Pistas: bloques contiguos de tamaño parecido, pares repetidos (400/400, 150/150, 200/200), series de tres en el color y el jaspeado `W:KB`. La cuerda final grande que se repite (500/500) es propia de la sierra: **en la costa no se espera y no es un criterio** (ver «Errores ya corregidos»).

### Lo que dijo Alejo Rojas en la inauguración (ver `docs/fuentes/facebook-vid/README.md`)
- Las variables van en este orden de importancia: **posición** (grupos y distancia entre grupos) > **valor** (el número ya calculado, no el tipo de nudo) > **color** (tratado como código estructural, nunca como significado). El anclaje es opcional, y si se usa hay que discutir si es constructivo o informativo.
- La pista que según él "resuelve medio problema": un patrón de **6 categorías tributarias locales** junto a la dualidad estatal/local. La unidad base es 40 (el 1 % de 4.000) y aparecen proporciones repetidas como 120 : 60.
- Propuso usar Puruchuco como **control positivo** y quitar los valores residuales y las cuerdas fuera de lugar antes de comparar.
- Estas pistas vienen de una charla oral. Si contradicen la ficha QU1001 (que tiene 7 grupos), **manda la ficha**, y la discrepancia se documenta.

### Lo que precisó en la charla de etnohistoria (ver `docs/fuentes/yt-vid/README.md`)
- **Buscar el formato, no los valores.** El corpus tiene quipus de ejecución o rendimiento, no de planificación: no se esperan las cifras de Huánuco.
- **Las 6 categorías locales van en orden fijo**: extractores → tejedores → pastores → productores → cazadores → artesanos.
- **El espaciado manda sobre el color.** Puede haber 6 grupos separados por espacio, o 2 colores alternados. Qué colores sean da igual: los de QU1001 los eligió él.
- **En la costa** (el 90–98 % del corpus) **no se espera el cierre 500/500.**
- **El quipu se arma con totales que se dividen en partes iguales o proporcionales**: pares, 2:1, 10:1 y la unidad 40.
- **Fuera del modelo básico** quedan el 68, las cuerdas azules y verdes y las subsidiarias. El gran aporte es el espacio entre la cuerda 6 y la 7, entre lo estatal y lo local.

## Reglas para trabajar con los datos (obligatorias)
1. **Vacío/NULL ≠ 0, salvo el «cero verificado».** Nunca imputes cero a ciegas. Marca los bloques con faltantes como incompletos y repórtalos.
   - **Cero verificado (29-nov):** el mentor respondió «sin nudos = 0» (`docs/fuentes/mentoria.md`, M10). Una cuerda `no_knots` con terminación **K, U o D** (entera, `okr_cord.TERMINATION` en `data/large`) vale **0**; si es **B** (rota), R, C o no hay dato, sigue siendo NULL. Los dos casos de Puruchuco donde `no_knots` escondía un valor perdido son cuerdas rotas de 6 y 3,5 cm (`mentoria.md` §2). Los intentos anteriores al 29-nov usan NULL ≠ 0 para todo `no_knots`.
   - Con ceros, **un sumando 0 no cuenta**: exige ≥ 2 sumandos positivos, o el cero fabrica igualdades triviales (x = x + 0).
2. **Conserva el orden** (`recorded_order`) dentro de cada ficha. En Small, filtra siempre por `quipu_id` **y** `okr_id`; en Medium, por `quipu_id` + `record_index`, o haz el join con `json_each(okr_ids)`.
3. **`group_spacing_cm` se lee una vez por grupo** (`okr_group_id`). Un 0 registrado es 0 y un vacío no se estima.
   - **Ojo: no siempre es el hueco** (ver error 10). Para comparar huecos, usa el **hueco medido** `START_POSITION(g+1) − END_POSITION(g)` de `okr_cord_cluster` (`data/large`).
4. Subsidiarias: `okr_level` > 1 y `parent_cord_id`. Su `recorded_order` es local entre hermanas.
5. QU1001 (Huánuco) es la **referencia, no un candidato**. Exclúyelo de los rankings del corpus.
6. Los CSV llevan BOM: en pandas, `encoding="utf-8-sig"`. Para distinguir NULL de cadena vacía, usa SQLite.
7. Las coincidencias son "estructura compatible", nunca "traducción". Reporta siempre qué se evaluó, qué coincidió y **qué no se pudo evaluar**.
8. Fija las semillas aleatorias en las permutaciones y documenta cuántas iteraciones se hicieron.

## Errores ya corregidos: no los repitas en intentos nuevos (obligatorio)
Estos errores aparecieron en intentos anteriores y se corrigieron el 28-nov. Revisa cada punto antes de dar por bueno un método nuevo.

1. **El cierre 500/500 no es un criterio.** No lo uses como regla, rasgo ni peso: en la costa (el 90–98 % del corpus) no se espera. try-1, try-2 y try-3 dependían de él, y QU0329, el n.º 1 de try-3, desapareció al quitarlo. Si lo calculas, que sea una columna informativa que no puntúe.
2. **La referencia es QU1001 depurado: G1–G4** (800, 700, 800, 580). Quedan fuera G5 (68 40 40: el 68 y las cuerdas azules y verdes, fuera del modelo básico), G6–G7 (el cierre) y las subsidiarias. Vigila que el cierre no vuelva por otro lado. En try-3, R2 contaba G6 = G7 = 500 como subtotal, y R3 apartaba «los 2 últimos grupos» de cada ficha: las dos cosas seguían suponiendo el cierre.
3. **El control positivo de Puruchuco es la jerarquía publicada:** QU0287 (UR063), QU0297 (UR073), QU0288 (UR064), QU0292 (UR068), QU0290 (UR066) y QU0291 (UR067) (`docs/lecturas.md` §3).
   - No filtres por `provenance = "Puruchuco"`: ese filtro mete a QU0301 (UR077) y deja fuera a tres quipus que figuran como "Huaquerones". El filtro equivocado venía de `docs/README.md` y lo heredaron try-3 y try-7.
   - Las relaciones publicadas son **entre quipus**: sumas posición por posición (UR068 A + B + C = UR067 = UR066; UR063 ≈ UR068-B) y duplicados (UR066 ↔ UR067, UR063 ↔ UR073).
   - Un detector que solo mira dentro de cada ficha no puede recuperarlas. En ese caso, dilo y no lo presentes como control. Hoy solo try-9 las recupera.
4. **Todo lo que se reporta sale del script, con un solo comando.** try-3 tenía un paso de 4999 permutaciones en el top 20 hecho aparte, que no se podía reproducir, y del que dependía `scripts/consenso.py`. Si con N permutaciones p no baja de 1/(N+1) y BH no deja pasar a nadie, sube N para **todas** las fichas. No hagas un paso fino solo en el top por score: las fichas que quedan fuera del top no se comparan en igualdad.
5. **No copies a mano los resultados de otros intentos** (un top 5, una lista de candidatos). Léelos de sus salidas: try-9 tenía fijado en el código el top 5 antiguo de try-3. Cuando cambie un intento, vuelve a correr los que lo leen y `scripts/consenso.py`, y actualiza las cifras en `README.md`, `docs/hallazgos.md` y este archivo.
6. **Un control compara cosas comparables:** el mismo denominador en los dos lados y una cifra de azar (p binomial o permutación). try-3 calculaba la tasa de Puruchuco sobre todas sus fichas y la del resto solo sobre las evaluables.
7. **Reporta cuántas reglas o detectores se evaluaron en cada ficha** (por ejemplo, la columna `n_reglas`). Un score con 2 de 3 reglas no vale lo mismo que uno con 3, y NULL ≠ 0 impide completarlo.
8. **Antes de cambiar un método, comprueba que tu entorno reproduce sus salidas versionadas:** corre la versión sin cambios y compárala byte a byte. Así separas el efecto del cambio del efecto del entorno. Instala `requirements.txt` completo, porque try-7 y try-9 usan numba y scipy.
9. **Numeración antigua:** `lecturas.md` y los `SPEC*.md`, `VERIFICACION*.md` y `logs/` de try-7, try-8 y try-9 usan los nombres del repo anterior (su try-4 es nuestro try-7, su try-5 es try-8 y su try-6 es try-9). Confírmalo en el código antes de corregir nada.
10. **`group_spacing_cm` no significa lo mismo en todas las fichas** (comprobado el 29-nov). Es el `SPACING` de `okr_cord_cluster`, y en 178 de 368 quipus con ≥ 4 grupos anchos coincide con el hueco hasta el grupo siguiente, pero en **150 coincide con el ancho del grupo** (`END − START`; p. ej. QU0552, QU0506, QU0048). Los métodos por espaciado anteriores (V2 de try-1-m, F-ESP de try-10, la prueba de espacio de try-2-m y try-5-m) lo usaron tal cual. Los intentos nuevos usan el **hueco medido** y dejan `group_spacing_cm` como sensibilidad.
11. **Una cuerda rota puede tener el valor truncado.** La parte baja de la cuerda, donde van las unidades, es la primera que se pierde (`okr_cord.TERMINATION = 'B'`), y eso infla los múltiplos de 10. Reporta `frac_rotas` de cada candidato. QU0136 tiene 19 de 23 cuerdas rotas: sus «múltiplos de 400» pueden ser un efecto de la rotura, así que no lo presentes como evidencia de valor sin esa advertencia.
12. **Duplicados físicos:** cuenta una sola vez cada familia de duplicados en los tests globales y en el consenso (QU0269↔QU0434 ya está documentado). **QU0458 (UR237) es QU0118 (AS107) leído al revés**: los dos están en Berlín y la secuencia coincide invertida salvo 3 cuerdas (500 frente a 50, 10 frente a 100, 66 frente a ?). Es, casi seguro, el mismo quipu registrado dos veces en sentido contrario: cuéntalo una vez. También muestra que el sentido de `recorded_order` depende del registrador (M7 de `mentoria.md`).

## Reglas del repo y la entrega (de las bases)
- **No subas `data/` ni redistribuyas el corpus** (§8). El repo final debe ser **público** y tener **licencia abierta** (MIT o Apache-2.0).
- El README final debe incluir:
  - la pregunta principal (1, 2 o 3) y las secundarias;
  - las instrucciones de reproducción;
  - el **uso del corpus**: qué quipus, cómo se filtraron y qué evidencia se obtuvo;
  - la **declaración de uso de IA**: qué herramientas y en qué partes (obligatoria, §9).
- Todo el código debe crearse durante la hackatón. El equipo tiene que poder explicar cada módulo con sus propias palabras.
- Demo: una URL desplegada o una ejecución en vivo. Basta con una app pequeña o un notebook reproducible, siempre que muestre la evidencia.

## Estado del trabajo (29-nov, 04:30) — lo que se entrega
- **Respuesta final, top 5 y entregables:** `README.md` («Respuesta en una página»), `docs/hallazgos.md` §0, `entrega/slides/slides.pdf`, `entrega/informe/informe.pdf` y la demo.
- **Enfoques finales:** try-11 (orden mayor y cero verificado) y try-12 (sumas de Ascher validadas contra el Khipu Field Guide). Línea -m cerrada: la forma D de try-5-m es la recomendada (`try-4-m/README.md`).
- **Reglas nuevas** (arriba): cero verificado (regla 1), hueco medido (regla 3 y error 10), cuerdas rotas (error 11), duplicados (error 12).

## Estado del trabajo (29-nov, madrugada, antes de los enfoques finales)
**Lee `docs/hallazgos.md` antes de seguir.** En resumen:
- **Pregunta declarada en el `README.md`:** principal 3 (evidencia) y secundaria 1 (patrones).
- **Mejor método entre fichas: try-9** (bloques paralelos y unidad del 1 %): es el único que recupera la contabilidad publicada de Puruchuco (p_hit = 0,005), usa nulos que conservan el redondeo y tiene verificación independiente.
- **Mejor método dentro de la ficha: try-10** (formato + composición, `try-10/README.md`):
  - recupera sin codificarlos QU0131 (suma interna publicada en Urton 2025; p = 0,0001), QU0287 (6 columnas de UR063), QU0067 (1:2 de Urton; q = 0,003) y el bloque local de QU1001;
  - mide la potencia con un Huánuco sintético (87 % de detección);
  - resultado negativo con potencia: los bloques de 6 unidades no tienen más composición «tipo Huánuco» que la del redondeo (N3c: 9/131, p = 0,21);
  - resultado positivo: regla de Locke (14 frente a 1,6) y sumas internas (6 frente a 0,02; nueva: QU0373);
  - N1v infla los pares por la autocorrelación local de magnitudes; usa N1g (barajar dentro del grupo) como control. **Ningún candidato fuerte es robusto a N1g y de tamaño Huánuco (≤ 40 cuerdas).**
- **QU0131 es control positivo publicado intra-ficha** (decisión del equipo, `docs/lecturas.md` §6): lo encontró el equipo en Urton (2025), una fuente que el reto no menciona.
- **Consenso** (`scripts/consenso.py`, 10 intentos): QU0118, QU0136, QU0269, QU0413, QU0434, QU0492 y QU0506 tienen 3 apoyos (0,66 por azar); 6 contando una vez el par QU0269↔QU0434.
- **try-3 (el oficial) ya está corregido (28-nov):**
  - El cierre ya no puntúa, ni como regla (R4) ni a través de la referencia, que ahora es QU1001 depurado (G1–G4).
  - El control de Puruchuco usa la jerarquía publicada. Su R5 no discrimina (2/6 frente al 18 %, P = 0,28), porque las relaciones publicadas son entre quipus.
  - Hace 4999 permutaciones por ficha, todo dentro del script.
  - Resultado: 8 candidatos con q ≤ 0,10 y test global p = 0,005.
- **try-7 y try-9 también se corrigieron:** try-7 usa el control de Puruchuco publicado, y try-9 lee el top 5 de try-3 desde su ranking. Las reglas que salen de estos errores están en «Errores ya corregidos».

Hay diez intentos (más try-1-m y try-2-m del compañero), y la tabla con el resultado de cada uno está en el `README.md` raíz («Uso del corpus»):
- try-3 es el oficial (árbol de sumas).
- try-4, try-5 y try-6 se hicieron en este repo: TDA, grupos y color, y la firma 2 + 4.
- try-10 se hizo en este repo el 29-nov (SPEC propia, implementación de codex y agy, verificación independiente).
- try-7, try-8 y try-9 vienen del repo anterior del equipo, donde se llamaban try-4, try-5 y try-6: contabilidad, QuipuBLAST, y bloques paralelos con asignación (con el control positivo de Puruchuco verificado). En esas carpetas, `SPEC*.md`, `VERIFICACION*.md` y `logs/` conservan las rutas antiguas, y los títulos de las figuras de try-7 dicen «try-4» hasta que se vuelva a correr el script.

La tabla de abajo compara los dos primeros enfoques. Los dos leen `data/medium` y `data/huanuco`, usan como unidad la ficha (`quipu_id` + `record_index`, solo cuerdas de nivel 1) y dejan fuera a QU1001.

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
- Todos los scripts encuentran `data/` por su propia ruta y se corren desde la raíz del repo con `python try-N/<script>.py` (los comandos están en el `README.md` raíz). Los README de try-7, try-8 y try-9 usan `.venv/bin/python`, que equivale a lo mismo con un entorno virtual en la raíz.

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
