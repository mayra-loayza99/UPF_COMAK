# Copia parametrizada para Correfoc de D:\mayra\osim_work\lote_prepers\HOLOA_004\work\run_step4.py; cambios: tras cargar el JSON se expanden los marcadores {SUBJ} (variable de entorno SUBJ) y {PERS_ROOT} (variable PERS_ROOT, error claro si falta) en los valores de "directories"; el resto es identico al original.
"""Step 4 without the input window: settings are read from a JSON file.

The lab script personalizedbonemorph.py is not modified: only its window function
(prompt_initial_settings) is replaced by one that returns the JSON content.

Usage (comak43 env, from the work folder):
    python run_step4.py config_step4_S207.json            build the model
    python run_step4.py config_step4_S207.json --check    only check the inputs
    python run_step4.py config_step4_S207.json --save-plots   save the plot as PNG, no window
    add --debug-nan to report where NaN values first appear (env_setup/debug_personalize.py)
Relative paths in the JSON are relative to the folder of the JSON file.
Markers {SUBJ} and {PERS_ROOT} in "directories" values are replaced from the environment.
"""
import json, os, sys

if len(sys.argv) < 2:
    sys.exit(__doc__)
work = os.path.dirname(os.path.abspath(__file__))
config = os.path.abspath(sys.argv[1])
with open(config, encoding="utf-8") as f:
    settings = json.load(f)

def expand(text):
    if "{PERS_ROOT}" in text:
        if not os.environ.get("PERS_ROOT"):
            sys.exit("ERROR: PERS_ROOT is not set (needed by {PERS_ROOT} in " + config + ")")
        text = text.replace("{PERS_ROOT}", os.environ["PERS_ROOT"])
    if "{SUBJ}" in text:
        if not os.environ.get("SUBJ"):
            sys.exit("ERROR: SUBJ is not set (needed by {SUBJ} in " + config + ")")
        text = text.replace("{SUBJ}", os.environ["SUBJ"])
    return text

for key, path in settings["directories"].items():
    settings["directories"][key] = expand(path)

base = os.path.dirname(config)
for key, path in settings["directories"].items():
    full = os.path.abspath(os.path.join(base, path)).replace("\\", "/")
    if not os.path.isfile(full):
        sys.exit(f"Input not found ({key}): {full}")
    settings["directories"][key] = full

s = settings["settings"]
if s["side"] not in ("Left", "Right"):
    sys.exit("side must be Left or Right")
with open(settings["directories"]["scaledmodel"], encoding="utf-8") as f:
    model_text = f.read()
for key in ("medialFemCondyle", "lateralFemCondyle"):
    if f'<Marker name="{s[key]}">' not in model_text:
        sys.exit(f"Marker not found in the scaled model ({key}): {s[key]}")

print(f"Settings from {config}:")
print(json.dumps(settings, indent=2))

os.chdir(work)                      # the lab script reads ./additional_files
sys.path.insert(0, work)
import personalizedbonemorph as pbm

if "--check" in sys.argv[2:]:
    assert callable(pbm.prompt_initial_settings) and callable(pbm.main)
    print("CHECK OK: inputs found, lab script imported. Model not built.")
else:
    pbm.prompt_initial_settings = lambda: settings
    if "--save-plots" in sys.argv[2:]:      # save figures to logs/ instead of opening windows
        import time
        pbm.plt.switch_backend("Agg")
        stamp = time.strftime("%Y%m%d-%H%M")
        def save_figures(*args, **kwargs):
            for n in pbm.plt.get_fignums():
                out = os.path.join(work, "logs", f"step4_{stamp}_fig{n}.png")
                pbm.plt.figure(n).savefig(out, dpi=150, bbox_inches="tight")
                print("Figure saved:", out)
            pbm.plt.close("all")
        pbm.plt.show = save_figures
    if "--debug-nan" in sys.argv[2:]:       # report where NaN first appears (kit diagnostic)
        sys.path.append(os.path.join(work, "env_setup"))
        import debug_personalize            # patches pbm with reporting wrappers on import
    pbm.main()
