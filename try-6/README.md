# try-6: la firma "2 + 4" de las 6 categorías locales

## La idea

En Huánuco, las 6 categorías locales ocupan dos grupos seguidos:

```
cuerda:   7   8    9  10 |   11  12 ┊   13 |  14  15  16  17 |  18 |  19  20  21
valor : 120  60  120  60 |  400  40 ┊  240 |  40  40  40  60 |  40 |  40  40  40
color :  AB  AB   AB  AB |    W   W ┊   AB |   W   W   W   W |  AB |   W   W   W
        └───────T1──────┘   └──T2──┘   └T3┘   └──────T4─────┘    T5   └────T6───┘
                 G3 = 2 tramos          ┊          G4 = 4 tramos
```

`┊` marca el hueco entre grupos y `|` marca un cambio de color.

## Método

1. **Grupos.** Se cortan las cuerdas donde cambia `okr_group_id`, es decir, donde hay un hueco en el cordel.
2. **Tramos.** Dentro de cada grupo se cuenta cuántos tramos forma el color. Cada vez que una cuerda tiene un color distinto al de la anterior, empieza un tramo nuevo.
   - Se cuentan **tramos, no colores distintos**. G4 tiene 2 colores, pero forma 4 tramos.
   - **Qué colores son da igual.** Solo importa dónde cambian.
3. **Par 2 + 4.** Se revisan los grupos de dos en dos, en orden (G1-G2, G2-G3, …). Hay hallazgo cuando el primero forma 2 tramos y el siguiente forma 4.
   - Si a alguna cuerda de esos dos grupos le falta el color, el par no cuenta: un vacío no es un color.
4. **Una sola vez.** En Huánuco el patrón 2 + 4 aparece una vez. Si un quipu lo tiene 2 o más veces, se trata de un formato que se repite (una tabla) y queda fuera.

**Sin barajado.** Es un filtro determinista: el mismo quipu siempre da el mismo resultado. Barajar las cuerdas o los grupos cambiaría justo lo que se mide (un par 4-2 puede convertirse en 2-4), así que no se usa.

## Cómo correrlo

Desde la raíz del repo:

```
python try-6/dos_cuatro.py
```

## Resultado

Se revisaron 587 fichas.

| Criterio | Quipus |
| --- | --- |
| Tienen el 2 + 4 al menos una vez | 31 |
| **Lo tienen exactamente una vez (seleccionados)** | **27** |
| Seleccionados sin valores faltantes en esos 6 tramos | 11 |

- La firma 2 + 4 es un **filtro**: deja los quipus que tienen la misma organización por grupos y color que Huánuco.
- El parecido se decide después, comparando los valores de cada tramo con los de Huánuco en los diagramas.
- **Los más cercanos**, ordenados del más al menos parecido, son:
  1. **QU0136**: tamaños 1-1-1-2-1-4, valores de 300 a 2800, y el último tramo largo (300 600 1200 300).
  2. **QU0101**: tamaños 3-2-1-1-1-2, los más parecidos a 4-2-1-4-1-3.
  3. **QU0226** y **QU0239**.
  4. **QU0552**: los valores 40 40 40 40 son como los de Huánuco, pero cada uno está en un tramo distinto.

## Salidas

- `out/hallazgos.csv`: todos los pares 2 + 4 encontrados. Para cada uno se indica cuántas veces aparece en el quipu, sus tamaños y valores, cuántos faltan y si quedó seleccionado.
- `out/diagramas.txt`: el diagrama de Huánuco y el de cada quipu seleccionado, con el mismo formato de arriba.
- `out/resumen.csv`: la tabla de resultados.

## Presentación

En `docs/` está la presentación del método paso a paso: `presentacion.pdf`, generada a partir de `presentacion.tex` y `cuerpo.tex`.

Las figuras se dibujan con los datos reales. Para regenerarlas y recompilar el PDF:

```
python try-6/docs/generar_figuras.py
cd try-6/docs && pdflatex presentacion.tex && pdflatex presentacion.tex
```

El script escribe las figuras en `docs/figs/`. `pdflatex` se corre dos veces para que se actualice el índice.
