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

# ------------------------------------------------------------------------------
# Fase 1 — extracción de curvas
# ------------------------------------------------------------------------------
# Los plot_all_patients_*_save_data.m normalizan a linspace(0, 100, 100) (100 puntos,
# NO 101) con interpolación lineal sobre (t - t0)/(tN - t0)*100. Se replica tal cual.
N_POINTS = 100
GRAVITY = 9.81

# Regiones del contacto TF (tibia_cartilage.regional.*_<r>): el MATLAB toma 4 = medial
# y 5 = lateral (columnas 672+k / 675+k). Se verifica por sujeto con el COP en z
# (z crece hacia lateral en el modelo derecho): COP_z(4) < COP_z(5).
TF_REGION_MEDIAL = 4
TF_REGION_LATERAL = 5
TF_CONTACT_PREFIX = "tf_contact.tibia_cartilage"
PF_CONTACT_PREFIX = "pf_contact.patella_cartilage"
NO_CONTACT_SENTINEL = -1000.0   # el ForceReporter escribe -1000 en el COP sin contacto

# Coordenadas del lado derecho en *_values.sto (las mismas que
# plot_all_patients_kinematics_save_data.m)
KINEMATIC_COORDS = [
    "knee_flex_r", "knee_add_r", "knee_rot_r", "knee_tx_r", "knee_ty_r", "knee_tz_r",
    "pf_flex_r", "pf_rot_r", "pf_tilt_r", "pf_tx_r", "pf_ty_r", "pf_tz_r",
]
