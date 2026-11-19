# Reunión: dónde estamos y qué propongo

Resumen corto. El detalle está en `notes/ku_leuven_stay_plan.md` y `notes/plan_para_reuniones.md`. Actualizado el 12 de noviembre de 2026 (reunión con KU Leuven).

## 0. Acuerdo de la reunión del 12 de noviembre

El grupo me comparte sus códigos, ya actualizados (**ya no son Python 2.7**). Plan en 4 fases:

1. Aprender a ejecutar el pipeline completo con **su protocolo de marcadores** y el modelo **genérico**.
2. Aplicar el pipeline completo con **mi protocolo (Helen Hayes)** y el modelo **genérico** (línea base).
3. Aprender a ejecutar el pipeline completo con su protocolo y la **geometría personalizada**.
4. Aplicar la personalización con el pipeline completo y **mi protocolo**.

**Decidido: se usa nuestro BCPD** aunque el grupo tenga su morphing, porque su personalización parte de segmentaciones manuales y BCPD es automático (y cubre el cartílago). "Protocolo de marcadores" = marcadores de marcha en los sujetos, no los landmarks de las mallas. Su pipeline cubre de escalado a JM; la fase 1 comprueba además si el escalado queda igual de bien con su protocolo de marcadores que con el mío. Me ayuda **Ali Abedi** (reunión cada miércoles). La reunión con Renate está programada y mi mensaje enviado (responderá allí). Pendiente de ver con los códigos: dónde está su protocolo de marcadores y qué incluye su personalización. Lo preparado hasta ahora (modelo reasignado, paquete BCPD, protocolo de landmarks) sigue en pie para las fases 3–4. Estado a 13 nov: repo nuevo del grupo clonado (rama `pyt38osim43`); Ali me dará datos de ejemplo; BCPD de Renate recibido (solo fémur y tibia; puntos extra por confirmar con ella). Inventario en `notes/inventario_estancia_2026-11-13.md`. Ali compartió el **PhD Starter Pack** (OpenSim JAM 4.3, guía, sujeto de práctica S207 con datos completos y 3 scripts corregidos que se usarán en lugar de los del repo); faltan los datos de segmentación. Inventario en `notes/inventario_phd_starter_pack_2026-11-13.md`. Plan paso a paso de la fase 1 en `notes/fase1_plan_2026-11-13.md`. Lo de las secciones 1–5 es anterior a la reunión; la decisión sobre Python 2.7 (8) queda superada, y el acceso al BCPD de la compañera (2) sigue abierto.

## 1. Dónde estamos

**Objetivo:** (WP-A) medir la forma de la rodilla en mujeres con KOA y (WP-B) personalizar el modelo COMAK con esa geometría para ver cuánto cambian las fuerzas y la localización del contacto.

**Lo que ya existe en el grupo** (Killen 2024, Willems 2024): un pipeline que personaliza el modelo COMAK con la resonancia (huesos y cartílago segmentados sustituyen a los genéricos; inserciones movidas con *host-mesh fitting*; calibración automática de ligamentos y músculos). Está en Python 2.7, es de código abierto y lo he leído. Con n = 1 reportan cambios del 30–35 % en la presión de contacto, sin validación contra datos medidos.

**Lo que aporto:** el cartílago no se puede segmentar en nuestras voluntarias, así que **se deforma desde el genérico con BCPD** (con la herramienta de BCPD de una compañera de grupo, que me la compartiría y me enseñaría a usarla). Además, una cohorte real de mujeres con KOA y la relación con la morfometría.

**Datos (inventario de segmentaciones):**
- 129 sujetos en el Excel (85 mujeres). MRI con la persona tumbada. 4 mallas por paciente: fémur, tibia, rótula y peroné (sin cartílago).
- **73 sujetos tienen segmentación; 56 no** (38 de 41 STRATO y 18 HOLOA). Mi compañera las seguirá haciendo en los próximos meses.
- **69 sujetos tienen la rodilla afectada completa** (42–43 mujeres; 39 con marcha procesada).
- Cobertura de hueso casi igual que las mallas del modelo (fémur ~111–118 mm frente a 113; tibia ~77–92 frente a 90). Apenas hará falta recortar.
- Mallas muy densas (~200 000 vértices el fémur): hay que submuestrear.
- Pilotos candidatos con segmentación completa: HOLOA_002, 030, 045, 094, 103, 112, 126, 141, 143, 167, 174, 176, 195, 204.

**Lo que mi compañera me ha contestado (BCPD):** su plantilla de partida es el modelo **Open-knee** (no el de COMAK), conserva el orden de los vértices, interpola el cartílago a partir del hueso, guarda el campo de deformación y su versión ajustada puede mover **puntos extra** dentro del algoritmo (como las inserciones). Sus salidas están en coordenadas del escáner y espeja las rodillas izquierdas. Aún no tiene resultados con la plantilla nueva.

**Mi propuesta:** que me **comparta su BCPD** y me enseñe a usarlo, para ejecutarlo yo con las **mallas de Lenhart como fuente** y las inserciones como puntos extra, empezando por 2 pilotos. Yo preparo el paquete de entrada. La propuesta original de la estancia ya pone este paso en mi parte. Si no pudiera compartirlo, que lo ejecute ella para los pilotos.

**Lo que aún no sé:** qué plano usa para espejar y cuándo tendrá resultados; los valores de sus parámetros; si el lado `Left/Right` del libro es fiable más allá de 3 rodillas derechas verificadas; el entorno de Python 2.7 del grupo no está instalado en mi equipo.

## 2. Lo que ya está hecho

**Preparación y lectura**
- Plan técnico de las 12 semanas (WP-A y WP-B, ~60 tareas, 16 decisiones abiertas) y este resumen para reuniones.
- Leídos el pipeline del grupo (código, guía de instalación y guía de uso) y cuatro trabajos: Killen 2020, Killen 2024, Willems 2024 y el preprint de Stansfield 2025 (otro grupo, otro modelo, sin COMAK).
- Detectado que la guía de uso del grupo está vacía y que la instalación tiene discrepancias menores con el repositorio.

**Datos**
- Inventario de las segmentaciones contra tu Excel de estado, con un script de solo lectura (`morpho/inventory_segmentations.py`): 129 sujetos, 73 con segmentación, 69 con la rodilla afectada completa (resultados en la sección 1).
- Medidos 3 pilotos (HOLOA_002, 045 y 174): mallas cerradas, en mm, normales hacia fuera; cobertura de hueso casi igual a la del modelo. Los ejes parecen los del escáner (tipo LPS), comprobado solo en 3 rodillas derechas.

**Modelo OpenSim (`personalisation/`)**
- Extraídos los 296 puntos de inserción y los 39 wraps del modelo COMAK, con su distancia a la malla ósea.
- **Reasignados 16 puntos y 8 wraps** de la zona de la rodilla a los cuerpos que deformará BCPD, con la misma lista que usa el grupo. Modelo nuevo: `lenhart2015_reassigned.osim` (el original no se toca).
- **Verificado en OpenSim (MATLAB):** 1 080 longitudes de músculos y ligamentos en 9 posturas, diferencia máxima de 1,7·10⁻¹⁵ m. Mover los puntos no cambia la física.
- **Paquete de entrada para BCPD listo** (`personalisation/output/bcpd_source/`): 7 mallas de Lenhart en mm (hueso y cartílago de fémur, tibia y rótula, y peroné) y 183 puntos extra (inserciones y centros de wraps), con el orden de vértices conservado. Probado con una vuelta completa (de la malla del modelo al paquete y de vuelta, error de ~10⁻¹⁰ m).
- Hallazgo: los 9 puntos de la tibia que parecían lejos de la malla son inserciones en el peroné, que tu cohorte sí tiene segmentado. Queda por decidir con el grupo si se mueven 2 candidatos más.

**WP-A: landmarks y morfometría (`morpho/`)**
- **Protocolo v0.1:** 23 landmarks (8 de fémur, 11 de tibia, 4 de rótula), con los 6 que necesita el pipeline del grupo. Define cada punto, los ejes, los descriptores y un plan de fiabilidad (`notes/protocolo_landmarks_v0.md`).
- **Herramienta de marcado 3D** (`pick_landmarks.py`): probada sin ventana. El uso interactivo con ratón y teclado está pendiente de que lo pruebes tú.
- **Cálculo de ~25 descriptores** (`descriptors.py`): anchuras, radios de cóndilos, pendiente tibial, índice de Insall-Salvati, posición relativa fémur-tibia, espacio articular. Probado con geometría sintética, incluidos los signos de los ángulos y la rodilla izquierda reflejada.

**Coordinación**
- Enviadas las preguntas a mi compañera de BCPD y recibidas sus respuestas (ver sección 1). Redactada mi respuesta con la propuesta de fuente Lenhart: `notes/mensaje_companera_bcpd_2.md`. **Pendiente de enviar.**

**Aún no hecho:** marcar landmarks en ningún paciente; instalar el entorno del grupo; crear `validation/check_outputs.py`; confirmar el lado `Left/Right` con más sujetos; ninguna simulación COMAK personalizada.

## 3. Qué quiero decidir en la reunión

1. **Cartílago:** morfado con el grosor genérico. No refleja el adelgazamiento de la artrosis, lo declaro como limitación. ¿Hay que ajustar el grosor (por ejemplo por grado KL)?
2. **Uso de su BCPD:** su plantilla es Open-knee, no la de COMAK. ¿Puede compartirme su versión ajustada (con permiso y reconocimiento de su trabajo) para ejecutarla yo con las mallas de Lenhart como fuente y las inserciones como puntos extra, empezando por 2 pilotos? ¿Cuándo podría enseñármela, dado que está mejorando la plantilla?
3. **Pilotos:** propongo HOLOA_002 y HOLOA_045 (rodilla derecha, sin espejo, con segmentación y COMAK completados).
4. **Protocolo de landmarks:** ¿se aprueban los 23 landmarks (unos 20–30 minutos por rodilla) y los descriptores? ¿Qué definiciones de Willems 2024 replicar y qué error de landmark es aceptable?
5. **Muestra:** ¿empezamos con los 69 que tienen datos y vamos añadiendo? Hay además 3 pacientes (HOLOA_037, 116, 173) con la rodilla afectada derecha pero solo la izquierda escaneada, y 4 ids con segmentación que no están en el Excel (1028, 1111, 1190, 1208).
6. **Marcha:** hay 34 sujetos sin procesar (26 mujeres). ¿Se procesarán?
7. **Resonancia tumbada:** haré simulaciones de asentamiento de tibia y rótula. ¿Existe algún registro del ángulo de flexión durante el escáner?
8. **Entorno:** ¿quién puede ayudarme con Python 2.7, OpenSim 4.0 y MeshLab 2016.12?
9. **Reasignación de puntos:** ¿movemos también `semiten_r[2]` y el wrap `AMisch_at_condyles_r`, que el pipeline del grupo no mueve?
10. **Qué comparar y con cuántos sujetos:** fuerzas de contacto y su localización, y cinemática secundaria; COMAK tarda ~20–40 min por ciclo.

## 4. Qué haré a continuación

| # | Tarea | Estado |
|---|---|---|
| 1 | Mensaje a Renate (BCPD) y reunión para acordar el formato | Mensaje enviado; reunión programada |
| 2 | Recibir los códigos del grupo, instalarlos y ejecutar su ejemplo (fase 1) | Pendiente |
| 2b | Comprobar que mis marcadores Helen Hayes encajan con el pipeline (fase 2) | Pendiente |
| 3 | Marcar landmarks en los 2 pilotos y repetirlos para medir la fiabilidad | Herramienta lista, falta probarla y marcar |
| 4 | Medir el resto de pilotos y confirmar el lado con más sujetos (izquierdos y los 7 con ambas piernas) | 3 pilotos medidos |
| 5 | Preparar el modelo OpenSim para recibir la deformación | **Hecho y verificado** |
| 6 | Crear `validation/check_outputs.py`, que el pipeline exige y todavía no existe | Pendiente |

## 5. Riesgos principales

- **Tiempo:** WP-B tiene solo 4 semanas y depende de que mi compañera me comparta su BCPD y me lo enseñe. Plan B: que lo ejecute ella para los pilotos, o usar una implementación pública de BCPD con sus mismos parámetros.
- **Código nuevo del grupo:** puede no instalarse o no encajar con mis marcadores. Plan B: ayuda del grupo; fases 1 y 2 separadas. (El riesgo de Python 2.7 ya no aplica.)
- **Muestra pequeña:** solo hay segmentaciones para 73 sujetos hoy. Plan B: pilotos primero y ampliar.
- **Efecto pequeño:** Killen y Willems encuentran cambios moderados. Planteo WP-B como análisis de sensibilidad.
- **Marcado manual:** 23 landmarks por rodilla es mucho trabajo para toda la cohorte. Plan B: reducir la lista tras la prueba de fiabilidad.
