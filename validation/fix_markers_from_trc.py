"""Mueve marcadores indicados de un modelo OpenSim 4.3 escalado a la posicion
media de un TRC estatico y guarda una COPIA del modelo.

- Aplica la pose estatica (.mot, primer frame) igual que measure_marker_error.py.
- Para cada marcador pedido: posicion TRC media (m, ground) -> coordenadas
  locales del frame padre del marcador -> marker.set_location().
- No toca ningun otro marcador ni nada mas del modelo.
- Aborta sin guardar si falta algun marcador en el modelo o en el TRC.
"""
import argparse
import os
import sys

import numpy as np
import opensim as osim

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from measure_marker_error import read_trc, read_first_mot_frame  # noqa: E402


def apply_static_pose(model, state, mot_path):
    in_deg, vals = read_first_mot_frame(mot_path)
    cset = model.getCoordinateSet()
    skipped = []
    for name, v in vals.items():
        if name == 'time':
            continue
        parts = name.split('/')
        if len(parts) > 2:
            if parts[-1] != 'value' or parts[1] != 'jointset':
                continue
            short = parts[-2]
        else:
            short = parts[-1]
        if not cset.contains(short):
            skipped.append(name)
            continue
        c = cset.get(short)
        if in_deg and c.getMotionType() == osim.Coordinate.Rotational:
            v = np.deg2rad(v)
        try:
            c.setValue(state, v, False)
        except Exception:
            skipped.append(name)
    model.realizePosition(state)
    return in_deg, skipped


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--model', required=True)
    ap.add_argument('--trc', required=True)
    ap.add_argument('--static_mot', required=True)
    ap.add_argument('--markers', required=True,
                    help='lista separada por comas, p.ej. RSHO,LSHO')
    ap.add_argument('--out_model', required=True)
    ap.add_argument('--out_log', required=True)
    a = ap.parse_args()

    if os.path.abspath(a.out_model).lower() == os.path.abspath(a.model).lower():
        raise SystemExit('ABORTADO: --out_model coincide con --model.')
    if os.path.exists(a.out_model):
        raise SystemExit('ABORTADO: --out_model ya existe: %s' % a.out_model)

    names = [m.strip() for m in a.markers.split(',') if m.strip()]
    if not names:
        raise SystemExit('ABORTADO: --markers vacio.')

    # El plugin JAM solo carga bien a traves de osimProcessing
    from osimProcessing import osimTools  # noqa: F401
    model = osim.Model(a.model)
    state = model.initSystem()

    trc, _ = read_trc(a.trc)
    in_deg, skipped = apply_static_pose(model, state, a.static_mot)

    mset = model.getMarkerSet()
    model_names = {mset.get(i).getName() for i in range(mset.getSize())}
    bad = []
    for n in names:
        if n not in model_names:
            bad.append('%s (no esta en el modelo)' % n)
        if n not in trc:
            bad.append('%s (no esta en el TRC)' % n)
    if bad:
        raise SystemExit('ABORTADO sin guardar: ' + '; '.join(bad))

    # Calcular todo antes de modificar nada
    results = []  # (name, parent, old_local, new_local, disp_mm)
    ground = model.getGround()
    for n in names:
        marker = model.updMarkerSet().get(n)
        parent = marker.getParentFrame()
        old = marker.get_location()
        old_a = np.array([old.get(0), old.get(1), old.get(2)])
        p = trc[n]
        v_ground = osim.Vec3(float(p[0]), float(p[1]), float(p[2]))
        loc = ground.findStationLocationInAnotherFrame(state, v_ground, parent)
        new_a = np.array([loc.get(0), loc.get(1), loc.get(2)])
        disp = float(np.linalg.norm(new_a - old_a) * 1000.0)
        results.append((n, parent.getName(), old_a, new_a, disp, loc))

    for n, _, _, _, _, loc in results:
        model.updMarkerSet().get(n).set_location(loc)

    out_dir = os.path.dirname(os.path.abspath(a.out_model))
    os.makedirs(out_dir, exist_ok=True)
    model.printToXML(a.out_model)

    log_dir = os.path.dirname(os.path.abspath(a.out_log))
    os.makedirs(log_dir, exist_ok=True)
    lines = []
    lines.append('# Fix de marcadores desde TRC')
    lines.append('')
    lines.append('- Modelo entrada: `%s`' % a.model)
    lines.append('- Modelo salida: `%s`' % a.out_model)
    lines.append('- TRC: `%s`' % a.trc)
    lines.append('- Pose estatica: `%s` (inDegrees=%s)' % (a.static_mot, 'yes' if in_deg else 'no'))
    if skipped:
        lines.append('- Columnas de pose no aplicadas: ' + ', '.join(skipped))
    lines.append('- Marcadores movidos: ' + ', '.join(names))
    lines.append('')
    lines.append('| Marcador | Frame padre | Local antigua (m) | Local nueva (m) | Desplazamiento (mm) |')
    lines.append('|---|---|---|---|---|')
    for n, par, o, nw, d, _ in results:
        lines.append('| %s | %s | %.5f %.5f %.5f | %.5f %.5f %.5f | %.2f |' % (
            n, par, o[0], o[1], o[2], nw[0], nw[1], nw[2], d))
    lines.append('')
    with open(a.out_log, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))

    for n, par, o, nw, d, _ in results:
        print('%s (%s): desplazamiento %.2f mm' % (n, par, d))
    print('Modelo guardado: %s' % a.out_model)


if __name__ == '__main__':
    main()
