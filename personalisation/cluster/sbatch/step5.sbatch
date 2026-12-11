#!/bin/bash
# Plantilla Slurm: paso 5 (optimizacion de wraps, 8 procesos en paralelo) por sujeto.
# Uso: mkdir -p logs; sbatch --array=1-$(wc -l < "$SUBJECTS_FILE")%5 sbatch/step5.sbatch
#SBATCH --job-name=step5
#SBATCH --partition=std-cpu
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=12:00:00
#SBATCH --array=1-1%5
#SBATCH --output=logs/slurm_step5_%A_%a.out
#SBATCH --error=logs/slurm_step5_%A_%a.err

set -e
CLUSTER_DIR="${CLUSTER_DIR:-$SLURM_SUBMIT_DIR}"
source "$CLUSTER_DIR/env.sh"

SUBJ=$(sed -n "${SLURM_ARRAY_TASK_ID}p" "$SUBJECTS_FILE" | tr -d '\r')
[ -n "$SUBJ" ] || { echo "No hay sujeto en la linea $SLURM_ARRAY_TASK_ID de $SUBJECTS_FILE" >&2; exit 2; }
mkdir -p "$CLUSTER_DIR/logs"
exec > "$CLUSTER_DIR/logs/${SUBJ}_step5.out" 2> "$CLUSTER_DIR/logs/${SUBJ}_step5.err"
echo "SUBJ=$SUBJ host=$(hostname) start=$(date)"

export OMP_NUM_THREADS=1
WORK="$PERS_ROOT/lote_prepers/$SUBJ/work"
cd "$WORK"
# --out-dir no debe existir (step5_parallel.py aborta si existe)
"$PYC" -u step5_parallel.py \
    --model "$SUBJ/model_${SUBJ}_ali_personalized_bcpd_fibula.osim" \
    --ref "$SUBJ/generic_right_updMuscPaths.osim" \
    --out-dir step5_par_seed0 --seed 0 \
    --workers "$SLURM_CPUS_PER_TASK"
# step5_parallel.py escribe <out-dir>/<stem del --model>_optimWraps.osim; muscleLigamentCalibration.py lo espera en <work>/<S>/
cp -f "step5_par_seed0/model_${SUBJ}_ali_personalized_bcpd_fibula_optimWraps.osim" \
      "$SUBJ/model_${SUBJ}_ali_personalized_bcpd_fibula_optimWraps.osim"
echo "end=$(date)"
