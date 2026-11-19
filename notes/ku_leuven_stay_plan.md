# Estancia KU Leuven — Plan WP-A (morfometría, sem. 3–5) y WP-B (BCPD, sem. 7–10)

Creado 2026-10-08 (orchestrator + análisis estático de `COMAK/models/lenhart2015_generic/lenhart2015.osim`).
**Revisado 2026-10-08** tras leer el repositorio del grupo (`opensimjampersonalisation`, ver sección 1) y confirmar con Mayra:
no hay cartílago segmentado → el cartílago se **morfa** con BCPD; el entorno del repositorio hay que conseguirlo en KU Leuven.

## Plan revisado tras la reunión con KU Leuven (2026-11-12)

**Acuerdo:** el grupo me comparte sus códigos. **Ya no están en Python 2.7: se han actualizado** (versión de Python, OpenSim y MeshLab por confirmar cuando los reciba). El trabajo pasa a ser **aprender a ejecutar su pipeline completo y después aplicarlo con mi protocolo**, en cuatro fases escalonadas:

| Fase | Qué se hace | Modelo | Protocolo de marcadores | Resultado |
|---|---|---|---|---|
| **1** | Aprender a ejecutar el pipeline completo (Scale → IK → COMAK → JM, el pipeline del grupo abarca todo eso). **Objetivo propio: comprobar si el escalado queda igual de bien con su protocolo de marcadores que con el nuestro** | Genérico | **Del grupo** | Pipeline reproducido; calidad del escalado con su protocolo; checklist de errores |
| **2** | Aplicar el pipeline completo | Genérico | **Mío (Helen Hayes)** | Resultados genéricos con mi protocolo = **línea base** de WP-B |
| **3** | Aprender a ejecutar el pipeline completo con la geometría personalizada | Personalizado | **Del grupo** | Pipeline de personalización reproducido (HMF o BCPD según lo que incluyan sus códigos) |
| **4** | Aplicar la personalización con el pipeline completo | Personalizado | **Mío (Helen Hayes)** | Comparación genérico vs personalizado (fuerzas de contacto, localización, cinemática secundaria) |

("Protocolo de marcadores" = los marcadores colocados en los sujetos para la marcha (confirmado 2026-11-12). El grupo usa el suyo; yo uso Helen Hayes. No son los landmarks anatómicos de las mallas de WP-A, que son aparte.)

**Lógica del orden:** cada fase cambia una sola cosa respecto a la anterior (1→2: protocolo de marcadores; 2→4: geometría; 1→3: geometría). Así, cualquier diferencia se puede atribuir a una causa. La 2 es la comparación genérica de la 4; la 1 y la 3 son de aprendizaje y de control (¿reproduzco lo que hace el grupo?).

**Criterios para dar cada fase por cerrada** (comprobación con `validation/check_outputs.py` tras cada etapa; el script aún no existe, ver P10):
- Fase 1: obtengo con su ejemplo y su protocolo los mismos resultados que ellos (o diferencias explicadas).
- Fase 2: pipeline completo sin errores sobre los pilotos HOLOA_002 y HOLOA_045 con mis marcadores.
- Fase 3: el modelo personalizado de su ejemplo pasa `initSystem()`, flexión pasiva sin contactos anómalos (B41d) y COMAK converge.
- Fase 4: lo mismo sobre HOLOA_002 y HOLOA_045 con mi protocolo; después ampliar sujeto a sujeto (B58).

**Cómo encaja con lo ya hecho:**
- El trabajo de `personalisation/` (puntos reasignados, paquete `bcpd_source`) y `morpho/` (landmarks y descriptores) **sigue siendo válido**, pero pasa a ser material para las fases 3–4 y para WP-A. No se descarta; se confronta con lo que traiga su código actualizado (puede que ya incluya la reasignación de puntos y el paso de landmarks).
- **BCPD (decidido 2026-11-12):** aunque el grupo tenga su propio morphing, **se usa nuestro BCPD**. Motivo: su personalización parte de segmentaciones **manuales** de cada estructura, y BCPD es **automático** (deforma el genérico sin segmentar a mano, y además cubre el cartílago, que no se puede segmentar). Entonces: la fase 3 aprende su pipeline (con su geometría/HMF) como referencia, y en la 4 la geometría personalizada sale de BCPD. Comparar BCPD con HMF queda como control. Lo que sigue abierto es qué incluyen sus códigos y el acceso al BCPD de la compañera (D16).
- **Python 2.7:** deja de ser un bloqueo (P12, P13b y el riesgo de entorno se reescriben cuando se vea la nueva versión).
- WP-A (landmarks, morfometría) sigue en paralelo y alimenta la fase 4.

**Siguientes pasos inmediatos:**
1. Recibir los códigos y la documentación; anotar versiones (Python, OpenSim, MeshLab) y si hay datos de ejemplo.
2. Instalar el entorno en un directorio aparte (sin tocar el repo del grupo ni el de upstream) y ejecutar su ejemplo (fase 1).
3. Pedir al grupo: sus marcadores y modelo de ejemplo, qué sujeto usar, quién me ayuda y fecha de la siguiente reunión.
4. Mientras tanto: probar la herramienta de marcado con HOLOA_002 y crear `validation/check_outputs.py`.
5. Verificar que mi pipeline de marcadores (Helen Hayes) es compatible con el modelo del grupo (nombres de marcadores, escalado) antes de la fase 2.

**Coordinación (2026-11-12):**
- **Apoyo en Leuven: Ali Abedi.** Reunión **cada miércoles**.
- **Renate (compañera del BCPD):** reunión ya programada; mi mensaje (`notes/mensaje_companera_bcpd_2.md`) está enviado y me responderá las cuestiones en esa reunión.
- **El pipeline del grupo cubre de escalado a JM** (confirmado). La fase 1 sirve además para comparar la calidad del escalado entre su protocolo de marcadores y el nuestro (Helen Hayes); métricas posibles: error de marcadores tras el escalado, factores de escala por segmento y error de IK (RMS por marcador).

**Estado del código (2026-11-13, detalle en `notes/inventario_estancia_2026-11-13.md`):**
- Repo nuevo del grupo clonado en `D:\mayra\Descargas\opensimjampersonalisation_new`, **rama `pyt38osim43` activa** (Python 3.8, OpenSim 4.3; la calibración de ligamentos y músculos ya está en Python). **Faltan en el repo** los datos de ejemplo y `setupFiles/` (setup de escalado y modelo): **Ali me dará los datos de ejemplo**. El protocolo de marcadores del grupo se ve en el modelo (31 marcadores, frente a los 22 del nuestro) y en el setup de escalado.
- BCPD de Renate recibido (licencia: se puede usar; Python 3.12 + Blender). Solo registra fémur y tibia, y no vi una opción de puntos extra en su código: hay que **verificarlo con ella en su reunión** (ya programada). No se da por hecho.
- La personalización del grupo pide por interfaz hueso y cartílago segmentados: nosotras sustituiremos el cartílago por el morfado.

**Starter Pack de Ali (2026-11-13), detalle en `notes/inventario_phd_starter_pack_2026-11-13.md`:** trae OpenSim JAM 4.3 para MATLAB (sin instalar), una guía del grupo, el sujeto de práctica **S207** (rodilla izquierda; modelo escalado, setup de escalado, TRC/MOT, resultados COMAK/JM, marcadores y pesos), literatura de MSK y FE, y el flujo de elementos finitos de Renate. **Para la fase 1: seguir la guía (ejemplos `exampleWalking` y `exampleWalkingMuscleCoordination`, luego S207).** Faltan los datos de segmentación para la personalización (Ali los subirá). Ali envió 3 scripts de personalización/optimización de wraps: **son las versiones corregidas y son las que se usan** (no las del repositorio). Comprobar con Ali el aparente error de sangría del optimizador (solo aplicaría el último wrap). Marcadores: el grupo usa clusters de 4 en muslo y pierna (47 en el modelo), tú 22 con barras de 2.

**Plan de la fase 1 (2026-11-13):** `notes/fase1_plan_2026-11-13.md` (34 pasos en 6 bloques, decisiones D1–D7 y preguntas para Ali). **Comparación de escalado: opción (iii)** (S207 con ambos subconjuntos de marcadores, como sustituto aproximado). **Escalado de S207 reproducido (2026-11-16):** factores de escala y masas idénticos a los del grupo; 40 de 43 marcadores coinciden (<0,5 mm), C7, T10 y CLAV difieren (19–50 mm; por aclarar con Ali). Detalle en `notes/fase1_plan_2026-11-13.md`. Copia corregida del optimizador de wraps (todos los wraps) en `opensimjampersonalisation_ali\`. **Respuestas de Ali (2026-11-16, tabla en `notes/fase1_plan_2026-11-13.md`):** usar `osimJAMPlugin.dll`; `mayavi` fuera; el setup de escalado está en la carpeta del sujeto; cambiar masa y lado por sujeto; los 43 marcadores son del protocolo HappyJoints; mi modelo escalado debe coincidir con `S207_scaled_left.osim`; en el optimizador deben actualizarse **todos** los wraps. **Entorno Python del grupo instalado en `D:\mayra\envs\osim43` (2026-11-13)**; falta MeshLab y probar el escalado con S207. **D2 resuelta: se reproduce el flujo exacto del grupo en Python** (pasos en `notes/fase1_entorno_python_2026-11-13.md`). **El grupo escala con el `ScaleTool` estándar** (por medidas entre pares de marcadores) más un paso propio que escala las mallas de contacto. Scripts corregidos de Ali copiados a `D:\mayra\Descargas\opensimjampersonalisation_ali\`.

**Preguntas abiertas para el grupo:** ¿dónde está su protocolo de marcadores?; ¿qué incluye la versión nueva en personalización (HMF, BCPD, ambos)?; ¿dónde está el ejemplo y los datos?; y las del BCPD de la compañera (D16), que responderá en su reunión.

> Las secciones siguientes son del plan anterior (2026-10/11). Donde mencionan Python 2.7, entorno HMF o el orden BCPD→HMF, quedan pendientes de revisar con los códigos nuevos.

## 0. Hallazgo clave: cómo define el modelo las inserciones

- **Músculos y ligamentos = `<PathPoint>`**: cada uno es `(socket_parent_frame, location xyz en m)` en el frame del body.
  **No son vértices de malla ni tienen vertex ID.** Su único identificador estable es el nombre (`MCLs1-P1`, `vasmed_r-P3`…).
- 45 músculos Millard, 76 ligamentos Blankevoort1991 (`slack_length`, `linear_stiffness`), 296 PathPoints y
  39 wrap objects analíticos (elipsoides y cilindros).
- Geometría de rodilla: 6 STL ASCII en el frame del body (`femur_distal_r`, `tibia_proximal_r`, `patella_r`).
  Vértices únicos: fémur hueso 32015, cartílago 15179; tibia 19153 / 4453; rótula 8656 / 3110.
  Cubren solo ~11 cm de fémur distal y ~10 cm de tibia proximal.
- 3 `Smith2018ContactMesh` (cartílago, `mesh_back_file` = hueso, grosor variable). `socket_scale_frame=/ground`:
  ScaleTool **no** los escala, pero sí escala los PathPoints → riesgo de desacople.
- Distancia de las inserciones a la superficie ósea genérica:
  - femur_distal_r: 69 puntos (ligamentos), máx 1.9 mm.
  - patella_r: 25 puntos, máx 1.5 mm.
  - tibia_proximal_r: 61 puntos, mediana 1.1 mm, **9 puntos >5 mm** (máx 14 mm).
  - femur_r (38 puntos) y tibia_r (35 puntos): **sin malla de rodilla** (cadera, vastos, gemelos, pata de ganso…).
- Las 33 carpetas de `processed_data` usan las STL genéricas (mismo md5), excepto STRATO_001.

**Consecuencia:** BCPD se aplica a los vértices de las STL; el índice de vértice es el ID (conservar orden y conectividad).
Las inserciones y los wraps no están en esa nube y se transportan con el campo de deformación:
(a) interpolación del campo BCPD en cada PathPoint; (b) triángulo más cercano + baricéntricas + offset normal.

## 1. Línea base del grupo: `opensimjampersonalisation` (Killen, KU Leuven)

Ruta local: `D:\mayra\Descargas\OneDrive - Universitat Pompeu Fabra\PhD_Mayra\COMAK_KU\opensimjampersonalisation`
(solo lectura; es del grupo). Misma familia de modelo que la tuya (Lenhart2015 / COMAK / OpenSim JAM). Es el trabajo posterior
a Killen et al. 2020 y sí cubre ligamentos y contacto. Pendiente de leer: `documentation/Installation.docx`, `UserGuide.docx` y el artículo "JOB".

**Qué hace `createPersonalisedModel.py`:**
1. Entradas: segmentaciones (hueso y cartílago de fémur, tibia, rótula), un XML con 6 landmarks
   (`femMedCond`, `femLatCond`, `patSup`, `patInf`, `patLat`, `patMed`) y el modelo COMAK ya escalado.
2. Reorienta ejes, pasa mm→m, alinea la segmentación del fémur con el fémur genérico escalado (ajuste rígido, MeshLab para remuestrear/suavizar) y aplica la misma transformación al resto.
3. Define frames locales con los landmarks (KJC = punto medio de cóndilos; frame de rótula) y mueve las articulaciones `femur_femur_distal` y `pf`.
4. **Hueso y cartílago: los sustituye por las STL de la persona** (actualiza `mesh_file` y `mesh_back_file` de los contactos). Aquí no hay morphing.
5. **Inserciones y wraps:** por cada body (`femur_distal`, `tibia_proximal`, `patella`) hace registro rígido+escala del hueso genérico escalado hacia el hueso de la persona y luego *host-mesh fitting* (HMF, `gias2`). Aplica ese campo a los PathPoints y a las posiciones de los wraps ("passive points"); hay variante que proyecta al vértice más cercano. Es nuestro método (a).
6. Si no hay peroné segmentado, devuelve LCL1-4 y PFL1-5 (punto P2) a la posición genérica escalada.
7. Fija a mano los cuadrantes de `Capsule_`, `Med_Lig_`, `Med_LigP_` y `PatTen_`.

**Otros scripts:**
- `moveSelMuscPaths.py`: *antes* de personalizar, pasa puntos concretos (bflh, bfsh, gaslat, gasmed, grac, sart, semimem, semiten, soleus, tfl, addmagIsch, ITB1) y 8 wraps de `femur_r`/`tibia_r` a `femur_distal`/`tibia_proximal`, para que la deformación los alcance. **Esta es la política que resuelve D3.**
- `muscleLigamentCalibration.m`: barre flexión −5…120°, toma la tensión relativa del genérico escalado y la longitud del personalizado, y fija `slack_length = media(L / tensión)`. Coincide con nuestra regla `slack_new = L_ref_pers/(1+eps_ref)`.
- `muscleLigamentPathOptimisation.py`: optimiza parámetros de wraps/vía-puntos con enjambre de partículas (`pyswarm`): suavidad, similitud de patrón con literatura, sin penetración ni cambio de polaridad.
- `scaleCOMAKmodel_popups.py`: escala el modelo y sus mallas de contacto.
- `genericModels/`: modelos derecho e izquierdo (`_mirror`), con puntos ya reasignados (`_updMuscPaths`), y `secondary_coordinate_constraint_functions_{l,r}.xml`.

**Documentación del repositorio (leída 2026-10-08):**
- `Installation.docx` está completa y es instalable por una misma persona; no depende de que otro tenga el entorno funcionando (P12 pasa a ser opcional). Requisitos:
  - Windows 10/11 (solo probado ahí).
  - **OpenSim 4.0** (descarga de versiones anteriores en SimTK) + `jam_plugin.dll` en `C:\OpenSim 4.0\plugins`. La personalización usa la API 4.0; el modelo resultante sí corre en OpenSim JAM 4.0–4.3, o sea, en tu pipeline MATLAB.
  - **Python 2.7** con Anaconda: `conda create --name osimjam --file osimjam_env.txt`; copiar los módulos propios a `site-packages`; `pip install` de ipython, xmltodict, meshlabxml, pyside, keyboard, easygui, xlsxwriter; API de OpenSim 4.0 para Python (si falla con "bad marshal", añadir `zip_safe = False` en su `setup.py`); `pip install gias2-0.6.5-py2-none-any.whl`; copiar `etc/` al entorno para que OpenSim 4.0 quede primero en el PATH.
  - **MeshLab 2016.12 exacta**: es la única versión compatible con la API de Python que usa.
- `UserGuide.docx` está **casi vacío**: los apartados "File preparations" y "How to run/use the code" solo tienen el título. Solo hay dos consideraciones útiles (ver abajo). El formato de entrada hay que sacarlo del código.
- Discrepancias entre el documento y el repositorio (posibles tropiezos al instalar):
  - El documento habla de la carpeta `dependentPackages`; en el repositorio es `forInstall/customModules`.
  - Pide copiar solo `osimProcessing` y `meshEditting`, pero `muscleLigamentPathOptimisation.py` también importa `ligamentWrappings`, que se añadió después en un commit. Hay que copiar los tres.
  - La comprobación final importa `shapeFitting`, y `meshEditting` no tiene ese archivo. Esa línea fallará; no es un fallo de instalación.
  - `osimjam_env.txt` es una lista explícita con URLs de 2019-2020 (algunas de `repo.continuum.io`). Puede que alguna ya no resuelva. No lo he comprobado.

**Consideraciones de la guía (importan para BCPD):**
1. **Suavidad de la malla de cartílago.** Es el factor que más afecta a la convergencia del modelo. Hay que revisar normales aberrantes y caras raras (ellos usan MeshLab). Un cartílago morfado con BCPD tiene que cumplir esto también.
2. **Simulaciones de asentamiento (settling).** Si la persona estaba tumbada boca arriba en la resonancia, la posición de tibia y rótula respecto al fémur puede estar mal. Se hacen dos simulaciones: una con todos los grados de libertad bloqueados salvo los de la rodilla (menos la flexión) para asentar la tibia, y otra con solo los de la rótula abiertos. La posición resultante pasa a ser la posición por defecto del modelo.
3. Tras construir el modelo conviene correr el ejemplo de flexión pasiva de OpenSim JAM y mirar los contactos en ParaView: detecta contactos raros rápido.

**Formato de entrada (sacado del código, no de la guía):**
- El XML de landmarks se lee con `readPointsXML`: elementos `<Point>` con `<Name>` y `<Coordinate>` (tres números). Nombres esperados: `femMedCond`, `femLatCond`, `patSup`, `patInf`, `patLat`, `patMed`.
- Hay que marcar a mano, con una herramienta interactiva por sujeto, los puntos que definen los ejes (`xPos`, `xNeg`, `yPos`, `yNeg`, `zPos`, `zNeg`) para convertir los ejes de la imagen a los de OpenSim.
- Entradas STL de hueso y de cartílago: en tu caso solo hueso; el cartílago se sustituye por la versión morfada del genérico.

**Problemas prácticos:**
- Entorno **Python 2.7** (conda, `gias2` 0.6.5, VTK 6.3, Mayavi, Tkinter), OpenSim 4.0 y MeshLab 2016.12. Se puede instalar uno mismo con la guía; si algo falla, preguntar al grupo (P12).
- Usa un modelo izquierdo aparte. Nuestro pipeline es solo `side='r'` + espejo: las mallas de la persona se espejan a derecha antes de entrar.

## 2. Qué cambia respecto al plan inicial

1. WP-B pasa a ser **"BCPD como alternativa a HMF" dentro del pipeline del grupo**. Entregable adicional: comparación BCPD vs HMF.
2. **Sin cartílago segmentado** → el cartílago genérico se morfa con el campo de BCPD. Decisión D7 cerrada.
   Limitación a documentar: el grosor del cartílago queda en el del modelo genérico, así que no captura el adelgazamiento propio de KOA. Consecuencia a vigilar: el cartílago morfado debe seguir apoyado sobre el hueso morfado (ver B16b).
3. Se reutilizan del grupo: política de reasignación de puntos (D3), calibración de ligamentos, optimización de wraps, manejo del peroné y la lista de 6 landmarks.
4. La lista de landmarks de WP-A (A1) debe **incluir los 6 landmarks del pipeline del grupo** para que el alineamiento sea compatible.
5. **BCPD: se usa la herramienta de una compañera de grupo** (que también hace la estancia), que tiene una versión ajustada de BCPD para sus modelos de elementos finitos. La propuesta original de la estancia pone el registro con BCPD en mi parte (semanas 7–10), así que **lo ideal es que ella me pase su BCPD y me enseñe a usarlo, y que lo ejecute yo** con las mallas de Lenhart. Si no fuera posible, la alternativa es que lo ejecute ella para los pilotos. Las tareas de ejecución de BCPD (B11–B13, B20–B22) son mías con su herramienta; ella aporta código, parámetros y apoyo. Ver D16 y la sección 5.

## 3. Datos disponibles (`subject_comak_status.xlsx`, versión del 2026-10-13)

Confirmado por Mayra: MRI con la persona tumbada; segmentaciones de fémur, tibia, rótula y peroné; datos de marcha para todos los sujetos con imagen. El Excel no tiene columna de imagen, así que la lista del Excel se toma como la lista de sujetos con imagen.

| | Total | Mujeres |
|---|---|---|
| Sujetos | 129 (88 HOLOA, 41 STRATO) | 85 (51 HOLOA, 34 STRATO) |
| Rodilla afectada (`OA Side`) | R 73, L 56 | R 47, L 38 |
| Marcha procesada (`Motion Data Available`) | 95 sí, 34 no | 59 sí, 26 no |
| COMAK completado (`COMAK Completed`) | 77 sí, 52 no | 45 sí, 40 no |
| Grupo (conservador / artroplastia) | 79 / 48 (2 sin dato) | 53 / 31 (1 sin dato) |

Notas:
- "Marcha procesada = No" significa que aún no se ha procesado, no que falten datos.
- "COMAK completado = Sí" no siempre significa que haya funcionado: hay notas de fallo en varios (HOLOA_083, 115, 131, 142, STRATO_007). Mirar las columnas de notas antes de elegir un piloto.
- Mujeres con rodilla izquierda afectada: 38 → su geometría y su marcha se espejan a derecha (metodología de CLAUDE.md).
- El grupo de artroplastia tiene artrosis más grave: esperar más osteofitos y peor ajuste de BCPD.
- Faltan datos en STRATO_027 (sexo y grupo) y STRATO_041 (grupo). HOLOA_182 tiene una nota de verificar pierna y sexo.

**Candidatos a piloto (22):** mujeres, rodilla afectada derecha (sin espejo), marcha procesada, COMAK completado y sin notas de fallo: HOLOA_002, 030, 045, 094, 103, 112, 126, 141, 143, 167, 174, 176, 181, 185, 195, 197, 204 y STRATO_002, 004, 009, 011, 016. Falta cruzar con la lista de sujetos que tienen segmentación (no está en el Excel).

### Inventario de segmentaciones (2026-11-04)

Origen: unidad `A:\Common\BMMB\PROJECTS\InSilicoHealth\Patient_segmentations` (`STL_per_patient`, `Conversion_book.xlsx`). Script: `morpho/inventory_segmentations.py` (solo lectura; salida en `morpho/output/`: `segmentation_inventory.csv` y `segmentation_coverage_by_subject.csv`). El libro da `id_paciente` ↔ nifti y la pierna de cada escaneo (`Left/Right`). Cada paciente tiene 4 STL binarias: Femur, Tibia, Patella, Fibula (sin cartílago).

- 93 carpetas, 338 STL leídas. 73 de los 129 sujetos del Excel tienen segmentación; **56 no** (38 STRATO de 41, 18 HOLOA).
- Rodilla afectada (`OA Side`) escaneada con las 4 estructuras: 69 sujetos (70 con HOLOA_174, cuyas STL fallaron por un corte de red y hay que volver a leer). De ellos, **42–43 mujeres** (23 con rodilla derecha, 19 con izquierda); 39 tienen la marcha procesada.
- Escaneos: 35 solo derecha, 31 solo izquierda, 7 ambas piernas.
- HOLOA_037, 116 y 173 tienen la rodilla afectada derecha pero solo se escaneó la izquierda.
- 8 carpetas vacías (ids 1080, 1175, 1181–1186) y 4 ids con STL que no están en el Excel de estado (1028, 1111, 1190, 1208). Una carpeta (1158) no está en el libro.
- Mallas muy densas: fémur ~320 000–550 000 caras, tibia ~230 000–435 000. Habrá que submuestrear antes de BCPD.
- Pilotos del plan (mujeres, rodilla derecha, COMAK sin fallos) **con segmentación completa: HOLOA_002, 030, 045, 094, 103, 112, 126, 141, 143, 167, 174, 176, 195, 204**. Ningún piloto STRATO tiene segmentación.
- **Medidos 3 pilotos** (HOLOA_002, 045, 174; salida en `morpho/output/pilots_measured/`): todas las mallas son cerradas, con normales hacia fuera y en mm. Longitud a lo largo del eje principal: fémur 111 / 118 / 110 mm, tibia 90 / 77 / 92 mm, peroné 63 / 56 / 59 mm, rótula 42 / 47 / 45 mm. Las STL genéricas del modelo miden 113 / 90 / 65 / 43 mm. **La cobertura de la resonancia es prácticamente igual a la de las mallas del modelo, así que el recorte (B9) apenas hará falta** (HOLOA_045 tiene la tibia ~15 % más corta). Tienen unos 200 000 vértices el fémur y 130 000–160 000 la tibia (el modelo genérico, 32 000 y 19 000): hay que submuestrear.
- Sistema de coordenadas (hipótesis a confirmar): ejes tipo LPS del escáner. En las 3 rodillas derechas la rótula está en x < 0 y más negativa en y que el fémur (anterior = −y), y el fémur está por encima de la tibia (superior = +z). Coincide con `Left/Right = R` del libro.
- Pendiente: confirmar el lado con más sujetos (sobre todo izquierdos y los 7 bilaterales), submuestrear, y medir los demás pilotos.

## 4. Avances técnicos (2026-11-04)

**Modelo OpenSim (carpeta `personalisation/`, tareas B3–B5b):**
- `extract_attachments.py` → `personalisation/output/attachments_points.csv` y `attachments_wraps.csv`: los 296 puntos y 39 wraps, con su distancia a la malla ósea, el margen axial y su categoría. Con el peroné incluido, **ninguno de los puntos de la tibia queda a más de 5 mm de la malla** (los 9 puntos que antes salían lejos son de inserción en el peroné). D3 queda resuelta.
- `reassign_attachments.py` → `COMAK/models/lenhart2015_generic/lenhart2015_reassigned.osim`: mueve los **16 puntos y 8 wraps** de la lista del grupo de `femur_r`/`tibia_r` a `femur_distal_r`/`tibia_proximal_r`, conservando su posición (uniones soldadas de traslación pura). Registro en `personalisation/output/reassignment_log.csv`.
- **Verificación en OpenSim/MATLAB** (`verify_reassignment.m`): 1 080 longitudes de músculos y ligamentos comparadas en 9 posturas, diferencia máxima 1,7·10⁻¹⁵ m. La reasignación no cambia la física del modelo.
- Candidatos adicionales por distancia, para decidir con el grupo: `semiten_r[2]` (5 mm de la malla) y el wrap `AMisch_at_condyles_r` (centro a 18 mm). `sart_r[1]` está en el límite (20 mm) pero el grupo sí lo mueve.

**WP-A (carpeta `morpho/`):**
- `landmark_definitions.py`: 23 landmarks (fémur 8, tibia 11, rótula 4); incluye los 6 que necesita el pipeline del grupo.
- `pick_landmarks.py`: herramienta 3D para marcarlos (ajuste al vértice más cercano; un JSON por rodilla en `morpho/landmarks/`). Probada sin ventana (carga, marcado, deshacer, saltar, guardar); **el uso interactivo con teclado y ratón aún no está probado**.
- `descriptors.py`: calcula los descriptores y sus ejes (fémur y tibia, comparables entre lados). Autotest con geometría sintética (`--selftest`) aprobado, incluidos los signos y la rodilla izquierda.
- `notes/protocolo_landmarks_v0.md`: borrador del protocolo con definiciones, ejes, descriptores, plan de fiabilidad y decisiones para los supervisores.

**Paquete de entrada para BCPD (2026-11-05):** `personalisation/export_bcpd_source.py` genera `personalisation/output/bcpd_source/` con 7 mallas de Lenhart (hueso y cartílago de fémur, tibia y rótula, y peroné) en mm y en el marco de su cuerpo, en `.obj` indexado y `.stl`, y 183 puntos extra (171 inserciones + 12 centros de wraps) en un CSV, más `manifest.json` y `README.txt`. Los vértices conservan el orden de la primera aparición en la STL original y las caras su orden. Prueba de ida y vuelta aprobada (error máximo 5·10⁻¹⁰ m). Módulo `mesh_io.py` para leer y escribir mallas con esa convención.

**Pendiente inmediato:** probar la herramienta de marcado con HOLOA_002; marcar los 2 pilotos; comparar landmarks propios con los de otro observador; decidir con el grupo los puntos extra de la reasignación.

## 5. Respuesta de la compañera sobre BCPD (2026-11-05)

Respuestas (resumidas):
- **Plantilla de partida:** el modelo **Open-knee de primera generación**, que está mejorando. Conserva orden de vértices y conectividad.
- **Cartílago:** no hay segmentación; lo **interpola a partir del morphing del hueso**.
- **Salidas de BCPD:** puede guardar el campo de desplazamiento y los parámetros. Su versión ajustada **interpola puntos extra dentro del algoritmo** (se podrían pasar las inserciones). Lo enseñará en persona.
- **Coordenadas y unidades:** las del objetivo (escáner, mm).
- **Rodillas izquierdas:** las espeja para que todas sean del mismo lado.
- **Resultados:** aún no ha compartido ninguno; tiene los de la plantilla antigua (imperfectos) y puede pasarlos si se piden.

Consecuencias:
1. Estamos en el **caso B** de D16: sus correspondencias son con Open-knee, no con Lenhart. Sus resultados no se pueden usar directamente para el modelo COMAK.
2. **Propuesta:** que me **pase su BCPD ajustado** (código, parámetros y una demostración) y lo **ejecuto yo** con las **mallas de Lenhart como fuente** (hueso y cartílago) y las **inserciones y centros de wraps como puntos extra**, empezando por HOLOA_002 y HOLOA_045. Yo preparo el paquete de entrada (STL en mm, en los marcos de los cuerpos de la rodilla, y un CSV de puntos). Los puntos ya están extraídos (`personalisation/output/attachments_points.csv`) y reasignados (`lenhart2015_reassigned.osim`). Ventajas: no dependo de su disponibilidad, puedo iterar sobre toda la cohorte y el código queda entregado a ambos grupos, como pide la propuesta. Cosas a acordar: permiso para usar su versión (aún sin publicar), cómo se cita o se reconoce su trabajo, y el entorno necesario para ejecutarla. Si no pudiera compartirla, la opción B es que lo ejecute ella para los pilotos.
3. **Plan B:** registrar una sola vez Lenhart contra Open-knee y componer con sus campos (más complejo y propenso a errores), o usar la implementación pública de BCPD con sus mismos parámetros.
4. **Las salidas están en coordenadas del escáner:** hay que llevarlas al marco del modelo con los landmarks (6 del pipeline del grupo) y la transformación inversa. Conviene alinear la fuente (Lenhart) al escáner antes de BCPD, o devolver la transformación.
5. **Espejo:** coincide con la metodología del proyecto (pierna derecha más espejo). Falta saber **sobre qué plano espeja** (¿el eje x del escáner?) y si sus salidas de rodillas izquierdas quedan espejadas.
6. **Tiempo:** no hay resultados hasta que termine la plantilla, así que WP-B no puede depender de ellos a corto plazo. Hasta entonces: landmarks, morfometría, preparación del paquete de entrada y pruebas sobre HOLOA_002.
7. **Pendiente de obtener:** valores de los parámetros (ω, λ, β, γ, submuestreo) y acceso a su versión ajustada de BCPD o a una demostración.

## Prerrequisitos (sem. 1–2)
- P1 ~~Modalidad de imagen~~ **Resuelto (Mayra 2026-10-14): resonancia (MRI), con la persona tumbada.** Falta anotar secuencia y tamaño de vóxel.
- P2 ~~Segmentaciones disponibles~~ **Resuelto: hay segmentaciones de fémur, tibia, rótula y peroné** (sin cartílago utilizable). Falta confirmar que hay una por cada sujeto del Excel.
- P3 Formato, unidades y sistema de coordenadas de las mallas. **Abierto.**
- P4 ~~Pierna adquirida y lado OA~~ **Parcialmente resuelto:** en algunos pacientes se escanearon ambas piernas. La rodilla principal afectada es la columna `OA Side` de `subject_comak_status.xlsx` (R/L); usar esa pierna. Falta anotar qué pierna(s) hay en cada archivo.
- P5 ~~FOV por estructura~~ **Medido (2026-11-04, 3 pilotos: HOLOA_002, 045, 174): la cobertura de la resonancia es prácticamente igual a la de las STL genéricas** (fémur 111 / 118 / 110 mm frente a 113; tibia 90 / 77 / 92 mm frente a 90; peroné 56–63 frente a 65; rótula 42–47 frente a 43). Aunque la diáfisis es corta, el recorte (B9) apenas hará falta; la excepción es HOLOA_045, con la tibia ~15 % más corta. **Peroné disponible** (no hace falta la rutina de reposición de LCL/PFL del grupo). Queda comprobar la cobertura en el resto de pilotos y, si algún sujeto queda corto, que sus inserciones más proximales del fémur o más distales de la tibia se queden con el escalado genérico, como en el pipeline del grupo. Ver el inventario (sección 3).
- P6 ~~Sujetos con imagen y marcha~~ **Resuelto: todos los sujetos con imagen tienen marcha; la lista es la del Excel.** La columna `Motion Data Available` indica si ya está procesada, no si existe (ver sección 3).
- P7 Política de datos (¿trabajo in situ?).
- P8 [executor] `bcpd -h` en Windows.
- P9 [executor] `git diff --stat COMAK/models/lenhart2015_generic/Geometry` (la referencia debe ser la upstream).
- P10 [code-writer] Crear `validation/check_outputs.py` (`--subject`, `--stage ik|comak|jm`). **Hoy no existe.**
- P11 [executor] Probarlo sobre un sujeto ya procesado.
- **P12 [user/sup] ~~Instalar el entorno siguiendo `Installation.docx` (Python 2.7…)~~ Cambiado el 2026-11-12: el grupo me pasa códigos actualizados (ya sin Python 2.7). Instalar según su documentación nueva (fase 1); `Installation.docx` queda como referencia de la versión antigua.**
- **P13 [user] Leer el artículo del pipeline: Killen BA, Willems M, Jonkers I (2024), "An open-source framework for the generation of OpenSim models with personalised knee joint geometries for the estimation of articular contact mechanics", J Biomech, doi:10.1016/j.jbiomech.2024.112387 (solo leído el resumen). Relacionado: Willems et al. 2024, J Orthop Res, doi:10.1002/jor.25934 (variación de forma de la rodilla e impacto en la carga articular). (`Installation.docx` y `UserGuide.docx` ya leídos: ver sección 1; la guía de uso está vacía, así que hay que preguntar al grupo por la preparación de archivos.)**
- **P13b [executor] Verificar la instalación: importar `osimProcessing`, `meshEditting` y `ligamentWrappings` en Python 2.7 (sin la línea de `shapeFitting`, que no existe).**
- **P14 [user/sup] Confirmar con el supervisor: BCPD se integra en el pipeline del grupo y se compara con HMF; el cartílago se morfa (confirmado por Mayra).**

## WP-A — Morfometría (sem. 3–5)
- A1 [user/sup] Conjunto de landmarks. Incluir `femMedCond`, `femLatCond`, `patSup`, `patInf`, `patLat`, `patMed` (compatibilidad con el pipeline del grupo) más los propios de morfometría (surco troclear, escotadura, espinas tibiales, centros y bordes de platillos, TAT…).
- A2 [user/sup] Descriptores. Base: los 8 modos de Willems 2024 (alineación frontal, rotación tibial, posición AP y ML de la tibia, anchura femoral, tamaño de cóndilo medial/lateral, anchura intercondílea, espacio articular medial/lateral) más ángulo del surco, radios condilares, pendiente tibial y profundidad de platillos.
- A3 [user/sup] Protocolo de landmarking v0.1 (software, orden, osteofitos).
- A4 [user/sup] Sistemas de coordenadas anatómicos de fémur y tibia (reutilizar la convención del pipeline del grupo: KJC = punto medio de cóndilos).
- A5 [code-writer] `morpho/io_meshes.py`: carga, mm→m, reorientación, espejo a derecha invirtiendo el winding.
- A6 [executor] Ejecutarlo en 2 pilotos (uno R, uno L): normales hacia fuera.
- A7 [user] Landmarks manuales en los pilotos.
- A8 [user] Repetición intra-observador.
- A9 [user/sup] Segundo observador.
- A10 [code-writer] `morpho/reliability.py` (ICC y distancia por landmark).
- A11 [executor] Ejecutarlo.
- A12 [user/sup] Protocolo v1.0 congelado (umbral D2).
- A13 [user] **Landmarks v1.0 sobre las STL genéricas, guardando el vertex ID.**
- A14 [user] Landmarks de todos los participantes.
- A15 [code-writer] `morpho/descriptors.py`.
- A16 [executor] `--all` → `morpho/output/morphometrics.csv`.
- A17 [executor] `--generic`.
- A18 [user/sup] Revisión de outliers (entregable: dataset).
- A19 [user] Protocolo y diccionario de datos (entregable).

## WP-B — BCPD dentro del pipeline de personalización (sem. 7–10; sem. 6 = buffer)

### B.0 Línea base (sem. 6)
- B0a [user/sup] Obtener el entorno del grupo (P12) y ejecutar su pipeline HMF en un piloto con datos de ejemplo del grupo.
- B0b [executor] Guardar como referencia el modelo HMF del piloto (`*_personalised.osim` + STL) en `COMAK/models/personalised/<suj>_hmf/`.

### B.1 Puntos fuente genéricos
- B1/B2 `personalisation/extract_generic_points.py`: 6 STL con orden y conectividad conservados; comprobar conteos.
- B3/B4 `extract_attachments.py`: 296 PathPoints y 39 wraps a CSV con la API de OpenSim.
- B5 Clasificar cada PathPoint: on-mesh / far-from-mesh / body sin malla; marcar cuáles reasigna `moveSelMuscPaths.py`.
- **B5b [code-writer] Reproducir o reutilizar la reasignación de `moveSelMuscPaths.py` sobre `lenhart2015.osim` (en el workspace, sin tocar el repo del grupo).**

### B.2 Alineación rígida del sujeto
- B6/B7 `rigid_align.py`: Kabsch/similaridad con los 6 landmarks (sujeto vs genérico); guardar 4×4 y escala.
- B8 [user] Inspección visual: sin inversión ML ni AP.
- B9/B10 `crop_target.py`: recortar a la extensión de la STL genérica. **Baja prioridad:** la cobertura medida es casi igual a la del modelo (P5); solo hace falta si algún sujeto sale más largo o más corto que el genérico.

### B.3 Registro BCPD (con la herramienta de mi compañera; lo ejecuto yo)
Antes de nada, acordar con ella (ver D16): malla fuente, formato y sistema de coordenadas de las salidas, si guarda el campo de deformación, parámetros y preprocesado, y si ya deforma cartílago.
- B11–B13 `run_bcpd.py`: **hueso** de fémur, tibia, rótula (el destino es solo hueso).
- B14/B15 `rebuild_stl.py`: misma conectividad.
- **B15b [code-writer] `morph_cartilage.py`: aplicar el campo BCPD del hueso a los vértices del cartílago genérico (los cartílagos no están sobre la superficie del hueso, así que se evalúa el campo por interpolación de kernel).**
- B16/B17 `mesh_qc.py`: auto-intersecciones, caras invertidas, RMS/Hausdorff del hueso. **Añadir para el cartílago: normales consistentes, sin caras aberrantes ni elementos degenerados, y, si hace falta, suavizado (la guía del grupo lo señala como el factor principal de convergencia).**
- **B16b [code-writer] Añadir a `mesh_qc.py` comprobaciones de cartílago: grosor entre cartílago y hueso morfados en rango plausible (mínimo 1 mm, máximo 10 mm, valores de `min/max_thickness` del modelo), y sin penetración entre cartílagos opuestos en la pose de referencia.**
- B18/B19 Error de landmarks tras el morphing (subconjunto no usado en la alineación, D4).
- B20/B21 `bcpd_sensitivity.py`: barrido de beta/lambda/omega en 2–3 pilotos.
- B22 [user/sup] Parámetros de producción (D5).

### B.4 Transferencia de inserciones
- B23/B25 `transfer_kernel.py` (método a).
- B24/B26 `transfer_barycentric.py` (método b).
- B27/B28 `compare_transfer.py`: a vs b vs HMF del grupo (misma pose, mismos pilotos).
- B29 [user/sup] Elegir D1; D3 ya resuelta por reasignación (queda decidir los puntos >5 mm de la tibia).
- B30 `transfer_policy.py`.

### B.5 Wraps, ligamentos, contacto
- B31/B32 Wraps: trasladar centros con el campo; **luego reutilizar la optimización por enjambre del grupo** (`muscleLigamentPathOptimisation.py`) para tamaños y suavidad, y fijar los cuadrantes como hace el pipeline (Capsule_, Med_Lig_, Med_LigP_, PatTen_).
- B33/B34 `build_model.py` → `COMAK/models/personalised/<suj>_bcpd/<suj>_bcpd.osim`; debe pasar `initSystem()`.
- B35/B36 Ligamentos **y músculos**: reutilizar `muscleLigamentCalibration.m`. Ligamentos: longitud de reposo para igualar la tensión del modelo genérico en toda la flexión (−5…120°). Músculos: longitud óptima de fibra y longitud de reposo del tendón, para igualar la longitud normalizada de fibra y la deformación del tendón (Killen 2024, Willems 2024).
- B37/B38 `contact_check.py`: grosor variable y penetración inicial ≈ 0.
- B39/B40 `path_qc.py`: flexión 0–120°, longitudes y brazos de momento sin saltos.

### B.6 Integración y simulación
- B41 [user/sup] D10: orden Scale ↔ personalización (el grupo personaliza *después* de escalar).
- B42 [code-writer] Ruta de modelo personalizado en los scripts MATLAB; resultados en `results/<suj>_bcpd/` y `results/<suj>_hmf/`.
- **B41b ~~Decidir si hacen falta los asentamientos~~ Resuelto: la resonancia es tumbada, así que sí hacen falta (ver sección 1).**
- **B41c [executor] Si hacen falta: asentar la tibia (solo grados de libertad de rodilla excepto flexión abiertos) y luego la rótula (solo los de la rótula abiertos); fijar el resultado como posición por defecto del modelo. Misma pose para el modelo genérico y el personalizado.**
- **B41d [executor] Correr el ejemplo de flexión pasiva de OpenSim JAM con el modelo personalizado y revisar los contactos en ParaView.**
- B43 [executor] Comprobar que no hay procesos huérfanos.
- B44–B50 Genérico: Scale → IK → check → COMAK → check → JM → check.
- B51–B56 Personalizado BCPD: IK (o reutilizar el genérico, D11) → check → COMAK → check → JM → check.
- B56b [executor] Repetir con el modelo HMF si hay tiempo (D12).
- B57 [user] Revisar el piloto antes de escalar.
- B58 Sujeto a sujeto, sin automatización masiva.
- B59/B60 `compare_generic_vs_pers.py` (genérico vs BCPD, y BCPD vs HMF), relacionado con los descriptores WP-A.
- B61 [user] Documentación del pipeline (entregable).

## Riesgos
- `check_outputs.py` no existe.
- (Desactualizado desde 2026-11-12: el grupo ha actualizado los códigos y ya no usan Python 2.7; revisar al recibirlos.) Entorno Python 2.7 / OpenSim 4.0 / MeshLab 2016.12: la guía lo describe bien, pero algunas URLs de `osimjam_env.txt` pueden estar caídas y hay discrepancias menores entre el documento y el repositorio (sección 1).
- Convivencia de OpenSim 4.0 (personalización, Python 2.7) con la instalación de OpenSim que usas en MATLAB: el PATH debe apuntar a la versión correcta en cada caso.
- Posición tibia/rótula incorrecta si la resonancia es en decúbito: puede dar contactos anómalos y fallos de convergencia de COMAK (B41b–B41d).
- Convergencia de COMAK sensible a la suavidad del cartílago morfado.
- Efecto esperado pequeño: Killen 2020 (BMMB, doi:10.1007/s10237-020-01398-1; PDF en `D:\mayra\Descargas\s10237-020-01398-1.pdf`) encontró que la optimización de wraps y los mecanismos articulares personalizados no mejoraron de forma significativa muchas métricas; el resumen de Killen 2024 también reporta cambios pequeños de cinemática con n = 1. Plantear la comparación como análisis de sensibilidad, no como "mejora" esperada.
- Killen 2020 propone validar de forma indirecta con las predicciones del modelo neuromusculoesquelético (momentos o fuerzas de contacto); eso es justo lo que hace WP-B, y sirve como argumento para el informe.
- La guía de uso del grupo está vacía: el flujo hay que reconstruirlo desde el código y preguntando.
- Cartílago morfado con grosor genérico: no representa el adelgazamiento de KOA; puede sesgar las fuerzas de contacto.
- Cartílago que se separa del hueso o se solapa tras morfar.
- Doble escalado: ScaleTool escala PathPoints pero no los contact meshes.
- Errores de espejo y de ejes que intercambian medial y lateral.
- FOV parcial, o peroné/rótula ausentes.
- Osteofitos en KL alto.
- Puntos lejos de la malla (9 tibiales).
- Wraps discontinuos.
- Penetración inicial de contacto.
- Circularidad de la validación por landmarks.
- Calendario: COMAK tarda 20–40 min por trial.
- Acceso a datos y compilación de BCPD en Windows.
- Árbol Geometry genérico modificado en git.

## Decisiones abiertas
- D1 Método de transferencia (a / b); la línea base del grupo usa (a) con proyección.
- D2 Umbrales.
- D3 *Resuelta en principio*: reasignar puntos como `moveSelMuscPaths.py`. Falta: puntos tibiales >5 mm.
- D4 Landmarks de alineación vs de validación.
- D5 Parámetros BCPD; estructuras por separado o juntas.
- D6 **Cerrada: la rótula y el peroné están segmentados, se incluyen** (queda comprobar el FOV).
- D7 **Cerrada: sin cartílago segmentado, se morfa el cartílago genérico con BCPD.**
- D8 Método para los wraps (trasladar con el campo + optimización del grupo).
- D9 `linear_stiffness`.
- D10 Orden Scale / personalización.
- D11 IK genérico o recalculado.
- D12 Nº de sujetos y trials; si se corre también el modelo HMF.
- D13 Landmarks, descriptores y sistemas de coordenadas finales.
- D14 Almacenamiento de datos.
- **D16 BCPD lo ejecuta una compañera del grupo para generar mallas de elementos finitos. Hay que decidir si se reutiliza su morphing para el modelo OpenSim. Depende de cuál sea su malla fuente:** (A) si es el hueso genérico de Lenhart, sirve directamente; (B) si es otra plantilla, hace falta registrar antes Lenhart contra esa plantilla, o repetir BCPD con Lenhart como fuente reutilizando sus parámetros y su preprocesado; (C) si solo guarda la malla deformada y no el campo, se puede usar el método (b) (triángulo más cercano + baricéntricas) solo en el caso A. Preguntar también si ella ya deforma cartílago para elementos finitos, porque eso resolvería B15b.
- **D15 ¿Cartílago morfado con grosor genérico, o ajustar el grosor (p. ej. por KL)? Hablar con el supervisor.**

- 2026-11-17: escalado con subconjunto de marcadores propio (v2, 22 marcadores) hecho; QC de cinemática y comparación con la referencia S207; hallazgo: COMAK de S207 corre un ciclo completo HS->HS. Ver `notes/fase1_plan_2026-11-13.md`. Preguntas para Ali en `notes/plan_para_reuniones.md`.
