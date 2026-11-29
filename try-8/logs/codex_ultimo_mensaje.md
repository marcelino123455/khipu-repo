Implementé y verifiqué **QuipuBLAST v2**. Dos corridas completas de `.venv/bin/python try-3/quipublast.py` tardaron **56,99 s** y **64,60 s**, con `hits.csv` idéntico byte a byte. El modo `--quick` tardó **5,79 s**. [README](/home/diegorandolp/Code/Others/Hackathons/hack-quipu/try-3/README.md) · [Ranking CSV](/home/diegorandolp/Code/Others/Hackathons/hack-quipu/try-3/out/hits.csv)

**El orden importa. La especificidad de Huánuco queda sin demostrar.** La consulta real dio **93** fichas con `p empírico ≤ 0,05`, frente a una media de **24,53** en los 200 corpus nulos (**p global = 0,00498**). La consulta invertida dio **84** y las 20 barajadas dieron **20–35**. [Figura de especificidad](/home/diegorandolp/Code/Others/Hackathons/hack-quipu/try-3/out/especificidad.png)

**Top 5 de los 11 quipus elegibles.** Solo QU0333 alcanzó `E ≤ 0,05`. [Alineamientos](/home/diegorandolp/Code/Others/Hackathons/hack-quipu/try-3/out/top5.md)

| Quipu | E | p_senuelo | S*/S_max |
| --- | ---: | ---: | ---: |
| QU0333 | 0,04708 | 0,005 | 29,2 % |
| QU0110 | 0,09429 | 0,005 | 32,1 % |
| QU0193 | 0,1165 | 0,035 | 16,4 % |
| QU0492 | 0,6598 | 0,005 | 20,0 % |
| QU0191 | 0,8793 | 0,050 | 9,2 % |

**Cambios respecto a v1**

- Rejilla anclada en `s = 1`. El autocontrol alinea **26/26** y alcanza el máximo calculado de **99,0**.
- Gumbel por ficha con `E = 498 × p`, dos ajustes BH y calibración con permutaciones retenidas. El modelo común queda como diagnóstico. La cola sigue siendo conservadora a `p ≤ 0,01`, con **0,427 %** observado.
- Controles con 500 permutaciones propias. El recall fue **50/50 en todas las variantes** con ambos criterios. El remapeo verificó la invariancia cromática. En el control negativo hubo **0/300** con `E < 0,05`, **12/300** con `p ≤ 0,05` y **0/300** con `p ≤ 0,01`. Se reemplazaron 40 sorteos que incumplían los mínimos de evaluación.
- El top 5 exige `p_senuelo ≤ 0,05` frente a **199 consultas barajadas**. La invertida se reporta como contraste fijo.
- Se marcan los bordes de escala. **121/498** fichas tocaron el inferior. Exigir unidad ≥ 3 conservó **8/10** del top 10, y los pesos `(1,3,1)` conservaron **4/10**.

Los candidatos quedaron por debajo de la mediana del control positivo más degradado. **495/498** fichas tuvieron algún bloque incompleto y ninguna del top 5 permitió calcular la razón estatal/local.