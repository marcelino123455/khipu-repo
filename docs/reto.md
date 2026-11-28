# El reto: preguntas, modelo y enfoque

> Fuentes: portada, `/bases` (secciones del modelo, "Qué buscar", "Cómo empezar", 3 y 19). Detalle numérico del modelo en [huanuco.md](huanuco.md).

## Objetivo del evento

- **Propósito:** lograr el mayor avance e impacto en el desciframiento del quipu.
- **Misión:** definir la naturaleza del quipu y reconocer las posibilidades y los límites del sistema.
- **Resultado esperado (sección 19):** un avance verificable en la reconstrucción de la lógica del quipu. Concretamente:
  1. una firma validada respecto del modelo etnohistórico,
  2. candidatos priorizados con evidencia útil para un arqueólogo,
  3. una demostración de que el hallazgo no es casualidad.

## Las tres preguntas guía

Cada equipo declara **una pregunta principal** (nivel 1, 2 o 3) el viernes 27 en la formación de equipos. Puede abordar también las otras.

| Nivel | Nombre corto | Pregunta | Enfoque |
| --- | --- | --- | --- |
| 1 | Patrones | ¿Qué quipus del corpus presentan patrones estructurales, numéricos y cromáticos compatibles con el modelo etnohistórico? | Reconocimiento y validación del modelo |
| 2 | Cinco quipus | ¿Cuáles son los cinco quipus arqueológicos del corpus que mejor representan el género del modelo etnohistórico y qué evidencias sustentan su selección? | Representatividad y selección de candidatos |
| 3 | Evidencia | ¿Cómo demostrar que las correspondencias identificadas responden a una regularidad verificable y no a una coincidencia? | Validación, controles e incertidumbre |

## El modelo en una frase

En 1549 un documento colonial registró los servicios que los chupaychos de Huánuco prestaban al Inca (cultivar, construir, tejer...). Alejo Rojas propone que ese registro se organizó en un quipu con **dos bloques**:

- **Servicios estatales:** (800 + 700) + 500 = **2.000**
- **Servicios locales:** (800 + 580) + 500 = **1.880**

La hipótesis espera dos bloques de 2.000 (total 4.000 ≈ cuatro *waranqas*), pero **la ficha no es simétrica**: el tramo local suma 580, no 700. La consigna es buscar estructuras comparables y **no forzar los datos a coincidir**.

## Qué buscar en los datos

| Dimensión | Indicaciones |
| --- | --- |
| **Posición** | Conserva el orden de las cuerdas colgantes dentro de cada ficha. El ordinal (`recorded_order`) y la distancia al punto de unión son medidas distintas. Revisa los saltos o las repeticiones antes de formar bloques. |
| **Valor** | Suma los valores por bloque y compara sus proporciones con el total. Si falta un valor, el bloque queda incompleto: **un campo vacío no es un cero**. |
| **Color** | Busca repeticiones y contrastes entre grupos de cuerdas. En la reconstrucción aparecen series de tres. Compara la secuencia de códigos sin suponer que un color equivale siempre a un servicio. |
| **Espaciado** | `group_spacing_cm` es un atributo del grupo y se repite en cada cuerda. Léelo una vez por grupo. Vacío no es cero, pero un cero registrado sí es cero. |

## Cómo empezar (método sugerido por la organización)

1. **Busca candidatos.** Define qué contará como "parecido" *antes* de recorrer el corpus. Por ejemplo: dos bloques contiguos que sumen cerca de la mitad del total cada uno, con una subdivisión comparable.
2. **Explica tu selección.** En la pregunta 2, muestra tus cinco mejores candidatos y señala las cuerdas, los valores, el patrón de color y los datos faltantes que sustentan el orden.
3. **Ponlo a prueba.** Si la hipótesis depende del orden, mezcla varias veces las cuerdas dentro de cada ficha, manteniendo juntas las características de cada cuerda (test de permutación). Aplica la misma regla a los datos reales y a cada mezcla. Compara el número de coincidencias y reporta también los casos que no pudiste evaluar.

> Una coincidencia es evidencia de una **estructura compatible**. No es una traducción del quipu ni prueba que registrara lo mismo.

## Qué se puede construir (ejemplos de la web)

Basta con una app pequeña o un notebook reproducible, siempre que muestre la evidencia.

| # | Proyecto | Qué hace | Qué mostrar en la demo |
| --- | --- | --- | --- |
| I | **Buscador visual** | Dibuja las cuerdas de cada quipu en el orden registrado y resalta los grupos que cumplen una regla del modelo de Huánuco | Abrir un quipu y mostrar qué cuerdas coinciden y qué datos faltan |
| II | **Ranking de cinco quipus** | Compara proporciones, posiciones y patrones de color, y explica la puntuación de cada candidato sin tratar los vacíos como ceros | Comparar el 5.º y el 6.º puesto y señalar qué evidencia cambió el orden |
| III | **Notebook de validación** | Mezcla las cuerdas dentro de cada ficha varias veces y aplica la misma regla al orden original y a cada mezcla | Graficar cuántas coincidencias aparecen con el orden original y cuántas al mezclar |

## Etapas de referencia (sección 12, no son entregas)

1. Comprender y formalizar el modelo.
2. Aplicarlo al corpus y responder la pregunta guía.
3. Validación, uso del corpus, documentación y resultados.

## Implicaciones para puntuar bien

Rúbrica completa en [bases-resumen.md](bases-resumen.md#13-evaluación-100-puntos).

- El 35 % de la nota es **resultados y respuesta a la pregunta**, y es además el primer criterio de desempate. Hay que contestar la pregunta principal de forma explícita.
- El 25 % es **coherencia etnohistórica**: justifica cada regla con el modelo de Huánuco (bloques, subtotales, colores, espaciado).
- El 15 % es **validación y transparencia**: haz visibles las reglas, los supuestos, los límites, los casos no evaluables y el uso de IA.
- En la demo, muestra qué se evaluó, qué coincidió y qué no se pudo evaluar.
