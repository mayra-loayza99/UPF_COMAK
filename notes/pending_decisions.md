# Decisiones pendientes

- [ ] Crear validation/check_outputs.py (validador post-pipeline)
- [ ] Resolver dónde se guardan los resultados: ¿dejarlos en UPF_COMAK-master\COMAK\results\ o moverlos al workspace local? 
  - Argumento a favor de moverlos: master debería estar 100% intocable, ni siquiera para output
  - Argumento en contra: requiere modificar el script MATLAB o copiar post-ejecución
- [ ] Confirmar lista de sujetos disponibles
- [ ] Decidir: ¿borrar lenhart2015_reserve_actuators.xml (sin sufijo)?
      Usa nomenclatura vieja incompatible con el modelo bilateral actual.
      No está referenciado en código activo, pero es una mina latente
      si algún script futuro lo invoca por error.
- [ ] Limpieza: lenhart2015_reserve_actuators.xml en models/lenhart2015_generic/
      no se usa por ningún script ni por los .osim. Workspace y master
      tienen tamaños distintos. Decidir si borrarlo o sincronizar a master.
- [ ] run_ik.m: el try/catch traga la excepción del COMAKInverseKinematicsTool
      y reporta "IK completado" en 1.2 s aunque haya fallado. Esto es el
      patrón "silent failure" ya documentado para COMAK. Hay que aplicar
      el mismo fix: rethrow + assert de output. Trabajo del code-writer
      después de validar el pipeline E2E.

- [ ] **Fix post-regeneración `lenhart2015_left.osim`**: si se re-genera el modelo con
      `extract_left_model.py`, el `attached_geometry` del body `tibia_proximal_l`
      queda con `lenhart2015-R-tibia-cartilage.stl` (bug del script de extracción).
      Hay que corregir manualmente a `lenhart2015-L-tibia-cartilage.stl` en línea ~807.
      La API OpenSim no expone `attached_geometry` por nombre desde Python, así que
      es edición directa del XML hasta que eso cambie.

- [ ] preparar_modelo_bilateral.m: actualmente genera el modelo en
      results/<sujeto>/ pero no replica el directorio Geometry/ necesario
      para OpenSim/JAM. Fix: que la función cree la junction
      (o copie los STLs) automáticamente, así no hay que hacerlo manual
      por cada sujeto. Trabajo del code-writer.

## Auditoría estática side='l' — Paso C (2026-07-03)

Auditoría de main_comak_workflow_function.m y callees para soporte de
side='l'. Solo lectura, sin ejecución. Bugs críticos que bloquean 'l':

- [ ] **BLOCKER**: HOLOA_040/model/ tiene 3 archivos .osim
      (model_HOLOA_040.osim, model_two_legs_HOLOA_040.osim,
      model_HOLOA_040_left.osim). main_comak_workflow_function.m
      L103-105 y L167-168 usa dir('*.osim') asumiendo un único archivo
      (bug histórico ya conocido: "dir(*.osim) con múltiples archivos
      concatena nombres"). Bloquea el pipeline incluso para side='r'
      con estos datos. Hay que decidir explícitamente qué .osim
      corresponde a cada side antes de tocar código.
- [ ] main_comak_workflow_function.m L94-95: time_start/time_stop
      siempre usan hs_data.eRHS, ignorando side. Con side='l' la
      ventana temporal de IK/COMAK queda mal anclada (debería usar
      eLHS). eLHS/eLTO sí existen y son válidos en
      Event_Sequences_HOLOA_ID_40.emt, así que no es blocker de datos,
      solo falta el branch en código.
- [ ] main_comak_workflow_function.m L150: la llamada a run_ik no pasa
      el argumento side, así que run_ik siempre usa su default interno
      'r' aunque main reciba side='l' → inconsistencia IK↔COMAK.
- [ ] preparar_modelo_bilateral() y espejo_cinematica() manejan side
      correctamente pero nunca se invocan desde el workflow de
      producción (solo desde test_bilateral_comak.m). Falta decidir
      si/cómo integrarlos en main_comak_workflow_function.m.
- [ ] ~19 archivos de visualización/reportes (plot_kinematics.m,
      plot_activations.m, plot_primary_coordinates_vs_mocap.m,
      generateMeanReport.m, create_report.m, etc.) tienen hardcoding
      sistémico a sufijo _r. No auditados línea por línea todavía;
      es la superficie de cambio más grande fuera del pipeline
      núcleo IK/COMAK/JM.
- [ ] run_comak.m configurar_muscle_weights() (L153-184) tiene lista
      de músculos hardcoded a _r, pero la rama está dormida
      (custom_muscle_weights=false hoy). Riesgo de regresión silenciosa
      si alguien la activa con side='l' sin adaptarla antes.
- [ ] run_ik.m: confirmado que el try/catch silencioso en L22 sigue
      ahí (ver entrada anterior de este mismo archivo). No se toca en
      este paso, ya está trackeado arriba.

## Pipeline de espejo STRATO_001 — COMAK Bad Frames (2026-09-14)

- [ ] **Revisar frames 94, 95, 110, 112, 117, 130** de la corrida COMAK
      `COMAK/results/STRATO_001_mirror/comak/` (side='r', ventana IK
      t=[4.848, 5.944]s, 275 frames). El propio `Convergence Summary`
      de COMAKTool los marcó como "Bad Frames" (udot error 1.2-2.34),
      coincidiendo con 15 fallos puntuales de IPOPT en todo el log
      (6 "Maximum Number of Iterations Exceeded" + 9 "Restoration
      Failed!") — ninguno abortó la corrida, COMAK continuó al
      siguiente timestep en cada caso.
      Corresponden aprox. al 36-68% del ciclo de marcha normalizado
      (t≈5.238-5.598s), justo en la transición de apoyo a despegue del
      pie de interés (el apoyo real terminaba en t=5.476s según los
      datos de GRF).
      Confirmado visualmente en `graphics/kinematics/`: las curvas de
      ROTACIÓN (flexión/aducción/rotación tibiofemoral y patelofemoral)
      se ven suaves y fisiológicamente razonables, pero las curvas de
      TRASLACIÓN (`knee_tx_r`, `knee_ty_r`, `pf_ty_r`, `pf_tz_r`)
      muestran quiebres/zigzags pequeños pero reales justo en esa
      ventana (55-60% del ciclo) — no es solo ruido del solver que se
      autocorrigió sin dejar rastro.
      Decisión (2026-09-14): se avanzó a Joint Mechanics de todas
      formas, dejando esto anotado para volver a revisarlo si los
      resultados de contacto (presión/área) muestran algo anómalo en
      esa misma ventana temporal.

## ScaleTool en el rollout de espejo — 3 fixes descubiertos (2026-09-14)

Al escalar los 12 sujetos nuevos del rollout de espejo (notes/mirror_rollout_status.md),
`ScaleTool` falló de forma idéntica y sistemática en los 12. Diagnosticado por el
debugger, comparando contra los logs previos exitosos de STRATO_001/HOLOA_040
(`stdout_scale_strato_mirror.log` etc., en la raíz del workspace):

1. **No pasar la ruta absoluta del XML al constructor de `ScaleTool`.** Si se hace
   `ScaleTool('D:/.../Scale_Setup_X_mirror.xml')` con ruta absoluta, OpenSim antepone
   el directorio del XML a `<model_file>` aunque ese campo YA sea absoluto, produciendo
   una ruta anidada inexistente (`.../model/D:/.../lenhart2015.osim`) y fallando con
   "ScaleTool: No model specified." Fix: hacer `cd()` al directorio que contiene el
   XML y pasar solo el nombre de archivo relativo al constructor.
2. **`<marker_set_file>` debe ser ruta absoluta**, no relativa (`markers.xml`). Con el
   patrón `cd()` + nombre relativo del fix #1, las rutas relativas dentro del XML
   resuelven contra el nuevo CWD (el directorio del sujeto), no contra el directorio
   del modelo genérico donde vive `markers.xml` — así que hay que apuntarlo absoluto
   a `COMAK/models/lenhart2015_generic/markers.xml`.
3. **`<MarkerPlacer><apply>` viene en `false` en la plantilla genérica**
   (`COMAK/models/lenhart2015_generic/Scale_setup_003.xml`), pero debe ser `true`
   (así está en el XML de STRATO_001 que sí completó el pipeline). Con `apply=false`,
   ScaleTool corre el `ModelScaler` (genera `..._mirror_scaled.osim`) pero nunca corre
   el `MarkerPlacer`, así que nunca se genera `..._mirror.osim` (el modelo final que
   usan IK/COMAK) — y no lanza ningún error, simplemente se detiene ahí silenciosamente.

Los 3 fixes ya están aplicados en los 12 `Scale_Setup_<sujeto>_mirror.xml` del rollout
actual. Si se genera un `Scale_Setup_*_mirror.xml` nuevo para un sujeto futuro
(copiando la plantilla genérica), aplicar los 3 fixes de nuevo — la plantilla en sí
NO se corrigió (para no modificar un archivo compartido sin aprobación explícita).

RMS marker error de referencia tras el fix: HOLOA_144 = 37.6mm (max 88.7mm en
l.should), más alto que STRATO_001 (~20mm) pero se dejó pasar. Vigilar si algún
sujeto del lote sale notablemente más alto (podría indicar problema real de
marcadores, no solo del fix de Scale).

- [ ] **Paraview no es opcional en el workflow de producción**: la
      usuaria pidió que la visualización Paraview (`runParaviewVisualization.m`)
      sea un paso opcional "según la simulación", pero está cableada de
      forma incondicional (dentro de un try/catch, sin flag) en
      `main_comak_workflow_function.m` (L272) y `PLOT_EVERYTHING_RESULTS.m`
      (L47). Si se corre el workflow de producción completo para un
      sujeto, Paraview se dispara siempre, con el riesgo de que intente
      descargar ffmpeg de internet si el ffmpeg local
      (`COMAK/matlab_scripts/ffmpeg/ffmpeg-8.0.1-essentials_build/bin/`)
      no está en el PATH de esa sesión. Hacerlo verdaderamente opcional
      requeriría añadir un flag/parámetro a esos dos scripts — no se
      tocó porque implica editar código de producción sin aprobación
      explícita. Por ahora, la forma de mantenerlo "opcional" es seguir
      invocando `plot_joint_mechanics_extended`/`runParaviewVisualization`
      sueltas por fuera del workflow, como se hizo el 2026-09-14 para
      STRATO_001_mirror.

## Colapso de convergencia en swing terminal — pico de flexión de rodilla (2026-09-18)

Patrón recurrente en el pipeline directo (sin espejo) de la nueva extracción:
COMAK no crashea, pero el "udot error" queda clavado en el techo de tolerancia
(50.0) de forma consecutiva desde algún punto de la fase de swing hasta el
final de la ventana temporal (eRHS(2)). Visto en HOLOA_047 (41/124 frames,
t=8.77-9.17s) y HOLOA_083 (42/141 frames, t=9.06-9.47s) — ambos ~0.40-0.41s
antes del final de su ventana. HOLOA_080 y HOLOA_086 no mostraron el problema.

Diagnóstico del debugger (investigación de lectura, sin ejecutar nada):
descartadas por evidencia directa: mala calidad de GRF (caída limpia a cero,
idéntica en el sujeto exitoso HOLOA_080), mala calidad de marcadores/IK
(marker_error_RMS bajo, sin picos correlacionados), extrapolación de las
splines de acoplamiento secundario patelofemoral/tibiofemoral (picos de
flexión dentro del dominio ajustado), y estructura del GRF unilateral vs
bilateral (HOLOA_080, exitoso, también es unilateral).

Señal cinemática más consistente encontrada (4 sujetos comparados): pico de
`knee_flex_r` en swing correlaciona monótonamente con el resultado —
HOLOA_086≈45.8° (limpio, mejor caso), HOLOA_080≈48.2° (limpio), HOLOA_047≈54.8°
(colapso), HOLOA_083≈56-57° (colapso). Sigue siendo la señal de alerta temprana
más útil, pero el MECANISMO propuesto inicialmente (saturación muscular/de
reserva por falta de capacidad de fuerza) quedó **descartado** tras
verificación directa (2026-09-18):

- `walking_XXX_activation.sto` en la ventana de colapso: filas consecutivas
  **bit-idénticas** al último frame válido (42 filas en HOLOA_047 desde
  t=8.76s; mismo patrón en HOLOA_083 desde t≈9.05s). Ningún músculo cerca de
  activación=1.0 (rango observado 0.01–0.30, normal).
- `walking_XXX_force.sto`: mismo congelamiento exacto en las 16 columnas de
  reserva. Valores de fuerza de reserva ~1e-6 a 1e-8 (prácticamente cero, no
  cerca de ningún límite). Confirmado en `lenhart2015_reserve_actuators_r.xml`
  que además `min_control=-Inf`/`max_control=Inf` — no hay límite físico que
  estos actuadores puedan saturar.

**Diagnóstico real**: el solver frame-a-frame de COMAK deja de converger/falla
internamente en esos frames, y en vez de lanzar una excepción capturable, el
wrapper conserva el último resultado válido y lo reescribe en cada frame
subsiguiente — mientras el chequeo de udot error (que sí compara contra la
cinemática real, no contra el output congelado) sigue reportando divergencia
y queda clampeado en 50. Los archivos `_activation.sto`/`_force.sto` de esos
frames son output inválido (copias congeladas), no un intento fallido de
esfuerzo muscular. Esto refuerza la necesidad de truncar (no es solo "error
alto", es "sin datos dinámicos reales").

**Nota para validación futura**: `validation/check_outputs.py` (si llega a
existir) debería detectar filas consecutivas bit-idénticas en
`*_activation.sto` como chequeo adicional post-COMAK — el criterio actual de
tamaño/duración de archivo no detecta este modo de fallo, porque el archivo
se ve "normal" en tamaño.

**Acción recomendada para sujetos futuros de esta extracción**: revisar el
pico de `knee_flex_r` en la fase de swing del IK-only (antes de correr COMAK
completo) como señal de alerta temprana — picos notablemente por encima de
~50° podrían anticipar este mismo colapso.

**Sujetos pendientes de truncar** (ver notes/direct_simulation_status.md,
estado `PENDIENTE_TRUNCAR`): HOLOA_047 (truncar a t≤8.76s, ~66.6% del ciclo),
HOLOA_083 (truncar a t≤9.06s, ~70.7% del ciclo). Pendiente de indicación de
la usuaria para relanzar — no se ha tocado nada todavía.

## HOLOA_108 (mirror) — crash LAPACK en COMAK, PATRÓN NUEVO (2026-09-22)

Distinto al colapso de convergencia en swing terminal descrito arriba (ese es
una congelación SILENCIOSA de filas, sin crash). Aquí el proceso MATLAB murió
de verdad, sin generar `_states.sto`:

- Frame 68/152 (t=7.396s) no convergió tras 25 iteraciones: `Max udot Error:
  3392.31` en `pf_rot_r` — muchísimo más alto que cualquier bad frame visto
  en otros sujetos (donde el máximo rondaba 40-50, cerca pero por debajo del
  techo de tolerancia de 50.0).
- Al iniciar el Frame 69, crash: `** On entry to DLASCL parameter number 4
  had an illegal value` — sin traceback de MATLAB, el log se corta ahí.
- Espejo/Scale/IK completaron bien (RMS=18.6mm, 383 frames, rango
  6.716-8.244s) — el problema es específico de COMAK en ese frame.
- Log completo (7.66MB, 103350 líneas) en el scratchpad de la sesión que lo
  generó: `comak_HOLOA_108.log` (no persistido en el repo, pedir que se
  guarde en logs/ si se necesita para el debugging).

**Pendiente**: investigar con el debugger por qué `pf_rot_r` diverge tan
fuerte en ese frame antes de reintentar. No se ha tocado nada del staging de
HOLOA_108 (Scale/IK ya generados quedan intactos para cuando se retome).

## HOLOA_114 (mirror) — SEGUNDA OCURRENCIA del mismo patrón (2026-09-22)

Mismo tipo de fallo que HOLOA_108, esta vez sin crash: `pf_rot_r` diverge sin
control en Frame 68/107 (t=6.854s), udot llega a **9.4e6** (mucho peor que
los ~3392 de HOLOA_108). El proceso no murió solo — quedó reintentando
indefinidamente ("Restoration Failed!" / "Maximum Number of Iterations
Exceeded" en bucle, 13+ intentos observados) sin converger ni crashear. Se
mató manualmente el proceso MATLAB (PID 9944, verificado por CommandLine
antes de matar) porque no iba a progresar solo.

Frames 1-67 convergieron con normalidad. Espejo/Scale/IK completaron bien
(RMS=21.8mm, 268 frames, rango 6.184-7.252s) — el problema es específico de
COMAK en ese frame, igual que en HOLOA_108.

**Hilo común entre ambos casos bloqueados**: los dos son sujetos de espejo
(mirror) con GRF de pierna única (un solo force plate). Vale la pena revisar
si el patrón se repite en otros sujetos con esa misma combinación
(mirror + GRF unilateral) antes de seguir procesando el lote a ciegas.

**Pendiente**: investigar con el debugger la causa de la divergencia en
`pf_rot_r`, comparando HOLOA_108 y HOLOA_114 para buscar el hilo común
(¿mismo rango de movimiento, mismo momento del ciclo, mismo tipo de
contacto patelofemoral?). Log completo de HOLOA_114 en
`logs/comak_HOLOA_114_mirror.log` (9.5MB). Staging de HOLOA_114
(Scale/IK ya generados) queda intacto para cuando se retome.

## CORRECCIÓN (2026-09-26): causa raíz de HOLOA_114 y qué queda abierto

La hipótesis "mirror + GRF unilateral" de las secciones anteriores estaba
CONFUNDIDA por HOLOA_114. Su fallo se debía a un `l.heel` defectuoso en el
TRC manual (salta hasta 384 mm en swing; desviación de la distancia
talón-metatarso de 119 mm frente a ~3 mm en el MDX), en 6.67-7.36s, que
coincide con la divergencia en t=6.854s. Con el TRC regenerado por el
extractor (COMAK/python/extraction/extract_subject.py) y espejado con eje 'x',
IK+COMAK+JM completaron (pico de udot 3.6e5 en el frame 68 que se recuperó).
Primer diagnóstico para cualquier fallo de COMAK: comprobar la rigidez de los
marcadores del pie (distancias heel-met, heel-mall, met-mall en la ventana).

Lo que queda SIN explicar: HOLOA_108 (crash LAPACK, Frame 69) y HOLOA_127
(colapso desde Frame 95, t=7.29s). Ambos tienen los marcadores del pie
RÍGIDOS (127 comprobado el 2026-09-26: desviación 1.3-4.4 mm antes y después
de t=7.29s; 108 ya descartado según la memoria del extractor). Por tanto ya
no hay un hilo común demostrado con GRF unilateral: son 2 casos abiertos, no
3. Siguientes comprobaciones sugeridas antes de lanzar al debugger: rigidez de
otros segmentos (tibia/muslo: knee1/kneem/bar1/bar2), y regenerar el TRC con
el extractor y comparar.

**TERCERA OCURRENCIA (HOLOA_127, mirror + GRF unilateral izquierdo,
2026-09-24)**: colapso desde Frame 95/128 (t=7.29s, ~74% del ciclo) hasta el
final. udot de 1e6 a 2.4e8 en pf_rot_r/pf_flex_r/pf_tilt_r (y ankle_flex_r),
25 iteraciones agotadas por frame, 857 "COMAK Optimization failed", 46 bad
frames en el summary (34 de ellos clavados en el techo de 50.0). Sin crash
LAPACK y sin bloqueo indefinido: avanzó por el tope de 25 iteraciones (83 min
en total). activation/force quedaron congelados (35 filas idénticas) desde
t=7.28; states.sto no tuvo filas duplicadas pese a ser basura. Frames 1-94
convergieron con normalidad (picos transitorios de hasta ~4e3, nivel a/b).
Mitigación aplicada con aprobación de la usuaria: IK truncado a t<=7.27s
(72.5% del ciclo) y COMAK+JM relanzados -> convergió limpio (93 frames, 13
min, 9 bad frames, ninguno cerca de 1e6).

Con esta ya son 3 de 3 sujetos con perfil (mirror + GRF unilateral) que
muestran algún grado de colapso pf_* (108: crash LAPACK; 114: divergencia
sostenida; 127: colapso en cola). Contrasta con los mirror bilaterales
(104, 105, 117: limpios). El onset varía (Frame 68 en 108 y 114, Frame 95 en
127), así que no es un frame fijo. Sigue pendiente el debugger.

**Dato de contraste (HOLOA_117, mirror bilateral, 2026-09-23)**: tercer
sujeto mirror con GRF BILATERAL (junto a HOLOA_104 y HOLOA_105) que corre
limpio sin ningún signo del patrón de HOLOA_108/114 (ambos mirror con GRF
UNILATERAL). Refuerza la hipótesis de que el problema está correlacionado
con GRF de una sola pierna en el método de espejo — aún sin confirmar
causalidad, pero el patrón es consistente en 2/2 fallos vs 3/3 éxitos.

**Dato que MATIZA la hipótesis anterior (HOLOA_124, DIRECTO no-mirror, GRF
unilateral, 2026-09-23)**: aparece una versión INTERMEDIA del problema —
picos grandes de udot en pf_rot_r/pf_flex_r/pf_tilt_r en t=8.10-8.37s
(~17 "bad frames", varios topando el techo de tolerancia 50.0) que a
diferencia de HOLOA_108/114 SÍ lograron avanzar de frame (IPOPT reportó
"Optimal Solution Found" tras varios reintentos, en vez de fallar
indefinidamente) — el pipeline completó los 133 frames sin atascarse. Hubo
6 filas duplicadas consecutivas (racha máx 5) en `activation.sto` (no en
`states.sto`) coincidiendo con esos bad frames, localizadas a mitad de
ciclo, no en swing terminal.

Esto sugiere que el problema NO es exclusivo del método de espejo (este
sujeto es simulación directa) — sí sigue estando presente en un sujeto con
GRF unilateral, lo que mantiene esa correlación, pero ahora hay un espectro
de severidad (HOLOA_115/116: picos que se resuelven solos → HOLOA_124: picos
que no bajan pero el frame igual avanza tras reintentos → HOLOA_108/114:
divergencia sin recuperación, nunca avanza) en vez de un fallo binario.
Pendiente revisar visualmente frames 118-142 de HOLOA_124 antes de usar sus
resultados en análisis downstream.

**Confirmación visual (usuaria, inspección ParaView de HOLOA_124,
2026-09-23)**: en la animación (100 frames normalizados sobre el rango
7.588-8.908s), alrededor del frame ~48 (≈t=8.22s) la tibia hace un
desplazamiento raro y en el siguiente frame vuelve a la posición anterior —
"nada muy anómalo" según la usuaria. El tiempo estimado cae justo dentro de
la ventana t=8.10-8.37s ya identificada por el Convergence Summary de COMAK
(bad frames, udot alto, filas duplicadas en activation.sto). Es la primera
confirmación VISUAL de que el hipo numérico intermedio (que sí se recupera,
a diferencia de HOLOA_108/114) se manifiesta como un salto geométrico
transitorio de un solo frame en la tibia, no como un artefacto invisible.

**Dato de contraste (HOLOA_115, directo, 2026-09-23)**: picos transitorios de
udot en `pf_rot_r`/`pf_tilt_r` (hasta ~20788 en un frame) NO son en sí mismos
el problema — en HOLOA_115 esos picos aparecieron en iteraciones intermedias
de varios frames y se resolvieron solos dentro del mismo frame a valores
normales (<1), sin bloquear la convergencia. Lo que distingue a HOLOA_108/114
es que la divergencia en `pf_rot_r` fue SOSTENIDA — nunca se recuperó dentro
del frame, con "Restoration Failed"/"Maximum Iterations Exceeded" repitiendo
indefinidamente. El debugger debería enfocarse en por qué en esos dos casos
específicos el frame nunca logra recuperarse, no en la mera presencia de
picos de udot (que parecen ser ruido normal del solver).

## HOLOA_102 (directo, GRF bilateral) — cuelgue silencioso de COMAK, PENDIENTE (2026-09-26)

COMAK se colgó en silencio en el frame 27/112 (t=5.924s, ~24% del ciclo,
iteración 1): >11 min sin salida de Ipopt, CPU al 100%, sin avanzar de frame;
el proceso se mató (PID 19960). Frames 1-26 convergieron con normalidad. Sin
_states.sto, JM no ejecutado. Mismo tipo de cuelgue que HOLOA_011/033/037
(sin diagnosticar).

Descartado como causa: NaN/inf en GRF o IK; huecos de marcadores cerca de
t=5.924; GRF (suave, Fy_r≈722N); rigidez del pie (2-7 mm); diferencias con el
extractor MDX (trial 07 idéntico al export manual, 0.000 mm). Señales débiles
sin confirmar: salto de IK de 2.5° en hip_flex_l en t=5.928 y pico de l.heel
de 26 mm/frame en t=5.968 (pie izquierdo en balanceo).

**Decisión de la usuaria (2026-09-26): NO reintentar por ahora, dejar
pendiente.** Truncar no sirve (24% del ciclo, por debajo del 60-80%). Staging
e IK intactos en COMAK/data/HOLOA_102 y COMAK/results/HOLOA_102. Logs:
logs/comak_HOLOA_102.log. Cuando se retome: reintento simple (~20 min) y, si
vuelve a colgarse, debugger junto con 011/033/037.

## HOLOA_136 (mirror, GRF bilateral, extractor MDX) — colapso de COMAK, PENDIENTE (2026-09-26)

COMAK detenido por la usuaria en el frame 83/113. Frames 1-71 (hasta
t=6.108s) convergieron, salvo el 46 (t=5.858, udot 8.3e3); desde el frame 72
(t=6.118, 63% del ciclo) ningún frame converge (25 iteraciones, udot 5e6-4e8
en knee_rot_r/pf_rot_r). Sin crash LAPACK, avanzaba por el tope de iteraciones.

Va contra las explicaciones anteriores: tiene GRF BILATERAL (no unilateral),
marcadores del pie rígidos (1-4 mm) y datos del extractor automático. Casos
sin explicar ya: 108, 127, 136 (todos mirror); el patrón de colapso tardío
también aparece en directos (047, 083).

**Decisión de la usuaria: no relanzar por ahora.** Opción abierta: truncar el
IK a t≤6.100s (61.6%) y relanzar COMAK+JM. IK completo intacto; respaldo del
log colapsado en logs/comak_HOLOA_136_mirror_FULL_collapsed.log.

## Cuelgue silencioso de COMAK — TERCERA OCURRENCIA (HOLOA_148, 2026-09-28)

Mismo patrón que HOLOA_102 (frame 27/112, t=5.924, 24% ciclo) y el intento
con trial 8 de HOLOA_142 (frame 98/113, t=8.204, 87% ciclo): un frame converge
con normalidad (a veces con udot algo alto, como aquí: 0.843 en pf_flex_r,
frame 42) y el SIGUIENTE frame se congela desde la iteración 1 — el proceso
sigue vivo (CPU al 100%, confirmado por tiempo de CPU creciente) pero el log
deja de imprimir cualquier línea nueva, sin excepción, sin "Restoration
Failed", sin nada. HOLOA_148: frame 43/130, t=6.388s (33% del ciclo).

Ya son 3 casos con el mismo patrón exacto pero en % de ciclo distintos (24%,
87%, 33%) y sujetos distintos (directo GRF bilateral en 102, unilateral en
142 y 148). No se ha encontrado relación con: rigidez de marcadores del pie
(las 3 verificadas OK), forma de la curva Fy del GRF (verificada limpia en
142 y 148), ni con el % del ciclo. Distinto del patrón de colapso-con-avance
de 108/114/127/136 (que sí avanza por el tope de 25 iteraciones y se puede
truncar) — este es un cuelgue real, sin avance, no se arregla truncando.

Candidatos sin probar: memoria RAM insuficiente en ese momento específico
(competencia con otros procesos MATLAB en paralelo — comprobar si coincide
con momentos de carga alta del sistema), o un bug específico del optimizador
COMAK/IPOPT en ciertas configuraciones geométricas del frame que no se
manifiesta como excepción. Pendiente investigación por debugger — comparar
los 3 logs (HOLOA_102, HOLOA_142 trial8, HOLOA_148) en la transición del
último frame bueno al frame congelado.

## Cuelgue silencioso — CUARTA OCURRENCIA, primera vez en IK settle (HOLOA_011, 2026-09-29)

Mismo patrón que HOLOA_102/142(trial8)/148, pero por primera vez en la fase
de "Settling Simulation" de IK (COMAKInverseKinematicsTool), no en COMAK.
Con el trial 6 de HOLOA_011 (relanzamiento tras un intento previo con otro
trial que se colgó 87min también en el settle), el cuelgue ocurre en
Time=0.03s del settle — muy temprano — precedido de un salto brusco en
pf_tilt_r (11.03°) y pf_flex_r (2.995°) desde valores <0.01° en el paso
anterior. Sugiere que el settle simulation, que ajusta las secondary
coordinates (pf_*, knee_*) del modelo escalado antes del tracking real,
puede quedarse en un bucle de optimización sin salida cuando esas
coordenadas saltan a valores grandes de golpe.

Esto es un dato nuevo relevante: los 3 casos anteriores (102/142/148) eran
todos cuelgues DENTRO de COMAK (que también ajusta secondary coordinates
frame a frame). Ahora tenemos un cuelgue en el settle de IK, que usa un
mecanismo de optimización distinto pero conceptualmente similar (ajustar
secondary coordinates hasta que las fuerzas de contacto se equilibren). Esto
apunta a un posible hilo común: el solver de secondary coordinates (usado
tanto en el settle de IK como en cada frame de COMAK) puede quedarse
colgado sin excepción cuando el modelo escalado + la pose objetivo llevan a
una configuración inicial mala para esas coordenadas.

HOLOA_011 ya lleva 2 intentos fallidos (2 trials de walking distintos,
ambos colgados en el mismo punto del settle) — a diferencia de HOLOA_142,
donde cambiar de trial SÍ resolvió el problema. Esto sugiere que en
HOLOA_011 el problema podría estar en el modelo escalado (model_HOLOA_11.osim)
o en el standing/Scale, no en el trial de walking. Pendiente: revisar el
Scale_Setup y el marker error de Scale de este sujeto, y comparar el mismo
settle con otro modelo (p.ej. re-escalar) antes de un tercer intento con
otro trial.

## Causa raíz identificada: crash LAPACK "DLASCL parameter 4" y divergencia sostenida patelofemoral — LIMITACIÓN DEL BINARIO OpenSim-JAM 4.3 (2026-11-04)

**Patrones afectados** (documentados individualmente en direct_simulation_status.md / mirror_rollout_status.md):
- Crash real de LAPACK "On entry to DLASCL parameter number 4 had an illegal value": HOLOA_108, STRATO_013, STRATO_035 (3 ocurrencias)
- Divergencia sostenida (udot error en millones, sin autorresolverse) en coordenadas pf_rot_r/pf_flex_r/pf_tilt_r/ankle_flex_r: HOLOA_127, HOLOA_136, STRATO_014, STRATO_018, STRATO_036 (5 ocurrencias)

**Diagnóstico** (debugger subagent + lectura directa del código fuente en github.com/opensim-jam-org/opensim-core, commit 54b40380c = versión exacta instalada, confirmada via `UPF_COMAK-master/sdk/Python/opensim/version.py` → "4.3-2021-06-27-54b40380c"; binario compilado en `UPF_COMAK-master/bin/osimJAM.dll`, no hay código fuente en este workspace):

1. Ambos patrones comparten la misma causa raíz: mal condicionamiento numérico del subsistema de coordenadas secundarias patelofemorales/tobillo dentro del solver COMAK/IPOPT. La divergencia sostenida es el modo "intermedio" (el solver sigue corriendo pero no reconverge); el crash LAPACK es la manifestación más severa del mismo mecanismo.
2. Localización exacta en el código fuente (`OpenSim/JAM/COMAKTarget.cpp` y `COMAKTool.cpp`): el print "Num Primary Coordinates: N" (visible en los logs justo antes de cada crash/cuelgue) es la ÚLTIMA línea de `ComakTarget::initialize()`, inmediatamente antes de que el control pase a `optimizer.optimize()` (IPOPT vía `SimTK::InteriorPoint`), que llama internamente a LAPACK para su álgebra lineal (Hessian/KKT). El crash ocurre DENTRO de esa llamada a IPOPT, no en código propio de JAM.
3. El `catch` en `COMAKTool.cpp::performCOMAK()` solo atrapa `SimTK::Exception::Base` (excepción de C++). Un abort nativo de LAPACK (vía XERBLA) NO es una excepción catcheable — mata el proceso completo sin dejar traceback. Esto explica por qué este crash es categóricamente distinto de los cientos de "Restoration Failed" benignos que sí se recuperan (esos sí son excepciones de IPOPT que el catch sí atrapa).
4. Entre iteraciones fallidas dentro del mismo frame, los parámetros de los MÚSCULOS no se resetean (solo se resetean coordenadas secundarias y reserve-actuators) — un estado muscular degenerado de una iteración puede persistir a la siguiente dentro del mismo frame.
5. DLASCL parámetro 4 = CFROM (factor de escala "desde"). "Illegal value" para este parámetro casi siempre significa CFROM=0 exacto, NO NaN/Inf — confirmado: grep de "nan|inf" en los logs completos de STRATO_013 y STRATO_035 dio 0 ocurrencias en ambos. Un CFROM=0 ocurre cuando IPOPT calcula un factor de escala literal cero para alguna variable con gradiente local exactamente nulo en esa configuración geométrica específica del frame (p.ej. un músculo con brazo de momento momentáneamente nulo).

**Conclusión**: es un límite real del binario compilado OpenSim-JAM 4.3, NO un bug en los scripts MATLAB de este workspace ni en la calidad de los datos de los sujetos (confirmado por sujetos con IK excepcionalmente limpio — STRATO_035 RMS=7.2mm, STRATO_036 RMS=5.5mm — que fallaron igual). No hay fix posible sin recompilar `osimJAM.dll` desde el código fuente (cambio mayor, fuera de alcance). Las únicas palancas reales desde MATLAB son los parámetros expuestos en `configurar_comak_base.m` (`ipopt_nlp_scaling_min_value`=1e-8 vs. 1e-9 por defecto en el código fuente, `ipopt_nlp_scaling_max_gradient`=10000 vs. 1000 por defecto, `max_iterations`, `udot_worse_case_tolerance`) y la mitigación práctica ya aplicada (truncar antes del frame problemático o descartar el sujeto).

**Decisión de la usuaria (2026-11-04)**: documentar como limitación conocida, sin intentar fix ni ajuste de parámetros IPOPT por ahora. No bloquea el pipeline — se sigue tratando cada ocurrencia como BLOQUEADO/DESCARTADO caso por caso, igual que hasta ahora.

**Referencias**: github.com/opensim-jam-org/opensim-core (commit 54b40380c), archivos `OpenSim/JAM/COMAKTarget.cpp` y `OpenSim/JAM/COMAKTool.cpp`.

## D16 (BCPD de Renate) — estado 2026-11-13
- Código recibido y leído (ver notes/inventario_estancia_2026-11-13.md, sección 4). Licencia: se puede usar.
- Solo registra fémur y tibia (no rótula); los tejidos blandos son STL interpoladas. Según Test_bcpd_adjusted.py, los puntos extra se pueden pasar como filas de tipo 0 en el archivo de nodos y salen en y.txt en el mismo orden (por probar). Parámetros de ese script distintos a los de main.py: preguntar los de producción.
- Entorno: Python 3.12 + Blender, distinto al Python 3.8 del repo del grupo.

## contact_energy_weight: sensibilidad pendiente (2026-11-18)
- Produccion: run_comak.m:12 default 100; configurar_comak_base.m:206 lo aplica; XML impresos de HOLOA_002/033/034/037 y espejos 008/026/032 llevan 100; HOLOA_040 lleva 0 (excluido por marcadores, no por esto).
- Scripts de Ali y Gloria: 0 (Ali EMG: 25). exampleWalking del Starter Pack: 0 y pf_flex se desacopla en balanceo (hipotesis debil, NO probada; tambien cambian ventana y settle).
- Mayra: el original tambien tenia 0; es un parametro para probar sensibilidad. No se sabe si alguna simulacion fallo por tener 0.
- Pendiente: (1) revisar git/XML por sujeto para ver si alguna corrida uso 0; (2) prueba de sensibilidad 0/10/100 en un sujeto con compare_contact_energy_weight; (3) preguntar a Ali por que 0.
- ACTUALIZACION 2026-11-19: hecha la sensibilidad en HOLOA_002 (V0->V3, ver notes/sensibilidad_holoa002_config_ali_2026-11-19.md). contact_energy 0 (con el resto igual) sube la convergencia de 112/119 a 118/119 y baja las iteraciones/frame de 6,5 a 4,8; TF p1 +10 %BW. No se probo 10. (1) y (3) siguen pendientes.

## Sensibilidad HOLOA_002 vs configuracion de Ali: decisiones abiertas (2026-11-19)
- Integrador de la IK de produccion (1e-2, run_ik.m:65): con 1e-4 TF p1 baja 24 %BW (335 -> 311) y cambia knee_flex hasta 6,5 deg. Decidir si se prueba en otro sujeto antes de cambiar el pipeline (no se ha cambiado). El integrador 1e-6 tarda >77 min solo en el asentamiento: no probado.
- Pesos musculares de Ali (-33 %BW en TF p1): decidir si pasan a produccion (la copia sens_run_comak.m ya los aplica con glmed2 corregido).
- contact_energy 0 y settle 1e-4/1e-6: contact_energy 0 mejora la convergencia; el settle estricto no aporta nada medible (y duplica el tiempo de settle).
- Contacto de Ali (lineal, lumped, E=1e7 Pa, espesor fijo): con CE 0 sube TF p1 +10 a +13 %BW y converge 119/119 con menos iteraciones; con CE 100 NO converge bien (V4a 94/119, V4b 85/119, 30-36 min de COMAK). Presion y area no comparables con el contacto original (si lo son entre variantes con el mismo contacto). Decidir cual usar en Study 3.
- Factorial contacto x CE x pesos hecho (V4a-V4e, 2026-11-20; ver sensibilidad_holoa002_config_ali_2026-11-19.md): efectos aditivos; pesos -33 a -40 %BW, contacto Ali +10 a +13, CE 0 +10 a +15 (solo celdas convergidas). PF casi insensible. Pendientes: CE intermedio (p. ej. 10) con contacto de Ali; V4d con settle estricto; replicar en otro sujeto; debugger sobre el artefacto PF del frame 2 del JM (en las 13 versiones; 120-200 kN con contacto original, 20-25 kN con el de Ali).
- Pendientes de prueba: barrido de IK 70 frente a 100; cargas externas y pesos de marcadores de Ali; V0 con solo el contacto de Ali; artefacto PF del frame 2 del JM (en todas las variantes, sin diagnosticar).
- run_sens_chain_ik.bat no detecta el fallo de MATLAB en la IK y sigue con COMAK sobre una IK inexistente (visto al cancelar V2); usar run_sens_chain_ik2.bat y vigilar el log de IK.

## S207 (2026-11-18): decisiones tomadas
- Modelo de Ali: marcadores T10/C7/CLAV NO se modifican (referencia). Mi escalado: RSHO/LSHO corregidos en copia _mkfix.
- Se corre Ali primero (hecho: IK, COMAK estandar, COMAK pesos, JM estandar y pesos); falta mi modelo.
- EMG: etapa bloqueada hasta resolver vasmed_l/vaslat_l con Ali.
- Alineacion manual TF: desactivada hasta la fase de personalizacion.
