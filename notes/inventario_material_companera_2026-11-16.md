# Inventario del material de la compañera (2026-11-16)

Fuentes (solo lectura, no se ha ejecutado nada de ello):
- `C:\Users\mayra\anaconda3\envs\acljamtest\acljamtest` (entorno conda; la carpeta del entorno está anidada)
- `D:\mayra\Descargas\Mayra` (4,6 GB, 6 153 archivos)

## 1. Entorno `acljamtest`
- **Python 2.7.15**, OpenSim **4.0** (API `opensim`), gias2 **0.6.5**, vtk 6.3, numpy 1.11, scipy 1.1, mayavi, PyQt4, easygui, keyboard, etc. Es el flujo ANTIGUO (el grupo nuevo usa Python 3.8 + OpenSim 4.3 + gias2 0.6.14).
- Trae `osimProcessing`, `meshEditting` y `gias2` de esa época (versión py2, con `.pyc`).
- `osimProcessing\setupFiles\` (no está en el repo nuevo): `COMAK\` con `comak_inverse_kinematics_settings.xml` (+ `_settleSim`), `comak_settings_left/right.xml`, `generic_secondary_coordinate_constraint_functions_left/right.xml`, `inverse_dynamics_settings.xml`, `joint_mechanics_settings.xml` (+ `_ml_`), `externalLoads.xml`, actuadores de reserva `OActive_reserve_actuators_*` y `Geometry\` genérica. También `osimProcessing\data\` (`mlsplit.npy`, `referenceBiomechanics.mat`) y `opensim-jam\bin\` (`comak.exe`, `joint-mechanics.exe`, `comak-inverse-kinematics.exe`, `jam_plugin.dll` para OpenSim 4.0).
- Al activarlo pone `C:\GBW_MyPrograms\OpenSim-4.0\bin` primero en el PATH (en este equipo esa ruta no existe).
- `acljamtest.zip` (935 MB, oct 2024) en la carpeta Mayra: el mismo entorno comprimido.
- **No sirve para tu flujo** (Python 3.8). No instalarlo ni activarlo junto a `osim43`.

## 2. Carpeta `Mayra`
| Elemento | Contenido |
|---|---|
| `Manual_AutomatedScalingPython_vAnna.docx` | Manual de escalado en Python (grupo MSK de Rehabilitación, KU Leuven; adaptado por Anna Vanmechelen) |
| `Manual COMAK workflow_PTOA_NTOA_data.docx` | Manual de todo el flujo COMAK de ese grupo (PTOA/NTOA, ACL) |
| `scaleCOMAKmodel_popups.py` | Script de escalado en **Python 2** (`tkFileDialog`, `Tkinter`), con `S403_0m`, 57,2 kg, lado `R` |
| `Scaling_S313_0m/` (130 MB) | Plantilla de escalado completa: `GenericSettings_Left/Right.xml`, `Model_Left/Right.osim`, `Geometry\` (190), `Input\` (estático `.c3d/.mot/.trc`), y salidas (`S313_0m_scaled_L.osim`, `scaleFactors`, `scaleSetup`, `staticPose`) |
| `S313/` (176 MB) | Sujeto completo: `models\` (escalado, `_ID`, geometría) y `Gait\Left\{A–E}`, `Gait\Right\{A–E}` con `comak\EMGinformed`, `comak-inverse-kinematics\ik_generic`, `inverse-dynamics`, `joint-mechanics\EMGinformed` (incl. MuscleAnalysis), `HappyJoints_extloads.xml`, `NTOA_PTOA_extloads*.xml`, `MuscleConstants.xlsx`, actuadores de reserva |
| `opensim-core-4.3.1-2021-10-11-7dcf3d5c3/` (3,4 GB) | Paquete JAM en MATLAB, versión 4.3.1 (`osimJAM.dll`), con sus scripts propios (ver §3) |

## 3. Código dentro de `...\Resouces\Code\Matlab\`
- `JAM\examplePTOA`, `examplePTOA_v0`, `examplePTOA_v0.1`: COMAK estándar frente a EMG-informado sobre S002 (c3d, mot, trc, `treadmill_externalforces*.xml`, `submuscles.mat`, scripts `COMAK_EMG_vs_noEMG_MielWillems.m`, `Normalize_EMG_MW.m`). READMEs de uso.
- `JAM\exampleWalking`, `exampleWalkingMuscleCoordination`: variantes de ellos (`_Annemie`, `_Dan`, `_LindeRavenDepuydt`).
- `JAM\OSJAM_functions` (77 archivos; `OS_JAM_MAIN_v18.m`, `comak_ik_settings_v1.m`, `comak_settings_v1.m`, `joint_mechanics_settings_v1.m`, `marker_set_TBM.m`, `marker_set_UL.m`, etc.): pipeline en funciones de otro grupo; incluye comprobaciones de masa.
- `JAM\subject_models`: modelos y setups de **otros protocolos de marcadores** (`marker_set_KUL.xml`, `marker_set_UL.xml`, `markerset_TBM.xml`, `oactiveScale*_KUL/TBM/UL.xml`, modelos `OActive*`).
- `ProcessEMG-main`: clasificador de EMG (AlexNet); `Generic_codes\` (C3D→OSIM, EMG, Xsens); `ProcessC3D\`.
- **No están** los scripts que nombra el manual (`COMAK_IK_PTOAInverseKinematics.m`, `COMAK_PTOA.m`, `InverseDynamics_PTOA.m`, `EMG_preparationCOMAK.m`, `Plot_*`, `CuttingGaitCycles_*`, `CreateIDModel_removeLigsContacts`); solo se citan.

## 4. Lo que te sirve, por fase
| Qué | Para qué | Fase |
|---|---|---|
| **S313** como segundo sujeto completo | 2.º caso de validación del escalado (generic + `Input\*.trc`, 85,1 kg, izquierda → comparar con `S313_0m_scaled_L.osim`) y del COMAK; trae resultados EMG-informado de 5 ensayos | 1 |
| Manual COMAK: 3 variantes (estándar con pesos bi-articulares de `MuscleConstants.xlsx`, EMG-informado, sin pesos), ID, y flujo de EMG | Es el paso 2 de la guía de Ali (pesos de marcadores y músculos + EMG); explica `MuscleConstants.xlsx` | 1 |
| `examplePTOA*` + `COMAK_EMG_vs_noEMG_MielWillems.m` + `Normalize_EMG_MW.m` + `ProcessEMG-main` | Plantilla de EMG-informado (con el mismo script que probamos) y normalización de EMG | 1–2 |
| Manual de escalado: **comprobación visual** (OpenSim GUI: `.mot` + `.trc`, marcadores azules/rosas) y problemas conocidos (error de DLL; la rótula "dentro de la rodilla" al fijar la Tx se considera solo visual según Miel) | Verificar el escalado además de comparar números | 1 |
| `osimProcessing\setupFiles\COMAK\` (settings XML generados por el flujo Python) | Referencia de ajustes de IK/COMAK/JM del grupo; el repo nuevo no los traía | 1 |
| `subject_models\marker_set_*` y setups `oactive*` | Comparar protocolos de marcadores (KUL, UL, TBM) con el tuyo | 2 |
| `OSJAM_functions` | Ejemplo de pipeline modular (IK, COMAK, JM, gráficas, masa) | 1 (referencia) |

## 5. Lo que NO usar / cuidado
- **El entorno y el script de escalado de Python 2**: usa tu `osim43` y la versión de Ali.
- **Manual de escalado**: manda poner OpenSim **4.0** primero en el PATH para Python y 4.3 para MATLAB. Tu configuración aislada (`osim43` + `matlab_prefs_jam`) evita ese conflicto; no sigas ese paso.
- **JAM 4.3.1** del paquete (`2021-10-11`) es otra compilación distinta del de Starter Pack (`2021-06-27`): no mezclar DLL.
- Los scripts de ellos tienen rutas absolutas (`C:\COMAK`, `C:\GBW_MyPrograms`, `C:\Users\u...`).
- **S313**: el modelo genérico (`Model_Left.osim`) tiene los mismos 47 marcadores que el de S207 pero otro contenido (md5 distinto); el escalado de S313 tiene 47 marcadores (el de S207, 43). Antes de comparar, preguntar a Ali cuál es el genérico vigente.

## 6. Pendiente de verificar
- No he leído `COMAK_EMG_vs_noEMG_MielWillems.m`, `OSJAM_functions\*` ni `MuscleConstants.xlsx` a fondo.
- Si los datos de S313 (c3d/EMG) están completos para ambos lados (`Gait\Right\*` solo tiene 6 archivos por ensayo).
- Permiso de uso: el material es de una compañera y de otro grupo; confirmar con ella/Ali antes de citarlo o difundirlo.
