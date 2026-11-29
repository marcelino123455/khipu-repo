Añadí `E_unidad3` y `S_invertida_sobre_S` al final del CSV, incorporé ambos diagnósticos en las tablas y marqué el borde de escala en la figura. [README](/home/diegorandolp/Code/Others/Hackathons/hack-quipu/try-3/README.md) · [Top 5](/home/diegorandolp/Code/Others/Hackathons/hack-quipu/try-3/out/top5.md) · [Figura](/home/diegorandolp/Code/Others/Hackathons/hack-quipu/try-3/out/alineamientos_top5.png)

**QU0333 fue el único con E ≤ 0,05 en la rejilla principal, y ese resultado es frágil.** Está en el borde inferior, con unidad 1. Su E pasa de **0,04708** a **0,46598** al exigir unidad ≥ 3, y la consulta invertida alcanza el **92,2 %** de su puntuación. QU0110 obtiene **E = 0,03332** con la rejilla restringida.

| Quipu | E con unidad ≥ 3 | S_inv/S* |
| --- | ---: | ---: |
| QU0333 | 0,46598 | 0,922 |
| QU0110 | 0,03332 | 0,524 |
| QU0193 | 0,08952 | 0,416 |
| QU0492 | 0,65977 | 0,721 |
| QU0191 | 0,91444 | 0,073 |

Las dos corridas completas tardaron **58,72 s** y **58,30 s**. `--quick` terminó en **12,85 s**. Los CSV completos fueron idénticos byte a byte, y las **47 columnas anteriores** conservaron el orden y los valores de las **605 fichas**.

**SHA-256 de ambas corridas**  
`6d327a11fdaeb91c14e66a518a25ff8b54c86595bacaa61281fe1fc1f9397cab`