# try-5: grupos, luego color, luego valor

Busca en el corpus la firma de las **6 categorías locales** de Huánuco siguiendo tres pasos en orden:

1. **Espaciado:** se corta la ficha en grupos (`okr_group_id`).
2. **Color:** dentro de cada grupo, se corta donde cambia el color. Cada trozo es un tramo.
3. **Valor:** se mira el patrón de valores de cada tramo.

En Huánuco, los grupos G3 y G4 dan 6 tramos que alternan los colores AB y W, con tamaños 4-2-1-4-1-3 y patrones de valores ABAB, AB, A, AAAB, A y AAA.

## Cómo correrlo

Desde la raíz del repo:

```
python try-5/grupos_color.py
```

## Niveles

Cada nivel exige cumplir también los anteriores.

| Nivel | Condición | Quipus reales | Al barajar (media) | p |
| --- | --- | --- | --- | --- |
| N1 | 1 o 2 grupos seguidos con 5 a 7 tramos que alternan 2 colores | 46 | 80,4 | 1,000 |
| N2 | Exactamente 6 tramos | 19 | 29,0 | 0,995 |
| N3 | La misma secuencia de colores no se repite en otro grupo (no es una tabla repetida) | 11 | 20,1 | 0,995 |
| N4 | Además, algún tramo con repetición interna (AA, AAA o ABAB) y valores de 10 o más | **0** | 0,7 | 1,000 |

Huánuco (QU1001) alcanza el nivel 4.

En la columna de barajado, las cuerdas de cada ficha se mezclan conservando el valor y el color de cada cuerda y los tamaños de los grupos. Se hicieron 200 mezclas con la semilla 2026.

## Conclusión

- **Ningún quipu del corpus reproduce la firma completa** de las 6 categorías locales.
- En todos los niveles, los quipus reales tienen la estructura **menos** que sus versiones barajadas. Los quipus reales tienden a formar tramos largos de un solo color o bloques repetidos, no alternancias cortas.
- La firma de Huánuco no es un patrón común del corpus.

## Salidas

- `out/hallazgos.csv`: cada ficha con el nivel más alto que alcanza y el detalle del hallazgo.
- `out/resumen.csv`: la tabla de niveles de arriba.
