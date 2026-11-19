# Estancia en KU Leuven — plan para reuniones con supervisores

Versión corta y legible del plan. El detalle técnico (tareas B1…B61, decisiones D1…D15, riesgos) sigue en `notes/ku_leuven_stay_plan.md`.
Borrador 2026-10-14. **Actualizado 2026-11-12** tras la reunión con KU Leuven (ver sección 0).

---

## 0. Plan acordado el 12 de noviembre

El grupo me comparte sus códigos, ya actualizados (**ya no son Python 2.7**). El plan es aprender su pipeline y luego aplicarlo con mi protocolo, en 4 fases:

| Fase | Qué hago | Modelo | Marcadores |
|---|---|---|---|
| 1 | Aprender a ejecutar el pipeline completo (escalar, IK, COMAK, mecánica articular) y ver si **el escalado queda igual de bien con su protocolo que con el mío** | Genérico | Del grupo |
| 2 | Aplicar el pipeline completo | Genérico | Los míos (Helen Hayes) |
| 3 | Aprender a ejecutar el pipeline completo | Personalizado | Del grupo |
| 4 | Aplicar la personalización con el pipeline completo | Personalizado | Los míos (Helen Hayes) |

**Por qué este orden:** cada fase cambia una sola cosa. Así, cualquier diferencia se explica por una causa. La fase 2 da la línea base genérica con mi protocolo, y la 4 se compara con ella (fuerzas de contacto y su localización, cinemática secundaria).

**Decidido: se usa nuestro BCPD**, aunque el grupo tenga su morphing. Su personalización parte de segmentaciones manuales de cada estructura; BCPD es automático (y deforma también el cartílago, que no se puede segmentar). La fase 3 aprende su pipeline como referencia y en la fase 4 la geometría sale de BCPD. Comparar con su método queda como control.

**"Protocolo de marcadores"** = los marcadores colocados en los sujetos para la marcha (no los landmarks de las mallas).

**Lo ya preparado** (modelo con puntos reasignados y verificado, paquete de entrada para BCPD, protocolo de landmarks y herramientas de morfometría) sigue en pie y se usará en las fases 3–4 y en WP-A. El detalle de las secciones 3, 5, 6 y 7 es del plan anterior y se ajusta cuando vea los códigos.

**Coordinación:** me ayuda **Ali Abedi** y nos reunimos **cada miércoles**. La reunión con Renate (BCPD) ya está programada y mi mensaje enviado; me responderá las preguntas allí. El pipeline del grupo cubre de escalado a JM.

**Estado del código (13 nov):** repo nuevo del grupo clonado (rama `pyt38osim43`, Python 3.8 + OpenSim 4.3); Ali me dará datos de ejemplo (faltan en el repo, igual que el setup de escalado). BCPD de Renate recibido y utilizable; solo registra fémur y tibia, y los puntos extra (inserciones) hay que confirmarlos con ella. Inventario completo en `notes/inventario_estancia_2026-11-13.md`.

**Starter Pack recibido:** OpenSim JAM 4.3 para MATLAB, guía del grupo, sujeto de práctica S207 con datos completos, y 3 scripts corregidos de Ali (se usan en lugar de los del repo). Faltan los datos de segmentación para la personalización. Inventario en `notes/inventario_phd_starter_pack_2026-11-13.md`.

**Plan de la fase 1:** `notes/fase1_plan_2026-11-13.md` (incluye las preguntas para Ali del miércoles).

**Qué pediré a Ali:** los códigos y un ejemplo con datos; el protocolo de marcadores del grupo; y qué incluye la personalización (HMF, BCPD o ambos).

---

## 1. La idea en 30 segundos

> Los modelos de rodilla que usamos para simular la marcha (COMAK) son un modelo **genérico escalado**: la forma de los huesos y el cartílago es la misma para todas las personas. Pero la forma de la rodilla cambia la carga: el grupo ya mostró que cóndilos más pequeños o un espacio articular medial más estrecho aumentan la carga medial (Willems 2024).
>
> En mi estancia haré dos cosas:
> 1. **Medir la forma de la rodilla** de cada participante (fémur y tibia) con un protocolo reproducible.
> 2. **Personalizar el modelo COMAK** con esa geometría y ver cuánto cambian las fuerzas y la localización del contacto frente al modelo genérico.
>
> La diferencia con lo que ya hace el grupo: en nuestras voluntarias **el cartílago no se puede segmentar** (mala calidad de imagen). Por eso el cartílago se **deforma a partir del genérico** con BCPD, en lugar de sustituirlo por uno segmentado.

---

## 2. Qué ya existe y qué aportaría yo

| | Ya existe (grupo de KU Leuven) | Lo que haré yo |
|---|---|---|
| Geometría ósea | Se sustituye por la segmentada de la resonancia | Igual (hueso segmentado) |
| **Cartílago** | Se sustituye por el segmentado | **Se deforma desde el genérico con BCPD** (no hay segmentación utilizable) |
| Inserciones de músculos y ligamentos | Se mueven con *host-mesh fitting* (HMF) | **BCPD**, comparado con HMF |
| Ligamentos, músculos y recorridos | Calibración y optimización automáticas | Se reutilizan |
| Cohorte | n = 1 (Killen 2024); modelos de población sintéticos (Willems 2024) | **Participantes reales**, mujeres con artrosis (KOA) |
| Relación forma ↔ marcha | No se mide en personas reales | **Morfometría de cada participante + análisis estadístico** |

Referencias del grupo: Killen, Willems, Jonkers 2024 (J Biomech) y Willems et al. 2024 (J Orthop Res); repositorio `opensimjampersonalisation`.

---

## 3. Calendario (12 semanas)

| Semanas | Qué | Entregable | Mi parte técnica |
|---|---|---|---|
| 1–2 | Incorporación y auditoría de datos | Plan de trabajo e inventario de datos | Instalar el entorno del grupo (códigos nuevos); correr su ejemplo (fase 1); revisar qué hay en la cohorte |
| 3–5 | **WP-A: morfometría de la rodilla** | Protocolo de landmarks y dataset morfométrico | Marcar landmarks en fémur y tibia; calcular descriptores |
| 5–7 | Estadística: morfología ↔ marcha (independiente de COMAK) | Informe técnico | (sin cambios respecto a la propuesta) |
| 7–10 | **WP-B: personalización de COMAK con BCPD** | Pipeline documentado y simulaciones por sujeto | Ver sección 5 |
| 10–12 | Comparación, difusión y cierre | Informe de comparación, borrador de resumen o sección de artículo, código y documentación entregados | Genérico vs personalizado; análisis de sensibilidad |

**Ojo:** la semana 6 se solapa con la estadística y WP-B tiene solo 4 semanas. Por eso quiero tener el entorno instalado y probado en las semanas 1–2.

---

## 4. WP-A en simple: medir la forma de la rodilla (sem. 3–5)

**Qué:** definir unos puntos anatómicos (landmarks) sobre la malla del fémur y de la tibia, y calcular con ellos medidas de forma.

**Cómo:**
1. Proponer la lista de landmarks y descriptores (con la literatura y el grupo).
2. Probar el protocolo en 2 sujetos piloto; repetirlo yo en otra sesión y con un segundo observador.
3. Calcular la fiabilidad por landmark y congelar el protocolo.
4. Marcar todos los participantes y calcular los descriptores.

**Dos decisiones prácticas que la hacen útil también para WP-B:**
- Incluir los 6 landmarks que usa el pipeline del grupo (cóndilos medial y lateral del fémur; medial, lateral, superior e inferior de la rótula), para alinear el modelo.
- Marcar los mismos landmarks sobre el fémur y la tibia genéricos de COMAK (guardando el número de vértice), para poder medir el error tras la deformación.

**Descriptores que propongo, tomados de Willems 2024 (así podremos comparar con sus resultados):**
alineación en el plano frontal, rotación de la tibia, posición antero-posterior y medio-lateral de la tibia, anchura femoral, tamaño del cóndilo femoral (medial y lateral), anchura intercondílea y espacio articular (medial y lateral).

**Entregable:** protocolo de landmarking (con su fiabilidad) y tabla de datos por participante.

---

## 5. WP-B en simple: personalizar COMAK con BCPD (sem. 7–10)

**Cómo funciona un modelo COMAK:** huesos y cartílago son mallas de triángulos. Los músculos y ligamentos son "cuerdas" que se clavan al hueso en puntos concretos. Estos puntos **no forman parte de la malla**: son coordenadas sueltas. Por eso hay que moverlos aparte.

**Flujo de trabajo:**
1. **Alinear** el hueso del participante con el modelo (con los 6 landmarks).
2. **BCPD:** deformar el hueso genérico hasta que encaje con el del participante. Cada vértice conserva su número, así que se mantiene la correspondencia con el modelo original. **Lo hago con la herramienta de BCPD de una compañera de grupo** (que desarrolló para su trabajo de elementos finitos), con su permiso y su ayuda.
3. **Cartílago:** aplicar esa misma deformación al cartílago genérico. Comprobar que queda apoyado sobre el hueso, que el grosor es razonable y que no se solapa con el cartílago opuesto.
4. **Inserciones y wraps:** mover los puntos de las cuerdas con la deformación. Probar dos formas y compararlas con HMF (la del grupo).
5. **Ligamentos y músculos:** recalcular las longitudes de reposo y ajustar las poleas (wraps) con las rutinas del grupo.
6. **Asentar** tibia y rótula (la resonancia es en decúbito) y revisar los contactos.
7. **Simular** con COMAK: modelo genérico vs modelo personalizado.

**Qué compararé:** fuerzas de contacto de la articulación tibiofemoral y su localización, y cinemática secundaria de la rodilla. Lo trataré como **análisis de sensibilidad**: cuánto cambia el resultado al personalizar.

**Entregables:** pipeline documentado y simulaciones por sujeto (genérico y personalizado).

---

## 6. Lo que necesito de vosotros

| Pregunta | Por qué importa |
|---|---|
| ¿En qué formato y sistema de coordenadas están las mallas (unidades, ejes)? (La cobertura ya está medida: es casi igual a la del modelo.) | Hay que alinearlas con el modelo |
| ¿Qué pierna contiene cada archivo (en los que se escanearon ambas)? | Uso la rodilla afectada principal; si es la izquierda, la espejo a derecha |
| ¿Se hizo alguna medida de la posición de la rodilla durante la resonancia (ángulo de flexión)? | La resonancia es tumbada, así que tengo que asentar tibia y rótula; el ángulo ayudaría a validar |
| ¿Hay datos de marcha sin procesar de las 34 personas marcadas como "No" en el Excel? ¿Se procesarán? | Sin procesar no puedo simularlas |
| ¿Quién me ayuda con la instalación y con las fases 1 y 3? ¿Qué versiones de Python, OpenSim y MeshLab usa el código nuevo? | Es la parte más frágil de la instalación |
| ¿Qué incluye su pipeline: solo personalización, o también escalado, IK, COMAK y JM? ¿Dónde está su protocolo de marcadores y un ejemplo con datos? | Define lo que aprendo en las fases 1 y 3 |
| ¿Se espera que compare BCPD con HMF? | Marca el alcance del entregable |
| ¿Cuál es la malla de partida de BCPD de mi compañera (¿el hueso de COMAK u otra plantilla?), qué guarda (malla, campo de deformación) y si ya deforma cartílago? | Decide si puedo reutilizar su morphing tal cual o necesito un paso extra |
| ¿Cuándo tendrá sus resultados para los pilotos? | Mi parte de WP-B depende de sus salidas |
| ¿Cuántos sujetos y ciclos de marcha son razonables? | COMAK tarda unos 20–40 min por ciclo |
| ¿Se puede sacar la geometría fuera de KU Leuven o hay que trabajar in situ? | Condiciona dónde ejecuto el código |

---

## 7. Riesgos y alternativas

| Riesgo | Plan B |
|---|---|
| Solo 4 semanas para WP-B | Empezar con 1 sujeto piloto y ampliar si funciona; preparar el entorno en las semanas 1–2 |
| No puedo usar el BCPD de mi compañera a tiempo (no me lo comparte, o no se instala) | Que lo ejecute ella para los pilotos, o usar una implementación pública de BCPD con sus mismos parámetros |
| El código actualizado no se instala o no corre en mi equipo | Ayuda del grupo o una máquina que ya lo tenga (el riesgo de Python 2.7 ya no aplica) |
| Mis marcadores (Helen Hayes) no encajan con el modelo o el pipeline del grupo | Fase 1 y 2 separadas: primero reproduzco su protocolo; luego adapto el mío |
| El cartílago deformado no encaja con el hueso (huecos, solapes) | Proyectar el cartílago sobre el hueso deformado con el grosor genérico |
| El cartílago deformado tiene grosor genérico | No refleja el adelgazamiento de la artrosis: lo declaro como limitación |
| Los contactos fallan al simular | Revisar la suavidad de la malla; asentar tibia y rótula; probar el ejemplo de flexión pasiva |
| Las diferencias entre genérico y personalizado son pequeñas | Es un resultado válido (sensibilidad); Killen 2020 y 2024 ya reportan efectos moderados |
| Pocas participantes con imagen y marcha | Reducir la muestra y apoyarme en la morfometría (WP-A) para la parte estadística |

---

## 8. Reuniones propuestas

| Cuándo | Qué enseño | Qué pido |
|---|---|---|
| Fin sem. 2 | Plan de trabajo e inventario de datos | Validar el plan, resolver las preguntas de la sección 6 |
| Fin sem. 5 | Protocolo de landmarks, fiabilidad, dataset | Aprobar descriptores y protocolo |
| Tras fases 1–2 | Pipeline del grupo reproducido (genérico) y resultados genéricos con mis marcadores | Confirmar que reproduzco sus resultados y pasar a la personalización |
| Sem. 8 | Primer modelo piloto: hueso y cartílago deformados, controles de calidad | Opinión sobre el criterio de calidad del cartílago |
| Sem. 10 | Primeras simulaciones genérico vs personalizado | Decidir cuántos sujetos y qué comparaciones |
| Sem. 12 | Informe de comparación y borrador de resumen | Revisión y entrega del código |

---

## 9. Glosario rápido

- **COMAK:** método que resuelve a la vez la activación muscular y la cinemática secundaria de la rodilla, usando el contacto del cartílago.
- **Malla:** superficie de un hueso hecha de miles de triángulos; sus vértices están numerados.
- **Punto de inserción:** donde una cuerda (músculo o ligamento) se clava al hueso; es una coordenada, no un vértice de la malla.
- **Wrap (polea):** forma que curva el recorrido de la cuerda para que no atraviese el hueso.
- **BCPD:** método que deforma una nube de puntos para que encaje con otra, conservando la correspondencia punto a punto.
- **HMF (*host-mesh fitting*):** otro método de deformación (el que usa el grupo ahora).
- **Cinemática secundaria:** movimientos de la rodilla que no se imponen (rotación, aducción, traslaciones), sino que salen del contacto y las fuerzas.


## Preguntas para Ali — reunión 2026-11-18 (añadido 2026-11-17)
Prioridad: (1) script/XML del COMAK de S207 (comak\Generic; solo tenemos IK); (2) por qué corre un ciclo completo HS->HS (1,54-2,60 s, Gaitcycles_results.xlsx) y cómo elige inicio y fin; (3) desacople de pf_flex en balanceo tardío en exampleWalking (pf plana ~35°, hasta 25° de la IK; en S207 queda acoplada, pendiente 0,57) y 17/117 frames sin converger; (4) cuelgue del EMG-informado en el asentamiento y bug glmed2_r->glmed1_r; (5) C7/T10/CLAV 19-50 mm de diferencia y qué genérico es el vigente; (6) asimetría entre piernas en los factores de S207; (7) medida de longitud de torso con solo C7 y hombros (-3,9 % con protocolo Helen Hayes); (8) datos de segmentación, MeshLab, uso del material de la compañera. Detalle en `notes/prompt_presentacion_reunion_ali.md` y `notes/fase1_plan_2026-11-13.md`.

## Preguntas nuevas para Ali (2026-11-18, tras correr S207)
1. Pesos musculares: en el script bflh/semimem/semiten=2; en MuscleConstants.xlsx y en Gloria 0,9. Cuales usaste en comak\Generic? El xlsx no se lee en el script: es solo referencia?
2. MuscleAnalysis: tu carpeta joint-mechanics tiene 19 .sto; nuestro JM solo ForceReporter. Que paso/script lo genera?
3. MTP: en nuestra IK mtp_angle_l/r quedan en 0 constante (modelo con mtp libre); en tu S207_ik.mot varian unos grados. Como obtuviste esa IK?
4. EMG_NEW.mat (S207\Output) trial 16: vaslat_l duplicada (cols 11 y 19), falta vasmed_l. Cual columna es vasmed_l? Normalizacion de EMG_NEW (pico ~0,87) vs EMG.mat (1,0)?
5. contact_energy_weight: 0 en tu script y en el de Gloria; mi pipeline usa 100. Por que 0? Que ajustes de COMAK usaste en S207 (settle de 5 pasos)?
6. Tiempo de un COMAK de ciclo completo en vuestras maquinas y con que contacto (el mio: no lineal, no lumped, E=5 MPa, ~5 s/frame).
7. JM: como se definen las regiones de contacto (0..5)? No suman el total. Y por que los musculos de JM salen no fisicos con muscles=all?
8. Artefacto PF en el frame 2 (t=1,55): lo excluis?

### Resuelto con Ali el 2026-11-19 (quitar de la lista de preguntas)
- Pesos musculares (script correcto; xlsx no se lee) y MuscleAnalysis (tesis de Miel, no necesario). EMG: sigue pendiente, Ali lo esta revisando.
