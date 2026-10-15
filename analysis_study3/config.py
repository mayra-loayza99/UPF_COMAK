"""Configuración central del Estudio 3 (COMAK).

Rutas, nombres de columnas y constantes. Ningún ID de sujeto se define aquí:
la cohorte se construye siempre a partir de las fuentes de datos.
"""
from pathlib import Path

# ------------------------------------------------------------------------------
# Rutas
# ------------------------------------------------------------------------------
STUDY3_DIR = Path(__file__).resolve().parent
WORKSPACE_DIR = STUDY3_DIR.parent                      # D:\mayra\Descargas\UPF_COMAK
RESULTS_DIR = WORKSPACE_DIR / "COMAK" / "results"
OUTPUT_DIR = STUDY3_DIR / "outputs"

# REDCap export (separador ';')
REDCAP_CSV = WORKSPACE_DIR / "HOLOASTRATO-OASide_DATA_2026-05-21_2059.csv"
REDCAP_BASELINE_EVENT = "inicio_arm_1"

# Tabla de estado de simulaciones (libro de códigos: Sex 1=M 2=F,
# Group 1=Conservative 2=Arthroplasty, OA Side R/L). La versión de la raíz es
# la más reciente; la de COMAK/python se usa solo para detectar discrepancias.
STATUS_XLSX = WORKSPACE_DIR / "subject_comak_status.xlsx"
STATUS_XLSX_OLD = WORKSPACE_DIR / "COMAK" / "python" / "subject_comak_status.xlsx"
STATUS_SHEET = "Subject Status"

# Estudio 2 (repo HOLOA-STRATO-DATA-ANALYSIS, rama `clustering`; outputs en OneDrive)
STUDY2_DIR = Path(
    r"D:\mayra\Descargas\OneDrive - Universitat Pompeu Fabra\PhD_Mayra\MACHINE_LEARNING"
)
STUDY2_PARTITIONS_CSV = STUDY2_DIR / "study2_outputs" / "step2_reference_partitions.csv"
STUDY2_DATA_XLSX = STUDY2_DIR / "velocities_STRATO_HOLOA_CLINICAL_12_var.xlsx"
STUDY2_ID_COL = "reclutado"

# ------------------------------------------------------------------------------
# Convenciones de ID
#   canónico : HOLOA_002, STRATO_001
#   REDCap   : HOLOA 1000+n, STRATO 2000+n
#   Estudio 2: HOLOA n,      STRATO 2000+n
# ------------------------------------------------------------------------------
PROJECT_OFFSETS_REDCAP = {"HOLOA": 1000, "STRATO": 2000}
PROJECT_OFFSETS_STUDY2 = {"HOLOA": 0, "STRATO": 2000}
MIRROR_SUFFIX = "_mirror"

# ------------------------------------------------------------------------------
# Libro de códigos (de subject_comak_status.xlsx)
# ------------------------------------------------------------------------------
SEX_CODES = {1: "M", 2: "F"}
GROUP_CODES = {1: "Conservative", 2: "Arthroplasty"}

# ------------------------------------------------------------------------------
# Criterios mínimos de completitud por etapa (CLAUDE.md / mirror_rollout_status.md)
# ------------------------------------------------------------------------------
MIN_BYTES_IK = 1
MIN_BYTES_COMAK_STATES = 10_000
MIN_BYTES_JM_FORCES = 1_000

# ------------------------------------------------------------------------------
# Variables cinemáticas del Estudio 2 (12 retenidas; Δ = t3 − t1)
# ------------------------------------------------------------------------------
KINEMATIC_VARS = [
    "AFEM", "KFEM", "HPFEM",
    "PTILTM", "POBLIM", "PROTM",
    "SPMLM", "SPIEM",
    "SHTILTOFFM", "SHOBLIOFFM", "SHROTOFFM",
    "SPFEM",
]

SEED = 42
