#!/usr/bin/env bash
# Re-ejecuta JM con vtp, un proceso MATLAB por sujeto (ver run_jm_vtp_one.m), y valida/limpia
# con postprocess_jm_vtp.py. El exito se decide por el contenido de los archivos, no por el
# exit code de MATLAB (el finalizer de Java crashea al final aunque el JM termine bien).
# Salta carpetas que ya tienen .vtp de contacto. Para si quedan procesos MATLAB/Java huerfanos.
LIST="D:/mayra/Descargas/UPF_COMAK/analysis_study3/outputs/jm_vtp_todo.txt"
RES="D:/mayra/Descargas/UPF_COMAK/COMAK/results"
VAL="D:/mayra/Descargas/UPF_COMAK/validation"
PY="/c/Users/mayra/anaconda3/envs/study3/python.exe"
ML="/c/Program Files/MATLAB/R2020b/bin/matlab"
LOGDIR="D:/mayra/Descargas/UPF_COMAK/logs/jm_vtp"
mkdir -p "$LOGDIR"
ok=0; fail=0; skipped=0
while IFS= read -r f; do
  [ -z "$f" ] && continue
  if ls "$RES/$f/joint_mechanics/"*_contact_*.vtp >/dev/null 2>&1; then
    echo "[skip] $f ya tiene .vtp de contacto"; skipped=$((skipped+1)); continue
  fi
  if tasklist 2>/dev/null | grep -qiE "matlab|java|opensim"; then
    echo "[ABORT] hay procesos MATLAB/Java/OpenSim activos antes de $f"; fail=$((fail+1)); break
  fi
  echo "[run] $f $(date +%H:%M:%S)"
  "$ML" -batch "subject_folder='$f'; run('D:\mayra\Descargas\UPF_COMAK\validation\run_jm_vtp_one.m')" \
      > "$LOGDIR/$f.log" 2>&1
  echo "  matlab exit=$? $(grep -c 'RUN_JM_VTP_ONE_DONE' "$LOGDIR/$f.log") done-marker"
  if "$PY" -I "$VAL/postprocess_jm_vtp.py" "$f"; then ok=$((ok+1)); else fail=$((fail+1)); fi
  sleep 5
done < <(tr -d '\r' < "$LIST")
echo "RESUMEN: ok=$ok fail=$fail skipped=$skipped"
