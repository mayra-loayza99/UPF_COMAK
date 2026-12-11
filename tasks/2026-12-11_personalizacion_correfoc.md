---
id: 2026-12-11_personalizacion_correfoc
estado: en_curso
autonomia: pausa_en_fallo
permisos:
  matlab: no              # nada de MATLAB local en esta tarea; en cluster solo si el SIT confirma sbatch
  code_writer: tras_aprobacion
  escribir_notes: si
  git_commit: no
---

# Personalización de Ali en Correfoc (cluster UPF)

## Objetivo
Correr en Correfoc (Slurm) la personalización de Ali (pre-paso 4 BCPD, paso 4, fix peroné, paso 5 PSO de wraps, pasos 6-8) para los sujetos side='r' ya preparados, empezando por una regresión con HOLOA_004. La marcha (IK/COMAK/JM) queda para una fase posterior.

## Contexto
- notes/bcpd_personalizacion_HOLOA_002_2026-12-02.md
- notes/personalizacion_plan_y_preguntas_ali_2026-11-23.md
- notes/mensaje_ali_2026-12-03.md
- tasks/2026-12-08_lote_prepersonalizacion.md
- personalisation/lote/run_prepers.py
- Trabajo de HOLOA_004: D:\mayra\osim_work\lote_prepers\HOLOA_004\work\ (solo lectura)

## Datos del cluster
- Login/terminal: correfoc-01.s.upf.edu; VS Code: correfoc-vs.s.upf.edu; portal: correfoc-ood.s.upf.edu (VPN necesaria).
- Particiones: std-cpu (la que usamos), high-cpu, std-gpu, high-gpu. No se necesita GPU.
- Scratch: /gpfs/scratch/lab_jnoailly/mloayza (temporal, sin backup). Home: 50 GiB, con backup. Projects: con backup.
- Repo clonado en el home del cluster.

## Alcance
- Sujetos: primero HOLOA_004 (regresión). Después derechas con pre-paso 4 OK: 030, 113, 143, 168, 174, 184, 195, 047, 080, 083, 086, 094, 099; luego 13 pendientes; 002 y 045 se rehacen (corrección peroné P13).
- Fuera de alcance: sujetos izquierdos (esperan piloto 153), marcha en cluster, sujetos apartados (098, 115, 131, 175, 126, 032, 117, 196, 194, 129).

## Criterio de terminado
- [ ] Respuesta del SIT sobre JAM Linux, MATLAB por sbatch, cuotas
- [ ] Respuesta sobre permiso de datos de pacientes en el cluster
- [ ] Copias parametrizadas en personalisation/cluster/ aprobadas por Mayra
- [ ] BCPD compilado en Linux y OpenSim+JAM cargando un .osim de prueba
- [ ] Regresión HOLOA_004 en cluster coincide con Windows (mallas <0.05 mm, landmarks <0.1 mm, modelo final comparable)
- [ ] Lote lanzado con sbatch array y QC por sujeto

## Restricciones / avisos
- Nada se escribe en UPF_COMAK-master. Los scripts originales en osim_work y en el repo NO se modifican: se crean copias en personalisation/cluster/.
- No se suben datos de pacientes hasta confirmar el permiso.
- Scratch es temporal: copiar a projects los modelos finales y logs.
- No descargar los .vtp del paso 8 (~2 GB/sujeto).
- Sin plugin JAM en Linux no corre nada desde el paso 4: bloqueante.

---

## Plan (resumen del orchestrator, 2026-12-11)

Tiempos medidos: pre-paso 4 7-12 min; paso 4 ~28 min; paso 5 2.5-6 h (8 hilos; 10 h en serie); pasos 6-8 <1 h. Marcha: minutos por sujeto.

Bloqueantes: (1) plugin JAM .so para Linux; (2) binario BCPD (el .exe es Windows; falta código fuente, hay que pedirlo); (3) MATLAB por sbatch (si no, portar paso 7 a Python o usar OOD interactivo); (4) rutas D:\ hardcodeadas.

Fase A (Windows)
1. principal: registrar plan (este archivo).
2. executor: medir tamaños de segmentation, Geometry, work/HOLOA_004, bcpd code y template.
3. principal: mensaje al SIT (JAM Linux, MATLAB sbatch, compiladores, conda, cuotas, límites de tiempo) y pedir el código fuente de BCPD. Pausa: sí.
4. code-writer: crear personalisation/cluster/ con copias parametrizadas (variables PERS_ROOT, JAM_PLUGIN, PYB/PYC/PYA; sin .exe ni PowerShell) + plantillas sbatch. Pausa: revisión de Mayra.
5. principal: commit/push de personalisation/cluster/ (Mayra decide).

Fase B (cluster)
6. executor: module avail, sinfo, which gcc python3 matlab conda blender.
7. executor: miniforge en scratch, env bcpd_pipeline (Py 3.12).
8. executor: Blender 5.3.0 Linux en scratch.
9. executor: compilar BCPD (bloqueante, necesita fuente).
10. executor: OpenSim 4.3 + JAM en Linux; cargar HOLOA_004_personalised_final.osim (bloqueante).
11. executor: env comak43 equivalente (Py 3.8, gias2, vtk, pyswarm, módulos propios).
12. debugger: si 9-11 fallan.

Fase C (prueba HOLOA_004)
13. principal: aprobar lista de subida (tras permiso de datos).
14. executor: subir con scp/rsync a scratch; verificar md5.
15. executor: pre-paso 4 en cluster (srun interactivo).
16. analyst: comparar Windows vs cluster.
17-20. executor: paso 4, fix_fibula, paso 5 (sbatch 8 CPU, 32G, 8 h), pasos 6-8.
21. analyst: comparar con personalización Windows de 004.

Fase D (lote)
22. principal: decidir lista y orden. 23-24. subir y pre-paso 4 en array. 25. analyst: QC y revisión de landmarks. 26. executor: pasos 4-8 por sujeto (array/dependencias). 27. analyst: QC. 28. principal: descargar modelos finales y logs, actualizar notes/.

Fase E (marcha, después): make_ali_contact_model, IK estándar, COMAK con pesos Ali, JM sin vtp.

Esquema sbatch: prepers (std-cpu, 4 CPU, 16G, 1h, array %5); step4 (4 CPU, 16G, 1.5h); step5 (8 CPU, 32G, 8h, --workers = CPUs; más de 8 CPU no acelera); step678 (4 CPU, 16G, 1h). Un .out/.err por sujeto.

## Registro
- 2026-12-11 | Plan orchestrator | orchestrator | hecho | plan registrado aquí
- 2026-12-11 | Paso 4 (copias parametrizadas) | code-writer | hecho (copias, sin probar) | personalisation/cluster/
- 2026-12-11 | Revisión estática | debugger | hecho | 4 bloqueantes, ver sección Hallazgos
- 2026-12-11 | Arreglos seguros (fix_fibula, staging, CRLF, tiempos, .gitattributes, README pendientes) | code-writer | lanzado tras aprobación de Mayra | personalisation/cluster/

## Cambio de alcance (2026-12-11, decisión de Mayra)
El pre-paso 4 (BCPD, Blender, QC, landmarks) se queda en el PC de Mayra (7-12 min/sujeto; 14 sujetos ya listos). Al cluster solo se suben los resultados (`lote_prepers\<S>\work\<S>\`, `config_step4_<S>.json`, landmarks) y corren los pasos 4-8. Por tanto NO hace falta código fuente de BCPD ni Blender en el cluster. `run_prepers.py` y `prepers.sbatch` quedan opcionales.

## Hallazgos de la revisión estática (debugger, 2026-12-11)
Las 8 copias son fieles a los originales (sin errores de sintaxis). Faltan cosas que las copias no cubren:
- BLOQUEANTE B3: el paso 4 usa meshlabserver 2016.12 + meshlabxml con ruta D:\ (meshEditting/tools.py:114-131; personalizedbonemorph.py:1180-1182). Linux: MeshLab compatible o portar a pymeshlab/trimesh (cambia el método numérico: aprobación + regresión con 004).
- BLOQUEANTE B2: osimProcessing (osimTools.py:13-14, comakTools.py:16-17) carga opensim-jam/osimJAMPlugin.dll con ruta fija dentro del paquete; JAM_PLUGIN no llega ahí.
- B4: faltaba fix_fibula entre pasos 4 y 5 y los nombres de modelo no encadenaban (arreglado por code-writer, sin probar).
- B5: faltaban step5_parallel.py, matlab_tools/ y generic_right_updMuscPaths.osim en work/ (stage_work.sh, el .osim hay que subirlo a mano).
- B1 y carrera de copytree solo afectan si prepers corre en el cluster (ya no).
- Menores: CRLF en subjects.txt, tiempos (paso 5 a 12 h, 678 a 2 h), LD_LIBRARY_PATH, tkinter, javaclasspath de MATLAB, .gitattributes.

## Decisiones pendientes
0. Añadir al mensaje del SIT: MeshLab (meshlabserver 2016.12 / meshlabxml) y cómo cargar el plugin JAM por nombre en Linux.
1. Permiso de datos de pacientes en Correfoc (preguntar a directora/responsable de datos).
2. Código fuente de bcpd_adjusted_norm (pedir a la persona que lo adaptó).
3. Respuesta del SIT: JAM Linux, MATLAB por sbatch, cuotas, límite de tiempo.
4. Repetir pre-paso 4 en cluster o subir lo preparado en Windows (decidir tras regresión de 004).
5. Semilla del PSO (0 como en 045, o sin semilla).
6. Esperar respuesta de Ali sobre método y fijar P9 (rótula) y P13 (peroné) antes del lote.
7. Rama git en el cluster y quién hace commit.

## Resultado
(pendiente)
