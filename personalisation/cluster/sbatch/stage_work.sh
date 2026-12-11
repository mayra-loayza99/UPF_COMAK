#!/bin/bash
# Prepara <work> de un sujeto con los archivos que NO deja run_prepers.py (que corre en el PC de Mayra).
# Uso: bash stage_work.sh <SUJETO>      (o con SUBJ exportada). Requiere env.sh cargado (PERS_ROOT, GENERIC_OSIM)
# y CLUSTER_DIR (defecto: carpeta padre de este script). Copia a $PERS_ROOT/lote_prepers/<S>/work/:
#   step5_parallel.py, matlab_tools/ (desde CLUSTER_DIR) y <S>/generic_right_updMuscPaths.osim (desde GENERIC_OSIM).
set -e
SUBJ="${1:-$SUBJ}"
[ -n "$SUBJ" ] || { echo "stage_work.sh: falta SUJETO (argumento o variable SUBJ)" >&2; exit 2; }
CLUSTER_DIR="${CLUSTER_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"
[ -n "$PERS_ROOT" ] || { echo "stage_work.sh: falta PERS_ROOT" >&2; exit 2; }
[ -f "$GENERIC_OSIM" ] || { echo "stage_work.sh: GENERIC_OSIM no existe o no definida: '$GENERIC_OSIM' (hay que subirlo manualmente; ver env.sh.example)" >&2; exit 2; }

WORK="$PERS_ROOT/lote_prepers/$SUBJ/work"
mkdir -p "$WORK/$SUBJ"
cp -f "$CLUSTER_DIR/step5_parallel.py" "$WORK/step5_parallel.py"
mkdir -p "$WORK/matlab_tools"
cp -rf "$CLUSTER_DIR/matlab_tools/." "$WORK/matlab_tools/"
cp -f "$GENERIC_OSIM" "$WORK/$SUBJ/generic_right_updMuscPaths.osim"
echo "stage_work OK: $WORK"
