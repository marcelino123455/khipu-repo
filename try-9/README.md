# try-9 · Contabilidad administrativa: de la silueta a la lógica

> Este intento se desarrolló como `try-6/` en el repo anterior del equipo y se renombró a `try-9/` al migrar a este repo, porque aquí `try-6/` ya es otro intento (firma 2 + 4). Las referencias a try-4 y try-5 pasan a ser `try-7/` y `try-8/`. `SPEC.md`, `VERIFICACION_*.md` y `logs/` conservan las rutas antiguas.

**Preguntas:** la principal es la **3** (evidencia). La **1** (patrones) es secundaria.
**Base etnohistórica:** `docs/lecturas.md`, con la visita de 1549, Julien (1988), Urton y Brezine (2005, 2007) y *Textos andinos*.
**Especificación:** `SPEC.md`. **Informes completos:** `BLOQUES.md` y `TOTALES.md`. **Verificaciones independientes:** `VERIFICACION_BLOQUES.md` y `VERIFICACION_TOTALES.md`.

## Idea
QU1001 es una reconstrucción moderna hecha a partir de un texto colonial. Urton desconfía de comparar quipus reales con quipus "cifrados" desde textos (2007, nota 4). Por eso try-9 no compara la **silueta** de QU1001 (orden y colores), sino las **operaciones contables** que describen las fuentes:
1. **Bloques paralelos** (`bloques.py`): sumas posición por posición, duplicados y repartos proporcionales entre bloques de la misma seriación de color. Es la contabilidad publicada de Puruchuco y el reparto de Lupaca.
2. **La firma de la asignación** (`totales.py`): totales decimales y una unidad igual al 1 % del total ideal, como los 40 de 4.000 en Huánuco. Todo se mide **más allá del redondeo de cada cuerda**, con un nulo que conserva ese redondeo.

## Resultados

### 1. El método recupera solo la contabilidad publicada de Puruchuco (control positivo)
La búsqueda genérica, sin fichas codificadas a mano, encuentra que A + B + C de UR068 (QU0292) es igual a UR067 (QU0291) y a UR066 (QU0290):

| Objetivo | Iguales | Cercanas | NULL | p_hit |
| --- | --- | --- | --- | --- |
| UR067 | 11 | 2 (2.904/2.908 y 161/162, las mismas discrepancias que el artículo) | 7 | 0,005 |
| UR066 | 13 | 1 | 6 | 0,005 |

También encuentra el par duplicado UR066↔UR067 (p 0,045) y UR064↔UR068.

No encuentra UR063↔UR073, porque UR073 está roto y la búsqueda no admite huecos. Bajo el supuesto `no_knots` = 0 reproduce los totales publicados de UR068 (3.498 ≈ 3.500; A 1.430, B 1.447, C 621) y el control interno de UR063. Pero ese supuesto falla 2 de 4 veces en Puruchuco, así que NULL ≠ 0 se mantiene.

### 2. En el corpus hay más aritmética entre bloques paralelos que por azar
Nulo N1v: dentro de cada ficha se permutan los valores conocidos, con los NULL, colores y grupos fijos. Son 200 réplicas con semilla 2026.

| Relación | Real | Media nula (IC 95 %) | p |
| --- | --- | --- | --- |
| Suma posición por posición (R-SUMA) | 15 | 1,85 (0–6,0) | 0,010 |
| Bloques duplicados (R-DUP) | 103 | 19,2 (11,0–28,0) | 0,005 |
| Bloques proporcionales (R-PROP) | 20 | 1,55 (0–8,1) | 0,015 |

Los mejores hits fuera de Puruchuco tienen p_hit = 0,005:
- **QU0131** (Ica, Berlín): las cuerdas 1–8 son la suma de 9–16, 17–24 y 25–32 (7 iguales y 1 cercana). **Además, cada bloque es una fracción constante del total en las 8 posiciones: 0,339, 0,426 y 0,235, que suman 1.** Es la firma de un **reparto** como el de Lupaca (Julien 1988). La suma ya figura entre las "sumas indexadas" de Ascher (AS120, según el Khipu Field Guide). La proporcionalidad constante no la encontramos descrita.
- **QU0048** (Costa Sur): las cuerdas 1–18 son la suma de 19–36 y 37–54 (14 iguales y 1 cercana). Es un bloque resumen al principio, como el que describe *Textos andinos*. Además está duplicado en QU0346 (Nazca, Gotemburgo).
- **Duplicados entre museos:** QU0137↔QU0468 (Pachacamac) y QU0269↔QU0434. Pueden ser copias de control o registros repetidos en el catálogo.

### 3. La firma de Huánuco está en la unidad, no en los subtotales, y en el corpus es rara
Lo medimos sobre QU1001 con el mismo código y el nulo N3c, que conserva el redondeo de cada cuerda:
- **Unidad del 1 %:** 18 de 26 cuerdas son múltiplos de u₁ = 40 = 4.000 / 100. p ≈ 5·10⁻⁵. **Es la única firma significativa.**
- **Subtotales redondos:** S_G p = 0,44 y S_R p = 1,0. Los 800, 700 y 800 de Huánuco salen de cuerdas que ya son redondas (400 + 400, 150 + 150 + 200 + 200).

En el corpus, con N3c:
- **No hay exceso global de totales de grupo redondos** (371 frente a 358,8; p = 0,21). Contra N2, que destruye el redondeo, sí lo hay (286,5; p = 0,001). Es el mismo resultado que try-7: el redondeo de las cuerdas lo explica.
- **Hay un exceso marginal de tramos con total redondo** (113 frente a 103,5; p = 0,024).
- **No hay exceso de "unidad del 1 %"** (3 fichas frente a 3,5 esperadas; p = 0,70).
- La calibración es conservadora: la tasa de p ≤ 0,05 en réplicas nulas va del 0 al 4,1 %.

**Los candidatos más cercanos a una asignación** no sobreviven a BH:
- **QU0492 (Incahuasi):** un tramo de 4.034 ≈ 4.000 con u₁ = 40 (8 múltiplos), pares 240/240, 200/200 y 100/100, y un grupo que suma 1.300 exacto. p_U = 0,071 con N3c y 0,001 con N2. También estaba en el top 5 de try-8.
- **QU0136 (Márquez):** 19.585 ≈ 20.000, con u₁ = 200. p_U = 0,016.

## Qué significa para el reto
- **Pregunta 3:** el pipeline recupera una contabilidad publicada antes de aplicarse al corpus, y las relaciones que encuentra superan a un nulo que conserva todo menos la aritmética. Es el control positivo que pidió Alejo, ahora con el conjunto correcto (`docs/lecturas.md` §3).
- **Pregunta 1:** en el corpus hay estructura administrativa del mismo tipo que Huánuco (sumas, duplicados y repartos). En cambio, la firma específica de una asignación con unidad del 1 % de un total decimal es rara: QU0492 y QU0136 son los únicos indicios. Que los mejores candidatos de varios métodos vengan de **Incahuasi** (QU0492, QU0501, QU0485, QU0502) encaja con que fue un centro administrativo inca.
- **No afirmamos** ninguna traducción ni que un hit sea "contabilidad". Son relaciones numéricas exactas, compatibles con una contabilidad administrativa. Los duplicados pueden ser copias o registros repetidos en el catálogo.

## Qué no se pudo evaluar
- Los bloques con NULL: el 33,9 % de las cuerdas de nivel 1 no tiene valor. UR068 solo es evaluable con `no_knots` = 0.
- Las proporciones entre fichas distintas; las sumas con huecos (UR073); los bloques de menos de 4 cuerdas, que es el caso del 120:60 de QU1001.

## Reproducción
Desde la raíz, con los SQLite locales de `data/`:
```bash
.venv/bin/python try-9/bloques.py              # unos 13 min con 200 réplicas; --quick ≈ 15 s
.venv/bin/python try-9/totales.py              # unos 15 s con B = 999; --quick ≈ 8 s
.venv/bin/python try-9/totales.py --no-knots-cero   # sensibilidad (etiquetada)
```

## Uso de IA
- **La especificación** (`SPEC.md`) y las notas de lectura las redactó Claude (Anthropic, Claude Code) a partir de las fuentes.
- **`bloques.py`** lo implementó OpenAI Codex y **`totales.py`** Antigravity (Gemini).
- **Los supervisores** fueron agentes de Claude, que verificaron con código propio, independiente del de los implementadores (ver `VERIFICACION_*.md`).
- **El número de réplicas de `bloques.py`** lo subió Claude de 20 a 200.
