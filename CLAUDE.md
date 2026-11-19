# UPF_COMAK — Workspace de Mayra

## Contexto
Investigación PhD: biomecánica de KOA en mujeres. Pipeline OpenSim
(IK + COMAK + JointMechanics) ejecutado desde MATLAB sobre cohorte
HOLOA + STRATO.

## Metodología del modelo: SOLO pierna derecha + espejo (NO bilateral)

**El pipeline de producción usa siempre el modelo/pipeline `side='r'`.**
No hay un modelo bilateral en uso. Esto aplica a TODOS los sujetos,
tengan la rodilla afectada (OA Side) a la derecha o a la izquierda:

- **OA Side = R** (pierna afectada = derecha): pipeline directo, se
  simulan los datos reales de la pierna derecha tal cual, `side='r'`.
  Ver `notes/direct_simulation_status.md`.
- **OA Side = L** (pierna afectada = izquierda): se haces ESPEJO de
  los datos de marcha (TRC + GRF) de la pierna sana/disponible sobre
  el plano sagital (`espejo_trc.m`, `espejo_grf.m`, intercambiando
  prefijos de marcador r./l.), y el resultado espejado se corre por
  el mismo pipeline `side='r'` ya estable. El resultado final,
  aunque generado con el modelo derecho, representa la biomecánica
  de la rodilla izquierda (afectada). Ver `notes/mirror_rollout_status.md`.

El soporte directo `side='l'` (correr el modelo con la rodilla
izquierda real, sin espejo) se intentó y se ABANDONÓ — quedó bloqueado
por cuelgues de IK con geometría STL del lado izquierdo mal orientada
y desajustes de escalado (ver auditoría estática en
`notes/pending_decisions.md`, sección "Auditoría estática side='l'").
No asumir que existe o que se está usando un modelo bilateral en
ningún sujeto — si algo en el código o en notas antiguas lo sugiere,
está desactualizado.

## Layout físico de archivos

### Read-only (NUNCA modificar)
- Datos originales: `D:\mayra\Descargas\UPF_COMAK-master\UPF_COMAK-master\COMAK\processed_data\<sujeto>\`
  Estructura: `model/*.osim`, `walking/*.trc + *.mot + *Event*`,
  `standing/`, y `*.emt` (peso) en la raíz. Es el ORIGEN: se copia al
  workspace, no se trabaja directamente sobre él.
- Scripts originales (referencia, fallback): `UPF_COMAK-master\COMAK\matlab_scripts\`

### Workspace activo (este directorio: D:\mayra\Descargas\UPF_COMAK\)
- Datos de trabajo por sujeto: `COMAK\data\<sujeto>\`
  → Copia de processed_data + lo generado aquí (modelos escalados,
  `walking_mirror/` con TRC/GRF espejados, `external_loads*.xml`).
- Scripts MATLAB de trabajo: `COMAK\matlab_scripts\`
  → Es donde se editan y se ejecutan los scripts. La versión que sí cambia.
- Settings XML generados por run_ik/run_comak/run_joint_mechanics: `COMAK\inputs\<PROY>_<id>[_mirror]\`
- Resultados generados: `COMAK\results\<PROY>_<id>[_mirror]\{comak_inverse_kinematics,comak,joint_mechanics}\`
  → Outputs de IK, COMAK y JointMechanics aquí, no en master.
- Análisis Study 3 (Python): `analysis_study3\`
- Orquestación: `.claude/`, `tasks/`, `validation/`, `notes/`, `logs/`

### Reglas de paths para agentes
- Datos: leer de UPF_COMAK\COMAK\data\<sujeto>\ (si falta algo, copiarlo
  desde processed_data de master, nunca escribir allí)
- Scripts a ejecutar/editar: UPF_COMAK\COMAK\matlab_scripts\
- Resultados a verificar: UPF_COMAK\COMAK\results\<PROY>_<id>[_mirror]\
- Si algo falla en los scripts del workspace, comparar con los de master
  como referencia (sin copiar de vuelta sin permiso explícito).

## Reglas inviolables

### Read-only paths
NUNCA modifiques, crees ni borres archivos en:
- D:\mayra\Descargas\UPF_COMAK-master\

Esa carpeta es el repositorio upstream. Solo se lee. Cualquier
modificación al pipeline se hace en este workspace y se documenta.

### Roles
Trabajamos con subagents especializados (.claude/agents/):
- orchestrator: planifica, no ejecuta
- executor: ejecuta comandos MATLAB/Python
- debugger: diagnostica errores, propone hipótesis
- code-writer: aplica cambios mínimos y crea archivos nuevos especificados,
  solo tras hipótesis/cambio aprobado por Mayra
- analyst: analiza resultados ya generados con Python (QC, estadística,
  figuras; Study 3). No lanza MATLAB ni toca el pipeline

Invócalos con la Agent tool. Nunca uses un rol para algo fuera de su
ámbito.

### Delegación por defecto (obligatoria)
La sesión principal NO hace el trabajo de los agentes; delega:
- Tarea no trivial (varios pasos, varios sujetos, o que toque el pipeline)
  → primero `orchestrator` para el plan, antes de ejecutar nada.
- Cualquier comando MATLAB/OpenSim/validación → `executor` (con comando exacto).
- Error o resultado inesperado → `debugger` antes de proponer un arreglo.
- Cambio de código o archivo nuevo (tras aprobación de Mayra) → `code-writer`.
- Análisis de resultados ya generados (QC, estadística, figuras) → `analyst`.
Excepciones: preguntas, lectura/búsqueda de un archivo, edición de notas/docs
y tareas de uno o dos pasos triviales se hacen directamente.
Al empezar una tarea di en una línea qué agentes vas a usar. Si Mayra pide
algo no trivial y no se delega, hay que justificarlo.

### Flujo de tareas
Cada tarea se describe en un .md en `tasks/` (plantilla:
`tasks/_TEMPLATE.md`) y se lanza con `/run-task tasks/<archivo>.md`.
La sesión principal pasa la tarea al orchestrator, copia el plan en el
.md, reparte cada paso al agente que toca y lo anota en el Registro.
Ver `.claude/skills/run-task/SKILL.md`.

### Validaciones
Después de cada paso del pipeline, ejecutar
`python validation/check_outputs.py --subject <PROY>_<id>[_mirror] --stage <etapa>`.
Si falla, abortar — no continuar. (El script está pendiente de crear:
ver `tasks/2026-11-13_check_outputs.md`.)

## Pipeline canónico (un sujeto)
0. Chequeo de procesos MATLAB/Java/OpenSim huérfanos
1. Verificar único model_<sujeto>[_mirror].osim en COMAK/data/<sujeto>/model/
   (si no existe → Scale, con rutas relativas en el Scale_Setup XML)
2. IK     → COMAK/results/<PROY>_<id>[_mirror]/comak_inverse_kinematics/*_ik.mot
3. COMAK  → COMAK/results/<PROY>_<id>[_mirror]/comak/*_states.sto    (>60s, >10KB)
4. JM     → COMAK/results/<PROY>_<id>[_mirror]/joint_mechanics/*.sto

Comandos MATLAB: `matlab -batch "cd('D:/mayra/Descargas/UPF_COMAK/COMAK/matlab_scripts'); ..."`
y para sujetos espejo `numeric_id='<id>_mirror'`.

## Contexto persistente
- notes/known_paths.md → rutas reales del proyecto
- notes/pending_decisions.md → decisiones abiertas

## Histórico
Bugs ya resueltos (no repetir):
- `dir(*.osim)` con múltiples archivos concatena nombres → validar count==1
- `toc` sin argumento si `tic` está en variable → usar siempre tic/toc
  con ID local