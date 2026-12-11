# personalisation/cluster: copias parametrizadas para Correfoc (Slurm, Linux)

Solo archivos nuevos. Los originales no se han tocado. Sin datos de pacientes (ni .osim, STL ni configs reales).
Ningun archivo se ha ejecutado ni probado en Linux.

## Variables requeridas (ver `env.sh.example`)

| Variable | Obligatoria | Uso |
|---|---|---|
| `PERS_ROOT` | si | raiz de trabajo (`/gpfs/scratch/lab_jnoailly/mloayza/pers`); error claro si falta |
| `PERS_REPO` | no (defecto `$PERS_ROOT/repo`) | repo con `COMAK/data/<S>/` y `personalisation/bcpd` (run_prepers.py) |
| `JAM_PLUGIN` | si (Python y MATLAB) | ruta al `osimJAMPlugin` `.so` |
| `JAM_ROOT`, `JAM_BIN` | solo MATLAB | runtime JAM (`JAM_BIN` defecto `$JAM_ROOT/bin`) |
| `PYB`, `PYC`, `PYA` | no (defecto `python3`) | PYB bcpd_pipeline, PYC comak43 (OpenSim), PYA Python >= 3.9 |
| `BCPD_BIN` | si (para BCPD) | binario `bcpd_adjusted_norm` (sin .exe); ver main.py abajo |
| `BLENDER_DIR` | no | carpeta con `blender` (BCPD lo usa para recortar); `blender` debe quedar en PATH |
| `SUBJECTS_FILE` | si (sbatch) | un ID por linea; `SLURM_ARRAY_TASK_ID` = numero de linea |
| `SUBJ` | si (MATLAB y config con marcadores) | lo exportan las sbatch |

## Archivos y cambios respecto al original

Originales: A = `d:\mayra\Descargas\UPF_COMAK\personalisation\lote\`, W = `D:\mayra\osim_work\lote_prepers\HOLOA_004\work\`.

- `run_prepers.py` (A\run_prepers.py)
  - L39-40 -> bloque que exige `PERS_ROOT`; `REPO` = `PERS_REPO` o `$PERS_ROOT/repo`.
  - L43-45 `PYB/PYC/PYA` desde entorno, defecto `python3`.
  - L46-48 `T45`, `W45`, `FEMUR_VTP` -> `$PERS_ROOT/ref/bcpd_holoa045`, `ref/HOLOA_045_personalization`, `ref/generic/Geometry/femur_r.vtp` (convencion mia: hay que crearla).
  - L63-70 `busy()` (PowerShell) -> devuelve `[]`. Se mantiene la llamada en `main()` (sin efecto).
  - L327-333 `--root` ya no es obligatorio (defecto `$PERS_ROOT/lote_prepers`); `--blender-dir` -> `BLENDER_DIR` opcional; comprobacion de `blender.exe` -> `shutil.which('blender')`.
  - Docstring/cabecera: uso sin rutas D:\ y variables documentadas. Lo demas identico.
- `run_step4.py` (W\run_step4.py)
  - Nueva funcion `expand()` y bucle tras `json.load`: sustituye `{SUBJ}` y `{PERS_ROOT}` en los valores de `directories` desde el entorno. Resto identico.
- `config_step4_TEMPLATE.json` (W\config_step4_HOLOA_004.json)
  - El original solo tiene rutas RELATIVAS al JSON (`HOLOA_004/Femur.stl`, `Femural_cartilage.stl`, `Tibia.stl`, `Tibial_cartilage.stl`, `HOLOA_004.xml`, `model_HOLOA_004_ali.osim`) y ajustes (`side`, marcadores r.kneem / r.knee1, `flexionDeg`, `pathPointSnapThresholdM`, `outputSuffix`). No contiene ninguna ruta absoluta.
  - La plantilla usa `{SUBJ}` en esas rutas. `{PERS_ROOT}` no hace falta (rutas relativas); `run_step4.py` lo admite si se pone.
- `step5_parallel.py` (W\step5_parallel.py)
  - L27 `PLUGIN = r'D:\...osimJAMPlugin.dll'` -> `os.environ.get('JAM_PLUGIN')` con `sys.exit` si falta (3 lineas).
  - Docstring: ejemplo con `/` en vez de `\\`. Lo demas identico (incluido `.replace('\\','/')`, que es inocuo en Linux).
- `patch_personalizedbonemorph.py` (W\personalizedbonemorph.py, 1542 lineas)
  - NO es una copia completa: es un parche que genera la copia a partir del original (evita transcribir 1542 lineas). Cambia solo la L4 (`LoadOpenSimLibraryExact(r'D:\...dll')` -> `LoadOpenSimLibraryExact(os.environ['JAM_PLUGIN'])` con error claro). Aborta si la L4 no coincide o el destino existe.
  - Uso: `python patch_personalizedbonemorph.py <original> <destino>/personalizedbonemorph.py`.
  - Importa `tkinter` (L10-13): el nodo necesita tkinter instalado (aunque no se abra ventana).
- `muscleLigamentCalibration.py` (W\muscleLigamentCalibration.py)
  - L11, 13, 15 (rutas `D:/.../HOLOA_004/...`) -> `os.path.join` con `PERS_ROOT` y sujeto `sys.argv[1]`. Argumento opcional 2: nombre del modelo de entrada (defecto `model_<S>_ali_personalized_bcpd_fibula_optimWraps.osim`, igual que el original). Salida `<S>_tobecalibrated.osim`.
  - Anadido bloque inicial (argumentos, `PERS_ROOT`, `os.chdir(work)` porque lee `./additional_files`).
- `muscleLigamentCalibration_fixed.m` (W\muscleLigamentCalibration_fixed.m)
  - L9-15 -> `WORK_DIR`, `CODES_DIR`, `SUBJ_DIR`, `SS_IN`, `OUT_MODEL` desde `getenv('PERS_ROOT')`/`getenv('SUBJ')` con `assert`. `CODES_DIR` = `<work>/matlab_tools` (hay que copiarla ahi). Resto identico.
- `passiveFlexion_fixed.m` (W\passiveFlexion_fixed.m)
  - L8, 9, 12 (`workDir`, `model_file`, `addpath`) -> `getenv`. Resto identico.
- `passiveFlexion_plot_only.m` (W\passiveFlexion_plot_only.m)
  - L6 (`workDir`) -> `getenv`; titulo L44 usa `SUBJ` en vez del literal `HOLOA_004`.
- `matlab_tools/initializeOpenSimJAM.m` (W\matlab_tools\initializeOpenSimJAM.m)
  - L5 `jamRoot` -> `getenv('JAM_ROOT')`.
  - L8 `jamLibrary`: `getenv('JAM_PLUGIN')` si existe; si no `bin/osimJAM.dll` como el original. `JAM_BIN` opcional.
  - L22-24: en Linux se usa `LD_LIBRARY_PATH` en vez de `PATH` (`ispc`). Sin verificar: la estructura del JAM Linux puede diferir (jar en `sdk/Java`, libs en `lib/`).
- `sbatch/prepers.sbatch`, `step4.sbatch`, `step5.sbatch`, `step678.sbatch`, `env.sh.example`: nuevos (partición `std-cpu`, `set -e`, SUBJ = linea `SLURM_ARRAY_TASK_ID` de `$SUBJECTS_FILE`, logs por sujeto `logs/<S>_<paso>.out/.err` mediante `exec`, mas `logs/slurm_*_%A_%a.*` de Slurm). `--array=1-1%5` es un marcador: se sobrescribe con `sbatch --array=1-N%5 ...`. Los pasos MATLAB 7/8 estan comentados en `step678.sbatch`.
  - Hay que crear `logs/` antes de `sbatch` y lanzar desde `personalisation/cluster/` (o exportar `CLUSTER_DIR`).

## BCPD (D:\mayra\osim_work\bcpd_holoa045\code\)

`BCPD_functions.py` NO contiene ningun `.exe`: `run_bcpd(..., bcpd_exe, ...)` recibe el ejecutable por parametro (L27, L57 `args = [bcpd_exe, ...]`) y funciona en Linux tal cual. El `.exe` esta en `main.py` L96:

```python
BCPD_EXE = os.path.join(SCRIPT_DIR, 'bin', 'bcpd_adjusted_norm.exe')
```

Cambio necesario (no aplicado, el original es de solo lectura; se copia a `$PERS_ROOT/ref/bcpd_holoa045/code/main.py` con este cambio):

```python
BCPD_EXE = os.environ.get('BCPD_BIN', 'bcpd_adjusted_norm')
```

OJO: `run_prepers.py` (`prepare_root`) compara el md5 de `main.py` con el de `T45/code/main.py`; si la copia se edita, `T45` debe apuntar a la version ya editada (el check seguira pasando porque ambos son la misma). Ademas `BCPD_functions.py` L175 usa `trimesh.interfaces.blender.boolean`, que exige `blender` en PATH en Linux.
El binario debe ser una compilacion Linux de `bcpd_adjusted_norm` (el `.exe` no sirve).

## Alcance en el cluster y cadena de pasos (decision de Mayra)

El pre-paso 4 (BCPD, `run_prepers.py`) se queda en el PC de Mayra; en el cluster solo corren los pasos 4 a 8.
`sbatch/prepers.sbatch` y `run_prepers.py` son OPCIONALES (solo si algun dia se corre prepers en cluster).
Hay que subir `lote_prepers/<S>/` (work/, segmentation_clean/, bcpd/<S>/, ...) y `lote_prepers/template/` ya generados.

- `sbatch/stage_work.sh <S>`: copia a `<work>` `step5_parallel.py`, `matlab_tools/` y `<S>/generic_right_updMuscPaths.osim` (desde `GENERIC_OSIM`, que hay que subir a mano). Lo llama `step4.sbatch` antes de `run_step4.py`.
- `step4.sbatch`: `run_step4.py` y luego `bcpd/fix_fibula_points.py` (con `PYB`) -> `<S>/model_<S>_ali_personalized_bcpd_fibula.osim`.
- `step5.sbatch`: `--model` = ese `_fibula.osim`; al terminar copia `step5_par_seed0/model_<S>_ali_personalized_bcpd_fibula_optimWraps.osim` a `<work>/<S>/` (donde lo espera `muscleLigamentCalibration.py`).
- Tiempos: step5 12 h, step678 2 h. Las sbatch leen SUBJ con `tr -d '\r'`.
- Sin verificar: que `ssTibia_r.stl` este en `<work>/<S>/Geometry/` y que la plantilla sea `$PERS_ROOT/lote_prepers/template` (con `extra_points_common_mm.csv`, `tibia_bone.obj`, `fibula_bone.obj`); y que `$PERS_REPO/personalisation/{bcpd/fix_fibula_points.py,mesh_io.py}` este en el repo subido.

## Pendientes conocidos (no resueltos, esperan respuesta del SIT)

- (a) `prepare_ali_model.py` tiene la ruta `D:\` del plugin (solo afecta si se corre prepers en cluster).
- (b) `osimProcessing/osimTools.py:13-14` y `comakTools.py:16-17` cargan `opensim-jam/osimJAMPlugin.dll` con ruta fija dentro del paquete: enlazar el `.so` con ese nombre o parchear.
- (c) El paso 4 usa `meshlabserver` 2016.12 + `meshlabxml` (`meshEditting/tools.py:114-131`, `personalizedbonemorph.py:1180-1182`) con ruta `D:\`. En Linux requiere un MeshLab compatible o portar a pymeshlab/trimesh (cambia el metodo numerico: requiere aprobacion de Mayra y regresion con HOLOA_004).
- (d) `tkinter` es requerido (import en `personalizedbonemorph.py`).
- (e) MATLAB: `javaclasspath.txt` del prefdir con el JAR de JAM y `LD_LIBRARY_PATH` exportado antes de arrancar.
- (f) Carrera de `copytree` en el array de prepers: crear `code/` y `template/` antes de lanzar el array.

## Estructura esperada bajo `$PERS_ROOT`

`repo/` (COMAK/data/<S>/..., personalisation/bcpd, reassign_attachments.py), `ref/bcpd_holoa045/{code,template}`, `ref/HOLOA_045_personalization/{run_step4.py,personalizedbonemorph.py,additional_files}` (las dos primeras, versiones Correfoc), `ref/generic/Geometry/femur_r.vtp`, `lote_prepers/<S>/work/{matlab_tools,additional_files,...}`, `subjects.txt`.
