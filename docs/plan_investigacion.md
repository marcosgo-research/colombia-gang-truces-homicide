# Plan de investigación: la tregua de Barranquilla (v1, 2026-12-15)

## 0. Las tres respuestas
1. **La idea.** La tregua entre Los Costeños y Los Pepes (2025-2026) ¿redujo los homicidios y la extorsión en el
   área metropolitana de Barranquilla más allá de lo que habría pasado sin ella, y qué ocurrió al terminar?
2. **El borde.** Para El Salvador (2012) se estimó una caída de homicidios de cerca del 40 %. Para Barranquilla
   solo encontramos cifras oficiales y de prensa que se contradicen (-57 % frente a "solo el 17 % se debe a la tregua").
   No encontramos estimación con grupo de comparación.
3. **El resultado que lo movería.** Una estimación con ciudades de comparación e inferencia por placebos, para
   la tregua y para los meses posteriores, junto con una medida de cuánto cambian las cifras oficiales al revisarse.

## 1. Lo que ya se había visto antes de escribir este plan
Este plan NO es un prerregistro ciego. Antes de escribirlo se vieron los totales mensuales del área metropolitana
(2023-2026) y los totales de octubre-enero de once municipios. No se había estimado ningún modelo.

## 2. Fechas (fijadas antes de estimar)
- **Anuncio:** finales de agosto de 2025 (carta del jefe de Los Costeños; adhesión de Los Pepes informada el 29 de agosto).
- **Firma:** 2 de octubre de 2025. **Vencimiento:** 20 de enero de 2026 (algunos medios dicen 26 o 30 de enero).
- **Ventana principal:** septiembre 2025 - enero 2026 (desde el anuncio). **Secundaria:** octubre 2025 - enero 2026.
- **Después:** febrero - agosto 2026 (principal); septiembre-octubre 2026 se informa aparte por posible registro tardío.
- **Periodo previo:** enero 2022 - agosto 2025.

## 3. Datos
MinDefensa en datos.gov.co: homicidio (m8fd-ahd9) y extorsión (q2ib-t9am), hechos hasta 2026-10-31, actualizados el
2026-11-17. Copias archivadas del conjunto de homicidios (Wayback, 2025-07-22 y 2026-11-29) para medir revisiones.
Unidad tratada: Barranquilla, Soledad, Malambo, Galapa y Puerto Colombia.

## 4. Método
- **Comparación:** los 30 municipios fuera del Atlántico con más homicidios en el periodo previo.
- **Estimador 1:** razón de razones (equivale a Poisson con efectos fijos de ciudad y mes): cambio de Barranquilla
  entre el periodo previo y la ventana, dividido por el cambio del grupo de comparación.
- **Estimador 2:** control sintético sobre la serie mensual indexada a su media previa, pesos no negativos.
- **Inferencia:** (a) placebo en el espacio, se repite con cada ciudad; (b) placebo en el tiempo, se repite con cada
  ventana anterior de igual longitud en Barranquilla.
- **Regla de decisión:** se habla de efecto solo si el resultado principal está en el 10 % más extremo de ambos placebos.
  Si falla uno, se dice que la caída no se distingue de la variación habitual.

## 5. Pruebas que podrían tumbar la idea
1. Ventana desde la firma en vez del anuncio.
2. Previo corto (los 12 meses anteriores): regresión a la media tras el pico de finales de 2024.
3. Sin ciudades con sus propios procesos de paz urbana (Medellín y su área, Buenaventura, Quibdó).
4. Sicariato frente al resto de homicidios: la tregua debería mover el primero.
5. Desplazamiento al resto del Atlántico.
6. Extorsión con el mismo diseño; denuncias, no delitos: un cambio en la denuncia se confunde con el delito.

## 6. Límites conocidos
Una sola ciudad tratada; operativos policiales simultáneos no separables; los datos no identifican al autor;
subregistro de extorsión. Solo datos agregados; no se nombra a personas más allá de lo público y necesario.

---
# Enmienda v2 (2026-12-15): de una ciudad a las treguas urbanas de Colombia

**Por qué.** La verificación independiente (`results/verificacion/`) mostró que con Barranquilla sola solo se detectaría
una caída de 41 % o más. La pregunta es la misma; se añaden unidades tratadas para tener más potencia.
**Ya visto antes de esta enmienda:** todos los resultados v1 y los totales trimestrales de Buenaventura, Quibdó y Medellín.

**Borde.** La FIP (2024) comparó antes y después, sin ciudades de comparación: homicidios -32 % en Buenaventura, -35 % en
Quibdó y -8 % en el valle de Aburrá. Falta comparar con otras ciudades, incluir Barranquilla y medir qué pasa al terminar.

**Inicio de cada tregua** (primer mes completo; se fija por fuentes, no por los datos):
| Ciudad | Inicio | Primer mes | Final o ruptura | Primer mes sin tregua |
|---|---|---|---|---|
| Buenaventura (1.ª) | sep-2022 (FIP: 28 ago o 20 sep) | 2022-10 | crisis en 2023, sin fecha firme | no se usa |
| Buenaventura (2.ª) | ago-2023 | 2023-09 | 2025-02-04 (LeaPaz) | 2025-02 |
| Quibdó (1.ª) | 2022-12-16 (FIP) | 2023-01 | 2024-09-02 (El Espectador) | 2024-09 |
| Quibdó (2.ª) | dic-2024 | 2025-01 | venció 2025-03-31, se mantuvo de hecho | no se usa |
| Barranquilla | 2025-08-29 | 2025-09 | 2026-01-20 | 2026-02 |
| Medellín y valle de Aburrá | 2022-09-01 (FIP) | 2022-09 | sigue | no se usa |

**Análisis principal (inicio).** Primera tregua de las tres ciudades con disputa activa (Buenaventura, Quibdó,
Barranquilla). Ventana: 5 meses desde el inicio, sin mirar cuándo se rompió. Previo: 24 meses. Estadístico: media simple
del log de la razón de razones. Inferencia: aleatorización, 20.000 sorteos de tres ciudades sin tregua a las mismas
fechas, entre municipios con al menos 5 homicidios al mes en 2020-2025. Prueba de una cola (caída), umbral 0,10; se informa también la de dos colas.
**Análisis principal (final).** Los 5 meses tras el final (Quibdó: 3, hasta la nueva tregua) frente a los últimos 5 meses
de tregua. Dos colas, umbral 0,10.
**Secundarios:** añadir Medellín; los seis inicios con previo de 12 meses; ventana de 12 meses; ponderar por homicidios
esperados; quitar una ciudad cada vez; extorsión (denuncias).
**Correcciones a v1:** placebos temporales sin solapamiento; septiembre-octubre 2026 no se interpreta (datos incompletos);
sicariato no se compara en 2026 (la fuente recodificó la categoría).

---
# Enmienda v3 (2026-12-15): correcciones tras la segunda verificación (`results/verificacion_v2/`)

Posterior a ver los resultados v2. El análisis principal de inicio NO cambia. Cambios:
1. Se añade el final omitido de Buenaventura (ruptura del 9 de abril de 2023; primer mes sin tregua: 2023-05; ventana de 3 meses,
   hasta la segunda tregua). El final se informa como descriptivo: la violencia ya subía antes de algunos finales.
2. La tregua de 2025 no fue la primera de Barranquilla (4-11 ago 2023; 13 dic 2023 - 31 ene 2024, solo Los Costeños).
   "Primera tregua" pasa a ser "tregua inicial analizada" y se informa la sensibilidad con las fechas de 2023.
3. Las treguas renovadas se informan aparte. 4. Inferencia exacta (26.970 asignaciones) en lugar de sorteos.
5. El anuncio de agosto de 2025: Los Costeños, 27 ago (El Heraldo); intención de Los Pepes de sumarse, informada el 29 ago (Infobae).

---
# Nota v4 (2026-12-15): correcciones tras la revisión final (`results/revision_final/`)
- La frase del plan v1 sobre cifras que "se contradicen" es imprecisa: el 17 % de la Policía se refería a septiembre de 2025 y es anterior al 57 % (octubre).
- Se publica el análisis ponderado previsto en v2 (-31 %, p = 0,044), que faltaba en el primer borrador.
- La fecha falsa se adelanta 6 meses en las tres ciudades (antes, 7 en Buenaventura): -13 % en vez de -11 %.
- Las fechas de Buenaventura en 2022 y 2023 se dan como intervalos, porque las fuentes difieren.
- Se retiraron alias de personas de los documentos.

---
# Nota v5 (2026-12-15): correcciones antes de publicar
- Una última revisión comprobó las fechas con más fuentes y cambió varias citas; los datos, el método y las estimaciones no cambian.
- El límite superior de la ventana de 9 meses es +1 (1,455), no +2. Se informan también los valores p de dos colas en el resumen.

---
# Nota de la versión 1.1 (2026-12-27)

La prueba 5 de la sección 5, «Desplazamiento al resto del Atlántico», se calculó en el primer análisis
(`results/estimaciones.csv`: 70 homicidios frente a 32,9 esperados), pero la versión 1.0 del artículo no la mencionó. La 1.1 la
informa con el método del artículo (`src/resto_atlantico.py`). La comparación con la tendencia propia de la zona y el resto del Chocó
se añadieron después de ver los totales y son exploratorios.
