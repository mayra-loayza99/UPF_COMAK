# Cómo ejecutar el pipeline tú sola (sin Claude)

Todo lo de esta guía se lanza con doble clic o con comandos que puedes copiar. Rutas reales de este equipo (2026-11-16).

## A. Ejemplos JAM del grupo en MATLAB (IK -> COMAK -> JointMechanics)
1. **Cierra MATLAB** si está abierto y comprueba en el Administrador de tareas que no quedan `MATLAB.exe` ni `java.exe` huérfanos.
2. Doble clic en `D:\mayra\matlab_prefs_jam\launch_matlab_jam.bat`. Abre un MATLAB **aparte** (preferencias propias) con OpenSim JAM del grupo. Tu MATLAB normal de COMAK no se toca.
3. Comprobar la conexión: `D:\mayra\matlab_prefs_jam\test_jam_connection.m` (Run). Debe imprimir `OpenSim version: 4.3-2021-06-27-54b40380c` y `Model loaded: lenhart2015`.
4. Ejemplos en la **copia de trabajo** (no en el Starter Pack): `D:\mayra\osim_work\jam_examples\exampleWalking\exampleWalking.m`. En MATLAB: `cd('D:\mayra\osim_work\jam_examples\exampleWalking')` y escribe `exampleWalking` (o F5 en el editor). Tarda unos 40 min; escribe en `.\results` y `.\inputs`.
5. Seguimiento: en la consola de MATLAB salen `Frame: N Time: t Iteration: k`. Al terminar verás `Joint Mechanics Analysis complete`.
6. Alternativa sin abrir MATLAB (como lo hizo Claude): `D:\mayra\osim_work\jam_examples\run_walking.bat` (el log queda en `walking_log.txt`; mira el final con `Get-Content ... -Tail 20 -Wait`).
7. Muestra: resultados de `results\comak\*.sto` y `results\joint-mechanics\*.vtp` (ParaView).

## B. Tu pipeline COMAK normal (HOLOA/STRATO)
MATLAB como siempre (NO el lanzador de JAM). Comando de CLAUDE.md:
`matlab -batch "cd('D:/mayra/Descargas/UPF_COMAK/COMAK/matlab_scripts'); ..."` (espejo: `numeric_id='<id>_mirror'`). Antes: comprobar procesos huérfanos.

## C. Escalado en Python (flujo exacto del grupo)
1. Anaconda Prompt: `conda activate D:\mayra\envs\osim43`.
2. Edita `D:\mayra\osim_work\S207\scale_S207.py`: `mass`, `side`, `trcDir`, `genSetupDir`, `genModelDir`, `outputDirectory`.
3. `python scale_S207.py` (o doble clic en `D:\mayra\osim_work\S207\run_scaling.bat`).
4. Salida: `<outputDirectory>\` con el modelo escalado y `*_scaleFactors*.txt`. Comparar con la referencia: `python compare_scaling.py`.
Para otro sujeto: cambiar masa (kg), lado (`left`/`right`), TRC estático, setup XML y modelo genérico.

## D. Cuando algo se cuelga
- Log parado y MATLAB casi sin CPU (Administrador de tareas) durante >15 min = cuelgue. Cerrar `MATLAB.exe` desde el Administrador y relanzar.
- No lances dos simulaciones a la vez. Una COMAK usa 1 GB de RAM y mucha CPU.
- Errores de IPOPT (`Maximum Number of Iterations Exceeded`) en unos pocos frames son habituales; ver `D:\mayra\osim_work\jam_examples\analysis\resumen_qc.md`.

## E. Lo que NO funciona todavía / pendiente
- `exampleWalkingMuscleCoordination`: la parte de pesos musculares corrió; la de EMG se colgó en el asentamiento inicial (a revisar con Ali).
- Personalización (HMF): faltan los datos de segmentación de Ali y MeshLab 2016.12.
