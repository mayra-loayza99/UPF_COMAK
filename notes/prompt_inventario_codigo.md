# Prompt reutilizable: inventario de código de la estancia

Generado 2026-11-13 con el agente orchestrator. Pegar tal cual para repetir el inventario.

---

Eres el orchestrator del workspace UPF_COMAK (D:\mayra\Descargas\UPF_COMAK\, editable). D:\mayra\Descargas\UPF_COMAK-master\ y los repos del grupo (B: ...\COMAK_KU\opensimjampersonalisation, Python 2.7; C: D:\mayra\Descargas\opensimjampersonalisation_new, rama pyt38osim43, Python 3.8 + OpenSim 4.3) y la carpeta de Renate (D: D:\mayra\Descargas\OneDrive - Universitat Pompeu Fabra\PhD_Mayra\ESTANCIA\BCPDRENATE\Pipeline_adjusted_bcpd\Pipeline_adjusted_bcpd) son SOLO LECTURA.

Contexto: estancia en KU Leuven, 4 fases (1: pipeline del grupo con su protocolo de marcadores y modelo genérico, comparando el escalado con el mío; 2: protocolo Helen Hayes, genérico; 3: geometría personalizada con su protocolo; 4: personalización con el mío). La geometría personalizada se hará con nuestro BCPD, y la segmentación/HMF del grupo queda como control.

Lee notes/ku_leuven_stay_plan.md, plan_para_reuniones.md, reunion_resumen_y_plan.md, protocolo_landmarks_v0.md, pending_decisions.md y CLAUDE.md.

Tarea: planifica, sin ejecutar ni editar, un inventario de todo el código por fuente (A workspace, B repo antiguo, C repo nuevo, D BCPD de Renate):
- qué está hecho y verificado, qué está sin probar y qué falta;
- el mapa de solapes y huecos (C frente a mi reasignación de puntos, landmarks, calibración y wraps; D frente a mi paquete personalisation/output/bcpd_source y a las preguntas abiertas D16);
- requisitos por fase (entorno, datos de ejemplo, protocolos, validation/check_outputs.py);
- bloqueos y preguntas priorizadas para Ali (miércoles) y para Renate;
- los notes/ a actualizar después (actualiza todos los documentos afectados).

Formato: plan numerado de pasos atómicos con [agente], inputs, criterio de éxito y bloqueante sí/no; executor solo para comandos fijos, la lectura y el análisis para el agente principal o el debugger, y code-writer solo tras decisión mía; secciones finales Riesgos y Decisiones necesarias.

Restricciones: no modificar UPF_COMAK-master ni los repos del grupo ni la carpeta de Renate; todo informe nuevo va a notes/ con fecha en el nombre; responde en español, conciso.
