# try-5-m · Formas C (Pareto) y D (evidencia contra el azar) — SPEC

> Continúa la línea del compañero (try-1-m → try-2-m → try-3-m → try-4-m). try-4-m hizo las formas
> **A** (embudo posición > valor > color) y **B** (tipo de cuenta primero): con filtros duros, **ninguna
> ficha supera todos los pasos** (`try-4-m/out/embudo.csv`). try-5-m hace las formas **C** y **D**, que no
> descartan por un solo paso, y una **comparación de las 4 formas** con los mismos controles.

Lee antes: `AGENTS.md` (reglas de datos y «Errores ya corregidos»), `try-1-m/README.md`, `try-2-m/README.md`,
`try-3-m/README.md`, `try-4-m/embudo.py` (docstring y `BASE`), `docs/fuentes/mentoria.md` (si existe) y
**`try-5-m/comun.py`**, que ya tiene casi todo (carga, zonas V1–V4, pruebas analíticas, Fisher, Stouffer, BH, dibujo).

## 0. Reglas
- Escribe **solo** en `try-5-m/` (`formas.py`, `out/`, `README.md`, y puedes corregir `comun.py` si encuentras un
  error; dilo en el README). No toques nada fuera de `try-5-m/`. No hagas commits. Sin red.
- `.venv/bin/python try-5-m/formas.py` desde la raíz, **≤ 5 min**. Semilla 2026 si algo es aleatorio (no debería).
- **NULL ≠ 0** en el análisis principal (la línea -m lo usa). **Sensibilidad `--cero-verificado`** (ver §4).
- QU1001 = referencia depurada G1–G4 (`comun.cargar_huanuco`), nunca compite. El cierre 500/500 no entra en nada.
- No copies a mano resultados de otros intentos: léelos de sus CSV (`try-4-m/out/*.csv`).
- Informe `try-5-m/README.md` en español, ≤ 220 líneas, con el estilo de los README de try-1-m…try-3-m
  (tabla «Nodo | A favor | En contra o límite | Decisión» con la **fuente** de cada criterio, rutas a
  `docs/fuentes/...` y `docs/lecturas.md`; las citas de libros van como «Autor año, p. X → docs/lecturas.md §N»;
  **no** enlaces a `../../../books/...`). Siempre: qué se evaluó, qué coincidió y **qué no se pudo evaluar**.
  «Estructura compatible», nunca «traducción».

## 1. Universo
Todas las zonas de 6 unidades de `comun.zonas(f)` para las 587 fichas (sin QU1001) + QU1001 depurado
(debe salir su zona G3+G4, cuerdas 7–21, por V1 y V3). Marca `control=True` en QU0287, QU0297, QU0288,
QU0292, QU0290, QU0291, QU0131, QU0067 (no se excluyen). Columna `duplicado` y `tamaños_iguales` como en try-1-m.

## 2. Criterios por zona (todos con su p analítico **dado la propia ficha**, sin barajar)
Usa las funciones de `comun.py`:
1. **forma** (`comun.forma`): similitud de tamaños con 4-2-1-4-1-3 / 2-2-1-4-1-3. Descriptivo.
2. **composición** (`prueba_composicion`): pares vecinos iguales, 2:1, 10:1; p exacto por programación dinámica.
3. **color** (`prueba_color`): alternancia de 2 colores; p exacto dadas las frecuencias de color de la ficha.
4. **espacio** (`prueba_espacio`): rango del hueco previo (frontera estatal/local).
5. **NUEVO · orden mayor** (`prueba_orden`, escríbela en `formas.py`). Respuesta del mentor: «el orden mayor es
   más determinante» y «lo que determina la función es el orden» (`docs/fuentes/mentoria.md`). Prueba
   **exacta** que permuta el orden de las 6 unidades completas (cada unidad conserva su contenido): enumera las
   720 permutaciones.
   - `orden_p_tam`: estadístico = máx. sobre las dos referencias de `sim(tamaños, ref)` (`comun.forma`).
     p = #{perm con S ≥ S_real} / 720 (incluye la identidad).
   - `orden_p_sum`: igual con las sumas de las unidades frente a 360:440:240:180:40:120 y
     180:440:240:180:40:120 (`try-3-m/filtro_final.py`, `SUM_REF`); **no evaluable** si alguna unidad tiene un
     NULL (NULL ≠ 0) o la suma es 0.
   - Para QU1001 (zona 7–21) los dos p deben ser pequeños (≈ 1/720 salvo empates): repórtalo.
6. **tipo de cuenta** (`prueba_unidad` sobre la ficha): **calificador, no criterio** (el mentor dijo que «los
   bloques iguales o desiguales no determinan la función»; try-3-m ya lo dejaba como calificador). Solo columna.

## 3. Las dos formas
### Forma C · Pareto (sin pesos)
- Objetivos (más es mejor): `forma`, `-log10(comp_midp)`, `-log10(color_midp)`, `-log10(esp_midp)`,
  `-log10(orden_midp)` donde `orden_midp` = mid-p del mejor de tam/sum (Bonferroni ×2 si se evalúan los dos).
- Un criterio no evaluable vale −∞ en la dominancia **y** se reporta `n_criterios_evaluados`.
- Ordenación no dominada (frentes 1, 2, 3…) entre todas las zonas del corpus + QU1001 (QU1001 entra para
  ubicarlo, no compite). Ranking de fichas por su mejor zona: frente, luego `n_criterios_evaluados`, luego suma
  de −log10. Reporta en qué frente cae QU1001 y QU0287.
- Sensibilidad: el frente 1 sin `forma` (solo pruebas con azar) y sin `espacio` (cm poco fiables).
### Forma D · evidencia contra el azar
- p de la zona = **Fisher** sobre los mid-p de los criterios con azar evaluados (composición, color, espacio,
  orden); exige ≥ 3 evaluados (si no, no evaluable). Stouffer como sensibilidad.
- p de la ficha = min p de sus zonas × n.º de zonas (Bonferroni, tope 1). **BH entre fichas** → q.
- **Cifras de azar** (la pregunta del compañero: «¿es válido incluir porcentajes al azar?»): para cada criterio,
  observados con p ≤ 0,05 frente a los **esperados** = Σ P_nulo(p ≤ 0,05) por zona (con la pmf exacta, no 0,05·n,
  porque son discretos), y p binomial/Poisson-binomial global. Lo mismo para p_zona ≤ 0,01 y q ≤ 0,10.
- **Calibración**: el mismo cálculo sobre la Forma D con QU1001 insertado como zona (potencia mínima: ¿QU1001
  sale con q ≤ 0,10 si compitiera?) y sobre los controles.

## 4. Sensibilidad `--cero-verificado` (nueva regla del equipo, 29-nov)
El mentor respondió «sin nudos = 0». En Puruchuco los dos casos donde `no_knots` escondía un valor perdido
(QU0291 #28 y QU0290 #31, `docs/lecturas.md` §3) son cuerdas **rotas** (terminación `B`, 6 y 3,5 cm).
Regla: `value_status='no_knots'` **y** terminación en {K, U, D} → 0; si es B, R, vacía o desconocida → NULL.
La terminación está en `data/large/quipus.sqlite`, tabla `okr_cord` (`TERMINATION`), unión:
`okr_cord.CORD_ID = CAST(substr(cord.cord_id, instr(cord.cord_id,'cord:')+5) AS INT)` solo para
`cord.cord_id LIKE 'okr:%'` (las `as1_as9:` no tienen terminación → siguen NULL). Corre las formas C y D también
con esta regla y reporta qué cambia (n.º de zonas evaluables, top 10, cifras de azar).

## 5. Comparación de las 4 formas (sección final del README y `out/comparacion_formas.csv`)
Para A y B lee `try-4-m/out/embudo.csv`, `candidatos_A.csv`, `candidatos_B.csv`. Para cada forma:
n.º de fichas finales, ¿pasa QU1001?, ¿sale QU0287 (control del formato)?, ¿usa cifra de azar?, ¿depende de
parámetros sin fuente? (lista), estabilidad (top 5 bajo `--cero-verificado` y sin `espacio`), y coherencia con
las respuestas del mentor (orden mayor, tipo de cuenta no determina la función, color local, grupos por espacio
o por color). Termina con un **veredicto** razonado: qué forma recomienda la línea -m y por qué.

## 6. Salidas en `try-5-m/out/`
`zonas.csv` (una fila por zona con todos los criterios, p, mid-p, pmin, n_criterios_evaluados, frente_C, p_D,
q_D, region, control, duplicado, tamaños_iguales, valores con `·` y `?`), `ranking_C.csv`, `ranking_D.csv`,
`azar.csv` (observado vs esperado por criterio), `controles.csv`, `comparacion_formas.csv`, `sensibilidad.csv`,
`diagramas.txt` (top 5 de C y de D + QU1001 con `comun.diagrama`), `formas.png` (dos paneles: frente de Pareto en
2D —composición vs orden— con QU1001 marcado; y observados vs esperados por criterio).

Termina con un resumen corto en consola: tiempos, QU1001 (frente y p_D), top 5 de C y D, cifras de azar y
veredicto.
