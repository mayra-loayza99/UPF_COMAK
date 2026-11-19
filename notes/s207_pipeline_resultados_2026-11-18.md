# S207: pipeline completo con el modelo de Ali (2026-11-18)

Tarea: tras la reunión del 18-nov, escalado + pipeline completo (IK, COMAK, JM) de S207 con los archivos "correctos" de Ali. Trabajo en `D:\mayra\osim_work\s207_pipeline\` (fuera del workspace; ver `known_paths.md`).

## Archivos de partida (solo lectura, no modificados)
- Script de Ali: `D:\mayra\Descargas\finalcodetorunmodels.m`
- Modelo genérico: `...\S207\COMAK\models\HappyJointsModel_Left.osim`; escalado por Ali: `...\S207\COMAK\models\S207_scaled_left.osim`
- External loads de referencia: `...\S207\COMAK\Gait\Left\A\HappyJoints_extloads.xml`
- Copia adaptada del script: `s207_pipeline\finalcodetorunmodels_S207.m` (STAGE = ik | comak | comak_mw | emg | jm; RUN_DIR; opcional `JM_VARIANT='mw'`). Lanzador: `run_matlab_s207.bat <STAGE> <RUN_DIR> [mw]` (MATLAB aislado, prefdir `D:\mayra\matlab_prefs_jam`).
- Cambios respecto al original: sin clear/clc, import al inicio, modelo `s207.osim` con subtalar libre (el bloque de bloqueo era código muerto), rutas relativas a RUN_DIR, extloads local, COMAK estándar y con pesos descomentados en etapas separadas, ventana de pesos 1,54-2,60 s (en el original 8-10 s, resto de otra prueba; el .mot de IK solo cubre 1,54-2,60), asentamiento de pesos en `results/comak_mw`, alineación manual TF desactivada, JM sobre nuestro propio states en dos pasadas con nombres distintos. Parámetros de IK/COMAK/JM sin cambios.

## Escalado (error frente al TRC estático; `validation/measure_marker_error.py`, `marker_error\`)
- Modelo de Ali (43 marcadores): RMS 9,3 mm; rojos (>10 mm): T10 50,5, C7 28,3, CLAV 19,3. DECISION de Mayra: no modificar (es el modelo de referencia).
- Mi escalado (47 marcadores): RMS 11,6 mm; rojos: RSHO y LSHO 56,3 mm. DECISION de Mayra: corregir. Copia `S207\scaled_mine\S207_scaled_left_mkfix.osim` (`validation/fix_markers_from_trc.py`); original intacto (md5 2d03e20f...). Usar la copia `_mkfix` al correr mi modelo.
- Los marcadores que el MarkerPlacer coloca dan 0,0 mm por construcción: solo los no movidos informan.

## Resultados con el modelo de Ali (run_A_ali)
- IK (parametros del script: settle 1e-4, integrador 1e-6): ~13,5 min, 107 frames, RMS marcadores 8,5 mm (Ali 11,0). Knee_flex RMS 0,84 deg frente a la IK de Ali; acople pf_flex/knee_flex r=0,994 (Ali igual). Aviso: mtp_angle_l/r = 0 constante (Ali varia -5,7..7,4 deg); modelo con mtp libre; causa desconocida.
- COMAK estandar: ~7,5 min, 107/107 convergen, 3,9 iteraciones/frame (Ali 3,8). Secundarias vs Ali: 0,1-0,8 deg, 0,1-1,9 mm. Difiere de Ali en el reparto muscular (gasmed 939 N vs 341, gaslat 391 vs 80, recfem 580 vs 395, soleus 1118 vs 2034).
- COMAK con pesos (bflh/semimem/semiten 2, gaslat 7, gasmed 4, recfem 3, soleus/glmed/glmin 0,9): ~8 min, 107/107. Reproduce el "Generic" de Ali: RMS fuerza 44 musculos 14 N (estandar 75 N): gasmed 324 N (Ali 341), soleus 2039 (2034). Conclusion: el Generic de Ali es la variante CON pesos.
- JM estandar: TF pico 3279 N a 2,04 s (4,9 BW), r=0,89 con Ali. JM con pesos: TF pico 2368 N a 1,66 s (3,55 BW; Ali 2517 N a 1,65 s), r=0,977 RMSE 152 N; PF 1073 N; presion TF 11,5 MPa; ligamentos PT6 236 N (Ali 230).
- Avisos JM: JM normaliza a 101 puntos (Ali 107); artefacto PF en el frame 2 (t=1,55), tambien en Ali: excluir; musculos de JM no fisicos (pasada sin vtp) o sospechosos (pasada vtp): usar los del COMAK; reparto medial/lateral NO validado (regiones no son particion); sin MuscleAnalysis (Ali tiene 19 .sto).
- Convergencia: 1 fallo IPOPT recuperado (std frame 98; pesos frame 82).

## Hallazgos de comparacion de flujos (`analysis\comparacion_flujos_ali_gloria_mayra.md`)
- Produccion de Mayra: contact_energy_weight 100 (run_comak.m:12), settle 1e-2/1e-2, integrador IK 1e-2, sin pesos musculares, contacto no lineal no lumped E=5 MPa. Ali y Gloria: contact_energy 0; Ali settle 1e-4/1e-6. Tiempos: STRATO_002 ~13 min/140 frames (~5 s/frame) vs S207 ~2,8 s/frame.
- Pesos: estan en el script (no se lee MuscleConstants.xlsx); bflh/semi 2 en el script vs 0,9 en xlsx y en Gloria.
- EMG: EMG_NEW.mat (carpeta S207\Output) trial 16 es el 4o campo; vaslat_l duplicada (cols 11 y 19), falta vasmed_l; hipotesis (por orden de canales): col 11 es vasmed_l. Pendiente confirmar con Ali. Etapa `emg` bloqueada con error() hasta entonces.

## Pendiente
- Correr mi modelo (run_B_mine con la copia `_mkfix`).
- Preguntas para Ali: ver `plan_para_reuniones.md` (pesos y xlsx, MuscleAnalysis, MTP, labels EMG, contact_energy, tiempos de COMAK, ajustes del COMAK de S207, regiones de contacto de JM).
- Sensibilidad contact_energy_weight 0/10/100 (ver `pending_decisions.md`).

## Estado al cierre (2026-11-18, ~20:10) y para retomar mañana
- Modelo B (mi escalado, copia `_mkfix`) en `run_B_mine`: IK hecha (9 min, 107 frames, sin NaN, RMS marcadores ~10 mm por frame; A: ~8 mm).
- COMAK con pesos de B: DETENIDO a mano a los 18 min en el frame 12/107. Cada frame agotaba las 10 iteraciones sin converger, con Max udot Error ~129 constante en `ankle_flex_l` (A: 3-5 iteraciones, udot <1); el settle tardó ~7 min (A: ~2,5). Sin fallos IPOPT. Causa NO diagnosticada. Hipotesis sin probar: cinematica/aceleracion del tobillo en la IK de B, o diferencias de escalado pie/tibia entre B y A.
- No se corrio JM de B. En `run_B_mine\results\comak_mw` solo queda `walking_settle_sim_states.sto` (borrar o ignorar antes de relanzar). Log: `logs\comak_mw_20261118_194851.log`.
- Siguiente paso: lanzar el `debugger` (solo lectura) para comparar IK de B vs A en tobillo (valores y aceleraciones por diferencias finitas), definicion de tobillo/pie en los dos .osim, logs y extloads de B vs A. No cambiar nada sin aprobacion.
- Sin procesos MATLAB/Java abiertos al cierre.
- Pendiente aparte: prompt de la diapositiva para la supervisora (entregado en el chat); mensaje para Ali (entregado); etapa EMG bloqueada.
