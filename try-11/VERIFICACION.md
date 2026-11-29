# Verificación independiente de try-11 (29-nov)

El supervisor reprodujo con **código propio** (no importa `orden.py`; consultas SQLite directas sobre `data/large`) las tres cifras en las que se apoya la entrega:

| Cifra | try-11 | Reproducción | Resultado |
| --- | --- | --- | --- |
| Puruchuco, A + B + C de UR068 frente a UR067 y UR066, por regla (iguales + cercanas / distintas / no evaluables) | R0 24+3 / 0 / 13 · R1 34+3 / 2 / 1 · R2 28+3 / 0 / 9 | R0 (11+2)+(13+1) / 0 / 7+6 · R1 (16+2)+(18+1) / 1+1 / 1+0 · R2 (13+2)+(15+1) / 0 / 5+4 | ✅ idéntico. Los 2 errores de R1 son QU0291 (pos. 16: 5 frente a 0) y QU0290 (pos. 19: 162 frente a 0), las dos cuerdas rotas |
| QU1001, prueba exacta de orden de las 6 categorías (7–21) | p tamaños 4/720, p sumas 1/720 | 4/720 y 1/720 (720 permutaciones enumeradas) | ✅ |
| `E_forma` global con R2 (pares de grupos vecinos del mismo tamaño ≥ 2) | 1.989 observados, 1.692,45 esperados (9.999 permutaciones) | 1.989 observados; esperado **exacto** Σ c_s(c_s − 1)/n por ficha = 1.692,33 | ✅ (la diferencia es Monte Carlo) |

Límite de esta verificación: no se reprodujeron las colas Poisson-binomial por variante ni el ranking de Fisher; codex las verificó por enumeración en casos pequeños (README, «Cobertura y límites»).
