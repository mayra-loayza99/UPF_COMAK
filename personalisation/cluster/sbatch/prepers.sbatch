#!/bin/bash
# Plantilla Slurm: pre-personalizacion (run_prepers.py) por sujeto.
# Uso (desde personalisation/cluster/, con env.sh creado y logs/ existente):
#   mkdir -p logs; sbatch --array=1-$(wc -l < "$SUBJECTS_FILE")%5 sbatch/prepers.sbatch
#SBATCH --job-name=prepers
#SBATCH --partition=std-cpu
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=01:00:00
#SBATCH --array=1-1%5
#SBATCH --output=logs/slurm_prepers_%A_%a.out
#SBATCH --error=logs/slurm_prepers_%A_%a.err

set -e
CLUSTER_DIR="${CLUSTER_DIR:-$SLURM_SUBMIT_DIR}"
source "$CLUSTER_DIR/env.sh"

SUBJ=$(sed -n "${SLURM_ARRAY_TASK_ID}p" "$SUBJECTS_FILE" | tr -d '\r')
[ -n "$SUBJ" ] || { echo "No hay sujeto en la linea $SLURM_ARRAY_TASK_ID de $SUBJECTS_FILE" >&2; exit 2; }
mkdir -p "$CLUSTER_DIR/logs"
exec > "$CLUSTER_DIR/logs/${SUBJ}_prepers.out" 2> "$CLUSTER_DIR/logs/${SUBJ}_prepers.err"
echo "SUBJ=$SUBJ host=$(hostname) start=$(date)"

"$PYB" "$CLUSTER_DIR/run_prepers.py" --subjects "$SUBJ" --root "$PERS_ROOT/lote_prepers"
echo "end=$(date)"
