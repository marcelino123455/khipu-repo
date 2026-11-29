# Bloques paralelos en Open Quipu

Corrida completa con 200 réplicas N1v, semilla 2026. Tiempo medido por el script: **469.22 s**. Comando `.venv/bin/python try-9/bloques.py --no-knots-cero`. La bandera solo añade los diagnósticos de sensibilidad de P5–P7. Los CSV de hits son idénticos sin ella: el supervisor lo comprobó por hash con R = 20, y otra vez se comprobó con R = 200 (también el 28-nov, al regenerar este informe). [CSV y figuras](out/bloques/) · [Controles detallados](out/bloques/controles.md)
Prueba previa con `.venv/bin/python try-9/bloques.py --quick`: 14.33 s, 3 réplicas.

## Qué se evaluó

Open Quipu Medium, commit `00f56d77`: 587 fichas QU+KH y 37526 cuerdas de nivel 1. Quedaron 12724 valores NULL, 103 cuerdas sin grupo conocido y 1117 sin color. Se conservaron el orden y las máscaras de datos ausentes.
Geometría y color habilitaron 14010 particiones R-SUMA, 148199 bloques fuente R-DUP y 1960211 pares R-PROP; 63 fichas quedaron sin fuente para los tres tipos. Una ficha sin fuente aún puede ofrecer ventanas objetivo para otras fichas. Las ventanas siguen el orden de las filas; los ordinales del catálogo pueden saltar o repetirse.
QU1001 se corrió aparte con los grupos de `model_group_spacing`: 0 particiones R-SUMA, 0 pares R-PROP tras los filtros de geometría y color. Hits propios: 0 R-SUMA, 0 R-PROP. R-DUP requiere otra ficha.
R-SUMA y R-DUP exigen dos semillas exactas de valor ≥10; se acepta cercanía del 1 % desde 20. R-SUMA exige dos aportes no cero en tres posiciones coincidentes. La media cromática de R-SUMA requiere posiciones comparables en cada par de bloques.
R-DUP une ventanas solapadas del mismo par y desplazamiento, vuelve a comprobar los umbrales y retiene el mejor I por par de fichas. Si la unión pierde densidad se conservan las ventanas válidas para elegir el mejor I. El par se orienta por orden QU+KH. La asignación uno a uno de colores maximiza el conteo de posiciones concordantes.
R-PROP usa la mediana de B/A sobre pares positivos. La regla del 80 % usa posiciones con al menos un valor ≥10 y exige cuatro concordancias con ambos valores ≥10. En sus CSV, IG indica B=cA, CE el redondeo admisible y DI el resto de pares positivos. I pondera por el valor observado en B, como valor objetivo de cada concordancia.
I da más peso a los valores objetivo raros en Medium y resta 1 por discrepancia. N1v conserva los grupos, los colores, los NULL y el multiconjunto de valores de cada ficha. El p de conteos usa el total de hits por tipo; p_hit usa el mayor I de cada tipo en cada réplica.

## Controles

| Control | Estado | Resultado |
| --- | --- | --- |
| P1 → QU0291 | Pasa | QU0292/1 14–33 + 34–53 + 54–73 → QU0291/1 13–32. Puesto #3, I=29.383, p_hit=0.0050. IG/CE/DI/NULL = 11/2/0/7. Esperado 11/2/0/7. |
| P1 → QU0290 | Pasa | QU0292/1 14–33 + 34–53 + 54–73 → QU0290/1 13–32. Puesto #4, I=29.165, p_hit=0.0050. IG/CE/DI/NULL = 13/1/0/6. Esperado 13/1/0/6. |
| P2 | Pasa | QU0290/1 1–32 → QU0291/1 1–32. Puesto #6, I=30.139, p_hit=0.0448. IG/CE/DI/NULL = 16/0/0/16. Color 31.2% → 65.6% (32 comparables; AB→MB AB:W→KB:W KB→GG KB:MB→GG:AB MB→AB W→W). |
| P3 | Sin hit | QU0287 y QU0297: sin R-DUP. UR073 está roto; la búsqueda conserva el orden sin introducir huecos. |
| P4 | Hallado | QU0288/1 1–37 → QU0292/1 1–37. Puesto #7, I=25.090, p_hit=0.1791. IG/CE/DI/NULL = 16/1/2/18. Color 56.8% → 78.4% (37 comparables; AB→AB CB:W→KB:W GG→GG W→W). |
| P5 | Parcial por NULL | IG/CE/DI/NULL = 3/1/1/15 en 20 casillas. Sensibilidad 14/1/5/0. |
| P6 | Parcial por NULL | Columna f, por juego NULL NULL NULL NULL, por color NULL NULL NULL NULL. En sensibilidad f recupera 225 6 2 0. |
| P7 | Parcial por NULL | A+B+C principal NULL, con sensibilidad 3498 frente a 3498 publicado. |

[Alineamiento de los dos objetivos de P1](out/bloques/alineamiento_p1.png)

### P5 · UR063 → UR068-B por casillas

Cada juego empieza en W y se alinea desde abajo. Orden de casillas W / MB o AB / GG / jaspeado. Cuerdas con color sin casilla: 0. Las casillas estructuralmente ausentes aportan cero cuerdas al cálculo; cualquier cuerda asignada con valor NULL deja su suma desconocida. B se lee en el orden de sus 20 posiciones.

| Juego | Suma fuentes | UR068-B | Clasificación | Aportes registrados |
| --- | --- | --- | --- | --- |
| 1 | NULL NULL NULL NULL | 2 NULL 1 NULL | NULL NULL NULL NULL | 5 5 5 4 |
| 2 | NULL NULL NULL NULL | 8 1 1 NULL | NULL NULL NULL NULL | 6 6 6 6 |
| 3 | 8 NULL NULL NULL | 8 1 3 1 | IG NULL NULL NULL | 6 6 6 6 |
| 4 | 57 NULL NULL NULL | 57 5 6 2 | IG NULL NULL NULL | 6 5 6 6 |
| 5 | 1247 46 NULL 6 | 1236 46 59 10 | CE IG NULL DI | 6 6 6 3 |

Sumas discrepantes citadas en la especificación (sin casilla asignada en el resumen): 9, 6, 2, 4, 1, 1247, 44 y 6.

### P6 · UR063, control interno por columna

Las clases cromáticas son las cuatro casillas de P5. La última columna cuenta igualdades entre sumas conocidas, con multiplicidad.

| Col. | Cuerdas | Sumas por juego | Sumas por clase | Sumas iguales |
| --- | --- | --- | --- | --- |
| a | 1–20 | NULL NULL NULL NULL 149 | NULL NULL NULL NULL | — |
| b | 21–38 | NULL NULL NULL 14 248 | NULL NULL NULL NULL | — |
| c | 39–56 | NULL NULL NULL NULL 157 | NULL NULL NULL NULL | — |
| d | 57–76 | NULL NULL NULL NULL 385 | 385 NULL NULL NULL | 385 |
| e | 77–96 | NULL NULL NULL NULL 179 | NULL NULL NULL NULL | — |
| f | 97–111 | NULL NULL NULL NULL | NULL NULL NULL NULL | — |

### P7 · UR068, totales y juegos de C

El total publicado cubre A+B+C (14–73); las cuerdas introductorias quedan fuera de P7. La columna de sensibilidad aplica `--no-knots-cero` solo a este diagnóstico. En Puruchuco, ese supuesto falla en dos de las cuatro posiciones contrastables.

| Tramo | Cuerdas | Principal | NULL | Sensibilidad | Publicado | Diferencia |
| --- | --- | --- | --- | --- | --- | --- |
| A+B+C | 14–73 | NULL | 12 | 3498 | 3498 | 0 |
| A | 14–33 | NULL | 4 | 1430 | 1430 | 0 |
| B | 34–53 | NULL | 3 | 1447 | 1447 | 0 |
| C | 54–73 | NULL | 5 | 621 | 621 | 0 |
| C, juego 1 | 54–57 | NULL | 3 | 1 | 1 | 0 |
| C, juego 2 | 58–61 | NULL | 1 | 5 | 5 | 0 |
| C, juego 3 | 62–65 | NULL | 1 | 10 | 10 | 0 |
| C, juego 4 | 66–69 | 50 | 0 | 50 | 50 | 0 |
| C, juego 5 | 70–73 | 555 | 0 | 555 | 555 | 0 |

### Sensibilidad adicional `--no-knots-cero` para P5 y P6

| Juego P5 | Suma fuentes | UR068-B | Clasificación | Aportes |
| --- | --- | --- | --- | --- |
| 1 | 2 0 1 0 | 2 0 1 0 | IG IG IG IG | 5 5 5 4 |
| 2 | 9 1 1 0 | 8 1 1 0 | DI IG IG IG | 6 6 6 6 |
| 3 | 8 2 3 1 | 8 1 3 1 | IG DI IG IG | 6 6 6 6 |
| 4 | 57 5 4 2 | 57 5 6 2 | IG IG DI IG | 6 5 6 6 |
| 5 | 1247 46 44 6 | 1236 46 59 10 | CE IG DI DI | 6 6 6 3 |

| Col. P6 | Cuerdas | Sumas por juego | Sumas por clase | Sumas iguales |
| --- | --- | --- | --- | --- |
| a | 1–20 | 1 2 2 11 149 | 139 13 11 2 | 11 2 |
| b | 21–38 | 0 1 3 14 248 | 244 6 15 1 | 1 |
| c | 39–56 | 0 1 2 12 157 | 159 10 3 0 | 0 |
| d | 57–76 | 2 4 2 13 385 | 385 11 8 2 | 385 2 |
| e | 77–96 | 0 3 3 12 179 | 171 8 14 4 | — |
| f | 97–111 | 0 2 6 225 | 225 6 2 0 | 225 6 2 0 |

## Real frente a N1v

| Tipo | Real | Media nula | Intervalo central 95 % | p de conteo | Hits con p_hit mínimo |
| --- | --- | --- | --- | --- | --- |
| R-SUMA | 15 | 1.85 | 0.00–6.03 | 0.0100 | 6 |
| R-DUP | 103 | 19.24 | 10.98–28.03 | 0.0050 | 3 |
| R-PROP | 20 | 1.55 | 0.00–8.05 | 0.0149 | 8 |

![Conteos observados y distribución nula](out/bloques/real_frente_a_nulo.png)

## Mejores hits fuera de Puruchuco

Hasta 15 por tipo según I. Se excluyen las seis fichas del conjunto publicado y las fichas catalogadas con procedencia Puruchuco. Puestos y p_hit mantienen el contraste de todo el corpus. IG/CE/DI/NULL son iguales, cercanas, distintas y no evaluables.

### R-SUMA

| # | Alineamiento | Procedencia | Museo | IG/CE/DI/NULL | I | p_hit | Detalle |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | QU0048/1 19–36 + 37–54 → QU0048/1 1–18 | Costa Sur | Museo Nacional de Arqueología, Antropología e Historia del Perú, Lima, Peru | 14/1/0/3 | 65.616 | 0.0050 | — |
| 2 | QU0131/1 9–16 + 17–24 + 25–32 → QU0131/1 1–8 | Ica | Ethnologisches Museum, Berlin, Germany | 7/1/0/0 | 35.156 | 0.0050 | — |
| 7 | QU0076/1 100–108 + 109–116 + 118–125 + 127–135 + 136–143 + 145–152 → QU0457/1 68–75 | s/d → s/d | Óscar Núñez del Prado, Cuzco, Peru → Ethnologisches Museum, Berlin, Germany | 2/2/1/3 | 10.699 | 0.0100 | — |
| 8 | QU0076/1 154–161 + 163–170 → QU0434/1 31–38 | s/d → Ica/Pisco | Óscar Núñez del Prado, Cuzco, Peru → Ethnologisches Museum, Berlin, Germany | 6/0/1/1 | 6.834 | 0.5473 | — |
| 9 | QU0568/1 5–9 + 10–14 → QU0100/1 44–48 | s/d → Peru | Museo Nacional de Arqueología, Antropología e Historia del Perú, Lima, Peru → Museum Fünf Kontinente, Munich, Germany | 4/0/1/0 | 6.734 | 0.5771 | — |
| 10 | QU0076/1 154–161 + 163–170 → QU0434/1 18–25 | s/d → Ica/Pisco | Óscar Núñez del Prado, Cuzco, Peru → Ethnologisches Museum, Berlin, Germany | 5/0/1/2 | 5.528 | 0.7065 | — |
| 11 | QU0076/1 154–161 + 163–170 → QU0434/1 55–62 | s/d → Ica/Pisco | Óscar Núñez del Prado, Cuzco, Peru → Ethnologisches Museum, Berlin, Germany | 5/0/1/2 | 5.528 | 0.7065 | — |
| 12 | QU0076/1 154–161 + 163–170 → QU0434/1 57–64 | s/d → Ica/Pisco | Óscar Núñez del Prado, Cuzco, Peru → Ethnologisches Museum, Berlin, Germany | 5/0/1/2 | 5.528 | 0.7065 | — |
| 13 | QU0076/1 154–161 + 163–170 → QU0047/1 21–28 | s/d → s/d | Óscar Núñez del Prado, Cuzco, Peru → Museo Jacinto Jijón y Caamaño, Quito, Ecuador | 4/0/1/3 | 4.223 | 0.7562 | — |
| 14 | QU0076/1 154–161 + 163–170 → QU0413/1 157–164 | s/d → Huaca Perez, Lima (a.k.a Hda. Infantas and Tambo Inca) | Óscar Núñez del Prado, Cuzco, Peru → Musée du quai Branly - Jacques Chirac, Paris, France | 4/0/1/3 | 4.223 | 0.7562 | — |
| 15 | QU0076/1 154–161 + 163–170 → QU0434/1 53–60 | s/d → Ica/Pisco | Óscar Núñez del Prado, Cuzco, Peru → Ethnologisches Museum, Berlin, Germany | 4/0/1/3 | 4.223 | 0.7562 | — |

### R-DUP

| # | Alineamiento | Procedencia | Museo | IG/CE/DI/NULL | I | p_hit | Detalle |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | QU0048/1 55–108 → QU0346/1 19–72 | Costa Sur → Nazca | Museo Nacional de Arqueología, Antropología e Historia del Perú, Lima, Peru → Världskulturmuseet, Gothenburg, Sweden | 28/4/8/14 | 119.309 | 0.0050 | — |
| 2 | QU0137/1 1–15 → QU0468/1 1–15 | Pachacamac → Pachacamac | Ethnologisches Museum, Berlin, Germany | 14/0/1/0 | 55.780 | 0.0050 | — |
| 3 | QU0269/1 1–47 → QU0434/1 48–90 | Pueblo Libre, Lima, Peru → Ica/Pisco | Museo Larco, Lima, Peru → Ethnologisches Museum, Berlin, Germany | 32/0/5/6 | 36.781 | 0.0050 | — |
| 4 | QU0094/1 50–75 → QU0571/1 51–76 | s/d → s/d | Musée du quai Branly - Jacques Chirac, Paris, France → Museo Nacional de Arqueología, Antropología e Historia del Perú, Lima, Peru | 15/1/4/6 | 33.642 | 0.0149 | — |
| 5 | QU0129/1 1–15 → QU0441/1 6–20 | Pachacamac → Pachacamac | Ethnologisches Museum, Berlin, Germany | 8/1/2/4 | 31.521 | 0.0249 | — |
| 8 | QU0125/1 30–49 → QU0134/1 31–50 | Between Ica and Pisco → Ica | Ethnologisches Museum, Berlin, Germany | 10/0/0/10 | 21.370 | 0.2736 | — |
| 9 | QU0219/1 187–204 → QU0434/1 70–87 | s/d → Ica/Pisco | Museum of Science, Buffalo, NY, USA → Ethnologisches Museum, Berlin, Germany | 14/0/3/1 | 15.279 | 0.7264 | — |
| 10 | QU0098/1 8–31 → QU0418/1 10–33 | Huacho → Huacho | Museum Fünf Kontinente, Munich, Germany → Ethnologisches Museum, Berlin, Germany | 15/0/3/6 | 14.837 | 0.7662 | — |
| 11 | QU0219/1 187–199 → QU0269/1 5–18 | s/d → Pueblo Libre, Lima, Peru | Museum of Science, Buffalo, NY, USA → Museo Larco, Lima, Peru | 11/0/1/1 | 13.362 | 0.8806 | — |
| 12 | QU0487/1 50–59 → QU0499/1 25–34 | Incahuasi → Incahuasi | Complejo arqueológico Inkawasi, Cañete, Lima, Peru | 4/0/1/5 | 11.917 | 0.9602 | — |
| 13 | QU0361/1 11–18 → QU0575/1 10–17 | Chancay, Central Coast → s/d | Lowe Art Museum, Miami, FL, USA → Dallas Museum of Art, Dallas, TX, USA | 7/0/1/0 | 11.706 | 0.9602 | — |
| 14 | QU0187/1 55–65 → QU0455/1 68–78 | Pachacamac → Huacho | Ethnologisches Museum, Berlin, Germany | 5/0/1/5 | 11.478 | 0.9602 | — |
| 15 | QU0138/1 66–80 → QU0442/1 51–65 | Ica → Ica | Ethnologisches Museum, Berlin, Germany | 5/0/1/9 | 9.117 | 1.0000 | — |
| 16 | QU0418/1 83–91 → QU0420/1 178–186 | Huacho → Pachacamac | Ethnologisches Museum, Berlin, Germany | 6/0/1/2 | 8.859 | 1.0000 | — |
| 17 | QU0120/1 190–197 → QU0258/1 30–37 | Ica → s/d | Ethnologisches Museum, Berlin, Germany → Phoebe Hearst Museum of Anthropology, Berkeley, CA, USA | 2/2/1/3 | 8.580 | 1.0000 | — |

### R-PROP

| # | Alineamiento | Procedencia | Museo | IG/CE/DI/NULL | I | p_hit | Detalle |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | QU0131/1 1–8 → QU0131/1 9–16 | Ica | Ethnologisches Museum, Berlin, Germany | 0/8/0/0 | 34.253 | 0.0050 | c=0.339 |
| 2 | QU0131/1 1–8 → QU0131/1 25–32 | Ica | Ethnologisches Museum, Berlin, Germany | 0/7/1/0 | 28.330 | 0.0050 | c=0.235 |
| 3 | QU0131/1 9–16 → QU0131/1 25–32 | Ica | Ethnologisches Museum, Berlin, Germany | 0/7/1/0 | 28.330 | 0.0050 | c=0.694 |
| 4 | QU0131/1 17–24 → QU0131/1 25–32 | Ica | Ethnologisches Museum, Berlin, Germany | 0/7/1/0 | 28.330 | 0.0050 | c=0.552 |
| 5 | QU0131/1 1–8 → QU0131/1 17–24 | Ica | Ethnologisches Museum, Berlin, Germany | 0/7/1/0 | 28.256 | 0.0050 | c=0.426 |
| 6 | QU0131/1 9–16 → QU0131/1 17–24 | Ica | Ethnologisches Museum, Berlin, Germany | 0/7/1/0 | 28.256 | 0.0050 | c=1.26 |
| 7 | QU0155/1 6–9 → QU0155/1 10–13 | Ica | Ethnologisches Museum, Berlin, Germany | 0/4/0/0 | 17.277 | 0.0050 | c=2.07 |
| 8 | QU0491/1 70–75 → QU0491/1 234–239 | Incahuasi | Complejo arqueológico Inkawasi, Cañete, Lima, Peru | 0/4/0/2 | 16.800 | 0.0050 | c=0.821 |
| 9 | QU0076/1 82–90 → QU0076/1 118–125 | s/d | Óscar Núñez del Prado, Cuzco, Peru | 5/2/1/0 | 15.741 | 0.0100 | c=2.38 |
| 10 | QU0346/1 1–18 → QU0346/1 19–36 | Nazca | Världskulturmuseet, Gothenburg, Sweden | 1/3/1/13 | 14.499 | 0.0100 | c=0.197 |
| 11 | QU0168/1 5–8 → QU0168/1 38–41 | Pachacamac | Ethnologisches Museum, Berlin, Germany | 2/2/0/0 | 8.637 | 0.2189 | c=0.143 |
| 12 | QU0168/1 5–8 → QU0168/1 42–45 | Pachacamac | Ethnologisches Museum, Berlin, Germany | 2/2/0/0 | 8.637 | 0.2189 | c=0.143 |
| 13 | QU0168/1 5–8 → QU0168/1 46–49 | Pachacamac | Ethnologisches Museum, Berlin, Germany | 2/2/0/0 | 8.637 | 0.2189 | c=0.143 |
| 14 | QU0168/1 5–8 → QU0168/1 58–61 | Pachacamac | Ethnologisches Museum, Berlin, Germany | 2/2/0/0 | 7.878 | 0.2587 | c=0.143 |
| 15 | QU0168/1 5–8 → QU0168/1 62–65 | Pachacamac | Ethnologisches Museum, Berlin, Germany | 2/2/0/0 | 7.878 | 0.2587 | c=0.143 |

## Contexto de los hits

| Tipo | Ámbito | Hits | Mismo sitio | Mismo museo | Sitio o museo |
| --- | --- | --- | --- | --- | --- |
| R-SUMA | Medium | 15 | 2 | 6 | 6 |
| R-SUMA | Fuera de Puruchuco | 11 | 2 | 2 | 2 |
| R-DUP | Medium | 103 | 11 | 29 | 30 |
| R-DUP | Fuera de Puruchuco | 101 | 10 | 27 | 28 |
| R-PROP | Medium | 20 | 19 | 20 | 20 |
| R-PROP | Fuera de Puruchuco | 20 | 19 | 20 | 20 |

Los recuentos comparan etiquetas de procedencia y museo conocidas. R-PROP se mide dentro de una ficha, por lo que las coincidencias de metadatos son inherentes a su diseño.

| Top 5 previo | Top 15 R-SUMA | Top 15 R-DUP | Top 15 R-PROP | Cualquier hit de bloques |
| --- | --- | --- | --- | --- |
| try-3 oficial | QU0076 | QU0420 | QU0076 | QU0076, QU0450, QU0420 |
| try-7 | QU0413 | QU0125 | — | QU0413, QU0125, QU0485 |
| try-8 | — | — | — | QU0333 |

Coincidencias con el ranking puntuado completo de try-3, contando QU únicos: 7 R-SUMA, 42 R-DUP y 6 R-PROP. Fuera de Puruchuco, 0 R-DUP cumplen la marca de posible duplicado de catálogo.

## Límites

- Con 200 réplicas, p mínimo = 0.0050. El máximo por tipo controla la búsqueda dentro de ese tipo. Los tres tipos se presentan por separado.
- Quedan fuera de alcance las R-PROP entre fichas, las fuentes que cruzan un grupo desconocido, las relaciones con menos de dos semillas exactas para R-SUMA/R-DUP y los duplicados que requieren huecos o reordenamientos.
- Un tramo puede cumplir los umbrales con cobertura parcial. Los NULL quedan en los vectores y los CSV indican cuántas posiciones se evaluaron y qué tramos están incompletos.
- Los hits son estructuras compatibles con relaciones contables. La dependencia entre piezas relacionadas y posibles duplicados de catálogo afecta los conteos; el nulo permuta cada ficha de forma independiente. R-SUMA y R-PROP pueden registrar varios alineamientos en una misma ficha o sobre la misma región.
- QU1001 es una reconstrucción de asignación. El alcance del control de Puruchuco es comprobar el detector de bloques en ejemplos publicados.

Fuentes locales. [Datos de Medium](../docs/datos.md) · [Lecturas etnohistóricas](../docs/lecturas.md) · [Especificación](SPEC.md).
