# Prueba de sensibilidad HOLOA_002: configuracion de Ali frente a la de Mayra (2026-11-19)

Objetivo: ver cuanto cambian TF/PF (fuerza, presion, area), activaciones y convergencia al pasar de la configuracion de produccion de Mayra (V0) a la del pipeline de Ali, un factor cada vez. Sujeto HOLOA_002, rodilla derecha, side='r', n=1 (no es validacion de exactitud ni significancia).

## Variantes (acumulativas, un factor por paso)
| Variante | Que se anade | IK | Coste aprox |
|---|---|---|---|
| V0 | produccion actual (COMAK\results\HOLOA_002, NO se toca) | - | - |
| V0r | nada: control de ruido y log de convergencia | copia de V0 | ~15 min |
| V1 | pesos musculares de Ali | copia de V0 | ~15 min |
| V2a | + contact_energy_weight 0 | copia de V0 | ~15 min |
| V2b | + settle 1e-4/1e-6 | copia de V0 | ~15 min |
| V2 | + IK integrador 1e-6 e ik_accuracy 1e-6 | nueva | ~28 min |
| V3 | + contacto de Ali (copia model_HOLOA_002_sensV3.osim) | nueva | ~28 min |
Carpetas: COMAK\inputs\HOLOA_002_sens<V> y COMAK\results\HOLOA_002_sens<V> (numeric_id '002_sens<V>', project 'HOLOA', results_basename 'walking_002').

## Decisiones de Mayra (2026-11-19)
- Cargas externas: se deja el external_loads.xml de Mayra (HOLOA_002: 1 plataforma FP1/calcn_r, lowpass -1; algunos voluntarios tienen 2 plataformas y otros 1). V0 apunta a ese mismo archivo (comak_settings.xml).
- IK: se mantienen los 18 pesos de marcadores de Mayra y el barrido (secondary_coupled_coordinate_stop_value) en 100 (Ali: 70 en su script; su XML 120/100 sin resolver). PENDIENTE: decidir si se prueba 70.
- Nombres: X1 (solo contact_energy 0) pasa a llamarse V2a; el antiguo V2a (ce 0 + settle) pasa a V2b.
- JointMechanics SIN vtp: el ForceReporter ya trae area, presion media/maxima y centro de presion por superficie y region (1065 columnas). Se podran generar vtp en la variante que interese.
- Pesos musculares: se aplican en el COMAK estandar (no en la etapa MW separada de Ali), manteniendo model_assembly_accuracy 1e-12 de Mayra para aislar el efecto de los pesos. Valores: bflh/semimem/semiten 2, gaslat 7, gasmed 4, recfem 3, soleus/glmed1-3/glmin1-3 0,9 (sin bfsh). Corregido el bug glmed2->glmed1 de run_comak.m:~167 en la copia.
- Modelo de contacto V3 (copia, 10 lineas): elastic_foundation_formulation nonlinear->linear (x2), use_lumped_contact_model false->true (x2), elastic_modulus 5e6->1e7 (x3), use_variable_thickness true->false (x3).
- Scripts nuevos (originales intactos): matlab_scripts\sens_run_ik.m, sens_configurar_comak_base.m, sens_run_comak.m.
- MATLAB: el normal de Mayra (no el aislado). No solapar con la cadena run_A_v2 de Ali; comprobar procesos antes de cada lanzamiento.
- Comparacion por analyst: TF/PF (pico 1 y 2, tiempos, forma r/RMSE), presion y area, convergencia (iteraciones/frame, IPOPT, udot), activaciones y fuerzas musculares, secundarias COMAK; un cambio solo cuenta como efecto si supera el ruido V0r-V0.
