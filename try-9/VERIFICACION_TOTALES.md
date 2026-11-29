# Verificación independiente del Módulo 2 (`totales.py`)

Supervisor: Claude (Sonnet 5.5), 28-nov. Implementó agy (Antigravity) en 2 rondas. Scripts de verificación propios fuera del repo (no versionados). `data/` no se tocó.

## Tabla de comprobaciones

| # | Comprobación | Resultado | Evidencia |
| --- | --- | --- | --- |
| 1 | Alcance de archivos (`git status`, mtimes) | OK | Solo `try-6/totales.py`, `out/totales/`, `TOTALES.md`, `logs/agy_*`. Nada en `data/`, `try-1..5`, `AGENTS.md`. `docs/lecturas.md` cambió a las 17:48 por otra vía (el log de agy no la edita). |
| 2 | Tiempos | OK | `--quick` 7–9 s (límite 2 min); completo 13,7–15,9 s (límite 15 min); `--no-knots-cero` 6–8 s. |
| 3 | Reproducibilidad | OK | `perfiles.csv` idéntico en 2 corridas completas (sha256 `2ebd4d36…`) e igual al de agy; los otros 9 CSV/MD también. `--no-knots-cero` suelto da lo mismo que el bloque nkc de la corrida completa. |
| 4 | Ejemplos de T* del SPEC | OK | 4.028→4.000 (d 0,695 %), 3.498→3.500, 800→800, 580→600 (3,45 %), 1.880→1.900 (1,06 %), 148→150 (1,35 %), 2.000→2.000, con mi código y con `calc_u_tstar_d` de agy. |
| 5 | Candidatos de N3c | OK | 400→{300,400,500}; 150→{150} inmóvil; 120→{90,100,…,150}; 68→51..85; 500 y 200 inmóviles. Idéntico a `get_n3c_bounds`. |
| 6 | T*, U y u₁ se recalculan en cada réplica | OK | `eval_ficha_numba` los recalcula (totales 3.700/4.200/4.300/4.500 dan u₁ 35/40/45/45). En mi nulo propio de QU1001 (20.000 réplicas) u₁ sale 40 (89 %), 45 (8 %) y 35 (3 %). |
| 7 | Estadísticos observados, 587 fichas | OK | Reimplementé G, R, S_G, S_R, T*, u₁, S_U y `discriminante` desde SQLite: 0 discrepancias con `perfiles.csv`. |
| 8 | p de N3c con nulo propio independiente | OK | QU1001: p_G 0,433 (agy 0,443), p_R 1,0, p_U 0,00005 (agy 0,001 = piso de B=999). 10 fichas del corpus: p_G, p_R, p_U coinciden con agy dentro del error de Monte Carlo (p. ej. QU0136 p_U 0,015 vs 0,016; QU0492 0,091 vs 0,071). |
| 9 | QU1001 con `model_group_spacing` | OK | G1 800, G2 700, G3 800, G4 580, G5 148 (G6 y G7 con 1 cuerda, fuera de G); total 4.028, T* 4.000, u₁ 40; 18 de 26 cuerdas son múltiplos de 40; 6 inmóviles; 21 tramos R con min d = 0. Igual que el informe. |
| 10 | NULL ≠ 0 | OK | Valor solo si `value_status='available'`; NULL = −1 (centinela) y los bloques con NULL se excluyen de G y R. Sin `fillna`/`nansum`/`or 0`. El 0 aparece solo bajo `--no-knots-cero`. 0 cuerdas `available` con valor 0 en el corpus. |
| 11 | Perfil fijado antes del ranking | OK | `run_corpus_analysis` evalúa QU1001 primero (rng propio). Pasa solo S_U (p_U 0,001); S_G (0,443) y S_R (1,0) no. El ranking usa solo S_U. QU1001 no está en `perfiles.csv`. |
| 12 | Calibración y contraste N2 | OK | `calibracion.csv`: 200 réplicas nulas como pseudo-observadas, tasa p ≤ 0,05 entre 0 % y 4,1 % (conservadora: estadísticos discretos). `global.csv` trae N3c y N2 para los 3 tests (y variantes exactas e informativas). |
| 13 | Cifras de `TOTALES.md` frente a CSV | OK tras ronda 2 | Perfil, tests globales, calibración, top 10, sensibilidad, UR068 (A 1.430, B 1.447, C 621, juegos 1/5/10/50/555, intro 3) y Santa coinciden con los CSV y con SQLite. Ver problema 1. |
| 14 | Informe: ≤ 200 líneas, español, sin "traducción" | OK | 144 líneas; dice lo no evaluable (241 fichas sin G, 417 sin R, 282 poco informativas; 3 de 6 de Santa sin bloques); "traducción" solo en negativo. |

## Problemas encontrados

1. **Ronda 1, corregido en ronda 2.** La comparación con try-3/4/5 (§8, §9.3) traía cifras que no estaban en `perfiles.csv` (p. ej. QU0051 con T = 1.077 y rango 58, cuando el CSV dice 1.706 y rango 125; QU0329 con T = 749, cuando suma 288 y no es evaluable; QU0485 y QU0501 con u₁ trivial, cuando son 8 y 40). Ahora sale de `out/totales/comparacion_otros_intentos.csv`, generado por el script; comprobé los tramos y los u₁ con mi código.
2. **Ronda 1, corregido.** La calibración decía que la tasa era "exactamente igual" al 3/137 del corpus; era falso. Ahora dice que va de 0 % a 4,1 % y que es conservadora, "probablemente" por la discretización.
3. **Ronda 1, corregido.** Santa: la frase "ninguno muestra la firma" ahora aclara que solo QU0314 tiene un tramo R evaluable.

## Problemas abiertos (no son errores de código)

- p_U de QU1001 sale 0,001 porque B = 999; con 20.000 réplicas propias es ~5·10⁻⁵. Es un piso, no un valor exacto.
- Con el perfil `['S_U']`, la sensibilidad a δ no puede cambiar el top 10 (S_U no depende de δ): el 10/10 es trivial. Solo la ventana (±20 %: 8/10) y `--no-knots-cero` (6/10) lo mueven.
- S_U se evalúa aunque T* sea poco redondo: QU0007 y QU0516 (puestos 2 y 3) tienen d = 5,4 % y 5,6 % y u₁ = 8 y 6. Cumple el SPEC, pero no son "asignaciones decimales".
- Un 0 conocido contaría como múltiplo de u₁; no afecta al corpus (no hay ceros `available`).
- Ninguna ficha sobrevive a BH (q_U = 1,0). El mínimo es QU0136 con p_U = 0,016. En el test global, 3 de 150 fichas con p_U ≤ 0,05 es lo esperado por azar (3,5).
- Figura `perfil_qu1001.png`: la leyenda tapa un poco las barras. Es solo estética.
