---
id: 2026-11-13_check_outputs
estado: borrador
autonomia: pausa_en_fallo
permisos:
  matlab: no
  code_writer: tras_aprobacion
  escribir_notes: si
  git_commit: no
---

# Crear validation/check_outputs.py

## Objetivo
Crear el validador que CLAUDE.md exige tras cada etapa del pipeline y que hoy no existe:
`python validation/check_outputs.py --subject <PROY>_<id>[_mirror] --stage <scale|ik|comak|jm|all>`.
Debe devolver exit code 0 si la etapa está bien y ≠0 si no, con un resumen legible.

## Contexto
- CLAUDE.md (sección "Pipeline canónico" y "Validaciones")
- .claude/agents/orchestrator.md (rutas y estructura de results/)
- validation/postprocess_jm_vtp.py (ya juzga el éxito de JM con vtp por archivos)
- validation/run_HOLOA_114_mirror.m (asserts post-run que ya se usan en MATLAB)
- COMAK/results/HOLOA_114_mirror/ (sujeto de referencia completo)

## Alcance
- Checks por etapa (propuesta, el orchestrator puede refinarla):
  - scale: exactamente un `model_<SUJETO>[_mirror].osim` en `COMAK/data/<SUJETO>/model/`
  - ik: `comak_inverse_kinematics/<basename>_ik.mot` existe, no vacío, sin NaN, rango de tiempo coherente
  - comak: `comak/*_states.sto` > 10 KB, cubre la ventana de tiempo esperada
  - jm: `joint_mechanics/*.sto` existe(n), fuerzas TF sin NaN y picos físicamente plausibles (marcar > 10 BW)
- Solo lectura sobre `COMAK/results/` y `COMAK/data/`. Solo librería estándar + numpy/pandas.
- Fuera de alcance: modificar runners MATLAB, re-ejecutar simulaciones.

## Criterio de terminado
- [ ] Existe `validation/check_outputs.py` con `--subject` y `--stage`
- [ ] Pasa (exit 0) con `--stage all` en HOLOA_114_mirror
- [ ] Falla (exit ≠0) con un sujeto inexistente y con una etapa sin outputs
- [ ] Marca como aviso al menos uno de los sujetos con picos TF no físicos (HOLOA_047, HOLOA_120_mirror, HOLOA_175_mirror, HOLOA_196)
- [ ] CLAUDE.md y el executor documentan el comando final

## Restricciones / avisos
- No escribir nada en UPF_COMAK-master.
- Umbral de picos (10 BW) es provisional: dejarlo como constante configurable.

---

## Plan

## Registro

## Decisiones pendientes

## Resultado
