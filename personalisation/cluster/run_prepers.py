#!/usr/bin/env python3
# Copia parametrizada para Correfoc de d:\mayra\Descargas\UPF_COMAK\personalisation\lote\run_prepers.py; cambios: (1) rutas D:\ / C:\ sustituidas por PERS_ROOT (variable obligatoria) y PERS_REPO; (2) PYB, PYC, PYA desde variables de entorno (defecto 'python3'); (3) T45, W45, FEMUR_VTP bajo PERS_ROOT/ref; (4) busy() (PowerShell) sustituida por una funcion que no hace nada; (5) comprobacion de blender.exe sustituida por shutil.which('blender'); --root con valor por defecto PERS_ROOT/lote_prepers. El resto es identico al original.
"""Pre-personalizacion de rodilla por sujeto, hasta el paso 4 (sin construir el modelo del paso 4).

Reproduce la secuencia de HOLOA_002 / HOLOA_045. Por sujeto y reanudable (estado.json):
  model        copia model_<S>.osim y Geometry a <root>/<S>/work/<S>/
  inputs       make_inputs.py patient
  bcpd         main.py (rotacion Z por defecto, --dup-check 20)
  qc           qc_morph.py
  landmarks    auto_landmarks.py
  reassign     reassign_attachments.py            (exige 16 puntos / 8 wraps)
  ali_model    prepare_ali_model.py
  tooling      copia run_step4.py, personalizedbonemorph.py y additional_files de HOLOA_045 (md5)
  ali_inputs   make_ali_inputs.py
  check_inputs check_ali_inputs.py
  step4_check  run_step4.py --check

Si un sujeto falla, se aparta (estado FALLO + etapa) y sigue con el siguiente; el metodo no se cambia.
En Correfoc/Slurm no se comprueban procesos ajenos (cada tarea tiene su nodo/recursos). Solo lee
<PERS_REPO>/COMAK/data/<S>/ ; escribe solo bajo --root. Tiempos por etapa en <root>/_resumen/tiempos.csv.

Variables de entorno: PERS_ROOT (obligatoria), PERS_REPO (defecto $PERS_ROOT/repo), PYB, PYC, PYA
(defecto python3), BLENDER_DIR (opcional, se antepone a PATH; 'blender' debe quedar en PATH).

Uso:
  python run_prepers.py --subjects HOLOA_086 [...] [--root $PERS_ROOT/lote_prepers] [--dry-run]
Codigo de salida: 0 todos bien; 1 algun sujeto apartado.
"""
import argparse
import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

if not os.environ.get("PERS_ROOT"):
    sys.exit("ERROR: falta la variable de entorno PERS_ROOT (raiz de trabajo, p. ej. /gpfs/scratch/lab_jnoailly/mloayza/pers). Ver env.sh.example")
PERS_ROOT = Path(os.environ["PERS_ROOT"])
REPO = Path(os.environ.get("PERS_REPO", str(PERS_ROOT / "repo")))
DATA = REPO / "COMAK" / "data"
BCPD_SCRIPTS = REPO / "personalisation" / "bcpd"
REASSIGN = REPO / "personalisation" / "reassign_attachments.py"
PYB = os.environ.get("PYB", "python3")
PYC = os.environ.get("PYC", "python3")
PYA = os.environ.get("PYA", "python3")  # Python >= 3.9 con numpy, scipy y openpyxl: reassign_attachments.py usa ET.indent (>=3.9)
T45 = PERS_ROOT / "ref" / "bcpd_holoa045"
W45 = PERS_ROOT / "ref" / "HOLOA_045_personalization"
FEMUR_VTP = (PERS_ROOT / "ref" / "generic" / "Geometry" / "femur_r.vtp").as_posix()
TOOLING = ("run_step4.py", "personalizedbonemorph.py", "additional_files")
EXPECTED_MOVES = (16, 8)  # puntos y wraps reasignados (002 y 045)
STAGES = ("model", "clean", "inputs", "bcpd", "qc", "landmarks", "reassign", "ali_model",
          "tooling", "ali_inputs", "check_inputs", "step4_check")


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def busy():
    """En Correfoc no se vigilan procesos ajenos (cada tarea Slurm tiene sus recursos). Siempre []."""
    return []


class Fail(Exception):
    pass


class Subject:
    def __init__(self, name, root, side, env, dry):
        self.name, self.side, self.env, self.dry = name, side, env, dry
        self.base = root / name
        self.work = self.base / "work"
        self.sdir = self.work / name
        self.logs = self.base / "logs"
        self.bcpd_in, self.bcpd = self.base / "bcpd_in", self.base / "bcpd"
        self.qc, self.lm = self.base / "qc", self.base / "landmarks"
        self.seg_orig = DATA / name / "segmentation"   # segmentacion original (solo lectura)
        self.seg = self.base / "segmentation_clean"    # copia limpia: la usan todas las etapas desde inputs
        self.code, self.template = root / "code", root / "template"
        self.state_file = self.base / "estado.json"
        self.state = json.loads(self.state_file.read_text()) if self.state_file.exists() else {}
        self.prefix = None

    # --- utilidades -------------------------------------------------------------------
    def sh(self, stage, cmd, cwd=None):
        """Ejecuta, guarda el log completo y devuelve (codigo, texto)."""
        shown = " ".join(str(c) for c in cmd)
        if self.dry:
            print("   [dry-run]", shown)
            return 0, ""
        self.logs.mkdir(parents=True, exist_ok=True)
        with open(self.logs / f"{stage}.log", "w", encoding="utf-8") as log:
            log.write(shown + "\n\n")
            proc = subprocess.run([str(c) for c in cmd], cwd=cwd, env=self.env, text=True,
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT, errors="replace")
            log.write(proc.stdout)
        return proc.returncode, proc.stdout

    def need(self, stage, cmd, cwd=None):
        code, text = self.sh(stage, cmd, cwd)
        if code != 0:
            raise Fail(f"{stage}: codigo de salida {code} (ver {self.logs / (stage + '.log')})")
        return text

    def transforms(self):
        return self.bcpd / self.name / f"{self.name}_preprocess_transforms.json"

    # --- etapas -----------------------------------------------------------------------
    def find_prefix(self):
        femurs = sorted(self.seg_orig.glob("*_Femur.stl"))
        if len(femurs) != 1:
            raise Fail(f"se esperaba 1 *_Femur.stl en {self.seg_orig}, hay {len(femurs)}")
        prefix = femurs[0].name[: -len("_Femur.stl")]
        for part in ("Femur", "Tibia", "Fibula", "Patella"):
            if not (self.seg_orig / f"{prefix}_{part}.stl").is_file():
                raise Fail(f"falta {prefix}_{part}.stl en {self.seg_orig}")
        self.prefix = prefix

    def st_model(self):
        models = list((DATA / self.name / "model").glob(f"model_{self.name}.osim"))
        if len(models) != 1:
            raise Fail(f"se esperaba 1 model_{self.name}.osim, hay {len(models)}")
        geom = DATA / self.name / "model" / "Geometry"
        if not geom.is_dir():
            raise Fail(f"no existe {geom}")
        if not self.dry:
            self.sdir.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(models[0], self.sdir / models[0].name)
            if not (self.sdir / "Geometry").exists():
                shutil.copytree(geom, self.sdir / "Geometry")
        return str(models[0])

    def st_clean(self):
        """Conserva solo el componente conexo de mayor volumen de Femur, Tibia y Fibula (copias en
        segmentation_clean; el original no se toca). Aparta al sujeto si lo descartado supera el 1 % del
        volumen cerrado de algun hueso. Registro por hueso en <base>/limpieza.csv."""
        if self.dry:
            print("   [dry-run] clean:", self.seg_orig, "->", self.seg)
            return ""
        import numpy as np
        import trimesh
        from trimesh.graph import connected_components
        self.seg.mkdir(parents=True, exist_ok=True)
        rows, bad, parts = [], [], []
        for src in sorted(self.seg_orig.glob(f"{self.prefix}_*.stl")):
            part = src.name[len(self.prefix) + 1:-4]
            dst = self.seg / src.name
            if part not in ("Femur", "Tibia", "Fibula"):
                shutil.copy2(src, dst)
                continue
            m = trimesh.load(src, force="mesh", process=True)
            labs = connected_components(m.face_adjacency, nodes=np.arange(len(m.faces)), engine="scipy")
            comps = [trimesh.Trimesh(vertices=m.vertices, faces=m.faces[i], process=True) for i in labs]
            vols = np.array([abs(c.volume) if c.is_watertight else 0.0 for c in comps])
            order = np.argsort(-vols - 1e-9 * np.array([len(c.faces) for c in comps]))
            keep = comps[order[0]]
            drop = [c for i, c in enumerate(comps) if i != order[0]]
            tot = float(vols.sum()) or 1.0
            pct = 100.0 * float(sum(vols[i] for i in order[1:])) / tot
            big = max(drop, key=lambda c: len(c.faces)) if drop else None
            rows.append([part, len(comps), len(keep.faces), round(abs(keep.volume)), keep.is_watertight, len(drop),
                         sum(len(c.faces) for c in drop), round(pct, 3),
                         len(big.faces) if big is not None else 0,
                         round(float(np.linalg.norm(big.extents)), 1) if big is not None else 0.0])
            keep.export(dst)
            parts.append(f"{part[0]} {pct:.2f}%")
            if pct > 1.0:
                bad.append(f"{part} {pct:.1f}%")
        with open(self.base / "limpieza.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["hueso", "componentes", "caras_conservadas", "volumen_conservado_mm3", "conservado_cerrado",
                        "descartados", "caras_descartadas", "volumen_descartado_pct", "caras_mayor_descartado",
                        "diagonal_mayor_descartado_mm"])
            w.writerows(rows)
        if bad:
            raise Fail("clean: se descarta mas del 1 % del volumen en " + ", ".join(bad))
        return "descartado " + ", ".join(parts)

    def st_inputs(self):
        self.need("inputs", [PYB, BCPD_SCRIPTS / "make_inputs.py", "patient", "--seg", self.seg,
                             "--prefix", self.prefix, "--id", self.name, "--out", self.bcpd_in])

    def st_bcpd(self):
        self.need("bcpd", [PYB, self.code / "main.py", "--id", self.name, "--template", self.template,
                           "--patients", self.bcpd_in, "--out", self.bcpd, "--dup-check", "20"],
                  cwd=self.code)
        if not self.dry:
            mirrored = json.loads(self.transforms().read_text(encoding="utf-8"))["mirrored"]
            if mirrored != (self.side == "L"):
                raise Fail(f"bcpd: mirrored={mirrored} no coincide con side={self.side}")

    def st_qc(self):
        self.need("qc", [PYB, BCPD_SCRIPTS / "qc_morph.py", "--template", self.template, "--run", self.bcpd,
                         "--id", self.name, "--out", self.qc, "--patient", self.seg, "--prefix", self.prefix])

    def st_landmarks(self):
        self.lm.mkdir(parents=True, exist_ok=True)
        self.need("landmarks", [PYB, BCPD_SCRIPTS / "auto_landmarks.py", "--run", self.bcpd,
                                "--transforms", self.transforms(), "--seg", self.seg, "--prefix", self.prefix,
                                "--out", self.lm, "--id", self.name])

    def st_reassign(self):
        text = self.need("reassign", [PYA, REASSIGN, "--model", self.sdir / f"model_{self.name}.osim",
                                      "--out-name", f"model_{self.name}_reassigned.osim",
                                      "--log", self.logs / "reassignment_log.csv"])
        if self.dry:
            return ""
        m = re.search(r"Puntos movidos:\s*(\d+)\s*\|\s*wraps movidos:\s*(\d+)", text)
        got = (int(m.group(1)), int(m.group(2))) if m else None
        if got != EXPECTED_MOVES:
            raise Fail(f"reassign: puntos/wraps {got}, se esperaba {EXPECTED_MOVES}")
        if not (self.sdir / f"model_{self.name}_reassigned.osim").is_file():
            raise Fail("reassign: no se creo model_<S>_reassigned.osim junto al modelo")
        return f"{got[0]}/{got[1]}"

    def st_ali_model(self):
        self.need("ali_model", [PYC, BCPD_SCRIPTS / "prepare_ali_model.py",
                                "--model", self.sdir / f"model_{self.name}_reassigned.osim",
                                "--femur-vtp", FEMUR_VTP, "--out", self.sdir / f"model_{self.name}_ali.osim"])

    def st_tooling(self):
        notes = []
        for item in TOOLING:
            src, dst = W45 / item, self.work / item
            if self.dry:
                continue
            if src.is_dir():
                if not dst.exists():
                    shutil.copytree(src, dst)
                pairs = [(p, dst / p.relative_to(src)) for p in src.rglob("*") if p.is_file()]
            else:
                if not dst.exists():
                    shutil.copyfile(src, dst)
                pairs = [(src, dst)]
            for a, b in pairs:
                if md5(a) != md5(b):
                    raise Fail(f"tooling: {b} difiere de {a}")
            notes.append(item)
        config = {
            "directories": {
                "femurbone": f"{self.name}/Femur.stl", "femurcartilage": f"{self.name}/Femural_cartilage.stl",
                "tibiabone": f"{self.name}/Tibia.stl", "tibiacartilage": f"{self.name}/Tibial_cartilage.stl",
                "landmarks": f"{self.name}/{self.name}.xml",
                "scaledmodel": f"{self.name}/model_{self.name}_ali.osim"},
            "settings": {"side": "Right", "medialFemCondyle": "r.kneem", "lateralFemCondyle": "r.knee1",
                         "flexionDeg": 0.0, "pathPointSnapThresholdM": 0.01,
                         "outputSuffix": "_personalized_bcpd"}}
        if not self.dry:
            (self.work / f"config_step4_{self.name}.json").write_text(json.dumps(config, indent=2), encoding="utf-8")

    def st_ali_inputs(self):
        self.need("ali_inputs", [PYB, BCPD_SCRIPTS / "make_ali_inputs.py", "--run", self.bcpd,
                                 "--transforms", self.transforms(), "--seg", self.seg, "--prefix", self.prefix,
                                 "--landmarks", self.lm / f"{self.name}_R.json", "--template", self.template,
                                 "--out", self.sdir, "--id", self.name])

    def st_check_inputs(self):
        self.need("check_inputs", [PYC, BCPD_SCRIPTS / "check_ali_inputs.py", "--work", self.work,
                                   "--subject-dir", self.sdir, "--model-ref", f"model_{self.name}.osim",
                                   "--model-ali", f"model_{self.name}_ali.osim"])

    def st_step4_check(self):
        text = self.need("step4_check", [PYC, "run_step4.py", f"config_step4_{self.name}.json", "--check"],
                         cwd=self.work)
        if not self.dry and "CHECK OK" not in text:
            raise Fail("step4_check: no aparece 'CHECK OK'")

    # --- ejecucion --------------------------------------------------------------------
    def run(self, times):
        status = "OK"
        try:
            self.find_prefix()
            for stage in STAGES:
                if self.state.get(stage, {}).get("ok") and not self.dry:
                    continue
                t0 = time.time()
                print(f"  {self.name}: {stage} ...", flush=True)
                try:
                    detail = getattr(self, "st_" + stage)() or ""
                except Fail:
                    self.state[stage] = {"ok": False, "detalle": "fallo"}
                    raise
                secs = round(time.time() - t0, 1)
                self.state[stage] = {"ok": True, "s": secs, "detalle": detail}
                times.append([self.name, stage, secs, "ok", detail])
                self.save()
        except Fail as exc:
            status = f"FALLO: {exc}"
            times.append([self.name, "fallo", "", "FALLO", str(exc)])
        except Exception as exc:  # error inesperado: se aparta tambien
            status = f"FALLO inesperado: {type(exc).__name__}: {exc}"
            times.append([self.name, "fallo", "", "FALLO", status])
        self.state["_resultado"] = status
        self.save()
        return status

    def save(self):
        if not self.dry:
            self.base.mkdir(parents=True, exist_ok=True)
            self.state_file.write_text(json.dumps(self.state, indent=2, ensure_ascii=False), encoding="utf-8")


def prepare_root(root, dry):
    """Copia (una vez) el codigo y la plantilla BCPD de HOLOA_045; verifica md5 de main.py."""
    for name in ("code", "template"):
        if not (root / name).exists() and not dry:
            shutil.copytree(T45 / name, root / name, ignore=shutil.ignore_patterns("__pycache__"))
    if not dry and md5(root / "code" / "main.py") != md5(T45 / "code" / "main.py"):
        sys.exit("ERROR: main.py de la copia difiere del de HOLOA_045")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--subjects", nargs="+", required=True)
    ap.add_argument("--root", type=Path, default=PERS_ROOT / "lote_prepers")
    ap.add_argument("--side", choices=("R", "L"), default="R",
                    help="lado de la rodilla afectada; L exige que los scripts acepten mirrored=true")
    ap.add_argument("--blender-dir", type=Path, default=(Path(os.environ["BLENDER_DIR"]) if os.environ.get("BLENDER_DIR") else None))
    ap.add_argument("--dry-run", action="store_true", help="muestra los comandos sin ejecutar nada")
    args = ap.parse_args()

    env = dict(os.environ)
    if args.blender_dir is not None:
        env["PATH"] = str(args.blender_dir) + os.pathsep + os.environ["PATH"]
    if shutil.which("blender", path=env["PATH"]) is None:
        sys.exit("ERROR: no se encuentra 'blender' en PATH (BCPD lo necesita para recortar). Defina BLENDER_DIR o cargue el modulo")

    prepare_root(args.root, args.dry_run)
    times, results = [], {}
    for name in args.subjects:
        others = busy()
        if others and not args.dry_run:
            print("Proceso ajeno en marcha, no se lanza nada mas:\n  " + "\n  ".join(others))
            if not args.dry_run:
                write_times(args.root, times)
            sys.exit(3)
        print(f"== {name} ({datetime.now():%H:%M:%S})", flush=True)
        results[name] = Subject(name, args.root, args.side, env, args.dry_run).run(times)
        print(f"   -> {results[name]}", flush=True)
    if not args.dry_run:
        write_times(args.root, times)
    bad = {k: v for k, v in results.items() if v != "OK"}
    print(f"\nTerminado: {len(results) - len(bad)} OK, {len(bad)} apartados")
    for name, why in bad.items():
        print(f"  {name}: {why}")
    sys.exit(1 if bad else 0)


def write_times(root, rows):
    path = root / "_resumen" / "tiempos.csv"
    if not rows:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    new = not path.exists()
    with open(path, "a", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["sujeto", "etapa", "segundos", "estado", "detalle"])
        w.writerows(rows)


if __name__ == "__main__":
    main()
