#!/bin/bash
# Plantilla Slurm: pasos 6 (Python), 7 y 8 (MATLAB) por sujeto.
# Los pasos 7 y 8 estan COMENTADOS hasta confirmar el modulo de MATLAB en Correfoc.
# Requiere que el modelo de entrada del paso 6 exista en <work>/<S>/ (ver muscleLigamentCalibration.py).
# Uso: mkdir -p logs; sbatch --array=1-$(wc -l < "$SUBJECTS_FILE")%5 sbatch/step678.sbatch
#SBATCH --job-name=step678
#SBATCH --partition=std-cpu
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=02:00:00
#SBATCH --array=1-1%5
#SBATCH --output=logs/slurm_step678_%A_%a.out
#SBATCH --error=logs/slurm_step678_%A_%a.err

set -e
CLUSTER_DIR="${CLUSTER_DIR:-$SLURM_SUBMIT_DIR}"
source "$CLUSTER_DIR/env.sh"

SUBJ=$(sed -n "${SLURM_ARRAY_TASK_ID}p" "$SUBJECTS_FILE" | tr -d '\r')
[ -n "$SUBJ" ] || { echo "No hay sujeto en la linea $SLURM_ARRAY_TASK_ID de $SUBJECTS_FILE" >&2; exit 2; }
export SUBJ
mkdir -p "$CLUSTER_DIR/logs"
exec > "$CLUSTER_DIR/logs/${SUBJ}_step678.out" 2> "$CLUSTER_DIR/logs/${SUBJ}_step678.err"
echo "SUBJ=$SUBJ host=$(hostname) start=$(date)"

WORK="$PERS_ROOT/lote_prepers/$SUBJ/work"
cd "$WORK"

# Paso 6 (Python): calibracion de musculos/ligamentos -> <S>_tobecalibrated.osim
"$PYC" "$CLUSTER_DIR/muscleLigamentCalibration.py" "$SUBJ"

# Paso 7 (MATLAB): descomentar tras confirmar el modulo
# module load matlab
# matlab -batch "run('$CLUSTER_DIR/muscleLigamentCalibration_fixed.m')"

# Paso 8 (MATLAB): descomentar tras confirmar el modulo
# matlab -batch "run('$CLUSTER_DIR/passiveFlexion_fixed.m')"

echo "end=$(date)"
