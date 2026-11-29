Implementé QuipuBLAST en `try-3/` y revisé el README, el ranking, los alineamientos y las cuatro figuras. La corrida completa con `.venv/bin/python try-3/quipublast.py` tardó **20,49 s** y usó **500 permutaciones por ficha**. De 605 fichas, 498 fueron evaluables. [README](/home/diegorandolp/Code/Others/Hackathons/hack-quipu/try-3/README.md) · [Ranking CSV](/home/diegorandolp/Code/Others/Hackathons/hack-quipu/try-3/out/hits.csv)

**Top 5 por E entre los 19 quipus elegibles.** Los cinco entraron por `q BH ≤ 0,10` y cobertura. Ninguna ficha alcanzó `E ≤ 0,05`. [Alineamientos cuerda a cuerda](/home/diegorandolp/Code/Others/Hackathons/hack-quipu/try-3/out/top5.md)

| Quipu | E |
| --- | ---: |
| QU0110 | 10,40 |
| QU0329 | 30,63 |
| QU0333 | 61,01 |
| QU0028 | 61,02 |
| QU0506 | 63,62 |

- **Test global.** El orden real produjo 91 fichas con `p ≤ 0,05`, frente a un máximo de 38 en los 200 corpus nulos. **p global = 0,00498**.
- **Controles positivos.** Recall de **92 %** con ruido σ = 0,25 y **94 %** con seis cuerdas residuales. El resto alcanzó **100 %**, con 50 réplicas por variante. Para el control de reordenamiento usé Q7↔Q10 porque Q7 y Q9 tienen el mismo valor y color.
- **Control negativo.** FPR de **0/300**, con 264 réplicas evaluables.
- **Límites.** 496 de 498 alineamientos dejaron algún bloque incompleto. Los p de Gumbel tendieron a ser conservadores en el control i.i.d., y los pesos alternativos conservaron 6 y 3 de las diez primeras fichas.