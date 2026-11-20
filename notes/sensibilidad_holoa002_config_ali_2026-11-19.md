# Prueba de sensibilidad HOLOA_002: configuracion de Ali frente a la de Mayra (2026-11-19)

Objetivo: ver cuanto cambian TF/PF (fuerza, presion, area), activaciones y convergencia al pasar de la configuracion de produccion de Mayra (V0) a la del pipeline de Ali, un factor cada vez. Sujeto HOLOA_002, rodilla derecha, side='r', n=1 (no es validacion de exactitud ni significancia).

## TABLA DE VERSIONES (registro de que es cada una, desde V0)
Factores: Contacto = modelo de contacto (orig = no lineal, no lumped, E 5 MPa, espesor variable; Ali = lineal, lumped, E 1e7 Pa, espesor fijo, copia model_HOLOA_002_sensV3.osim). CE = contact_energy_weight. Pesos = pesos musculares de Ali. IK = integrador / ik_accuracy (settle de IK siempre 1e-4, barrido 100). Settle = settle_threshold / settle_accuracy del COMAK. Siempre: mismo TRC y external_loads de Mayra, side 'r', JM sin vtp.

| Version | Que es | Contacto | IK (integr./acc) | CE | Settle COMAK | Pesos | Estado |
|---|---|---|---|---|---|---|---|
| V0 | Produccion de Mayra (no se toca) | orig | 1e-2 / 1e-5 | 100 | 1e-2 / 1e-2 | no | hecha |
| V0r | V0 repetida (control de ruido: identica bit a bit) | orig | (IK de V0) | 100 | 1e-2 / 1e-2 | no | hecha |
| V1 | V0 + pesos | orig | (IK de V0) | 100 | 1e-2 / 1e-2 | si | hecha |
| V2a | V1 + CE 0 | orig | (IK de V0) | 0 | 1e-2 / 1e-2 | si | hecha |
| V2b | V2a + settle estricto | orig | (IK de V0) | 0 | 1e-4 / 1e-6 | si | hecha |
| V2 | V2b + IK integr. 1e-6 / acc 1e-6 | orig | 1e-6 / 1e-6 | 0 | 1e-4 / 1e-6 | si | CANCELADA (>77 min en el asentamiento de IK; sin resultados) |
| V2k | V2b + IK acc 1e-6 (aisla ik_accuracy) | orig | 1e-2 / 1e-6 | 0 | 1e-4 / 1e-6 | si | hecha (= V2b bit a bit) |
| V2m | V2b + IK integr. 1e-4 (aisla integrador) | orig | 1e-4 / 1e-5 | 0 | 1e-4 / 1e-6 | si | hecha |
| V3 | V2m + contacto de Ali | Ali | 1e-4 / 1e-5 | 0 | 1e-4 / 1e-6 | si | hecha |
| V4a | V0 + contacto de Ali (contacto solo) | Ali | (IK de V0) 1e-2 / 1e-5 | 100 | 1e-2 / 1e-2 | no | hecha 2026-11-20: COMAK 94/119 (25 fallos), TF no interpretable |
| V4b | V0 + contacto + pesos | Ali | (IK de V0) | 100 | 1e-2 / 1e-2 | si | hecha: COMAK 85/119 (34 fallos), TF no interpretable |
| V4c | V0 + contacto + CE 0 | Ali | (IK de V0) | 0 | 1e-2 / 1e-2 | no | hecha: 119/119 |
| V4d | V0 + contacto + pesos + CE 0 (= V3 pero con IK y settle de produccion) | Ali | (IK de V0) | 0 | 1e-2 / 1e-2 | si | hecha: 119/119 |
| V4e | V0 + CE 0 solo (completa el factorial) | orig | (IK de V0) | 0 | 1e-2 / 1e-2 | no | hecha: 117/119 (2 fallos) |
| V4f | V0 + contacto de Ali + pesos + CE 10 (CE intermedio; compara con V4b CE 100 y V4d CE 0) | Ali | (IK de V0) | 10 | 1e-2 / 1e-2 | si | hecha 2026-11-20 (D2 de Mayra): COMAK 82/119 (37 fallos), ~28 min; CE 10 no arregla la convergencia con el contacto de Ali (por conteo de logs; sin analisis de frames) |

Notas de la tabla: (1) V1->V2a->V2b acumulan factores sobre V0; V4a-V4e parten de V0 y cambian contacto/CE/pesos, con IK y settle de produccion; junto con V0, V1 y V2a cubren el factorial contacto x CE x pesos (V4d vs V3 solo difieren en IK 1e-2 vs 1e-4 y settle). (2) Las V4 reutilizan la IK de V0 (el contacto no cambio la IK de V3 respecto a V2m a 1e-4; a 1e-2 no esta verificado). (3) Lanzador V4: validation
un_sens_variant2.bat <V> <CE> <settle_th> <settle_acc> <pesos> <orig|ali>.

## Variantes (acumulativas, un factor por paso)
| Variante | Que se anade | IK | Coste aprox |
|---|---|---|---|
| V0 | produccion actual (COMAK\results\HOLOA_002, NO se toca) | - | - |
| V0r | nada: control de ruido y log de convergencia | copia de V0 | ~15 min |
| V1 | pesos musculares de Ali | copia de V0 | ~15 min |
| V2a | + contact_energy_weight 0 | copia de V0 | ~15 min |
| V2b | + settle 1e-4/1e-6 | copia de V0 | ~15 min |
| V2 | + IK integrador 1e-6 e ik_accuracy 1e-6 | nueva | CANCELADA: >77 min solo en el asentamiento de IK (cancelada a mano el 19-nov 16:28; sin resultados; carpeta HOLOA_002_sensV2 vacia) |
| V2k | V2b + IK con integrador 1e-2 e ik_accuracy 1e-6 | nueva | IK ~6 min + COMAK ~22 min (solapada con V2m) |
| V2m | V2b + IK con integrador 1e-4 e ik_accuracy 1e-5 (la de produccion) | nueva | IK ~6 min + COMAK ~23 min (solapada con V2k) |
| V3 | V2m + contacto de Ali (copia model_HOLOA_002_sensV3.osim) | nueva (IK identica a V2m) | IK 6 min + COMAK 10 min + JM <1 min |
Nombres V2k/V2m: V2a y V2b ya estaban ocupados por las variantes de contact_energy. V2 (integrador 1e-6) se dividio en V2k y V2m porque mezclaba dos factores; el settle de la IK de produccion ya era 1e-4 (run_ik.m:61), asi que solo difiere el integrador (1e-2 en produccion).
Lanzadores: validation\run_sens_variant.bat (COMAK+JM), run_sens_chain_ik.bat (IK 1e-6; cancelada, no usar) y run_sens_chain_ik2.bat `<V> <integrador> <ik_acc>` (V2k: 1e-2 1e-6; V2m: 1e-4 1e-5; V3: 1e-4 1e-5). OJO: el .bat no detecta el fallo de MATLAB en la IK y sigue con COMAK sobre una IK inexistente.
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

## Resultados (HOLOA_002, n=1, BW 902,5 N, 119 frames COMAK; analisis en D:\mayra\osim_work\sens_holoa002\analysis\{V0r,V1,V2a,V2b,V2k_V2m,V3}\)
Informe completo: `analysis\V3\informe_final_sensibilidad_HOLOA002.txt`; tabla: `analysis\V3\tabla_final.csv`. Pico 1 de TF en 7,3-7,8 s; pico 2 en t>7,8 s; el artefacto PF del frame 2 del JM (t=7,034; 20-200 kN) esta en las 8 variantes y se excluye solo de los picos de PF.

| Var | TF p1 (%BW) | TF p2 | PF p1 | PF p2 | Convergidos | it/frame | COMAK (min) |
|---|---|---|---|---|---|---|---|
| V0 (produccion) | 357,6 | 76,6 | 22,2 | 45,8 | 113/119 | 7,10 | 17,6 |
| V0r (= V0 bit a bit) | 357,6 | 76,6 | 22,2 | 45,8 | 113/119 | 7,10 | 17,6 |
| V1 (+pesos Ali) | 324,7 | 79,9 | 22,5 | 46,9 | 112/119 | 6,46 | 15,3 |
| V2a (+contact_energy 0) | 334,9 | 84,2 | 23,8 | 49,6 | 118/119 | 4,83 | 11,1 |
| V2b (+settle 1e-4/1e-6) | 335,0 | 84,2 | 23,7 | 50,2 | 118/119 | 4,58 | 10,6 |
| V2k (V2b + ik_acc 1e-6) | 335,0 | 84,2 | 23,7 | 50,2 | 118/119 | 4,58 | 13,3 (solapada) |
| V2m (V2b + integrador IK 1e-4) | 311,3 | 87,3 | 23,0 | 51,3 | 118/119 | 4,73 | 13,6 (solapada) |
| V3 (V2m + contacto de Ali) | 319,9 | 90,1 | 23,3 | 52,3 | 119/119 | 3,52 | 7,3 |

Hallazgos:
- V0r = V0 exacto (pipeline determinista): cualquier diferencia no nula es real, no ruido.
- Factores sobre TF pico 1 (acumulativos, dependen del orden): pesos -33 %BW; integrador IK 1e-4 -24; contact_energy 0 +10; contacto de Ali +9; settle ~0. Total V0->V3: -38 %BW.
- contact_energy 0 es lo que arregla la convergencia (112/119 -> 118/119). El settle estricto no cambia nada medible (TF RMSE 1,8 N). V3 converge 119/119 con menos iteraciones; eso no demuestra mas exactitud.
- IK: ik_accuracy 1e-6 (V2k) es identica bit a bit a V0/V2b (nulo). El integrador 1e-4 (V2m) SI cambia la IK por las funciones de restriccion secundarias (4e-6 a 2,7e-3 rad/m por nodo): knee_flex RMS 1,9 deg (max 6,5), pf_flex 0,5 deg, pf_ty 1,5 mm; error medio de marcadores 15,05 mm frente a 15,45; peor marcador 35 frente a 50 mm. Conclusion: el integrador de produccion (1e-2) no esta convergido; no se sabe si 1e-4 lo esta (el 1e-6 no se pudo probar).
- V3 frente a V2m: IK identica a 0 en las 52 coordenadas (el contacto no afecta a la IK ni al barrido en este pipeline); TF p1 +8,6 %BW, forma r=0,9999 (RMSE 35 N); PF RMSE 2,7 N; musculos RMS mediana 1 N. Presion y area NO son comparables entre contactos (lumped lineal con espesor fijo frente a no lineal con espesor variable); la fuerza total si.
- Robusto: forma temporal de TF/PF (r>=0,99 entre cualquier par), instantes de los picos (p1 7,549-7,561 s; p2 8,148 s), TF p1 entre 311 y 358 %BW en todas las configuraciones.
- Solo n=1: todas las magnitudes y el orden de los factores.
- NO probado: integrador 1e-6 (>77 min solo en asentamiento); barrido 70 frente a 100; cargas externas y pesos de marcadores de Ali; V0 con solo el contacto de Ali; presion/area con el mismo modelo de contacto; fraccion medial (columnas regionales del ForceReporter; regiones no validadas).
- Implicacion para produccion: si el integrador de la IK (1e-2) mueve TF p1 -24 %BW en HOLOA_002, puede afectar a todos los sujetos. Decision pendiente de Mayra: repetir V2m en otro sujeto antes de tocar el pipeline. NO se ha modificado el pipeline de produccion.
- Rutas de resultados: COMAK\results\HOLOA_002 (V0, intacta, md5 states 9eee30f7...), HOLOA_002_sens{V0r,V1,V2a,V2b,V2k,V2m,V3}; V2 vacia.

## Resultados V4a-V4e: factorial contacto x contact_energy x pesos (2026-11-20)
Todas con la IK de V0 (identica, 0 en 52 coordenadas), settle 1e-2/1e-2. V4a-V4c corrieron solapadas (tiempos no comparables). Analisis: D:\mayra\osim_work\sens_holoa002\analysis\V4\ (informe_V4.txt, tabla_14_versiones.csv, tabla_factorial.csv, figuras). V2 cancelada => 13 versiones con resultados.

| Contacto / CE / pesos | Var | TF p1 / p2 (%BW) | PF p1 / p2 | Convergidos | it/frame |
|---|---|---|---|---|---|
| orig / 100 / no | V0 | 357,6 / 76,6 | 22,2 / 45,8 | 113 | 7,10 |
| orig / 100 / si | V1 | 324,7 / 79,9 | 22,5 / 46,9 | 112 | 6,46 |
| orig / 0 / no | V4e | 372,2 / 80,6 | 23,7 / 47,9 | 117 | 5,11 |
| orig / 0 / si | V2a | 334,9 / 84,2 | 23,8 / 49,6 | 118 | 4,83 |
| Ali / 100 / no | V4a | 279,3* / 77,0* | 22,6 / 46,0 | 94 | 8,34 |
| Ali / 100 / si | V4b | 284,0* / 136,7* | 22,6 / 46,1 | 85 | 9,89 |
| Ali / 0 / no | V4c | 385,2 / 83,9 | 24,4 / 48,7 | 119 | 3,48 |
| Ali / 0 / si | V4d | 345,2 / 87,4 | 24,4 / 50,3 | 119 | 3,46 |
(* contaminado por frames COMAK no convergidos en la ventana del pico; no interpretable.)

- Efectos en las celdas convergidas (CE 0 y contacto original; aditivos, interaccion contacto x pesos -1,4 %BW): pesos -33 a -40 %BW en TF p1; contacto de Ali +10 a +13; contact_energy 0 +10 a +15. PF apenas cambia (<=2,6 %BW con cualquier factor).
- Contacto de Ali con CE 100 NO converge bien (25 y 34 frames fallidos, 3 bloques: inicio, meseta del pico 1 y final de apoyo; agotan 25 iteraciones; IPOPT 'Maximum Iterations Exceeded' 782-961 veces; 30-36 min de COMAK). Con CE 0 converge 119/119 con menos iteraciones (3,5). El efecto del contacto con CE 100 no es estimable. Causa NO diagnosticada.
- V4d vs V3 (contacto, CE y pesos iguales; difieren IK 1e-2 vs 1e-4 y settle): TF p1 345 vs 320 (+25); >=93 % es el integrador de IK (mismo cambio da -23,7 con contacto original). Con el mismo contacto presion y area son comparables (TF 3,15 vs 3,19 MPa; 3,64 vs 3,82 cm2).
- Artefacto PF del frame 2 del JM (t=7,034): presente en las 13 versiones (120-200 kN con contacto original, 20-25 kN con el de Ali). Causa sin diagnosticar; candidato para el debugger.
- Robusto con n=1: forma temporal (r>=0,99), instantes de pico, PF p1 22-24,4 y p2 46-52 %BW, signo de los tres factores. No robusto: magnitudes y generalizacion a otros sujetos.
- Pendiente: CE intermedio con contacto de Ali (p. ej. 10) para ver si converge; V4d con settle estricto; replicar integrador de IK y contacto en otro sujeto antes de tocar produccion; debugger sobre el artefacto PF.

## V4f: contact_energy 10 con el contacto de Ali (2026-11-20)
- Resultado: COMAK 82/119 convergidos y 37 fallos (V4b CE 100: 85/34; V4a: 94/25; V4d CE 0: 119/0). Conteos de lineas de log; no se analizaron aun que frames fallan ni TF/PF. JM generado.
- Lectura provisional (n=1): con el contacto de Ali, cualquier contact_energy > 0 probado (10 y 100) rompe la convergencia; solo CE 0 converge 119/119. CE intermedio NO permite recuperar CE > 0 con ese contacto. Causa sin diagnosticar (candidato para el debugger, junto al artefacto PF del frame 2).
