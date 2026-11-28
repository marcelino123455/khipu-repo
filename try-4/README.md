# try-4: Análisis Topológico de Datos (TDA)

Describe la **forma** de cada quipu con homología persistente y la compara con la de Huánuco (QU1001). Así no hace falta escribir las reglas a mano.

## Cómo correrlo

Desde la raíz del repo:

```
python try-4/tda.py
```

Dependencias: `ripser`, `persim`, `scikit-learn`, `numpy`, `pandas` y `matplotlib`.

## Preparación de los datos

- La unidad es la **ficha**: `quipu_id` + `record_index`, con las cuerdas de nivel 1 en el orden de `recorded_order`.
- El valor se transforma como `x = log1p(valor) / max`. Así la escala no importa: 120 : 60 pesa lo mismo que 12 : 6.
- Una cuerda sin valor no se imputa (vacío ≠ 0). Por eso la ficha necesita tener valor en al menos el 80 % de sus cuerdas.
- Se descartan las fichas con menos de 8 cuerdas y las de más de 120, que son registros de otra escala.

## Las tres "lentes" topológicas

| Lente | Construcción | Qué captura |
| --- | --- | --- |
| D1 picos | H0 de superniveles de la secuencia de valores | Las cuerdas que sobresalen: 400/400, 240, 500/500 |
| D2 periodicidad | H1 de Vietoris-Rips sobre ventanas deslizantes de 4 cuerdas (Takens) | Motivos que se repiten, como ABAB o una tabla repetida por grupos |
| D3 bloques | H0 de Vietoris-Rips sobre la nube de cuerdas (posición, valor, grupo por espaciado, tramo de color) | Cómo se agrupan las cuerdas en bloques |

## Atributos

Cada diagrama se resume en 4 números:

- el número de barras con persistencia mayor que 0,05;
- la persistencia total;
- la persistencia máxima;
- la entropía de persistencia.

Con 3 diagramas, son **12 atributos** por ficha.

## Algoritmos

1. **Distancia de Wasserstein** entre los diagramas de cada ficha y los de Huánuco (D1 + D2 + D3). Ordenar por esa distancia da el ranking.
2. **KMeans**, eligiendo k por silhouette, sobre los 12 atributos estandarizados, más un **PCA** para dibujar el mapa.
3. **Prueba de permutación**:
   - en el top 25 se barajan las cuerdas, con su valor y su color juntos, y los tamaños de grupo fijos;
   - 199 permutaciones con la semilla 2026;
   - p = P(distancia de la versión barajada ≤ distancia real);
   - las p se corrigen con Benjamini-Hochberg.

## Salidas en `out/`

- `ranking.csv`
- `no_evaluables.csv`
- `mapa_tda.png`
- `diagramas.png`
