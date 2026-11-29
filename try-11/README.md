# try-11 · El orden como evidencia

**Pregunta principal 3, secundaria 1.** Los grupos vecinos de igual tamaño y las proporciones entre grupos y entre cuerdas se repiten más de lo esperado al permutar su orden. En cambio, el orden de tamaños de las seis categorías de Huánuco queda cerca del azar. Las sumas muestran una señal en la dirección canónica, concentrada en zonas delimitadas por espacio y sensible a cómo se miden los huecos y se tratan las cuerdas dañadas. El resultado describe **estructura compatible**. [SPEC](SPEC.md) · [Respuestas de mentoría](../docs/fuentes/mentoria.md)

## Reproducción y corpus

Desde la raíz, con los datos locales de Open Quipu Large y Huánuco:

```bash
.venv/bin/python try-11/orden.py --quick
.venv/bin/python try-11/orden.py
```

Se analizaron **587 fichas**, con 37.526 colgantes de nivel 1 en 6.560 grupos. Cada ficha se identifica por `quipu_id` y `record_index`. El orden es `recorded_order, cord_id`, y un grupo es una secuencia contigua del mismo `okr_group_id`. QU1001 se limita a las cuerdas 1–21, grupos G1–G4. G5, el cierre 500/500 y las subsidiarias quedan fuera. Los nueve controles arqueológicos están marcados y participan en el corpus. [Datos](../docs/datos.md) · [Modelo](../docs/huanuco.md)

Semilla 2026 con `numpy.random.default_rng`. Las categorías usan siempre 720 permutaciones exactas. La corrida rápida usa 199 permutaciones de grupos y cuerdas y escribe en `out/quick/`. La completa usa 9.999 por ficha y escribe en `out/`. Tiempos observados de **3,84 s** y **12,69 s**, respectivamente, con pico de **258,1 MiB** en la completa. Las permutaciones tomaron 10,29 s de la corrida completa.

### Huecos y valores

- **Hueco principal.** Se resta `END_POSITION` del grupo a `START_POSITION` del siguiente en `okr_cord_cluster` de nivel 1, siguiendo el ordinal físico y conservando las fronteras del orden registrado. Una distancia negativa, mayor que 100 cm o sin sus posiciones necesarias queda vacía. Se usa esa medida en 578 fichas OKR. En las 9 fichas `as1_as9:` se usa `SPACING`. En total hay 5.929 de 5.973 fronteras con hueco disponible. La sensibilidad usa `group_spacing_cm` tal cual, que a veces mide el ancho del grupo. QU1001 usa el espaciado ilustrativo de la reconstrucción. [Huecos por ficha](out/macro.csv)
- **R0** usa solo valores `available`. **R1** convierte cualquier `no_knots` en cero. **R2**, principal, convierte `no_knots` en cero solo si la terminación original es K, U o D. **R3** aplica R2 y deja como faltante cualquier cuerda B o R, incluidos valores registrados. `invalid_contribution` y `omitted_knots` quedan vacíos con las cuatro reglas. `frac_rotas` cuenta B sobre las cuerdas con terminación registrada y queda vacía si falta ese denominador. Una B puede haber perdido la parte inferior donde se anotan las unidades. [Ceros por región](out/cero_resumen.csv) · [Integridad por ficha](out/grupos_orden.csv)

## Respuesta del mentor → cómo se operacionalizó → resultado

| Respuesta del mentor | Cómo se operacionalizó | Resultado |
| --- | --- | --- |
| M1 · Comparar categorías y macrocategorías | Seis unidades y dos partes en el hueco mayor | 120 zonas. Balance ≥ 0,8 en 23 fichas frente a 20,64 esperadas |
| M2 · Grupos por espacio o color | V1–V4 de `comun.zonas`, con huecos medidos para V2 | V2 aporta 63 zonas con hueco medido y 69 con `SPACING` |
| M3, M4, M12 · Priorizar orden y usar el modelo básico | Referencia G1–G4 y detección sin condición de cierre | QU1001 recupera la zona 7–21 |
| M5, M6 · Priorizar orden, en especial el mayor | Barajar grupos completos y, por separado, cuerdas dentro de su grupo | La forma de grupos da el mayor z. Para proporciones, el z es mayor entre cuerdas |
| M7 · Leer desde la izquierda | Orden registrado y `cord_id` para desempatar. Referencias invertidas como control negativo | En R2 hay 5 zonas de sumas canónicas y 1 invertida con p local ≤ 0,05 |
| M8, M9 · Los pares y el tamaño dependen del contexto | Pares como estadísticos. Sin filtro por número de cuerdas | Las cinco primeras fichas destacan por reiteración de tamaños de grupo |
| M10 · Una cuerda entera sin nudos vale cero | Terminación K, U o D comprobada. R0 y R1 cotejadas con Puruchuco | R2 recupera 4 posiciones exactas frente a R0 y evita los 2 errores introducidos por R1 |
| M11 · Procedencia como contexto | Región de `comun.region`, sin filtro geográfico | Resultados por región con 218 fichas de procedencia desconocida |
| M13 · Colores locales y orden estándar | Color como frontera y reasignación a la paleta de cada anfitriona | Potencia de tamaños de 200/200 en las tres escalas. Señuelo 9/200 |

## Puruchuco valida el cero verificado

Se cotejaron las 20 posiciones de A + B + C de UR068 con otras 20 de UR067 y 20 de UR066, para 40 comparaciones por regla. La cercanía admite una diferencia de hasta el mayor entre 1 y el 0,2 % de A + B + C. Las pequeñas discrepancias publicadas 2.904/2.908 y 161/162 aparecen en la tabla por posición.

| Regla | Iguales | Cercanas | Distintas | No evaluables |
| --- | ---: | ---: | ---: | ---: |
| R0 | 24 | 3 | 0 | 13 |
| R1 | 34 | 3 | 2 | 1 |
| R2 | 28 | 3 | 0 | 9 |

R1 asigna 0 a QU0291 #28, con suma de origen 5, y a QU0290 #31, con suma de origen 162 y valor 161 en la ficha paralela. Las dos cuerdas son B y quedan como NULL bajo R2. QU0291 #13 sigue faltante por contribución inválida. En todo el corpus, R2 verifica **7.962 ceros** y da al menos una suma de grupo nueva a **309 fichas**, 1.898 grupos en total. [Control publicado](../docs/lecturas.md#3-urton-y-brezine-2005-2007-la-jerarquía-de-puruchuco) · [Cotejo por posición](out/cero_puruchuco.csv) · [Figura](out/fig_cero.png)

## Orden de las seis categorías

Se reutilizan V1 (2 + 4 tramos), V2 (huecos externos mayores que internos), V3 (alternancia) y V4 (serie). Las variantes que encuentran las mismas seis partes comparten una fila. Se toman sus tamaños y sumas completas y se comparan las proporciones con las dos referencias de la SPEC, la reconstrucción y el documento de 1549 sin oro ni plata. El estadístico toma la mayor similitud de las dos referencias en cada permutación. La PMF de cada zona guarda pares `[S, frecuencia]` sobre 720 permutaciones, incluida la identidad. Los esperados suman las probabilidades discretas de alcanzar cada umbral, con cola Poisson-binomial por variante, región y regla. [Zonas y PMF](out/zonas_orden.csv) · [Global](out/orden_global.csv)

**QU1001.** V1 y V3 recuperan 7–21, con tamaños 4–2–1–4–1–3 y sumas 360–440–240–180–40–120. En el orden canónico, p de tamaños = 4/720 por los empates y p de sumas = 1/720. Con el orden invertido dan 0,756 y 1, respectivamente. Su balance en el hueco mayor es 1.380/1.500 = 0,92. [Controles](out/controles.csv)

| R2, hueco principal | α | Zonas evaluables | Esperados por sentido | Canónico (global p) | Invertido (global p) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Tamaños | 0,05 | 120 | 2,04 | 2 (0,612) | 3 (0,336) |
| Tamaños | 0,01 | 120 | 0,04 | 0 (1) | 0 (1) |
| Sumas | 0,05 | 50 | 2,04 | 5 (0,0524) | 1 (0,877) |
| Sumas | 0,01 | 50 | 0,21 | 2 (0,0181) | 0 (1) |

En V2, a α = 0,05, las sumas canónicas dan 4/22 frente a 0,90 esperadas (p = 0,0109). Con `SPACING` hay 6/51 aciertos canónicos en el conjunto de variantes (p = 0,0206). Con huecos medidos, las sumas canónicas a ese umbral dan p = 0,0289 con R0, 0,1409 con R1 y 0,0978 con R3. Las colas globales se calculan por sentido y son marginales. Las zonas de una ficha pueden solaparse, y los estratos, umbrales y sensibilidades se leen como contrastes nominales. [Global](out/orden_global.csv) · [Figura](out/fig_orden.png)

**Potencia.** Se eligieron 200 fichas reales con al menos una frontera interna y dos colores conocidos. En una frontera elegida al azar se insertaron dos grupos con 2 + 4 unidades. El hueco original se repartió a ambos lados y el hueco interno es el ilustrativo de QU1001. En cada colgante insertada se aplicó ±10 % con probabilidad 0,20 y NULL con probabilidad 0,10, de forma independiente. Se conservaron los mismos sorteos para las tres escalas y para el señuelo. El señuelo baraja las seis unidades y reasigna los dos colores por posición para mantener el formato de seis tramos en ambos casos.

| Escalas ×1, ×0,1 y ×5, cada una | Zona detectada | p_tam ≤ 0,05 | Sumas evaluables | p_sum ≤ 0,05 entre evaluables |
| --- | ---: | ---: | ---: | ---: |
| Canónico | 200/200 | 200/200 | 48/200 | 48/48 |
| Señuelo | 200/200 | 9/200 | 48/200 | 2/48 |

El señuelo observa 9 aciertos de tamaño y 2 de suma frente a 8,89 y 2,35 esperados por el nulo exacto. El 100 % de potencia de sumas es condicional a las 48 zonas completas, un 24 % de las inserciones. El ensayo evalúa la recuperación de un bloque intacto en su estructura de color y grupos, con ruido en los valores. [Potencia por escala y anfitriona](out/potencia.csv)

## Orden mayor y menor

En el orden mayor se permutan grupos conservando tamaños, colgantes y faltantes. `E_prop` cuenta grupos vecinos con suma ≥ 10 en razón 1:1, 2:1 o 10:1. `E_total` cuenta una vez cada grupo que iguala la suma de 2–6 grupos contiguos anteriores o posteriores, con tolerancia del mayor entre 1 y 1 % del total. `E_forma` cuenta pares vecinos del mismo tamaño con al menos dos cuerdas por grupo. En el orden menor, `e_prop` usa las mismas razones y umbral entre cuerdas vecinas y permuta las cuerdas dentro de cada grupo. Los faltantes se mueven con su grupo o cuerda.

Una ficha es evaluable si en algún orden puede formarse un par o una ventana con suficientes datos para ese estadístico. Las columnas `n_E_prop`, `n_E_total`, `n_E_forma` y `n_e_prop` cuentan las oportunidades en el orden observado. El p de cada ficha incluye la identidad y BH se aplica por regla y estadístico. La suma global usa la misma réplica de cada ficha. La calibración de fichas con p ≤ 0,05 usa las colas de 10.000 realizaciones intercambiables por ficha, observación incluida. Los z se estandarizan contra su propio nulo y los denominadores dependen de los datos disponibles para cada estadístico. [Resultados por ficha](out/grupos_orden.csv) · [Global](out/orden_mayor_menor.csv)

| R2 | Fichas evaluables | Observado | Esperado | z | p global | Fichas con p ≤ 0,05 (esperadas) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `E_prop` | 373 | 120 | 64,56 | 8,62 | 0,0001 | 10 (1,10) |
| `E_total` | 353 | 557 | 529,53 | 1,60 | 0,0556 | 9 (3,81) |
| `E_forma` | 478 | 1.989 | 1.692,45 | 14,30 | 0,0001 | 53 (4,54) |
| `e_prop` | 456 | 994 | 806,94 | 10,58 | 0,0001 | 20 (4,38) |

La **forma del orden mayor** tiene el mayor exceso estandarizado del corpus. En proporciones, el **orden menor** tiene mayor z que su equivalente entre grupos, tanto en R2 (10,58 y 8,62) como en R3 (9,42 y 9,29). El patrón varía por región.

| Región | z `E_prop` | z `E_total` | z `E_forma` | z `e_prop` |
| --- | ---: | ---: | ---: | ---: |
| Costa | 7,20 | −1,10 | 6,06 | 9,36 |
| Desconocida | 4,64 | 1,80 | 9,88 | 4,35 |
| Otra (3 fichas) | 0,65 | 3,64 | −0,65 | 1,41 |
| Sierra | 0,81 | 1,81 | 0,99 | 0,69 |
| Valle medio (Cañete) | 1,69 | 1,79 | 11,99 | 2,83 |

**Controles.** QU0131 recupera G1 = G2 + G3 + G4 con 146.087 frente a 146.088. Su p = 0,496 es coherente con que G1 puede ir en cualquiera de los dos extremos en cuatro grupos. Este detector opera sobre totales de grupo y try-10 coteja la suma publicada posición por posición. QU0048 da 5 pares de igual tamaño (p = 0,093) y 0 totales. QU0287 tiene 2 pares de igual tamaño (p = 0,560) y V2 delimita zonas de seis grupos, con límites distintos de las seis columnas publicadas. QU0292 da 13 pares de igual tamaño (p = 0,331) y 1 total cercano (p = 0,263). QU1001 da cero en los tres estadísticos mayores y 12 pares en el menor (p = 0,0368). [Controles completos](out/controles.csv) · [Urton 2025](../docs/lecturas.md#8-urton-2025-y-sus-dos-artículos-qué-aportan-al-reto-29-nov) · [try-10](../try-10/README.md) · [Figura](out/fig_mayor_menor.png)

**Macrocategorías.** Se exige un hueco mayor único con todas las distancias entre grupos conocidas y ambos lados completos. En R2, 23 de 131 fichas evaluables tienen balance ≥ 0,8 frente a 20,64 si todas sus fronteras fueran equiprobables. El balance aporta contexto y queda fuera del ranking. [Macro](out/macro.csv)

## Candidatos y sensibilidad a roturas

El ranking combina por Fisher el mínimo p canónico de categorías multiplicado por el número de zonas y el mínimo p de orden mayor multiplicado por tres. Ambos se topan en 1. Se usa cada componente disponible, con `n_pruebas` en el CSV y BH entre fichas por regla y fuente de hueco. `robusto_R0` y `robusto_R3` exigen q ≤ 0,05 en la regla de la fila y en la comparación. Fisher se usa como resumen de cribado. Las dos pruebas pueden depender entre sí y el factor por zonas es el fijado en la SPEC.

| Puesto R2 | Ficha | p Fisher | q | Fracción rota | Puesto R3 |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | QU0008 | 0,0003 | 0,0273 | Sin terminación | 1 |
| 2 | QU0094 | 0,0003 | 0,0273 | 17,5 % | 2 |
| 3 | QU0132 | 0,0003 | 0,0273 | 0,4 % | 3 |
| 4 | QU0267 | 0,0003 | 0,0273 | 38,3 % | 4 |
| 5 | QU0496 | 0,0003 | 0,0273 | 27,2 % | 5 |

Las cinco empatan y se ordenan por ID. Las cinco tienen un solo componente evaluado, con `E_forma` p = 0,0001 y sin zona de seis unidades. En total, 12 fichas pasan q ≤ 0,05 en R2, 10 pasan también en R0 y las 12 pasan en R3. De las 56 fichas con mayoría de cuerdas B, 46 entran al ranking en cada una de R2 y R3, y ninguna alcanza q ≤ 0,05 con R2 o R3. QU0491 (163/289 B) pasa en R1 (q = 0,0479) y queda en q = 0,0558 en R2 y 0,0591 en R3. QU0498 (78/101 B) da q = 0,0558 en R2 y 0,0596 en R3. QU0136 (19/23 B) ocupa los puestos 120 y 107 en R2 y R3, con q = 1 en ambos. Los diagramas muestran las seis partes cuando hay zona y las fronteras y sumas de los grupos en los demás casos. [Ranking](out/ranking.csv) · [Diagramas de las diez primeras](out/diagramas.txt)

## Cobertura y límites

- Con hueco principal, 493 de 587 fichas quedaron sin zona detectada. De 120 zonas detectadas, 70 quedaron sin comparación de sumas en R2 por datos incompletos o suma nula. R3 deja 27 zonas con sumas comparables.
- El hueco mayor y el balance se evaluaron en 131 fichas con R2. Las demás tenían faltantes de distancia o de valor, empate de huecos, total nulo o carecían de fronteras entre grupos.
- La ordenación física se aproxima por registro y posiciones OKR. Quedan fuera los casos de orientación dudosa que requieren revisar anclajes. El ensayo tampoco distingue cantidades de identificadores ni asigna nombres históricos a las seis unidades.
- Se verificaron por enumeración independiente las colas de permutación, la Poisson-binomial y los cuatro conteos de orden en casos pequeños. OpenAI Codex se usó para implementar y verificar el código y para redactar este informe a partir de las salidas.
