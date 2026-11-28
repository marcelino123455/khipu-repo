# try-1 · Firma de Huánuco → ranking de 5 quipus + test de permutación

**Pregunta principal: 2** (los 5 quipus que mejor representan el modelo). Secundarias: **1** (qué quipus son compatibles) y **3** (permutaciones).

## Cómo correrlo
Requiere `data/` (`bash scripts/descargar_recursos.sh` desde la raíz del repo) y la `.venv` de la carpeta `khipu/` con numpy, pandas y matplotlib (`uv pip install --python .venv/Scripts/python.exe numpy pandas matplotlib`).

```bash
cd try-1
python run.py            # 199 permutaciones por ficha, semilla 2026 (~2 min)
python run.py --perms 999 --seed 7
```

Salidas en `results/`: `reporte.md` (top 5 y evidencia), `ranking.csv` (todas las fichas, incluidas las no evaluables y el motivo), `resumen.json`, `top5.png` y `validacion.png`.

## Método
1. **Unidad:** cada ficha del corpus Medium (`quipu_id` + `record_index`), con sus cuerdas de nivel 1 en `recorded_order`. QU1001 queda fuera del ranking.
2. **Firma del modelo**, convertida en reglas (ver `firma.py`):
   - **Motivo principal (60 %):** `[A][B](relleno)[c1][c2]`, donde A y B son tramos de grupos OKR contiguos. En QU1001: A = G1+G2, B = G3+G4, relleno = G5, c1 = c2 = 500. Se mide:
     - cierre: c1 ≈ c2;
     - dominio: los cierres superan a toda cuerda de A y B;
     - proporción: c/A ≈ c/B ≈ 1/3;
     - balance: A+c1 ≈ B+c2;
     - sub-bloque: G1 ≈ G3;
     - relevancia: los cierres están entre las cuerdas más grandes de la ficha.
   - **Rasgos secundarios (40 %),** comparados con los de QU1001 medidos con el mismo código: tasa de pares contiguos iguales, series de ≥ 3 del mismo color, par gemelo con jaspeado (`W:KB` en 2 y 26) y homogeneidad de color por grupo.
   - **Espaciado:** se reporta, pero **no puntúa**, porque en QU1001 es ilustrativo.
3. **Faltantes:** NULL nunca es 0. Un bloque o cierre con NULL no se evalúa. Las fichas sin ningún encaje completo quedan como **no evaluables**, con su motivo.
4. **Validación:** en cada ficha se mezclan las cuerdas (valor y color juntos, grupos fijos) 199 veces y se recalcula el score. Así salen p por ficha, q de Benjamini-Hochberg y un test global (cuántas fichas superan el percentil 90, en el orden real frente al mezclado).
5. **Top 5:** el mejor score por quipu, con p ≤ 0,05 y cobertura de valores ≥ 50 %.

## Resultados (semilla 2026, 199 permutaciones)
- **Control:** QU1001 contra sí mismo = 0,998.
- **Fichas:** 587 en total, 233 evaluables y 354 no evaluables (292 sin bloques completos y 62 con menos de 8 cuerdas).
- **Significancia:** 69 fichas con p ≤ 0,05 y 61 con q ≤ 0,10.
- **Test global:** 24 fichas superan el umbral con el orden real, contra 12,9 en promedio con las cuerdas mezcladas (**p = 0,005**). El orden real contiene más estructura "tipo Huánuco" que el azar.

| # | Quipu (ficha) | Score | p | Estructura encontrada |
|---|---|---|---|---|
| 1 | QU0055 (KH0056) | 0.819 | 0.005 | A 69 · B 94 · cierre 60/44 |
| 2 | QU0226 (KH0232) | 0.816 | 0.010 | A 86 · B 75 · cierre 32/33 |
| 3 | QU0298 (KH0311) | 0.807 | 0.015 | A 6 · B 6 · cierre 2/2 (valores pequeños, ver límites) |
| 4 | QU0458 (KH0473) | 0.799 | 0.005 | A 589 · B 491 · cierre 210/215 |
| 5 | QU0219 (KH0225) | 0.795 | 0.005 | A 30 · B 30 · cierre 11/12, series 1/9 alternadas |

Evidencia cuerda por cuerda y comparación del 5.º con el 6.º: `results/reporte.md`.

## Límites (decirlos en el pitch)
- Una coincidencia es **estructura compatible**, no una traducción.
- Los pesos (60/40) y las tolerancias se fijaron a priori con el modelo, no se ajustaron mirando el corpus. Aun así, son una elección del equipo.
- El encaje se busca sobre muchas posiciones posibles. El test de permutación compensa eso porque aplica **la misma búsqueda** a cada mezcla.
- Los candidatos con valores muy pequeños (QU0298) cumplen las proporciones, pero aportan poca evidencia numérica.
- El 60 % de las fichas no son evaluables con la regla estricta (NULL ≠ 0).
