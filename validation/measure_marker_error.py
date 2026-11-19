"""Mide el error de escalado de un modelo OpenSim 4.3 frente a un TRC estatico.

Para cada marcador del modelo presente en el TRC calcula la distancia entre la
posicion del marcador del modelo en ground y la posicion media del TRC.
- Sin --static_mot: pose por defecto + alineacion rigida (Kabsch, sin escala);
  se reporta error antes y despues.
- Con --static_mot: coordenadas del primer frame del .mot; error directo.
Solo numpy y opensim.
"""
import argparse
import csv
import os

import numpy as np
import opensim as osim

JAM_DLL = (r'D:\mayra\Descargas\PhD Starter Pack\MSK_PracLearning'
           r'\opensim-core-4.3-2021_JAM\bin\osimJAMPlugin.dll')

UNIT_TO_M = {'mm': 1e-3, 'cm': 1e-2, 'm': 1.0}


def read_trc(path):
    with open(path, 'r') as f:
        lines = f.read().splitlines()
    keys = lines[1].split('\t')
    vals = lines[2].split('\t')
    hdr = dict(zip([k.strip() for k in keys], [v.strip() for v in vals]))
    units = hdr.get('Units', 'mm').lower()
    scale = UNIT_TO_M[units]
    names_raw = lines[3].split('\t')  # cabecera TRC: linea 4 = Frame#, Time, nombres
    names = [n.strip() for n in names_raw[2:] if n.strip()]
    data = []
    for ln in lines[6:]:
        if not ln.strip():
            continue
        tok = ln.split('\t')
        row = []
        for t in tok[2:2 + 3 * len(names)]:
            t = t.strip()
            try:
                row.append(float(t))
            except ValueError:
                row.append(np.nan)
        row += [np.nan] * (3 * len(names) - len(row))
        data.append(row)
    arr = np.array(data, dtype=float).reshape(len(data), len(names), 3)
    out = {}
    for i, n in enumerate(names):
        pts = arr[:, i, :]
        ok = ~np.isnan(pts).any(axis=1)
        if ok.any():
            out[n] = pts[ok].mean(axis=0) * scale
    return out, names


def read_first_mot_frame(path):
    with open(path, 'r') as f:
        lines = f.read().splitlines()
    in_degrees = True
    idx = 0
    for i, ln in enumerate(lines):
        low = ln.strip().lower()
        if low.startswith('indegrees'):
            in_degrees = 'yes' in low
        if low == 'endheader':
            idx = i
            break
    labels = lines[idx + 1].split()
    first = lines[idx + 2].split()
    return in_degrees, dict(zip(labels, [float(x) for x in first]))


def kabsch(P, Q):
    """Rotacion R y traslacion t tales que R@P + t ~ Q (sin escala)."""
    pc, qc = P.mean(axis=0), Q.mean(axis=0)
    H = (P - pc).T @ (Q - qc)
    U, _, Vt = np.linalg.svd(H)
    d = np.sign(np.linalg.det(Vt.T @ U.T))
    D = np.diag([1.0, 1.0, d])
    R = Vt.T @ D @ U.T
    t = qc - R @ pc
    return R, t


def color_of(e_mm):
    if e_mm < 5.0:
        return 'verde'
    if e_mm <= 10.0:
        return 'ambar'
    return 'rojo'


def stats(err):
    err = np.asarray(err)
    return float(np.sqrt(np.mean(err ** 2))), float(err.mean()), float(err.max())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--model', required=True)
    ap.add_argument('--trc', required=True)
    ap.add_argument('--label', required=True)
    ap.add_argument('--out_csv', required=True)
    ap.add_argument('--out_md', required=True)
    ap.add_argument('--static_mot', default=None)
    a = ap.parse_args()

    # El plugin JAM solo carga bien a traves de osimProcessing (prepara PATH/DLL)
    from osimProcessing import osimTools  # noqa: F401
    model = osim.Model(a.model)
    state = model.initSystem()

    trc, _ = read_trc(a.trc)

    mot_note = 'pose por defecto + alineacion Kabsch'
    if a.static_mot:
        in_deg, vals = read_first_mot_frame(a.static_mot)
        cset = model.getCoordinateSet()
        skipped = []
        for name, v in vals.items():
            if name == 'time':
                continue
            parts = name.split('/')
            if len(parts) > 2:
                # formato OpenSim 4.x: /jointset/<joint>/<coord>/value
                if parts[-1] != 'value' or parts[1] != 'jointset':
                    continue  # speed, activaciones, longitudes de fibra: no son pose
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
        mot_note = 'pose del primer frame de %s (inDegrees=%s)' % (
            os.path.basename(a.static_mot), 'yes' if in_deg else 'no')
        if skipped:
            mot_note += '; columnas no aplicadas: ' + ', '.join(skipped)
    else:
        model.realizePosition(state)

    mset = model.getMarkerSet()
    rows = []  # (name, parent, model_pos, trc_pos)
    missing_in_trc = []
    model_names = set()
    for i in range(mset.getSize()):
        m = mset.get(i)
        n = m.getName()
        model_names.add(n)
        if n not in trc:
            missing_in_trc.append(n)
            continue
        p = m.getLocationInGround(state)
        pos = np.array([p.get(0), p.get(1), p.get(2)])
        parent = m.getParentFrame().getName()
        rows.append((n, parent, pos, trc[n]))
    missing_in_model = sorted(n for n in trc if n not in model_names)

    if not rows:
        raise SystemExit('Ningun marcador comun entre modelo y TRC.')

    P = np.array([r[2] for r in rows])
    Q = np.array([r[3] for r in rows])
    err_direct = np.linalg.norm(P - Q, axis=1) * 1000.0
    if a.static_mot:
        err_main = err_direct
        err_before = None
    else:
        R, t = kabsch(P, Q)
        P2 = (R @ P.T).T + t
        err_main = np.linalg.norm(P2 - Q, axis=1) * 1000.0
        err_before = err_direct

    for p in (a.out_csv, a.out_md):
        d = os.path.dirname(os.path.abspath(p))
        os.makedirs(d, exist_ok=True)

    with open(a.out_csv, 'w', newline='') as f:
        w = csv.writer(f)
        if err_before is None:
            w.writerow(['marker', 'parent_body', 'error_mm'])
            for r, e in zip(rows, err_main):
                w.writerow([r[0], r[1], '%.3f' % e])
        else:
            w.writerow(['marker', 'parent_body', 'error_mm', 'error_mm_before_alignment'])
            for r, e, eb in zip(rows, err_main, err_before):
                w.writerow([r[0], r[1], '%.3f' % e, '%.3f' % eb])

    rms, mean, mx = stats(err_main)
    imax = int(np.argmax(err_main))
    groups = {'verde': [], 'ambar': [], 'rojo': []}
    for r, e in zip(rows, err_main):
        groups[color_of(e)].append((r[0], e))

    md = []
    md.append('# Error de escalado: %s\n' % a.label)
    md.append('- Modelo: `%s`' % a.model)
    md.append('- TRC: `%s`' % a.trc)
    md.append('- Pose: %s' % mot_note)
    md.append('- Marcadores comparados: %d' % len(rows))
    md.append('')
    if err_before is not None:
        rb, mb, xb = stats(err_before)
        md.append('| Metrica | Antes de alinear | Tras Kabsch |')
        md.append('|---|---|---|')
        md.append('| RMS (mm) | %.2f | %.2f |' % (rb, rms))
        md.append('| Media (mm) | %.2f | %.2f |' % (mb, mean))
        ib = int(np.argmax(err_before))
        md.append('| Max (mm) | %.2f (%s) | %.2f (%s) |' % (xb, rows[ib][0], mx, rows[imax][0]))
    else:
        md.append('| Metrica | Valor |')
        md.append('|---|---|')
        md.append('| RMS (mm) | %.2f |' % rms)
        md.append('| Media (mm) | %.2f |' % mean)
        md.append('| Max (mm) | %.2f (%s) |' % (mx, rows[imax][0]))
    md.append('')
    md.append('## Marcadores ausentes')
    md.append('- En el modelo pero no en el TRC (%d): %s' % (
        len(missing_in_trc), ', '.join(missing_in_trc) or '-'))
    md.append('- En el TRC pero no en el modelo (%d): %s' % (
        len(missing_in_model), ', '.join(missing_in_model) or '-'))
    md.append('')
    md.append('## Semaforo por marcador (verde <5 mm, ambar 5-10 mm, rojo >10 mm)')
    for c in ('verde', 'ambar', 'rojo'):
        items = sorted(groups[c], key=lambda x: -x[1])
        md.append('- %s (%d): %s' % (
            c, len(items), ', '.join('%s (%.1f)' % it for it in items) or '-'))
    md.append('')
    md.append('## Referencia')
    md.append('Ali: RMS ~11 mm; maximo por marcador ~25.8-37 mm.')
    md.append('')
    with open(a.out_md, 'w', encoding='utf-8') as f:
        f.write('\n'.join(md))

    print('%s: n=%d RMS=%.2f mean=%.2f max=%.2f (%s)' % (
        a.label, len(rows), rms, mean, mx, rows[imax][0]))


if __name__ == '__main__':
    main()
