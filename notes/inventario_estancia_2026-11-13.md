# Inventario de código y requisitos para avanzar (2026-11-13)

Hecho leyendo código y listando carpetas (solo lectura). Lo marcado "sin probar" no se ha ejecutado.
Plan de referencia: 4 fases en `notes/ku_leuven_stay_plan.md`. Prompt para repetirlo: `notes/prompt_inventario_codigo.md`.

## 1. Fuentes

| | Ruta | Estado |
|---|---|---|
| A | Workspace `D:\mayra\Descargas\UPF_COMAK\` | Editable |
| B | Repo antiguo del grupo (Python 2.7), en OneDrive | Solo lectura; referencia |
| C | Repo nuevo del grupo, `D:\mayra\Descargas\opensimjampersonalisation_new` | **Rama `pyt38osim43` activa (comprobado)**. Último commit 2025-05-08. 231 archivos |
| D | BCPD de Renate, `...\ESTANCIA\BCPDRENATE\Pipeline_adjusted_bcpd\Pipeline_adjusted_bcpd` | Solo lectura. Licencia: se puede usar (confirmado por Mayra) |

## 2. A — Mi workspace

| Parte | Qué hay | Estado |
|---|---|---|
| `COMAK/matlab_scripts/` | `run_ik`, `run_comak`, `run_joint_mechanics`, `run_workflow`, `main_comak_workflow_function`, espejo (`espejo_trc/grf/cinematica`), extractores de peso, muchos `run_*_<sujeto>.m`, scripts de gráficas y comparación | En uso; COMAK completado en 77 de 129 sujetos |
| `validation/` | Scripts por sujeto (HOLOA_034, 114 espejo), `run_validation.m`, `validate_side.m`, logs | Ad hoc. **`check_outputs.py` NO existe** (lo exige CLAUDE.md) |
| `morpho/` | `inventory_segmentations.py`, `landmark_definitions.py`, `pick_landmarks.py`, `descriptors.py` | Inventario y descriptores probados (autotest); **el marcado interactivo no está probado** |
| `personalisation/` | `extract_attachments.py`, `reassign_attachments.py`, `verify_reassignment.m`, `mesh_io.py`, `export_bcpd_source.py`; `output/bcpd_source/` | Reasignación verificada en OpenSim (1,7·10⁻¹⁵ m); paquete de entrada probado por ida y vuelta |
| `workflows/` | **No existe** (CLAUDE.md lo menciona) | Hueco |
| `.claude/agents/` | orchestrator, executor, debugger, code-writer | OK |

## 3. C — Repo nuevo del grupo (Python 3.8 + OpenSim 4.3)

**Contenido:** `createPersonalisedModel_noVisualisation.py` (792 líneas), `scaleCOMAKmodel_popups.py`, `moveSelMuscPaths.py`, `muscleLigamentCalibration.py` (**nuevo: versión Python**, sin necesitar MATLAB hasta correr en OpenSim JAM) y `_MATLAB.m`, `muscleLigamentPathOptimisation.py`, `testSegmentationRotations.py`, módulos propios (`osimProcessing`, `meshEditting` con `shapeFitting`, `ligamentWrappings`) en `forInstall/customModules/`, `gias2-0.6.14` (py3), `genericModels/` (derecho e izquierdo, con y sin `_updMuscPaths`), `documentation/` (Installation, UserGuide, defineOrderPolarity), `osimjamMatlab/` y `commonCodeProblems.txt`.

**Qué cambió respecto al antiguo (B):** Python 3.8, `gias2` 0.6.14, calibración de ligamentos/músculos también en Python, y existe una versión sin visualización de la personalización. `shapeFitting` ya existe (en B la comprobación de instalación fallaba por eso).

**ACTUALIZACIÓN (tras recibir el PhD Starter Pack de Ali, ver `notes/inventario_phd_starter_pack_2026-11-13.md`):** los datos de ejemplo ya están (sujeto S207, con modelo escalado, setup de escalado, marcadores y resultados), y también la lista de marcadores y los pesos. Sigue pendiente que Ali suba los datos de segmentación para la personalización. Ali también envió 3 scripts, las versiones corregidas que se usarán en lugar de las del repo.

**Huecos que había visto (antes de recibir el Starter Pack):**
1. **No hay datos de ejemplo** (ni TRC, MOT, STL de paciente, ni XML de landmarks). Ali los dará.
2. **Faltan `setupFiles/`** (`oactiveScaleRight.xml`, `OActiveRight.osim` y la carpeta `Geometry`): el código de escalado los busca ahí (`osimTools.py`, ~l. 562–594) y no están en el repo. `scaleCOMAKmodel_popups.py` te pide el setup y el modelo genéricos con un cuadro de diálogo.
3. **La personalización pide por interfaz gráfica (tkinter)** hueso **y cartílago** segmentados de fémur, tibia y rótula. Nosotras no tenemos cartílago segmentado, así que el paso de cartílago habrá que sustituirlo por el cartílago morfado.
4. **Instalación:** `Installation.docx` puede estar desactualizado frente al cambio a Python 3.8; confirmar con Ali (`commonCodeProblems.txt` aún habla de Python antiguo).
5. **Protocolo de marcadores:** no hay un archivo propio. Se ve en el modelo y en el setup de escalado (este último falta, ver punto 2).

**Marcadores en los modelos (comprobado en los `.osim`):**

| | Grupo (`genericModels/generic_right.osim`) | Nuestro (`lenhart2015.osim`) |
|---|---|---|
| Nº | 31 | 22 |
| Pelvis | LASI, RASI, SACR, SAC1, SAC2 | r.asis, l.asis, sacrum |
| Muslo | RTHI, RTHI2, RTHI3 (y L) | r.bar1, r.bar2 (y l) |
| Rodilla | RKNE, RKNEmed | r.knee1, r.kneem |
| Pierna | RTIB, RTIB2, RTIB3 | (ver bar1/bar2) |
| Tobillo | RANK, RANKmed | r.mall, r.mallm |
| Pie | RTOE, RHEE, RLatFoot | r.heel, r.met |
| Tronco | — | r.should, l.should, c7 |

Son listas del modelo, no el protocolo completo ni los pesos del escalado. La comparación de escalado de la fase 1 necesita su setup.

## 4. D — BCPD de Renate (solo lectura del código)

- **Entrada:** plantilla con una STL por estructura (`FEMUR`, `TIBIA`, `ACF`, `ACT-LATERAL/MEDIAL`, `MENISCUS-*`, `ACL`, `PCL`, `LCL`, `MCL`), todas en mm y en el mismo sistema; paciente = una STL combinada de fémur, tibia y peroné (rótula opcional), con Z como eje largo.
- **Solo registra dos huesos** (`STRUCTURES['bones']` debe tener exactamente dos: fémur y tibia). Los tejidos blandos son STL que siguen al hueso por interpolación.
- **Campo de deformación:** guarda `<id>_v.txt` (desplazamientos), `_y.txt` (vértices registrados, mismo orden que `template_nodes.txt`), `_R/_s/_t`.
- **Preprocesado automático** (trimesh y Blender, obligatorio): separa huesos por volumen, detecta el lado y **espeja izquierdos a derecho**, centra, recorta a la altura de la plantilla, rota 180° en Z (`APPLY_Z_ROTATION`, a revisar).
- **Parámetros:** w=0.02, λ=7.5, β=2.8, γ=0.05, K=70, J=300. Salidas: STL morfada por estructura, informe de calidad y métricas (MSD, HD, HD95, RMSE, score).
- **Entorno:** Python 3.12 (distinto al 3.8 del grupo) + Blender; el `.exe` es solo Windows.

**ACTUALIZACIÓN (script `D:\mayra\Descargas\Test_bcpd_adjusted.py`, de Renate):** BCPD trabaja con un archivo de texto `x y z` por punto y un archivo de tipos (1 = hueso, 0 = resto); con `-R` solo se registran los de tipo 1 y los demás siguen el campo. `y.txt` devuelve todas las filas en el mismo orden. **Los 183 puntos extra se pueden añadir como filas de tipo 0** y recuperarse por posición (falta probarlo; sigue sin resolver la rótula). Sus parámetros de prueba (w=1e-7, λ=0.6, β=4, γ=0.1, submuestreo fijo `Dx/Dy` de su plantilla) difieren de los de `main.py`: preguntar cuáles son los de producción. Ese script depende de un paquete `functions` (Abaqus) y de `bcpd-master` que no se han recibido; no hacen falta para OpenSim.

(Lo siguiente es lo que se veía antes de leer ese script.) Sobre los puntos extra: en lo que había leído (`main.py` y `README.md`) **no hay una opción para puntos sueltos**. Lo único admitido son estructuras STL de tejido blando. Lo que sí está: el `.exe` interpola lo que no es hueso, y sus salidas en `_y.txt` conservan el orden de filas. Hay dos formas de pasarle nuestros 183 puntos: (i) como "tejido blando" tipo 0 en `template_nodes.txt`, o (ii) usar un modo de puntos extra del `.exe` si existe (ella dijo que su versión ajustada los interpola). **Hay que verificarlo con ella en la reunión.** Hasta entonces no lo doy por hecho.

**Choques con mi paquete `bcpd_source`:**
- **Rótula:** su pipeline solo registra fémur y tibia; mi plan incluye rótula y peroné.
- **Plantilla:** la suya es Open-knee (ligamentos y meniscos como STL); la mía es Lenhart (hueso y cartílago de 3 huesos más peroné). Hay que armar la plantilla Lenhart en su formato y en un único marco en mm.
- **Cartílago:** en su flujo es "tejido blando" interpolado, que es lo que yo quiero.

## 5. Solapes y huecos (C y D frente a lo mío)

| Tema | Mío | Grupo (C) / Renate (D) | Conclusión |
|---|---|---|---|
| Reasignar puntos a los cuerpos de la rodilla | `reassign_attachments.py` (16 puntos, 8 wraps, verificado) | `moveSelMuscPaths.py` + `genericModels/*_updMuscPaths.osim` | Solapa. Comparar listas y decidir si basta uno |
| Landmarks | 23 (`morpho/`), 6 coinciden con el pipeline | Los 6 los marca su herramienta interactiva | Compatible; el pipeline del grupo marca por sujeto |
| Calibración ligamentos/músculos | — | `muscleLigamentCalibration.py` (Python), `.m` | Reutilizar |
| Wraps | — | `muscleLigamentPathOptimisation.py`, `ligamentWrappings` | Reutilizar |
| Morphing de geometría | paquete de entrada (`bcpd_source`) | HMF (C) y BCPD (D) | Se usa BCPD (D) y HMF queda de control |
| Espejo | `espejo_trc/grf` (datos de marcha) | D espeja mallas | Complementarios; plano de espejo a confirmar |
| Escalado | `run_scale_*.m` con marcadores propios | `scaleCOMAKmodel_popups.py` con los suyos | Es justo la comparación de la fase 1 |

## 6. Requisitos por fase

| Fase | Qué hace falta | Estado |
|---|---|---|
| 1 (su pipeline, su protocolo, genérico) | Entorno 3.8 + OpenSim 4.3 (+ MATLAB para JAM); datos de ejemplo de Ali; `setupFiles` y su protocolo de marcadores; criterio de calidad de escalado | Sin entorno; datos de Ali pendientes |
| 2 (mi protocolo, genérico) | Adaptar mis marcadores al pipeline (nombres, pesos de escalado); mis sujetos ya tienen IK/COMAK/JM; `check_outputs.py` | `check_outputs.py` falta |
| 3 (su protocolo, geometría personalizada) | Entorno 3.8; entrada completa de la personalización; con BCPD: plantilla Lenhart en formato de Renate, entorno 3.12 y Blender | Sin probar |
| 4 (mi protocolo, personalización) | Todo lo anterior + landmarks de mis sujetos; los 6 para alinear | `pick_landmarks.py` sin probar |

## 7. Bloqueos priorizados

1. **Datos de ejemplo y `setupFiles` de Ali** (fases 1 y 3).
2. **Entornos:** 3.8 + OpenSim 4.3 (grupo) y 3.12 + Blender (Renate), por separado. Ninguno comprobado en este equipo.
3. **Puntos extra y rótula en el BCPD de Renate** (reunión con ella).
4. **`validation/check_outputs.py` no existe.**
5. Marco de coordenadas: mallas de Lenhart (mm, marco del cuerpo) frente a plantilla y paciente de Renate (Z eje largo) y escáner.
6. Cartílago: la interfaz de C exige cartílago segmentado.

## 8. Preguntas

**Ali (miércoles):** datos de ejemplo completos; `setupFiles` y plantilla de escalado; protocolo de marcadores y pesos; criterio para comparar el escalado; versión exacta de OpenSim y de Python; si el pipeline corre sin la interfaz gráfica; cómo usar C sin cartílago segmentado.

**Renate:** cómo pasar puntos extra (¿modo nativo del `.exe`?); si puede registrar también la rótula y el peroné; marco de coordenadas y plantilla (¿Lenhart en su formato?); plano de espejo; por qué `APPLY_Z_ROTATION`; versión Linux si se usa un clúster.

## 9. Documentos a mantener al día

`ku_leuven_stay_plan.md`, `plan_para_reuniones.md`, `reunion_resumen_y_plan.md`, `known_paths.md` (rutas de C y D), `pending_decisions.md` (D16) y este informe.
