# Rutas reales del proyecto

## Datos de entrada
- Repositorio upstream (read-only): D:\mayra\Descargas\UPF_COMAK-master\
- Datos por sujeto: D:\mayra\Descargas\UPF_COMAK-master\COMAK\processed_data\<sujeto>\
  Estructura: model/*.osim, walking/*.trc + *.mot + *Event*, standing/, *.emt
- Sujetos disponibles actualmente: STRATO_001, HOLOA_040 (añadir conforme aparezcan)

## Datos de trabajo (workspace)
- D:\mayra\Descargas\UPF_COMAK\COMAK\data\<sujeto>\ (copia de processed_data +
  modelos escalados, walking_mirror/, external_loads*.xml). ~96 sujetos.

## Resultados
- Workspace: D:\mayra\Descargas\UPF_COMAK\COMAK\results\<PROY>_<id>[_mirror]\
  {comak_inverse_kinematics, comak, joint_mechanics}
- Settings XML: D:\mayra\Descargas\UPF_COMAK\COMAK\inputs\<PROY>_<id>[_mirror]\
- (Resuelto: ya no se escribe en master; las rutas relativas '../results' se
  resuelven desde COMAK\matlab_scripts\ del workspace con cd() explícito.)

## Scripts
- De trabajo: D:\mayra\Descargas\UPF_COMAK\COMAK\matlab_scripts\
  (run_ik.m, run_comak.m, run_joint_mechanics.m)
- Runners por sujeto: D:\mayra\Descargas\UPF_COMAK\validation\run_<SUJETO>*.m
- Comando: matlab -batch "cd('D:/mayra/Descargas/UPF_COMAK/COMAK/matlab_scripts'); ..."
- Master (solo referencia): UPF_COMAK-master\UPF_COMAK-master\COMAK\matlab_scripts\

## Orquestación
- Tareas: D:\mayra\Descargas\UPF_COMAK\tasks\ (plantilla _TEMPLATE.md, lanzar con /run-task)
- Agentes: D:\mayra\Descargas\UPF_COMAK\.claude\agents\ (orchestrator, executor,
  debugger, code-writer, analyst)
- Análisis Study 3: D:\mayra\Descargas\UPF_COMAK\analysis_study3\

## Estancia KU Leuven (2026-11-13)
- Repo nuevo del grupo (Python 3.8 + OpenSim 4.3, rama pyt38osim43, solo lectura): D:\mayra\Descargas\opensimjampersonalisation_new
- Repo antiguo del grupo (Python 2.7, referencia): D:\mayra\Descargas\OneDrive - Universitat Pompeu Fabra\PhD_Mayra\COMAK_KU\opensimjampersonalisation
- BCPD de Renate (solo lectura): D:\mayra\Descargas\OneDrive - Universitat Pompeu Fabra\PhD_Mayra\ESTANCIA\BCPDRENATE\Pipeline_adjusted_bcpd\Pipeline_adjusted_bcpd
- Inventario: notes/inventario_estancia_2026-11-13.md

- MATLAB JAM aislado (2026-11-16): `D:\mayra\matlab_prefs_jam\` (prefdir propio + `launch_matlab_jam.bat`); paquete JAM: `D:\mayra\Descargas\PhD Starter Pack\MSK_PracLearning\opensim-core-4.3-2021_JAM`

- Guia para ejecutar sin Claude (2026-11-16): `notes/guia_ejecutar_sin_claude.md`

- Material de la compañera (2026-11-16): entorno `C:\Users\mayra\anaconda3\envs\acljamtest\acljamtest` (Python 2.7, OpenSim 4.0; no usar) y `D:\mayra\Descargas\Mayra` (S313, manuales, scripts); inventario en `notes/inventario_material_companera_2026-11-16.md`

## S207 pipeline (2026-11-18, fuera del workspace)
- Raiz: D:\mayra\osim_work\s207_pipeline\ (run_A_ali = modelo de Ali, run_B_mine = mi escalado, marker_error\, analysis\, logs\)
- Scripts: finalcodetorunmodels_S207.m, run_matlab_s207.bat <STAGE> <RUN_DIR> [mw]
- Resultados A: run_A_ali\results\{ik,comak,comak_mw,jm,jm_mw}
- Herramientas nuevas en el workspace: validation\measure_marker_error.py, validation\fix_markers_from_trc.py
- Modelo mio corregido: D:\mayra\osim_work\S207\scaled_mine\S207_scaled_left_mkfix.osim
- Resumen completo: notes\s207_pipeline_resultados_2026-11-18.md
