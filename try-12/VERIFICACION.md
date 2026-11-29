# Verificación independiente de try-12 (29-nov)

El supervisor reimplementó el detector de sumas colgante-colgante con **código propio** (sin importar `sumas.py`), con los criterios del Khipu Field Guide que fija la SPEC: total ≥ 11; tramo contiguo de sumandos a la derecha o a la izquierda dentro de una ventana de 250 cuerdas; los ceros se saltan y no cuentan; una cuerda NULL corta el tramo; ≥ 2 sumandos positivos; coincidencia exacta. Regla R2 (cero verificado) con la terminación de `okr_cord`.

| Cifra | try-12 | Reproducción | Resultado |
| --- | --- | --- | --- |
| Sumas detectadas en el corpus con R2 (≥ 2 sumandos) | 8.358 | 8.358 (4.580 a la derecha + 3.778 a la izquierda) | ✅ idéntico |
| Fracción con el total a la izquierda de sus sumandos (`f_der`) | 0,5483 (sin duplicados) | 0,548 (con duplicados) | ✅ |
| Controles: QU0287 / QU0048 / QU0131 | 11 / 5 / 0 | 11 / 5 / 0 | ✅ |

Una primera versión de la reproducción exigía que el tramo empezara junto al total y daba 596 sumas: el KFG no lo exige («generally within 20 to 50 cords of the sum cord»), y con la definición de la SPEC coincide. No se reprodujeron los nulos (199 réplicas) ni el mapeo `[grupo, posición]` del recall frente al KFG.
