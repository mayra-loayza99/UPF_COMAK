#!/usr/bin/env bash
# Genera la referencia MATLAB para el test de equivalencia de la Fase 1 (Estudio 3).
# Ejecuta las funciones ORIGINALES plot_all_patients_joint_mechanics_save_data y
# plot_all_patients_kinematics_save_data (sin modificarlas) sobre una copia aislada con
# 3 sujetos directos (el MATLAB no maneja las carpetas *_mirror: usa subdir(end-2:end)).
# Todo se escribe en un directorio temporal, nada en COMAK/mean_results.
# Uso: bash matlab_reference_phase1.sh <dir_salida> <sujeto1> <sujeto2> <sujeto3>
set -u
OUT="$1"; shift
SRC="D:/mayra/Descargas/UPF_COMAK/COMAK"
mkdir -p "$OUT/results" "$OUT/matlab_scripts"
for s in "$@"; do
  mkdir -p "$OUT/results/$s/joint_mechanics" "$OUT/results/$s/comak"
  cp "$SRC"/results/$s/joint_mechanics/walking_*_ForceReporter_forces.sto "$OUT/results/$s/joint_mechanics/"
  cp "$SRC"/results/$s/comak/walking_*_values.sto "$OUT/results/$s/comak/"
done
if tasklist 2>/dev/null | grep -qiE "matlab|java|opensim"; then echo "[ABORT] procesos MATLAB/Java activos"; exit 2; fi
WIN_OUT=$(cygpath -w "$OUT")
"/c/Program Files/MATLAB/R2020b/bin/matlab" -batch "addpath('D:\mayra\Descargas\UPF_COMAK\COMAK\matlab_scripts'); cd('${WIN_OUT}\matlab_scripts'); set(0,'DefaultFigureVisible','off'); r1 = plot_all_patients_joint_mechanics_save_data(); k1 = plot_all_patients_kinematics_save_data(); disp('REFERENCE_DONE');" > "$OUT/matlab_reference.log" 2>&1
echo "matlab exit=$? | $(grep -c REFERENCE_DONE "$OUT/matlab_reference.log") done-marker"
find "$OUT/mean_results" -name "*.mat"
