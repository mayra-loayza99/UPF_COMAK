# Prompt para otro chat: presentación "How OpenSim JAM works" (Quarto)

Copiar el bloque de abajo en un chat nuevo. Contexto: Ali Abedi (KU Leuven, grupo Happy Joints) pide, tras correr `exampleWalking` y `exampleWalkingMuscleCoordination`, una presentación corta para mostrar que se entiende cada paso, sus supuestos y la matemática. No es un examen.

---

```
Necesito que me ayudes a crear una presentación corta (≈15 min, 12-15 diapositivas) con Quarto (formato revealjs) titulada "How OpenSim JAM works: from markers to joint mechanics". La presento a Ali Abedi y al grupo Happy Joints (KU Leuven), que son expertos en JAM. Objetivo: demostrar que entiendo CADA paso del flujo, sus supuestos y la matemática. Las diapositivas van EN INGLÉS; tus explicaciones a mí, en español.

QUIÉN SOY: Mayra, doctoranda (UPF), biomecánica de artrosis de rodilla en mujeres; en estancia en KU Leuven. Ya uso COMAK en mi pipeline (MATLAB), así que conozco el uso, pero quiero explicar el fundamento.

FUENTES (solo lectura, léelas tú):
- Ejemplo: D:\mayra\Descargas\PhD Starter Pack\MSK_PracLearning\opensim-core-4.3-2021_JAM\Resources\Code\Matlab\JAM\exampleWalking\exampleWalking.m y exampleWalkingMuscleCoordination\exampleWalkingMuscleCoordination.m
- Resultados que he generado (copia de trabajo): D:\mayra\osim_work\jam_examples\exampleWalking\results\ (comak-inverse-kinematics, comak, joint-mechanics) y los XML de inputs\. Puede que aún se esté ejecutando; comprueba el log D:\mayra\osim_work\jam_examples\walking_log.txt
- Guía del grupo: pegaré su texto si hace falta. Referencias: Smith et al. 2018/2019 (OpenSim JAM, COMAK), Lenhart 2015 (modelo), Killen 2024 (modelo personalizado, en D:\mayra\Descargas\PhD Starter Pack\MSK_literature\), docs de clnsmith/opensim-jam en GitHub.
- Mi contexto de proyecto: D:\mayra\Descargas\UPF_COMAK\notes\ku_leuven_stay_plan.md (solo si necesitas contexto).

ESTRUCTURA PROPUESTA (ajústala si ves mejor):
1. Título y objetivo
2. Visión general del flujo: marcadores + GRF → IK → COMAK → JointMechanics (diagrama)
3. Modelo (Lenhart2015): articulación tibiofemoral y patelofemoral de 6 GdL, ligamentos (resortes no lineales), contacto cartílago-cartílago (Smith2018ContactMesh, elástico), músculos Millard
4. COMAK-IK paso 1: simulación de restricciones secundarias (barrido de flexión 0–100°, equilibrio pasivo, funciones secundaria = f(flexión) con 20 puntos de interpolación)
5. COMAK-IK paso 2: IK con modelo restringido; pesos de marcadores (ejemplo: pelvis/rodilla/tobillo 10, clusters 5, brazos 1, HJC 0)
6. COMAK: coordenadas prescritas / primarias / secundarias (qué es cada una en el ejemplo)
7. COMAK: el problema de optimización por instante (minimizar Σ activación^p, p=2, + reservas peso 1000; restricción de udot; las secundarias se mueven ≤ max_change; IPOPT) con ecuaciones
8. COMAK: settling inicial, tolerancias, qué sale (_states.sto, _force.sto)
9. JointMechanics: qué calcula (contacto, ligamentos, músculos, presión en mallas), normalización al ciclo, vtp
10. Resultados del ejemplo (figuras reales de mis resultados: flexión de rodilla, traslaciones tibiofemorales, fuerzas de contacto, activaciones)
11. Supuestos y limitaciones (cartílago elástico sin deformación del hueso, ligamentos genéricos, reparto muscular por mínimo esfuerzo, etc.)
12. Muscle coordination example: qué cambia respecto a exampleWalking
13. Siguientes pasos: S207 con marcadores/pesos del grupo y EMG-informed; escalado; modelo personalizado (BCPD)
14. Preguntas para Ali (las que yo te pase)

REQUISITOS TÉCNICOS:
- Quarto revealjs, un solo .qmd, ecuaciones con LaTeX, figuras generadas con Python (matplotlib) desde mis .sto (no inventes datos: si falta un resultado, deja el hueco marcado).
- Instala lo que falte en la unidad D: (mi disco C se llena); entorno Python de análisis: usa uno existente (p. ej. conda env "study3") o crea uno en D:\mayra\envs\.
- Guarda todo en D:\mayra\presentaciones\jam_ali\ (qmd, figuras, html renderizado). NO escribas en el Starter Pack ni en D:\mayra\Descargas\UPF_COMAK-master\.
- Antes de escribir, resume en 10 líneas cómo vas a explicar la matemática de COMAK y espera mi OK. Marca con "[verificar]" cualquier afirmación que no hayas confirmado en el código o en el paper; no inventes valores ni ecuaciones.
- Notas del orador (speaker notes) en cada diapositiva con lo que debo decir.
```
