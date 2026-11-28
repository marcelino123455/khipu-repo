# Descifrando el Quipu: Huánuco frente al corpus Open Quipu

Proyecto del equipo **hack-quipu** para la **Hackatón Global del Quipu 2026**, del 27 al 29 de noviembre de 2026.

## Pregunta que respondemos

> **Por confirmar antes del cierre.**

- **Principal: 1 (patrones).** ¿Qué quipus del corpus tienen patrones estructurales, numéricos y cromáticos compatibles con el modelo de Huánuco (QU1001)?
- **Secundaria: 3 (evidencia).** ¿Esas correspondencias son una regularidad o una coincidencia? Lo probamos barajando las cuerdas dentro de cada ficha (permutación), con semilla fija y corrección de Benjamini-Hochberg.

## Cómo reproducir

```bash
pip install -r requirements.txt          # o: uv pip install -r requirements.txt
bash scripts/descargar_recursos.sh       # descarga data/ (no versionado) y verifica los SHA-256

cd try-1 && python run.py && cd ..       # intento 1: reglas del motivo
python try-2/pipeline.py                 # intento 2: rasgos + clustering + árbol de decisión
python try-3/arbol.py                    # intento 3: árbol de sumas por grupos
python try-3/dibujar.py                  # dibujos de los quipus candidatos
python try-4/tda.py                      # intento 4: análisis topológico (TDA)
```

Cada carpeta `try-*` deja sus resultados en `results/` o `out/`.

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
| `try-3` | Árbol de sumas por grupos: pares, subtotales, mitades y cierre | 132 | 499 permutaciones (4999 en el top), BH, test global (p = 0,004) | QU0329, QU0051, QU0502 |
| `try-4` | TDA: picos (H0), periodicidad (H1, ventanas deslizantes) y bloques (H0 Rips); distancia de Wasserstein; KMeans | 251 | 199 permutaciones en el top 25, BH | QU0136, QU0552, QU0150 (q ≤ 0,05) |

**Qué evidencia obtuvimos:**
- **No hay consenso entre métodos.** Ningún quipu del corpus reproduce Huánuco completo.
- **QU0150 aparece en 3 de los 4 intentos**, pero es un registro tipo **tabla** (5 grupos × 6 columnas de color fijas), no las 6 categorías locales de Huánuco.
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
- Open Quipu tiene licencia MIT y se basa en Open Khipu Repository 2.1.0.
- El código de este repositorio tiene licencia [MIT](LICENSE).

## Declaración de uso de IA

> **Pendiente:** el equipo debe completar esta sección (obligatoria según §9 de las bases) indicando qué herramientas de IA se usaron y en qué partes.
