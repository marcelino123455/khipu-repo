# Descifrando el Quipu: Huánuco frente al corpus Open Quipu

Proyecto del equipo **hack-quipu** para la **Hackatón Global del Quipu 2026**, del 27 al 29 de noviembre de 2026.

## Pregunta que respondemos

> **Por confirmar antes del cierre.** Recomendación (ver [docs/hallazgos.md](docs/hallazgos.md)): principal **3** (evidencia) y secundaria **1** (patrones). Nuestros resultados más sólidos son de validación.

- **Principal: 1 (patrones).** ¿Qué quipus del corpus tienen patrones estructurales, numéricos y cromáticos compatibles con el modelo de Huánuco (QU1001)?
- **Secundaria: 3 (evidencia).** ¿Esas correspondencias son una regularidad o una coincidencia? Lo probamos barajando las cuerdas dentro de cada ficha (permutación), con semilla fija y corrección de Benjamini-Hochberg.

## Cómo reproducir

```bash
pip install -r requirements.txt          # o: uv pip install -r requirements.txt
bash scripts/descargar_recursos.sh       # descarga data/ (no versionado) y verifica los SHA-256

cd try-1 && python run.py && cd ..       # intento 1: reglas del motivo
python try-2/pipeline.py                 # intento 2: rasgos + clustering + árbol de decisión
python try-3/arbol.py                    # intento 3: árbol de sumas por grupos (~2,5 min)
python try-3/dibujar.py                  # dibujos de los quipus candidatos (después de arbol.py)
python try-4/tda.py                      # intento 4: análisis topológico (TDA)
python try-5/grupos_color.py             # intento 5: grupos → color → valor (6 categorías locales)
python try-6/dos_cuatro.py               # intento 6: firma «2 + 4»
python try-7/contabilidad.py             # intento 7: contabilidad jerárquica D1–D7 (~85 s; --quick ≈ 32 s)
python try-8/quipublast.py               # intento 8: QuipuBLAST (~57 s; --quick para una corrida corta)
python try-9/bloques.py                  # intento 9a: bloques paralelos (~13 min; --quick ≈ 15 s)
python try-9/totales.py                  # intento 9b: firma de la asignación (~15 s)
python scripts/consenso.py               # consenso entre los 9 intentos → docs/consenso_metodos.csv
```

Cada carpeta `try-*` deja sus resultados en `results/` o `out/`. try-7, try-8 y try-9 se desarrollaron en el repo anterior del equipo como try-4, try-5 y try-6, y se renombraron porque aquí esos nombres ya estaban ocupados. Cada README explica el cambio.

## Estructura del repositorio

```
.
├── README.md · LICENSE · requirements.txt   entrega, licencia MIT y dependencias
├── AGENTS.md                   contexto y reglas para agentes de IA
├── scripts/
│   └── descargar_recursos.sh   descarga data/ y verifica los SHA-256
├── docs/                       documentación del reto (índice: docs/README.md)
│   ├── lecturas.md             fuentes etnohistóricas y control positivo de Puruchuco
│   ├── img/                    figuras de las notas del modelo
│   ├── fuentes/                bases oficiales, sitio y charlas (facebook-vid/, yt-vid/)
│   └── books/                  NO versionado: PDF de las lecturas (derechos de autor)
├── try-1/   reglas del motivo           firma.py, run.py → results/
├── try-2/   rasgos + KMeans + árbol     pipeline.py, tmp_6locales.py → out/
├── try-3/   árbol de sumas              arbol.py, dibujar.py, explicar.py → out/ · docs/ (presentación)
├── try-4/   TDA                         tda.py → out/
├── try-5/   grupos → color → valor      grupos_color.py → out/
├── try-6/   firma «2 + 4»               dos_cuatro.py → out/ · docs/ (presentación)
├── try-7/   contabilidad D1–D7          contabilidad.py → out/ · SPEC.md, VERIFICACION.md, logs/
├── try-8/   QuipuBLAST                  quipublast.py → out/ · SPEC.md, VERIFICACION.md, logs/
├── try-9/   bloques y asignación        bloques.py, totales.py → out/bloques/, out/totales/
│                                        · SPEC.md, BLOQUES.md, TOTALES.md, VERIFICACION_*.md, logs/
└── data/                       NO versionado: small/, medium/, large/, huanuco/ (se descarga con el script)
```

## Uso del corpus

**Qué datos usamos:**
- **Corpus:** Open Quipu, edición **Medium** (`data/medium/quipus.sqlite`): 600 quipus, de los que salen 587 fichas.
- **Referencia:** ficha de **QU1001 Huánuco** (`data/huanuco/`). Es una reconstrucción moderna y **no compite** en los rankings.

**Cómo filtramos:**
- La **unidad** es la ficha: `quipu_id` + `record_index`, con las cuerdas de nivel 1 ordenadas por `recorded_order`.
- **Un vacío no es 0.** Nunca imputamos valores: un bloque al que le falta un valor queda **no evaluable**, y cada intento lo reporta en su CSV `no_evaluables`.
- **Los grupos** salen del espaciado (`okr_group_id`). Los centímetros de QU1001 no se comparan porque son ilustrativos.

| Intento | Método | Fichas evaluables | Validación | Resultado principal |
| --- | --- | --- | --- | --- |
| `try-1` | Reglas del motivo `[A][B](relleno)[c1][c2]` | 233 | 199 permutaciones por ficha, BH, test global | Top 5: QU0055, QU0226, QU0298, QU0458, QU0219 |
| `try-2` | 9 rasgos → KMeans → árbol de decisión → distancia a QU1001 | 498 | 1000 permutaciones en el top, BH | QU0329, QU0300, QU0375, QU0175 |
| `try-3` | Árbol de sumas por grupos: pares, subtotales y mitades, comparados con QU1001 depurado (G1–G4). El cierre 500/500 no puntúa, porque en la costa no se espera | 210 | 4999 permutaciones por ficha, BH, test global (p = 0,005) | 8 con q ≤ 0,10: QU0076, QU0450, QU0150, QU0506, QU0420 (Pachacamac), QU0492 y QU0502 (Incahuasi) y QU0308 |
| `try-4` | TDA: picos (H0), periodicidad (H1, ventanas deslizantes) y bloques (H0 Rips); distancia de Wasserstein; KMeans | 251 | 199 permutaciones en el top 25, BH | QU0136, QU0552, QU0150 (q ≤ 0,05) |
| `try-5` | Grupos → tramos de color → patrón de valores: firma de las 6 categorías locales en 4 niveles | No se reporta | 200 barajados por ficha, semilla 2026 | Ningún quipu llega al nivel 4 (Huánuco sí); en todos los niveles los reales quedan por debajo de los barajados |
| `try-6` | Firma «2 + 4»: un grupo con 2 tramos de color seguido de otro con 4, una sola vez | 587 | Filtro determinista, sin barajado | 27 seleccionados (11 sin faltantes); los más cercanos son QU0136, QU0101, QU0226 y QU0239 |
| `try-7` | Contabilidad jerárquica: detectores D1–D7 (sumas, subtotales, unidad base, 6 series de color, pares, enlaces) con nulos N1, N2 y N3 | 482 | B = 999 por ficha, semilla 2026, BH, controles negativos y Puruchuco | Top 5 G_N3: QU0413, QU0163, QU0125, QU0501, QU0485 (la aritmética de sumas se debilita con N3) |
| `try-8` | QuipuBLAST: alineamiento local de QU1001 contra cada ficha, con E-values por ficha | 498 | 200 corpus nulos (p global = 0,005), consultas invertida y señuelo, controles positivos y negativo | QU0333, QU0110, QU0193, QU0492, QU0191; solo QU0333 tiene E ≤ 0,05, y depende de la escala |
| `try-9` | Contabilidad administrativa: bloques paralelos (sumas, duplicados, repartos) y firma de la asignación (unidad del 1 %) | 587 (bloques), 214 (totales) | 200 réplicas N1v (bloques); B = 999 con N3c y N2 (totales); semilla 2026, BH | Recupera la contabilidad publicada de Puruchuco; hits QU0131 y QU0048; asignación: QU0492 y QU0136 (no sobreviven a BH) |

**Qué evidencia obtuvimos:**
- **Método con mejor evidencia: try-9.**
  - Es el único que recupera solo una contabilidad publicada: Puruchuco, con p_hit = 0,005 y las mismas discrepancias que el artículo.
  - Sus nulos conservan el redondeo de cada cuerda, y tiene verificación independiente.
  - Mide la composición que pide la charla: totales que se dividen en partes iguales o proporcionales.
  - No mide el formato de 6 categorías. El análisis completo y los próximos pasos están en [docs/hallazgos.md](docs/hallazgos.md).
- **Ningún quipu del corpus reproduce Huánuco completo, pero hay consenso parcial** (`scripts/consenso.py`):
  - QU0136, QU0118, QU0269, QU0434 y QU0492 tienen apoyo en 3 métodos, cuando por azar se esperarían 0,42 (P < 0,0001);
  - 19 quipus tienen 2 o más apoyos, frente a 8,6 esperados.
  - Es orientativo: los métodos no son independientes.
- **QU0269↔QU0434 tienen los mismos números en dos museos** (try-9: 32 valores iguales). Sus colores no coinciden, así que más que un duplicado de catálogo parecen quipus gemelos (*duplicate accounts*, Urton 2005).
- **QU0131 es un reparto exacto** (try-9). Un bloque total se divide en tres partes con la misma proporción en las 8 posiciones (33,9 %, 42,6 % y 23,5 %), como el reparto de Lupaca que describe Julien (1988).
- **La charla de etnohistoria cambia el criterio** ([docs/fuentes/yt-vid/README.md](docs/fuentes/yt-vid/README.md)). Hay que buscar el formato, no los valores, y en los quipus de la costa no se espera el cierre 500/500. Por eso try-3 ya no puntúa el cierre (R4), y try-1 y try-2, que dependen de él, quedan superados.
- **QU0150 aparece en 3 de los 4 primeros intentos.** En try-3 tiene q = 0,010 sin depender del cierre, gracias a sus mitades (2.443 | 1.911) y a la pareja 1.210 ≈ 1.215. Pero es un registro tipo **tabla** (5 grupos × 6 columnas de color fijas), no las 6 categorías locales de Huánuco.
- **QU0136 aparece en 3 intentos con métodos distintos:** try-4 (TDA), try-6 (firma 2 + 4) y try-9 (un total de 19.585 ≈ 20.000 con unidad 200, p_U = 0,016, que no sobrevive a BH).
- **El control positivo de Puruchuco funciona** (try-9). La búsqueda genérica, sin fichas codificadas a mano, recupera que A + B + C de UR068 (QU0292) es igual a UR067 (QU0291) y a UR066 (QU0290), con p_hit = 0,005.
- **En el corpus hay más aritmética entre bloques paralelos que por azar** (try-9): sumas, duplicados y repartos superan a un nulo que conserva todo menos la aritmética (p entre 0,005 y 0,015).
- **Gran parte de la señal aritmética viene del redondeo de las cuerdas.** Cuando el nulo lo conserva (N3 en try-7, N3c en try-9), desaparece el exceso de subtotales redondos. En Huánuco, lo único significativo es la unidad del 1 % (40 = 4.000 / 100).
- **Varios candidatos vienen de Incahuasi**, un centro administrativo inca: QU0492 (try-3, try-8 y try-9), QU0502 (try-3), y QU0501 y QU0485 (try-7).
- **QU0552 es el más compatible en la contabilidad:**
  - tiene una unidad base propia de 133 (133, 266, 666, 1334), equivalente al 40 de Huánuco;
  - tiene una serie 40 40 40 40, pares iguales (266/266, 667/667) y un cierre 500/500;
  - pero **no** repite la alternancia de color de las 6 categorías.
- **La firma de las 6 categorías locales es rara.** Seis tramos de color alternantes dentro de 1 o 2 grupos aparecen en solo 20 hallazgos, y los casos encontrados son patrones repetidos (QU0256), no categorías únicas.

Las notas del modelo (árbol de sumas, los dos 500, las 6 categorías) están en [docs/README.md](docs/README.md).

## Límites

- Los valores de Huánuco son asimétricos: 1380 en lugar de 1500. Por eso exigimos tolerancia, no sumas exactas.
- Muchas fichas tienen valores faltantes o una escala muy distinta, así que cada método evalúa un subconjunto diferente del corpus.
- Una coincidencia indica **estructura compatible**, nunca una traducción.

## Datos y licencias

- El corpus y los materiales oficiales **no se redistribuyen** (§8 de las bases): `data/` está en `.gitignore` y se descarga con el script.
- Los artículos de `docs/books/` tienen derechos de autor y tampoco se versionan. En el repo solo va su resumen, `docs/lecturas.md`.
- Open Quipu tiene licencia MIT y se basa en Open Khipu Repository 2.1.0.
- El código de este repositorio tiene licencia [MIT](LICENSE).

## Declaración de uso de IA

> **Pendiente:** el equipo debe completar esta sección (obligatoria según §9 de las bases) indicando qué herramientas de IA se usaron y en qué partes.
