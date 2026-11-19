---
name: run-task
description: Ejecuta una tarea descrita en un .md de tasks/ usando los agentes del workspace (orchestrator → executor / debugger / code-writer). Úsalo cuando Mayra diga "/run-task tasks/X.md", "ejecuta la tarea X" o "retoma la tarea X".
---

# run-task — flujo orquestado desde un .md de tarea

Argumento: ruta al .md de tarea (p. ej. `tasks/2026-11-13_holoa114.md`).
Si no se da, lista `tasks/*.md` con `estado` distinto de `hecha`/`abortada` y pregunta cuál.

**La sesión principal es quien reparte el trabajo.** Los subagentes no pueden lanzar otros
subagentes, así que el orchestrator solo devuelve el plan y la sesión principal
encarga cada paso. La sesión principal hace por sí misma lo de solo lectura y
las escrituras en `tasks/` y `notes/`. El ejecutor solo recibe comandos concretos.

## 0. Cargar la tarea
1. Lee el .md completo. Si falta `Objetivo` o `Criterio de terminado`, para y pregunta.
2. Si `estado` es `en_curso` o `bloqueada`, **retoma**: lee `Plan` y `Registro`, continúa
   desde el primer paso sin ✓. No re-planifiques salvo que el plan ya no sea válido.
3. Respeta `permisos` del frontmatter durante toda la ejecución.

## 1. Planificar (orchestrator)
Llama al agente `orchestrator` con un prompt autocontenido:
- ruta absoluta del .md de tarea y orden de leerlo junto con todo lo listado en `Contexto`
  y `CLAUDE.md`;
- los permisos del frontmatter;
- recordatorio: pipeline solo `side='r'` (+ espejo para OA Side = L), `numeric_id` con sufijo
  `_mirror`, MATLAB `-batch` con `cd()` explícito dentro del string, comprobar procesos
  MATLAB/Java huérfanos antes de COMAK.

Si el orchestrator devuelve preguntas de clarificación → pásalas a Mayra tal cual, escríbelas
en `Decisiones pendientes`, pon `estado: bloqueada` y termina el turno.

Si devuelve un PLAN → cópialo literal en la sección `## Plan`, pon `estado: planificada`.

## 2. Puerta de aprobación
- `autonomia: pausa_en_cada_paso` o primera ejecución de un método no verificado →
  muestra el plan y espera el OK de Mayra.
- `pausa_en_fallo` / `sin_pausa` → muestra el plan en 3-5 líneas y sigue.
Al empezar: `estado: en_curso`.

## 3. Ejecutar paso a paso
Para cada paso del plan, en orden:
1. Construye un prompt **autocontenido** para el agente asignado (empieza sin contexto):
   rutas absolutas, comando exacto, directorio, criterios de éxito, y qué NO hacer.
   - `executor`: un comando concreto (o secuencia atómica corta). Nada de "analiza y decide".
     Lanzamientos largos (COMAK) → `run_in_background`.
   - `analyst`: pregunta de análisis concreta + rutas de datos + dónde guardar outputs.
   - `code-writer`: cambio exacto o archivo nuevo con ruta y especificación.
   - Pasos `[principal]` de solo lectura o de redacción (comparar CSVs, escribir XML de setup, actualizar
     notas): hazlos tú directamente; no hace falta agente.
2. Al volver, añade una línea a `## Registro`:
   `AAAA-MM-DD HH:MM | paso N | agente | ✓/✗/⏳ | resultado clave o ruta del log`
3. Si el paso tiene validación (criterio de éxito o `validation/check_outputs.py`), compruébala
   antes de seguir. Si falla → sección 4.
4. Pasos independientes pueden lanzarse en paralelo; los dependientes, nunca.

## 4. Si algo falla
1. Para la cadena (nunca continuar tras un paso bloqueante fallido).
2. Llama al `debugger` con: el comando, rutas a stdout/stderr, el paso del plan y el .md de tarea.
3. Copia sus hipótesis a `Decisiones pendientes` y preséntalas a Mayra.
4. **`code-writer` solo tras aprobación explícita de Mayra** de una hipótesis concreta, y solo si
   `permisos.code_writer: tras_aprobacion`. Dale el cambio exacto (archivo, old/new).
5. Tras el arreglo, el `executor` re-ejecuta el paso fallido; registra ambos intentos.
- `autonomia: sin_pausa` NO salta este punto: un fallo siempre se para y se consulta.

## 5. Cerrar
1. Verifica cada casilla de `Criterio de terminado` (marca `[x]` con evidencia).
2. Rellena `## Resultado`: resumen, archivos generados, incidencias.
3. `estado: hecha` (o `abortada` con motivo).
4. Si `escribir_notes: si` → actualiza **todos** los documentos de `notes/` afectados
   (status de sujetos, pending_decisions, etc.), no solo uno.
5. Commit solo si `git_commit: si`.
6. Respuesta final a Mayra: 3-6 líneas + ruta del .md de tarea.

## Reglas inviolables (heredadas de CLAUDE.md)
- Nada se escribe en `D:\mayra\Descargas\UPF_COMAK-master\`.
- Ningún agente fuera de su rol (ver `.claude/agents/`).
