#!/bin/bash
# Plantilla Slurm: paso 4 (construccion del modelo personalizado) por sujeto.
# Requiere <PERS_ROOT>/lote_prepers/<S>/work/{run_step4.py,personalizedbonemorph.py,config_step4_<S>.json}
# (los deja run_prepers.py; run_step4.py y personalizedbonemorph.py deben ser las copias Correfoc).
# Uso: mkdir -p logs; sbatch --array=1-$(wc -l < "$SUBJECTS_FILE")%5 sbatch/step4.sbatch
#SBATCH --job-name=step4
#SBATCH --partition=std-cpu
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=01:30:00
#SBATCH --array=1-1%5
#SBATCH --output=logs/slurm_step4_%A_%a.out
#SBATCH --error=logs/slurm_step4_%A_%a.err

set -e
CLUSTER_DIR="${CLUSTER_DIR:-$SLURM_SUBMIT_DIR}"
source "$CLUSTER_DIR/env.sh"

SUBJ=$(sed -n "${SLURM_ARRAY_TASK_ID}p" "$SUBJECTS_FILE" | tr -d '\r')
[ -n "$SUBJ" ] || { echo "No hay sujeto en la linea $SLURM_ARRAY_TASK_ID de $SUBJECTS_FILE" >&2; exit 2; }
export SUBJ
mkdir -p "$CLUSTER_DIR/logs"
exec > "$CLUSTER_DIR/logs/${SUBJ}_step4.out" 2> "$CLUSTER_DIR/logs/${SUBJ}_step4.err"
echo "SUBJ=$SUBJ host=$(hostname) start=$(date)"

export MPLBACKEND=Agg
WORK="$PERS_ROOT/lote_prepers/$SUBJ/work"
mkdir -p "$WORK/logs"
bash "$CLUSTER_DIR/sbatch/stage_work.sh" "$SUBJ"
cd "$WORK"
"$PYC" run_step4.py "config_step4_${SUBJ}.json" --save-plots

# Recolocar las 11 inserciones del perone (va tras el paso 4 y antes del 5). Usa PYB (trimesh/scipy, sin OpenSim).
# Args: <raiz_sujeto> <plantilla> <modelo_paso4> <ssTibia_r.stl> <salida>. No sobrescribe: si la salida existe, se salta.
# SIN VERIFICAR: ssTibia_r.stl en <work>/<S>/Geometry/ y plantilla en $PERS_ROOT/lote_prepers/template (la de run_prepers.py)
FIB_OUT="$WORK/$SUBJ/model_${SUBJ}_ali_personalized_bcpd_fibula.osim"
if [ -e "$FIB_OUT" ]; then
    echo "fix_fibula: ya existe $FIB_OUT, se omite"
else
    "$PYB" "$PERS_REPO/personalisation/bcpd/fix_fibula_points.py" \
        "$PERS_ROOT/lote_prepers/$SUBJ" \
        "$PERS_ROOT/lote_prepers/template" \
        "$WORK/$SUBJ/model_${SUBJ}_ali_personalized_bcpd.osim" \
        "$WORK/$SUBJ/Geometry/ssTibia_r.stl" \
        "$FIB_OUT"
fi
echo "end=$(date)"
