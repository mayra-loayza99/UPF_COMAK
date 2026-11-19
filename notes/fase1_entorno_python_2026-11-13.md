# Fase 1: entorno Python del grupo (flujo exacto) — plan de instalación

## ESTADO (2026-11-13, tarde): entorno instalado en D:
- **Regla de Mayra:** todo lo que se pueda instalar, en D: (el disco C se llena rápido).
- **Entorno:** `D:\mayra\envs\osim43` (Python 3.8.20, creado con `conda create -p`). Caché de pip en `D:\mayra\pip_cache`. Para activarlo: `conda activate D:\mayra\envs\osim43`.
- **OpenSim 4.3:** el que ya tenías en `D:\mayra\Descargas\OpenSim 4.3` (API de Python instalada desde su `sdk\Python\setup_win_python38.py`; `import opensim` da 4.3). No se ha tocado esa carpeta.
- **Módulos del grupo** copiados al entorno: `osimProcessing`, `ligamentWrappings`, `meshEditting`. `osimProcessing` carga por sí mismo su `osimJAMPlugin.dll` (`osimProcessing\opensim-jam\`).
- **Carpeta `etc` del entorno:** copiada y editada (la copia del entorno, no la del repo) para que el PATH apunte a `D:\mayra\Descargas\OpenSim 4.3\bin` en lugar de `C:\OpenSim 4.3\bin`.
- **Paquetes pip:** numpy 1.24.4, scipy 1.10.1, vtk 9.5.2, xmltodict, tk, meshlabxml, keyboard, easygui, pyqt5, pyswarm, configobj, gias2 0.6.14.
- **Edición de gias2:** en `geometric_field_fitter.py` añadí `from numpy import array, linspace, newaxis, dot` (el documento dice `from scipy import ...`; con scipy 1.10 `from scipy import *` ya no exporta `array`). Copia del original: `geometric_field_fitter.py.orig`.
- **Verificado:** `opensim` 4.3, `vtk`, `gias2` (incluida `alignment_fitting` y `geometric_field_fitter`), `osimProcessing`, `meshEditting` (módulos de morphing, tools, shapeFitting…), `ligamentWrappings`, tkinter.
- **Pendiente / no instalado:**
  - **`mayavi`** falla al compilar. Solo lo importa `meshEditting.interactiveTools` (visualización); los scripts de escalado y de personalización no lo usan (el de Ali ya ignora la visualización).
  - **MeshLab 2016.12** (solo personalización): sin instalar.
  - ~~Probar el escalado real con S207~~ **Hecho (2026-11-16)**: ver `notes/fase1_plan_2026-11-13.md`.
- **Ali (2026-11-16):** usar `osimJAMPlugin.dll` (la del repo); `mayavi` no hace falta y hay que quitar las líneas que lo llaman. Hecho en la copia del entorno: `meshEditting\interactiveTools.py` línea 6 sustituida por `mlab = None` (original en `.orig`); `meshEditting` se importa completo. Las llamadas de `morphingTools.py` están dentro de bloques `if` de verificación que no se ejecutan (los scripts pasan `False`).
- **DLL de JAM:** hay dos distintas: `D:\mayra\Descargas\OpenSim 4.3\plugins\jam_plugin.dll` (5,7 MB, 2025) y `osimJAMPlugin.dll` del grupo (1,3 MB, md5 distinto). No son el mismo archivo. Los scripts del grupo cargan `osimJAMPlugin.dll`.


Decisión de Mayra (2026-11-13): reproducir el flujo exacto del grupo (escalado en Python), no solo con `ScaleTool` desde MATLAB. Fuente: `Installation.docx` del repo nuevo (rama `pyt38osim43`, ya actualizado a Python 3.8 + OpenSim 4.3). Nada instalado todavía.

## Qué comprobé en este equipo
- Entornos conda existentes: `base`, `analytics`, `osim37` (Python 3.7.1; `import opensim` falla con `os.add_dll_directory`), `paraview-env`, `study3`. **Ninguno vale**: hace falta uno nuevo con Python 3.8.
- **No hay OpenSim 4.3 oficial instalado** (no existe `C:\OpenSim 4.3`). Hay MATLAB en `C:\Matlab`.
- El paquete JAM del Starter Pack trae `sdk\Python`, pero con un `.egg` de Python 2.7 y sin `setup_win_python38.py`: **no sirve como API de Python 3.8**. Hay que usar el instalador oficial de OpenSim 4.3 (SimTK, "Previous Releases") y añadirle `osimJAMPlugin.dll` (viene en el repo del grupo: `forInstall\osimJAMPlugin.dll`).
- **Incluso el escalado necesita `gias2` y `vtk`:** `comakTools.py` y `miscTools.py` importan `vtk` y `gias2`. MeshLab (2016.12) solo hace falta para la personalización, no para escalar.
- Carpeta `C:\Program Files\VCG` existe pero no he visto su contenido: comprueba si es MeshLab y qué versión.

## Pasos (según `Installation.docx`)
1. **Instalar OpenSim 4.3** (instalador oficial) y copiar `osimJAMPlugin.dll` a `C:\OpenSim 4.3\plugins folder\` (crear la carpeta). Esta instalación es **solo para Python**; MATLAB sigue con su configuración actual (ver `notes/fase1_plan_2026-11-13.md`, bloque A).
2. **Crear el entorno:** `conda create -n osim43 python=3.8 ipython`; `conda activate osim43`.
3. **Copiar los módulos propios** `osimProcessing`, `ligamentWrappings` y `meshEditting` (de `forInstall\customModules\`) a `...\envs\osim43\Lib\site-packages\`. Copiar desde el clon, sin modificar el clon.
4. **`pip install`:** numpy, xmltodict, tk, meshlabxml, keyboard, easygui, pyqt5, `--upgrade pyswarm`, mayavi.
5. **API de OpenSim 4.3 en el entorno:** `cd "C:\OpenSim 4.3\sdk\Python"`; `python setup_win_python38.py`; `python -m pip install .`.
6. **gias2:** `pip install gias2-0.6.14-py3-none-any.whl` (en `forInstall\`).
7. **Carpeta `etc`:** copiar `forInstall\etc` al entorno (`...\envs\osim43\`), para que el PATH ponga OpenSim 4.3 primero al activar el entorno.
8. **Edición manual de gias2:** en `gias2\fieldwork\field\geometric_field_fitter.py` añadir `from scipy import array, linspace, newaxis, dot` (una línea por import). Es posible que `scipy` reciente no los exporte: si falla, fijar una versión de scipy anterior.
9. **Verificar:** en `ipython`: `from osimProcessing import xmlEditor, comakTools, osimTools` y `from meshEditting import interactiveTools, shapeFitting, morphingTools`.
10. **MeshLab 2016.12** (solo personalización): instalar la versión exacta.

## Riesgos
- Las versiones de `mayavi`, `vtk`, `pyqt5` y `meshlabxml` pueden chocar con Python 3.8; `commonCodeProblems.txt` describe cuelgues de `gias2` (comentar `from gias2.fieldwork.field import geometric_field` en su `__init__.py`).
- Dos OpenSim a la vez: no añadir `C:\OpenSim 4.3\bin` al PATH global; el entorno lo hace solo con `etc`.
- Hacer todo en carpetas cortas; instalar en un entorno nuevo, sin tocar `base`.

## Después de la instalación (fase 1)
Probar `scaleCOMAKmodel_popups.py` (con S207: XML `S207_scaleSetup_left.xml`, modelo `HappyJointsModel_Left.osim`, TRC `s207_static_01.trc`). El script tiene masa y lado fijos (`mass = 62.2`, `side = 'R'`): para S207 hay que usar 68 kg y lado izquierdo, en una **copia** del script fuera del clon. Comparar los factores con `S207_scaleFactors_left.txt`.

## Qué necesito confirmar con Ali
Si hay una lista de versiones fijas (`pip freeze`) del entorno de ellos; si MeshLab es imprescindible; y si el escalado se puede correr sin diálogos.

## MATLAB + OpenSim JAM aislado (2026-11-16)
Para seguir `getting started.docx` sin romper el COMAK de siempre (tu `javaclasspath.txt` normal apunta a `UPF_COMAK\sdk\Java\...jar`):
- **Directorio de preferencias propio:** `D:\mayra\matlab_prefs_jam\` (`javaclasspath.txt` -> jar del paquete JAM del Starter Pack; `javalibrarypath.txt` -> su `bin`). Se activa con la variable `MATLAB_PREFDIR` y un PATH solo de esa sesión.
- **Lanzador:** `D:\mayra\matlab_prefs_jam\launch_matlab_jam.bat` (abre MATLAB JAM en la carpeta de ejemplos). Para el COMAK normal, abrir MATLAB como siempre.
- **Para scripts/batch:** `MATLAB_PREFDIR=D:\mayra\matlab_prefs_jam` + PATH con `...opensim-core-4.3-2021_JAM\bin` delante, y `matlab -batch`.
- **Prueba:** `test_jam_connection.m` -> version `4.3-2021-06-27-54b40380c`, carga `lenhart2015.osim`. OK.
- La config normal de MATLAB (`AppData\Roaming\MathWorks\MATLAB\R2020b`) no se ha modificado.
- Nota: el modelo de ejemplo esta en `JAM\models\healthy\lenhart2015\`.

- 2026-11-17: escalado S207 con subconjunto tipo Helen Hayes hecho (`scale_S207_HH.py`); ver `notes/fase1_plan_2026-11-13.md`.

## Plugin JAM de la GUI de OpenSim 4.3 (2026-11-18)
- **Síntoma (Mayra):** el plugin de OpenSim 4.3 ya no funciona.
- **Qué se tocó en `D:\mayra\Descargas\OpenSim 4.3`:** solo `sdk\Python\` (2026-11-13 18:21: instalación de la API Python; `setup_win_python38.py` reescribió `opensim\__init__.py` y creó `build\` y `opensim.egg-info\`). `bin\` y `plugins\` sin cambios (`jam_plugin.dll` 2025-01-23; DLLs de OpenSim 2021-08-28). No se editó el PATH del usuario/sistema (contiene `C:\OpenSim 4.3\bin`, carpeta que no existe, ya estaba así).
- **Prueba (script `D:\mayra\osim_work\test_gui_plugin.py`, solo lectura):** `plugins\jam_plugin.dll` NO carga con las DLL de este OpenSim 4.3 (`Failed to load library`; ctypes: WinError 127 = procedimiento no encontrado, o sea incompatibilidad de ABI: esa DLL de 2025 se compiló contra otra versión de OpenSim). Los modelos S207 dan `Smith2018ArticularContactForce is not a registered Object`.
- **Con la DLL del grupo `osimProcessing\opensim-jam\osimJAMPlugin.dll`:** carga y abre `S207_scaled_left.osim` y el mío sin errores, con este mismo OpenSim 4.3.
- No sé si `jam_plugin.dll` funcionó antes en esta instalación; nada indica que se haya modificado.
- **Para la GUI:** Tools > User Plugins y seleccionar `osimJAMPlugin.dll` (copiada a una carpeta fuera de `bin`), como en el manual de la compañera. Pendiente de probar en la GUI.
