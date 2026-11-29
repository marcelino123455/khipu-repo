# Documentación de consulta: Hackatón Global del Quipu 2026

Información extraída de https://hackatonquipu.com y de sus recursos oficiales el 28-nov-2026.

| Archivo | Contenido | Consultar cuando… |
| --- | --- | --- |
| [evento.md](evento.md) | Fechas, lugar, inscripción, equipos, premios, personas, organizadores, FAQ y enlaces | Haya dudas de logística o contactos |
| [cronograma.md](cronograma.md) | Agenda hora a hora (vie–dom) e **inconsistencias** entre documentos | Se planifique el tiempo o haya que saber qué viene ahora |
| [reto.md](reto.md) | Las 3 preguntas guía, el resumen del modelo, qué buscar, el método sugerido e ideas de proyecto | Se decida qué construir o se enfoque el análisis |
| [huanuco.md](huanuco.md) | El modelo de Huánuco al detalle: las 28 cuerdas, servicios, colores, grupos, sumas y la firma a buscar | Se implementen reglas de comparación con el modelo |
| [datos.md](datos.md) | Corpus Open Quipu: ediciones, esquema, campos, códigos de color, estadísticas y consultas SQL verificadas | Se escriba código o SQL contra el corpus |
| [bases-resumen.md](bases-resumen.md) | Reglas: datos y licencias, IA, entregables, rúbrica, desempates, descalificación | Se prepare la entrega o haya dudas de cumplimiento |
| [marca.md](marca.md) | Colores, tipografías y logos oficiales | Se hagan las slides o la UI de la demo |
| [hallazgos.md](hallazgos.md) | **Estado de la investigación:** §0 lo que se presenta (respuesta, top 5, correcciones del 29-nov), mejores métodos, hallazgos frente a las fuentes, consenso, fichas de candidatos y la regla preregistrada del top 5 (§9) | Se continúe la investigación o se prepare el pitch |
| [top5_final.csv](top5_final.csv) | Top 5 con la regla preregistrada (lo genera `scripts/top5.py`) | Se presenten los candidatos |
| [lecturas.md](lecturas.md) | Visita de 1549, Julien (1988), Urton y Brezine (2005, 2007), *Textos andinos* y Urton (2025): el género de la asignación, la jerarquía de Puruchuco verificada en nuestros datos, el NULL de `no_knots`, QU0131 como suma interna publicada el formato proporcional de los quipus «reales» y (§9) el **Khipu Field Guide**: sumas de Ascher, control externo y correcciones | Se argumente la coherencia etnohistórica o se use Puruchuco como control positivo |

## `fuentes/` (originales)

| Archivo | Qué es |
| --- | --- |
| `bases-y-reglas.md` | Bases oficiales completas (texto que manda) |
| `guia-reconstruir-un-quipu.pdf` | Guía de 2 páginas para dibujar un quipu desde SQLite (ejemplo con KH0002) |
| `huanuco-presentacion-alejo-rojas.pdf` | 8 diapositivas del modelo (visita de 1549, protocolo y diagrama) |
| `huanuco-diagrama.png` | Diagrama del orden, las ramas, el color y el espaciado de QU1001 |
| `open-quipu-README.md` | README del repo de datos open-quipu/quipus |
| `facebook-vid/` | Inauguración: guía (`README.md`) y transcripción limpia |
| `yt-vid/` | Charla "Etnohistoria del quipu de Huánuco" de Alejo Rojas: guía con lo relevante para el reto (`README.md`), transcripción limpia y transcripción en bruto. Responde si importa el orden de las 6 categorías, qué pesa más entre espaciado y sumas, y si hay que buscar las mismas cifras |
| `visita-canta-1549.md` | Transcripción ordenada y análisis de *Textos Andinos*, Tomo II (Pärssinen y Kiviharju 2010), doc. 36: "Visitación del repartimiento de Nicolás de Ribera en Canta (1549)", pp. 293–315 (extraído de `docs/img/libro-extra/`) |
| `mentoria.md` | **Respuestas del mentor (M1–M13)** del 28–29-nov y la regla del **cero verificado**, con lo que cambia cada una |
| `sitio-*.txt` | Texto plano de la portada, las bases y la página de marca, tal como estaban al extraerlos |

Los PDF, PNG y `data/` no se versionan (ver `.gitignore`). Para recuperarlos: `bash scripts/descargar_recursos.sh`.

`books/`, con los artículos que resume `lecturas.md`, tampoco se versiona porque tienen derechos de autor. Solo existe en las copias locales.

---

## Notas importantes del modelo de Huánuco

> Fuentes: tabla y diagrama compartidos por la organización, charla inaugural de Alejo Rojas ([fuentes/facebook-vid/](fuentes/facebook-vid/)) y ficha `data/huanuco/`. Detalle cuerda a cuerda en [huanuco.md](huanuco.md).

### 1. El árbol de sumatorias

![Árbol de sumatorias y diagrama de QU1001](img/huanuco-arbol-sumas.png)

*Fuente de la figura:* Rojas, A. (2026). «Protocolo del quipu de Huánuco (1549)», diapositiva 5 de la presentación del modelo ([`fuentes/huanuco-presentacion-alejo-rojas.pdf`](fuentes/huanuco-presentacion-alejo-rojas.pdf)), mostrada en la inauguración (27-nov) y en la charla de etnohistoria (28-nov). Los valores vienen de la visita de 1549 (Helmer 1955–56, pp. 39–42). La organización en estatal y local, las 6 categorías, los colores, las sumas y los totales son una reconstrucción de Rojas (ver [`lecturas.md`](lecturas.md) §1b). En la tabla, oro 120 y plata 60 encabezan a los extractores, pero en la visita vienen de una pregunta aparte sobre las minas (Helmer pp. 40–41).

Cada nivel del quipu suma exactamente el nivel inferior: **partes que suman un todo**.

```
                                     4000
               ┌──────────────────────┴───────────────────────┐
         2000 (Estatal)                                  2000 (Local, esperado)
        ┌──────┴───────┐                                ┌──────┴───────┐
      1500            500                          1500 (esperado)     500
   ┌────┴────┐   Soldados y hamaqueros           6 categorías locales  Agricultores
  800       700     (cuerda 25)                  360+440+240+180+40+120  (cuerda 26)
 400+400   300 + 400                              = 1380 en la ficha
Albañiles 150+150  200+200
Agricult. Yanaconas Mitmas
(Cusco)            (Chachapoyas, Quito)
```

| Nivel | Estatal | Local |
| --- | --- | --- |
| Pares base | 400+400 = 800 · 150+150 = 300 · 200+200 = 400 | 120/60/120/60 · 400/40 · 240 · 40/40/40/60 · 40 · 40/40/40 |
| Subtotal | 800 + 700 = **1500** | 360+440+240+180+40+120 = **1380** (el modelo espera 1500) |
| Con cierre | 1500 + 500 = **2000** | 1380 + 500 = **1880** (el modelo espera 2000) |

- **Asimetría:** la imagen agrupa los locales en 1500, pero la suma real de la ficha es 1380. Son los "valores residuales" de los que habló Alejo (añadiduras o cuerdas fuera de lugar). **No hay que exigir sumas exactas** en el corpus: hace falta tolerancia.
- **Pista no explotada aún:** buscar en el corpus cuerdas o grupos cuyo valor sea la **suma de otros** (jerarquía de subtotales).

### 2. Los dos 500 del final son de bloques distintos

| Cuerda | Valor | Color | Servicio | Bloque |
| --- | --- | --- | --- | --- |
| 25 | 500 | W | **Soldados y hamaqueros** (ir a la guerra con el Inca) | **Estatal** |
| 26 | 500 | W:KB | **Agricultores** y otros servicios "sin salir de sus tierras" | **Local** |

- Las dos cuerdas van **juntas al final del quipu**, pero cada una cierra un bloque distinto: 1500 + 500 = 2000 (estatal) y 1380 + 500 = 1880 (local).
- **No busques este cierre en el corpus.** En la charla de etnohistoria, Alejo Rojas aclaró que en la costa (el 90–98 % del corpus) no se espera, porque la población costera no iba a la guerra. try-1, try-2 y la primera versión de try-3 lo usaron como criterio y hubo que corregirlos (ver «Errores ya corregidos» en `AGENTS.md`).

### 3. Las 6 categorías locales

"Si identifican ese patrón de seis géneros de categorías tributarias locales, tienen resuelto medio problema" (Alejo Rojas, charla inaugural).

| Categoría | Cuerdas | Valores | Suma | Color |
| --- | --- | --- | --- | --- |
| 1. Extractores | 7–10 | 120, 60, 120, 60 | 360 | AB AB AB AB |
| 2. Tejedores | 11–12 | 400, 40 | 440 | W W |
| 3. Pastores | 13 | 240 | 240 | AB |
| 4. Productores | 14–17 | 40, 40, 40, 60 | 180 | W W W W |
| 5. Cazadores | 18 | 40 | 40 | AB |
| 6. Artesanos | 19–21 | 40, 40, 40 | 120 | W W W |

- **El color separa las categorías:** cada cambio de color AB ↔ W marca una categoría nueva (bloques de 4-2-1-4-1-3).
- **El color NO identifica la categoría:** Extractores, Pastores y Cazadores son los tres AB.
- **En la base de datos no hay una columna de categoría:** en el corpus hay que *detectarlas*, no leerlas.
- **Resultado de la prueba** (`try-2/tmp_6locales.py`):
  - Solo con el color (6 bloques que alternan dos colores) **no hay señal**: aparece en 97 quipus reales y en 134 barajados.
  - Con color + proporciones de las sumas **sí hay señal**: 12 quipus reales frente a 2,5 barajados (p = 0,005). Pero los hallazgos son 6 cuerdas sueltas (1-1-1-1-1-1), no bloques de 4-2-1-4-1-3.

### 4. Qué identifica a un quipu "tipo Huánuco"

Cada quipu es el registro de **un lugar, un momento y un propósito** (Huánuco: 4000 tributarios de los chupaychos en 1549). Otro lugar tendrá otros números.

| ❌ No identifica | ✅ Sí identifica |
| --- | --- |
| Valores exactos ("tiene un 120") | Proporciones (bloque = 26 % del tramo) |
| Totales absolutos (4000, 2000) | Partes que suman un todo (jerarquía) |
| Colores concretos ("AB = extractor") | Cambios y alternancias de color (estructura) |
| El cierre "vale 500" | — (en la costa no se espera cierre: no lo uses como criterio) |
| — | Pares repetidos (400/400) y razones repetidas (120:60 dos veces) |

### 5. Otras pistas de la charla

- **Orden de importancia de las variables:** **posición/espaciado > valor > color**. La distancia entre grupos es "la variable fundamental".
- **Color = código estructural**, no significado (no interpretar "rojo = guerra").
- **Usar el valor ya calculado**, no el tipo de nudo.
- **Unidad base 40** (1 % de 4000): 120 = 3 × 40, 240 = 6 × 40, 60 = 120 / 2.
- **El espaciado de QU1001 es `illustrative`** (`model_group_spacing.csv`): lo inventaron para el dibujo, porque el documento de 1549 no trae centímetros. Se puede comparar el *patrón* de grupos, no los centímetros.
- **Control positivo:** la jerarquía publicada de Puruchuco (Urton y Brezine 2005, 2007), que en el corpus son QU0287 (UR063), QU0297 (UR073), QU0288 (UR064), QU0292 (UR068), QU0290 (UR066) y QU0291 (UR067). **No filtres por `provenance = "Puruchuco"`:** ese filtro incluye a QU0301 (UR077), que no forma parte de la jerarquía, y deja fuera a UR064, UR066 y UR067, que figuran como "Huaquerones". Ver `lecturas.md` §3.
