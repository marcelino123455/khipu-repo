# try-10: formato de 6 unidades + composición (con los añadidos de Urton 2025)

**La idea.** Hasta try-9, el formato de 6 unidades locales (try-5, try-6, try-1-m) y la composición (try-9, try-2-m) se medían por separado, y el formato nunca tuvo un nulo calibrado. try-10 junta las dos cosas: busca bloques de 6 unidades y prueba si **dentro** de ellos los números se arman como en Huánuco (pares iguales, 2:1, 10:1, una unidad propia), con nulos que conservan el redondeo. Añade además lo que aporta Urton (2025): **QU0131 como control positivo publicado dentro de una ficha**, el formato proporcional 1:2 en el número de cuerdas, la regla de Locke, la razón 5:1 y tests por región.

- Especificación (escrita antes de correr el corpus): [SPEC.md](SPEC.md)
- Informes completos: [FORMATO.md](FORMATO.md) (Módulo A) y [POSICION.md](POSICION.md) (Módulo B)
- Verificación independiente: [VERIFICACION.md](VERIFICACION.md)

## Cómo correrlo

Desde la raíz del repo:

```bash
python try-10/formato.py        # Módulo A (~70 s; --quick ≈ 7 s)
python try-10/posicion.py       # Módulo B (~77 s; --quick ≈ 5 s)
```

Semilla 2026. Módulo A: 9.999 réplicas de composición y 999 de formato por ficha. Módulo B: 99.999 réplicas en B1 y 9.999 en B2 y B3. Salidas en `out/formato/` y `out/posicion/`.

## Método en breve

**Módulo A · `formato.py` (implementó codex)**
1. **Formato** (solo estructura): **F-COL** = 6 tramos que alternan 2 colores cualesquiera en 1 o 2 grupos (QU1001: cuerdas 7–21, tramos 4-2-1-4-1-3); **F-ESP** = 6 unidades separadas por un espaciado jerárquico (QU0287/UR063: las 6 columnas publicadas 20-18-18-20-20-15).
2. **Composición** dentro de cada bloque: **S_ADJ** (pares vecinos 1:1, 2:1 o 10:1) y **S_UNI** (fracción de múltiplos de la mejor unidad entre 3 y 100, sin 5, 10, 50 ni 100).
3. **Nulos**: N1v (valores barajados en la ficha), **N3c** (conserva el redondeo de cada cuerda) y, como sensibilidad, **N1g** (valores barajados dentro de cada grupo). Max-T de Westfall-Young para varios bloques por ficha.
4. **Perfil preregistrado**: solo puntúan las combinaciones en las que QU1001 tiene p ≤ 0,05 (S_ADJ con N1v y N3c, S_UNI con N3c).
5. **Potencia**: el bloque local de Huánuco se inserta, con y sin ruido y a 4 escalas, en 100 fichas reales; un señuelo con los mismos valores barajados comprueba que la prueba responde al orden.

**Módulo B · `posicion.py` (implementó agy)**
- **B1**, formato proporcional 1:2 en el número de cuerdas de grupos vecinos (Urton, cap. IV); control: QU0067.
- **B2**, regla de Locke: la cuerda superior `T` es la suma de las colgantes vecinas; control: QU0001.
- **B3**, sumas internas: un bloque es la suma, posición por posición, de otros bloques de la misma ficha; control: **QU0131**.

## Resultados

### Controles positivos: todos pasan con la búsqueda genérica

| Control | Fuente | Resultado |
| --- | --- | --- |
| QU1001, bloque local | Rojas (diapositiva 5) | F-COL en 7–21; S_ADJ = 9/14; p = 0,023 (N1v), 0,0006 (N3c); S_UNI con N3c p = 0,0001 |
| QU0287 (UR063) | Urton y Brezine 2007 | F-ESP recupera las 6 columnas publicadas |
| **QU0131 (AS120)** | **Urton 2025, fig. 32 y 34** | **G2 + G3 + G4 = G1 (7 exactas y 1 por 1), p = 0,0001; reparto constante 34 / 43 / 23 % (CV ≤ 0,05)** |
| QU0067 (AS057) | Urton 2025, pp. 118–121 | El único quipu con 1:2 significativo: 42 pares frente a 21,9 esperados, p = 0,00001, q = 0,003 |
| QU0001 (AS001) | Guía oficial | T n.º 7 = 101 = suma de las cuerdas 1–6 |

### Lo que dice el corpus (pregunta 3)

| Prueba | Real | Azar | p | Lectura |
| --- | --- | --- | --- | --- |
| Formato F-COL frente al barajado de tramos dentro del grupo | 32 bloques | 13,7 | 0,001 | En exceso, pero este nulo está sesgado a la baja (al barajar tramos se fusionan vecinos). El formato solo no discrimina |
| Formato F-ESP (6 grupos por espaciado) frente al barajado de huecos | 346 bloques | 411,5 | 0,001 (cola inferior) | **Menos de lo esperado**: el espaciado real no forma 6 unidades más que el azar |
| Composición frente al **redondeo** (N3c), pares | 9/131 fichas | 6,6 | 0,21 | **Sin exceso.** En los bloques de formato del corpus no hay más composición «tipo Huánuco» que la que da el redondeo |
| Composición frente al redondeo (N3c), unidad | 9/130 | 6,5 | 0,20 | Sin exceso, igual que en try-9: la unidad del 1 % es rara |
| Composición frente a N1v, pares | 38/196 | 9,8 | 7·10⁻¹³ | En exceso, pero en parte por la similitud de magnitudes entre grupos vecinos |
| Composición frente a N1g, pares | 19/181 | 9,1 | 0,002 | Queda un exceso menor; QU1001 no lo muestra (p = 0,19), así que no es propio de Huánuco |
| Regla de Locke (B2) | 14 igualdades | 1,6 | 0,0001 | Las cuerdas superiores suman a sus colgantes (8 fichas) |
| Sumas internas (B3) | 6 hits | 0,02 | 0,0001 | Todos en la costa sur; 3 sólidos: QU0048, QU0131 y **QU0373** (nuevo) |
| Formato 1:2 en número de cuerdas (B1) | 196 pares | 190,1 | 0,30 | Sin exceso fuera de QU0067, en ninguna región |

**Potencia.** Si en una ficha hubiera un bloque local como el de Huánuco, lo veríamos: a escala 1 se detecta el formato en 87 de 100 anfitrionas, y la composición da p ≤ 0,05 en el 80 % (N1v) y el 87 % (N3c), frente al 61 % y el 55 % del señuelo barajado y al 7 % y el 1 % sin inserción. N3c pierde potencia a escala 1/20 y ×5, porque esos valores caen en pasos de redondeo gruesos y quedan inmóviles. Por eso el resultado negativo de N3c es informativo en la escala de Huánuco, no en todas.

### Candidatos

- **13 candidatos fuertes** según la definición preregistrada (FORMATO.md, «Top 10»): QU0140, QU0262, QU0413, QU0506, QU0347, QU0316, QU0548, QU0212, QU0555, QU0094, QU0393, QU0163 y QU0425.
- **Ninguno es fuerte, robusto a N1g y de un tamaño comparable al bloque de Huánuco (≤ 40 cuerdas) a la vez.** Los 6 robustos a N1g (QU0413, QU0506, QU0316, QU0548, QU0094 y QU0393) tienen bloques de 43 a 319 cuerdas; los fuertes pequeños no pasan N1g o son triviales (QU0212 es una serie de quince 2).
- **QU0506** (Armatambo) es el que más coincide con otros intentos: try-1-m, try-2-m, try-3 y try-6.
- **QU0552** (Huacho) tiene la composición más fuerte frente al redondeo entre los bloques ≤ 40 (N3c p = 0,0001), pero su unidad (133) queda fuera del rango de S_UNI.
- **QU0373** (UR149, Ica, Hacienda Ullujalla y Callengo) es una suma interna nueva: las cuerdas 120–128 + 129–137 dan las 111–119 en 7 de 8 posiciones. No la encontramos descrita en las fuentes que leímos.

## Qué significa

1. **Validación (pregunta 3).** Con controles positivos publicados que se recuperan sin codificarlos (QU0131, QU0287, QU0067), una potencia medida con Huánuco sintético y nulos que conservan el redondeo, el método distingue relaciones reales de coincidencias.
2. **El formato completo de Huánuco no aparece en el corpus como algo más frecuente que el azar.** Su composición tampoco aparece más allá del redondeo. Cuadra con la charla («quipus de ejecución, no de planificación») y con try-9 (la firma de la asignación es rara).
3. **Lo que sí aparece es contabilidad:** sumas internas, cuerdas superiores que suman y totales que se parten en partes proporcionales (QU0131).

## Qué no se pudo evaluar

- El **orden** de las 6 categorías (extractores → … → artesanos): hace falta conocer el contenido.
- 371 de 587 fichas no tienen ningún bloque de formato; 455 no tienen p con N3c (bloques con valores inmóviles o sin dispersión).
- Las 155 cuerdas `T` de nivel −1 (sin posición en la secuencia).
- Unidades mayores que 100 (QU0552: 133).
- Si un número es una cantidad o un identificador: Urton (2025, p. 215) estima que cerca de 1/10 del corpus no es cuantitativo.

## Límites

- F-COL y F-ESP son dos lecturas posibles de «6 unidades». Los nulos del formato dependen de qué se baraja, y ninguno es neutro.
- S_ADJ premia las series constantes (QU0212).
- La región sale de la procedencia registrada; 220 fichas son «desconocido» (incluido QU0067, que Urton da como de Ica).
- Una coincidencia es **estructura compatible**, nunca una traducción.
