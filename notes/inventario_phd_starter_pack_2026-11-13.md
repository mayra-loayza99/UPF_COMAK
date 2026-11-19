# Inventario del PhD Starter Pack y de los scripts de Ali (2026-11-13)

Ruta: `D:\mayra\Descargas\PhD Starter Pack` (≈835 MB, 3 715 archivos). Solo lectura. Es el material de Ali / grupo Happy Joints para aprender OpenSim JAM, correr un sujeto completo y crear un modelo personalizado.

## 1. Estructura

| Carpeta | Archivos | Tamaño | Contenido |
|---|---|---|---|
| `MSK_PracLearning/` | 3 178 | 767 MB | Núcleo del aprendizaje musculoesquelético (ver abajo) |
| `MSK_FE Model with Pressure Maps_PracLearning/` | 528 | 36 MB | Flujo de elementos finitos con mapas de presión (Abaqus) |
| `MSK_literature/` | 3 | 18 MB | `PersonalisedMSK.pdf`, tesis de Giacomo Di Raimondo, `t4KOA_Submitted_version.pdf` |
| `FE_literature/` | 6 | 14 MB | 4 PDFs (incluye Orozco 2024, J Orthop Res) y 2 documentos del modelo genérico de OA (`Confidential_Draft_Generic Model v2.1.docx`, `OAGeneric Model_technical check.pdf`) |

### MSK_PracLearning
- **`getting started.docx`** (guía del grupo, leída): instalar OpenSim JAM solo copiando la carpeta `opensim-core-4.3-2021_JAM` a MATLAB y añadiendo su `bin` al PATH (no hace falta instalar OpenSim). Orden recomendado: (1) correr y entender los ejemplos `exampleWalking` y `exampleWalkingMuscleCoordination`, y hacer una presentación corta de cómo funciona JAM; (2) adaptar `exampleWalking` a los datos del grupo con el sujeto S207 (nombres y pesos de marcadores en `comak_ik`, pesos de músculos en el solver COMAK), con dos tandas: pesos nuevos, y pesos nuevos + EMG como objetivo (EMG-informed); (3) escalar tus propios modelos con un script Python (mismas dependencias que la personalización); (4) crear tu primer modelo personalizado con el artículo de Killen 2024 y el repositorio de Bitbucket. **La guía dice que los datos de segmentación para el paso 4 "se subirán después".**
- **`opensim-core-4.3-2021_JAM/`** (≈2 700 archivos): `bin/` (78: `osimJAM.dll`, `osimJavaJNI.dll`, `ik.exe`, `scale.exe`…), `Resources/Code/Matlab/` con los ejemplos (`JAM/`: `exampleWalking`, `exampleWalkingMeniscus`, `exampleWalkingMuscleCoordination`, `examplePassiveFlexion`, `examplePassiveFlexionMeniscus`, `exampleAnteriorLaxity`, `exampleSensitivity`, `exampleVisualizeKinematics`, `models`; además Moco, OpenSense, KneeReflex…), `Resources/Code/{CPP,Python}`, `sdk/` (Java, Python, Simbody, lib, include), `setWindowsPath.m`. Es la misma versión que usa tu pipeline (4.3 JAM).
- **`happyJointsPracticeSubject/S207/`** (478 archivos, 211 MB): el sujeto de práctica (rodilla izquierda).
  - `COMAK/models/`: `HappyJointsModel_Left/Right.osim` (genéricos, 47 marcadores), `S207_scaled_left.osim` (escalado, 43 marcadores), `S207_scaled_left_ID.osim`, `S207_scaleSetup_left.xml`, `S207_scaleFactors_left.txt`, `S207_staticPose_left.mot`, `Geometry/` (196 archivos).
  - `COMAK/Gait/Left/{A,B,C…}/`: por trial, resultados de `comak`, `comak-inverse-kinematics`, `inverse-dynamics` y `joint-mechanics`, más `HappyJoints_extloads.xml`, `lenhart2015_reserve_actuators{L,R}.xml` y `MuscleConstants.xlsx` (231 archivos).
  - `COMAK/_forModelandWorkflowAdaptation/`: `markerlist.txt`, `exampleCodeSettingMarkerWeights.txt`, `exampleCodeSettingMuscleWeights.txt`, `MuscleConstants.xlsx`, `COMAK_EMGINformed.m`.
  - `Output/`: TRC y MOT (estática y 7 caminatas normales), `Results_L/R_*.mat`, `EMG.mat`, `EMG_NEW.mat`, `subjectInfo.mat`, 2 `.c3d` isométricos.
  - `Results_Detect_Gait_Events_S207/`: eventos de la marcha.
- **`IMU_Related/`:** 2 documentos de licencia e instalación de Xsens (no relevantes).
- **`OpenCapRelated/`: vacía** (0 archivos; puede ser una copia incompleta o una carpeta aún sin rellenar).

### MSK_FE Model with Pressure Maps_PracLearning
Scripts MATLAB y Python para generar un modelo de elementos finitos en Abaqus a partir de presiones de contacto de COMAK (`FE_modeling_forMultipleTasks.py`, `MultipleTasks_l.m`, `OdbProcess.m`, `ExtractOdbData_multi.py`, `Helper_functions/`), con `Read me.txt` y, en `Info_ctr/`, mallas `.inp` (`Remesh9*`), STL de cartílago de Lenhart, subrutina Fortran (`fort_NE_shear_MK.f`) y 2 archivos de presión `.npy`. **Es el flujo de elementos finitos de la compañera de BCPD; no es necesario para tus fases 1–4.**

## 2. Qué resuelve del inventario anterior

| Hueco que anoté | Estado |
|---|---|
| Datos de ejemplo del pipeline | **Resuelto: S207** (modelo escalado, TRC/MOT, resultados COMAK/JM) |
| `setupFiles` (setup de escalado y modelo genérico) | **Parcialmente:** hay `S207_scaleSetup_left.xml` y `HappyJointsModel_Left.osim` en el sujeto; el repo del grupo sigue sin carpeta `setupFiles` |
| Protocolo de marcadores | **Resuelto:** `markerlist.txt` y pesos de ejemplo (ver §4) |
| Entorno OpenSim | El paquete trae OpenSim JAM 4.3 listo para MATLAB (sin instalar) |
| Datos de segmentación para la personalización | **Pendiente:** la guía dice que Ali los subirá |

## 3. Los 3 scripts de Ali (en `D:\mayra\Descargas`)

Ali dice que en el repositorio dos scripts tenían errores y que comparte aquí **las versiones corregidas**. **Decisión (Mayra, 2026-11-13): se usan estas versiones corregidas, no las del repositorio** (`opensimjampersonalisation_new`), que quedan solo como referencia. He comparado con las del repo para ver qué cambia; aún no sé qué dos scripts eran los corregidos, pero no hace falta saberlo para usarlos. Guardar las corregidas en una carpeta aparte, sin sobrescribir el clon.

| Archivo | Qué es | Notas |
|---|---|---|
| `finalcodetocreatpersonalizedmodel1.py` | Versión de `createPersonalisedModel_noVisualisation.py`: interfaz de selección de archivos (hueso y cartílago de fémur, tibia y rótula, landmarks, modelo escalado, lado, nombres de marcadores de cóndilos); alineación rígida del fémur; marcos locales; sustitución de geometrías; HMF de puntos de inserción y wraps (por cuerpo); fija cuadrantes de wraps; guarda `*_personalisedFinals002.osim`. Diferencia con el del repo: 217 líneas | Orden y polaridad de ejes fijos (`'zxy'`, `'--+'`, convención KU Leuven). Carga `osimJAMPlugin.dll` desde `C:\OpenSim 4.3\plugins folder\`. Requiere gias2 y MeshLab (`...MLX`). Pide cartílago segmentado. Para el lado derecho, `ftR = r` sobrescribe el marco calculado |
| `personalizedbonemorph (1).py` | **Otra aproximación, no HMF:** ajuste rígido **global** de fémur y tibia (una sola transformación para ambos), corrección previa de flexión de la tibia (13° por defecto), y **ajuste de puntos de inserción a menos de 1 cm de su ancla ósea**. No toca wraps ni rótula. Exige un modelo de entrada ya corregido (`_updMuscPaths`) | Ejemplo de otra forma de personalizar; **hueso y cartílago de fémur y tibia solo** |
| `muscleLigamentPathOptimisationorg.py` | Optimización por enjambre (pyswarm) de los wraps para igualar las longitudes de ligamentos del genérico (rango −5…105°) | Rutas y lado fijos del autor (`S212`, `side='l'`). Límites de traslación ±3 cm y de rotación ±0,05 rad (el del repo usa ±5 cm y ±5°). **Aparente error de sangría:** al final, `editLigWraps(...)` está **fuera** del bucle sobre wraps, así que solo se aplicaría el último wrap optimizado. Confirmarlo con Ali antes de usarlo |

Comunes a los tres: requieren el entorno Python 3.8 + OpenSim 4.3 + gias2, la DLL de JAM, y rutas absolutas de otras personas que hay que cambiar.

## 4. Marcadores: protocolo del grupo (S207) frente al tuyo

- **Grupo (modelo `HappyJointsModel`, 47 marcadores; en S207 escalado, 43):** pelvis (LASI, SACL, SACR, SACM, CRISR/L), tronco (C7, T10, CLAV, STRN), rodilla (R/LKNElat, R/LKNEmed), tobillo (R/LANKlat, R/LANKmed), pie (TOE, HEE, LatFoot, MedFoot), y **clusters de muslo y pierna** (FEMPAL, FEMPPL, FEMDPL, FEMDAL… y TIBPAL, TIBPPL, TIBDPL, TIBDAL… para ambos lados), LTROC. Pesos de ejemplo: C7 y CLAV 15, T10 10, etc.
- **Tuyo (Lenhart del workspace, 22):** hombros, c7, asis, sacrum, barras de 2 marcadores en muslo y pierna, rodilla (knee1, kneem), tobillo (mall, mallm), talón y metatarso.
- Diferencias: ellos usan **4 marcadores por cluster** de muslo y de pierna; tú, barras de 2; ellos marcan trocánter, cresta ilíaca, esternón y sacro con varios puntos; los nombres no coinciden. Para la fase 1 el escalado y la IK dependerán de estos nombres y pesos.

## 5. Acciones sugeridas (por ordenar con Ali el miércoles)

0. **Respuesta de Ali (2026-11-16):** en el optimizador deben actualizarse todos los wraps; la línea `editLigWraps(...)` fuera del bucle es un error a corregir en una copia.
1. Usar las versiones corregidas de Ali. Antes de correr el optimizador de wraps, preguntarle si el aparente error de sangría (último bucle) es intencionado o si falta un arreglo en esa versión.
2. Seguir la guía: probar `exampleWalking` y `exampleWalkingMuscleCoordination`, y luego correr S207 (fase 1).
3. Pedir los datos de segmentación de práctica para la personalización.
4. Comprobar si `OpenCapRelated/` debería tener archivos.
5. Verificar que el copiado de `sdk/Java` no dejó archivos fuera (error de ruta larga): para tu uso no importa, pero conviene saberlo.
