# Descifrando el Quipu: Huánuco frente al corpus Open Quipu

Proyecto del equipo **hack-quipu** para la **Hackatón Global del Quipu 2026**, del 27 al 29 de noviembre de 2026.

## Pregunta que respondemos

> Decidido el 29-nov siguiendo la recomendación de [docs/hallazgos.md](docs/hallazgos.md): nuestros resultados más sólidos son de validación (controles positivos publicados que se recuperan, potencia medida y nulos que conservan el redondeo).

- **Principal: 3 (evidencia).** ¿Cómo demostrar que las correspondencias con el modelo de Huánuco (QU1001) son una regularidad verificable y no una coincidencia? Con permutaciones dentro de cada ficha (semilla fija, Benjamini-Hochberg), nulos que conservan el redondeo de cada cuerda, controles positivos publicados (Puruchuco, **QU0131**, QU0067, QU0287) y un Huánuco sintético insertado en el corpus para medir la potencia.
- **Secundaria: 1 (patrones).** ¿Qué quipus del corpus tienen patrones estructurales, numéricos y cromáticos compatibles con el modelo?

## Respuesta en una página (29-nov)

**Entregables:** [slides del pitch](entrega/slides/slides.pdf) · [informe académico](entrega/informe/informe.pdf) · **demo en vivo: <https://diegorandolp.github.io/hack-quipu-demo/>** (el navegador lee el corpus de la fuente oficial `open-quipu/quipus@00f56d7`; no lo redistribuimos) · código de la demo en [`web/`](web/).

**Pregunta 3: ¿cómo demostrar que una correspondencia es regularidad y no coincidencia?** Con cuatro pruebas, y las aplicamos al corpus:

1. **Controles positivos publicados que el método recupera sin codificarlos:** Puruchuco UR068 A+B+C = UR067 (try-9, p = 0,005), QU0131 G1 = G2+G3+G4 (try-10, p = 0,0001; ya anotado por Ascher), QU0287 (6 columnas), QU0067 (1:2) y QU1001 (orden de sus 6 categorías: 4/720 y 1/720). **Control externo:** nuestro detector de sumas reproduce las 6.956 sumas que publica el [Khipu Field Guide](https://www.khipufieldguide.com/notebook/analyses/ascher_sums_overview.html) (Spearman 0,89; 90,5 % de las que se pueden ubicar; [try-12](try-12/README.md)).
2. **Nulos que conservan lo que no se prueba:** el redondeo de cada cuerda (N3c), el orden menor (barajar dentro del grupo) y el **orden mayor** (permutar grupos completos), más una prueba exacta de las 720 permutaciones de las 6 categorías ([try-11](try-11/README.md)).
3. **Potencia medida:** un Huánuco sintético insertado en quipus reales se detecta (try-10: 87 % de la composición a escala 1; try-11: 200/200 del orden, frente a 9/200 de un señuelo).
4. **Reglas de datos validadas:** «sin nudos = 0» (respuesta del mentor, M10) solo en cuerdas **enteras**: en Puruchuco da 0 errores frente a 2 de «todo = 0», y sube el acuerdo con el KFG de 83,9 a 90,5 %. Además, el **hueco medido** (en 150 de 368 quipus `group_spacing_cm` es el ancho del grupo) y las **cuerdas rotas** (QU0136 tiene 19 de 23).

**Qué encontramos:**
- **El formato completo de Huánuco no aparece más que por azar:** composición de las 6 categorías 9/131 frente a 6,6 (p = 0,21, try-10); orden de sus tamaños 2 frente a 2,04 (try-11); embudos duros con fuente por paso, 0 fichas (try-4-m). Es lo esperable en quipus de ejecución de la costa (mentor M5 y M8). En el orden de las **sumas** hay una señal débil en sentido canónico (5 frente a 2,04, p = 0,052; el invertido da 1).
- **Lo que sí es regular es la contabilidad, y vive en el orden mayor:** grupos vecinos del mismo tamaño (1.989 frente a 1.692, z = 14,3), cuerdas que suman a sus vecinas (14 frente a 1,6), sumas internas (6 frente a 0,02) y la **dirección de las sumas**: el 54,8 % tiene el total a la izquierda, cae al 50,2 % al permutar grupos y apenas cambia al barajar dentro del grupo (53,6 %). Los datos confirman la respuesta del mentor: «el orden mayor es más determinante» (M6).
- **Top 5** con una regla escrita antes de ver los resultados ([`docs/hallazgos.md`](docs/hallazgos.md) §9, [`scripts/top5.py`](scripts/top5.py) → [`docs/top5_final.csv`](docs/top5_final.csv)): **QU0343** (UR119, Paracas), **QU0080** (AS070/UR035, Arica, la excepción costera que nombró el mentor), **QU0094** (UR1084), **QU0269** (UR047, con su gemelo QU0434) y **QU0006** (AS006). Son quipus de **contabilidad** con estructura compatible, no copias de Huánuco. El más cercano al **formato** es QU0191 (6 unidades con el orden de sumas de Huánuco, p = 0,003).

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
python try-10/formato.py                 # intento 10a: formato de 6 unidades + composición (~70 s; --quick ≈ 7 s)
python try-10/posicion.py                # intento 10b: 1:2 en cuerdas, regla de Locke, sumas internas (~77 s)
python try-1-m/filtro.py                 # filtro de 6 unidades (compañero; lo lee try-2-m)
python try-2-m/composicion.py            # composición sin barajado sobre las zonas de try-1-m
python try-2-m/c7_calculados.py          # tipo de cuenta (C7)
python try-3-m/filtro_final.py           # filtrado final (orden, color, proporción, tonos)
python try-3-m/tipo_cuenta.py            # tipo de cuenta como calificador
python try-4-m/embudo.py                 # línea -m: embudos A y B con fuente por paso (~1 min)
python try-5-m/formas.py                 # línea -m: formas C (Pareto) y D (evidencia contra el azar) (~7 s)
python try-5-m/formas.py --cero-verificado
python try-11/orden.py                   # enfoque final 1: el orden como evidencia (~13 s; --quick)
python try-12/sumas.py                   # enfoque final 2: sumas de Ascher con el KFG (~80 s; --quick)
python scripts/consenso.py               # consenso entre métodos → docs/consenso_metodos.csv
python scripts/top5.py                   # top 5 con la regla preregistrada → docs/top5_final.csv
python entrega/figuras.py                # figuras de las slides y el informe → entrega/figuras/
make -C entrega todo                     # slides e informe (LaTeX, xelatex)
python scripts/exportar_web.py           # resultados de la demo → web/data/resultados.json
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
├── try-10/  formato + composición       formato.py, posicion.py → out/formato/, out/posicion/
│                                        · SPEC.md, FORMATO.md, POSICION.md, VERIFICACION.md, logs/
├── try-1-m/ filtro de 6 unidades        filtro.py → out/ (lo lee try-2-m)
├── try-2-m/ composición sin barajado    composicion.py, c7_calculados.py → out/
├── try-3-m/ filtrado final              filtro_final.py, tipo_cuenta.py → out/
├── try-4-m/ embudos A y B               embudo.py → out/ · README con la validación de cada paso
├── try-5-m/ formas C y D                comun.py, formas.py → out/ · SPEC.md
├── try-11/  orden como evidencia        orden.py → out/ · SPEC.md (enfoque final 1)
├── try-12/  sumas de Ascher + KFG       kfg.py, sumas.py → out/ · SPEC.md (enfoque final 2)
├── entrega/ slides, informe y figuras   slides/, informe/, figuras.py → figuras/
├── web/     demo estática               index.html, app.js (lee el corpus en vivo de la fuente oficial)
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
| `try-10` | Formato de 6 unidades (6 tramos de 2 colores o 6 unidades por espaciado) + composición dentro (pares, 2:1, 10:1, unidad); 1:2 en número de cuerdas, regla de Locke y sumas internas (Urton 2025) | 200 (composición), 318 (1:2), 292 (sumas) | B = 9.999 por ficha con N1v, N3c y N1g; perfil preregistrado con QU1001; Huánuco sintético para la potencia; controles QU0131, QU0287, QU0067; tests por región | Ningún bloque «tipo Huánuco» supera al redondeo (N3c: 9/131, p = 0,21). Recupera QU0131 (p = 0,0001) y QU0067 (q = 0,003). Nueva suma interna: QU0373. 13 fuertes, 6 robustos a N1g (QU0413, QU0506, QU0316, QU0548, QU0094, QU0393), ninguno de tamaño Huánuco |
| `try-1-m`, `try-2-m` | Filtro estructural de 6 unidades (4 variantes) y composición sin barajado (compañero) | 126 zonas de 100 quipus | Controles positivos, sin nulo | Top: QU0552 (Huacho) y QU0506 (Armatambo); ninguna zona cumple los 4 criterios |
| `try-3-m`, `try-4-m`, `try-5-m` | Línea -m consolidada: embudos duros con fuente por paso (A: posición > valor > color; B: tipo de cuenta primero), Pareto (C) y evidencia contra el azar (D) con prueba exacta de orden mayor | 92 fichas con forma; 126 zonas | Esperados exactos por zona (Poisson-binomial), Fisher, BH; QU1001 insertado (q = 0,012) | A y B: 0 fichas. D: 4 con q ≤ 0,10 (QU0101, QU0076, QU0140, QU0316), apoyadas sobre todo en la composición; el orden exacto no supera al azar (4 frente a 2,5). **Veredicto de la línea: la forma D** ([try-4-m/README.md](try-4-m/README.md)) |
| `try-11` | **Enfoque final 1.** El orden como evidencia (respuestas del mentor): prueba exacta de las 720 permutaciones de las 6 categorías, orden mayor frente a menor, cero verificado, hueco medido | 587 fichas; 120 zonas | 9.999 permutaciones de grupos o cuerdas por ficha; Poisson-binomial; Huánuco sintético (200/200; señuelo 9/200); referencia invertida como control negativo | El orden de tamaños de Huánuco no supera al azar (2 frente a 2,04); sumas en sentido canónico 5 frente a 2,04 (p = 0,052). Orden mayor: grupos vecinos del mismo tamaño z = 14,3. El cero verificado da 0 errores en Puruchuco |
| `try-12` | **Enfoque final 2.** Sumas de Ascher con el Khipu Field Guide como control externo, y nulos de orden mayor, menor y de ficha | 585 fichas cruzadas con el KFG | 199 réplicas por ficha; validación contra 6.956 sumas publicadas; potencia con sumas sintéticas; auditoría de candidatos | Spearman 0,89 y 90,5 % de recall con el KFG. El número de sumas no supera al azar (como advierte el KFG), pero su **dirección** sí y depende del orden mayor (54,8 % frente a 50,2 %, p = 0,005) |

**Qué evidencia obtuvimos:**
- **try-10 completa la respuesta a la pregunta 3** ([try-10/README.md](try-10/README.md)):
  - **Controles positivos publicados que el método recupera sin codificarlos:** QU0131 (suma interna G2 + G3 + G4 = G1 de Urton 2025, fig. 34; p = 0,0001, con reparto constante 34 / 43 / 23 %), QU0287 (las 6 columnas de UR063), QU0067 (el quipu «real» 1:2 de Urton; q = 0,003) y QU1001 (el bloque local, como 6 tramos alternos). QU0131 lo encontró el equipo en Urton (2025), una fuente que el reto no menciona: es el control **dentro de una ficha** que faltaba, porque Puruchuco solo controla relaciones entre fichas.
  - **Potencia medida:** un bloque local de Huánuco insertado en fichas reales se detecta en el 87 % de los casos, y su composición en el 80–87 % (frente al 55–61 % de un señuelo barajado y al 1–7 % sin inserción).
  - **Resultado:** en el corpus, los bloques de 6 unidades no tienen más composición «tipo Huánuco» que la que explica el redondeo (9/131 fichas con N3c, p = 0,21). Lo que sí aparece es contabilidad: 14 cuerdas superiores que suman a sus colgantes (frente a 1,6 por azar) y 6 sumas internas (frente a 0,02), entre ellas **QU0373**, que no encontramos descrita.
- **Método con mejor evidencia entre fichas: try-9.**
  - Es el único que recupera solo una contabilidad publicada: Puruchuco, con p_hit = 0,005 y las mismas discrepancias que el artículo.
  - Sus nulos conservan el redondeo de cada cuerda, y tiene verificación independiente.
  - Mide la composición que pide la charla: totales que se dividen en partes iguales o proporcionales.
  - No mide el formato de 6 categorías. El análisis completo y los próximos pasos están en [docs/hallazgos.md](docs/hallazgos.md).
- **Ningún quipu del corpus reproduce Huánuco completo, pero hay consenso parcial** (`scripts/consenso.py`, 15 selecciones de método, con try-5-m, try-11 y try-12):
  - QU0076 tiene 4 apoyos; QU0094, QU0101, QU0118, QU0136, QU0191, QU0269, QU0413, QU0434, QU0492 y QU0506 tienen 3. Son 11 con 3 o más, cuando por azar se esperarían 1,39 (P < 0,0001); contando una vez la familia QU0269↔QU0434, 10;
  - 32 quipus tienen 2 o más apoyos, frente a 18,1 esperados.
  - Es orientativo: los métodos no son independientes. El top 5 final no sale del recuento de apoyos sino de la regla preregistrada (familias de evidencia + auditoría de roturas y duplicados).
- **QU0269↔QU0434 tienen los mismos números en dos museos** (try-9: 32 valores iguales). Sus colores no coinciden, así que más que un duplicado de catálogo parecen quipus gemelos (*duplicate accounts*, Urton 2005).
- **QU0131 es un reparto exacto** (try-9). Un bloque total se divide en tres partes con la misma proporción en las 8 posiciones (33,9 %, 42,6 % y 23,5 %), como el reparto de Lupaca que describe Julien (1988). **La suma y la proporción ya las anotó Ascher** (AS120, transcrito en el Khipu Field Guide, `docs/lecturas.md` §9): es un control positivo, no un hallazgo nuestro.
- **La charla de etnohistoria cambia el criterio** ([docs/fuentes/yt-vid/README.md](docs/fuentes/yt-vid/README.md)). Hay que buscar el formato, no los valores, y en los quipus de la costa no se espera el cierre 500/500. Por eso try-3 ya no puntúa el cierre (R4), y try-1 y try-2, que dependen de él, quedan superados.
- **QU0150 aparece en 3 de los 4 primeros intentos.** En try-3 tiene q = 0,010 sin depender del cierre, gracias a sus mitades (2.443 | 1.911) y a la pareja 1.210 ≈ 1.215. Pero es un registro tipo **tabla** (5 grupos × 6 columnas de color fijas), no las 6 categorías locales de Huánuco.
- **QU0136 aparece en 3 intentos con métodos distintos:** try-4 (TDA), try-6 (firma 2 + 4) y try-9 (un total de 19.585 ≈ 20.000 con unidad 200, p_U = 0,016, que no sobrevive a BH). **Pero 19 de sus 23 cuerdas están rotas** (`okr_cord.TERMINATION = 'B'`): sus múltiplos de 400 pueden deberse a las unidades perdidas, así que no entra en el top 5.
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

Obligatoria según §9 de las bases. Usamos tres asistentes de IA de forma sustancial, y los declaramos todos: **Claude Code, OpenAI Codex y Antigravity (Gemini)**. El equipo revisó cada salida y puede explicar cada módulo con sus palabras.

| Herramienta | Dónde |
| --- | --- |
| Claude (Claude Code) | Documentación de `docs/` (incluidos `fuentes/mentoria.md` y `lecturas.md` §9), especificaciones (`SPEC.md` de try-7 a try-12 y try-5-m), supervisión y verificación independiente con código propio (`VERIFICACION*.md`), `scripts/consenso.py`, `scripts/top5.py`, la línea -m (try-4-m, el README de try-4-m y la SPEC de try-5-m; el análisis y los criterios de try-1-m a try-3-m son del compañero), la extracción del Khipu Field Guide, las figuras (`entrega/figuras.py`), las slides y el informe (`entrega/`) y la demo web (`web/`, `scripts/exportar_web.py`) |
| OpenAI Codex (CLI) | Implementación de try-8, try-9a (`bloques.py`), try-10a (`formato.py`), try-5-m (`formas.py`) y try-11 (`orden.py`) |
| Antigravity (Gemini, CLI `agy`) | Implementación de try-7, try-9b (`totales.py`), try-10b (`posicion.py`) y try-12 (`kfg.py`, `sumas.py`) |
| Claude (Claude Code), también en la línea del compañero | try-1 a try-6 y la línea -m del compañero (try-1-m a try-3-m: filtro de 6 unidades, composición sin barajado, filtrado final y tipo de cuenta). Fue la única herramienta de IA que usó el compañero |

**Versiones.** En las tres herramientas usamos la versión más reciente disponible durante la hackatón (27 a 29 de noviembre de 2026). Los registros de Codex dejan constancia de la suya (CLI v0.172.0, modelo `gpt-6.2-sol`); los de Antigravity no guardan el identificador del modelo Gemini.

### La dirección de la investigación fue humana

Las herramientas escribieron código, especificaciones y texto; el rumbo lo marcamos nosotros. Cada intento nuevo nació de **corregir o mejorar los anteriores**, o de **información nueva** que llegó de los mentores, los libros o las grabaciones, y en cada caso decidimos qué se descartaba, qué se conservaba y por qué:

- **La charla de etnohistoria** de Alejo Rojas nos hizo retirar el cierre 500/500 como criterio (en la costa no se espera): dejamos superados try-1 y try-2 y corregimos try-3.
- **Puruchuco** (Urton y Brezine) como control positivo publicado dio forma a try-9, y **Urton (2025)**, que encontramos por nuestra cuenta, aportó QU0131 como control dentro de la ficha y dio forma a try-10.
- **Las respuestas del mentor** (M1 a M13) nos llevaron a try-11: el orden mayor como evidencia, el cero verificado y el hueco medido.
- **El Khipu Field Guide** como control externo dio forma a try-12.
- **La regla del top 5** la escribimos antes de ver los resultados de try-11 y try-12 (`docs/hallazgos.md` §9), para no elegir candidatos a posteriori.
- **Los errores que fuimos hallando**, como los de `group_spacing_cm` o los duplicados de QU0458, quedaron registrados en `AGENTS.md` para no repetirlos.

Los registros de los agentes están en `try-*/logs/` (los `*.log` no se versionan). Las cifras de los informes salen de las salidas de los scripts, no de los modelos.
