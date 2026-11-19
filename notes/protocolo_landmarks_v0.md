# Protocolo de landmarking de la rodilla — borrador v0.1

**Estado:** borrador para discutir con los supervisores. Las definiciones y los descriptores pueden cambiar tras la prueba de fiabilidad.
Se genera a partir de `morpho/landmark_definitions.py` (la tabla de landmarks) y `morpho/descriptors.py` (los cálculos).

## 1. Para qué sirve

1. **WP-A:** medir la forma de la rodilla (fémur distal, tibia proximal y rótula) de forma reproducible.
2. **WP-B:** los 6 landmarks marcados con (*) son los que necesita el pipeline de personalización del grupo (Killen 2024) para colocar la segmentación en el modelo.

## 2. Material

- Mallas STL de fémur, tibia y rótula de cada paciente (`STL_per_patient`, nombradas `<nifti>_Femur.stl`, etc.), en mm y en coordenadas del escáner.
- Pierna del escaneo: columna `Left/Right` del `Conversion_book`. La rodilla que se analiza es la afectada (`OA Side` de `subject_comak_status.xlsx`); si se escanearon ambas, se marca la afectada.
- Herramienta: `python morpho/pick_landmarks.py --stl-dir <carpeta> --subject <ID> --side <R|L>` (entorno `paraview-env`). Cada punto se ajusta al vértice más cercano, y se guarda un JSON por rodilla en `morpho/landmarks/`.

## 3. Cobertura limitada de la resonancia

Las mallas cubren unos 110 mm de fémur distal y 90 mm de tibia proximal (casi igual que las del modelo). Por eso:
- Todos los landmarks están en la zona de la rodilla.
- El eje de la diáfisis se estima con **la lámina de 10 mm más alejada de la rodilla** de cada malla (no con la diáfisis completa). Los ángulos relativos fémur-tibia son aproximados.

## 4. Orientación de las mallas

Se marca sobre la malla tal como está (sin espejar). Las rodillas izquierdas **no** se espejan para marcar: los nombres son anatómicos (medial/lateral), así que valen para ambos lados. Los descriptores se calculan con ejes definidos de forma que son comparables entre derecha e izquierda.

## 5. Landmarks (23)

### Femur

| Landmark | Definición operativa |
|---|---|
| `femMedCond` | (*) Punto más prominente del cóndilo femoral medial, en la dirección medial (zona del epicóndilo medial). |
| `femLatCond` | (*) Punto más prominente del cóndilo femoral lateral, en la dirección lateral (zona del epicóndilo lateral). |
| `femMedPostCond` | Punto más posterior del cóndilo medial, visto en un corte sagital que pase por su punto más posterior. |
| `femLatPostCond` | Punto más posterior del cóndilo lateral, visto en un corte sagital que pase por su punto más posterior. |
| `femMedDistCond` | Punto más distal del cóndilo medial a lo largo del eje de la diáfisis (se ve con la malla orientada con la diáfisis vertical). |
| `femLatDistCond` | Punto más distal del cóndilo lateral a lo largo del eje de la diáfisis. |
| `femNotchRoof` | Punto medio del techo de la escotadura intercondílea (el punto más anterior y proximal de la escotadura, en la línea media). |
| `femTrochDistal` | Punto más distal del surco troclear (donde el surco se une al techo de la escotadura). |

### Tibia

| Landmark | Definición operativa |
|---|---|
| `tibMedPlateauCenter` | Centro de la superficie articular del platillo tibial medial (el punto más profundo de la concavidad). |
| `tibLatPlateauCenter` | Centro de la superficie articular del platillo tibial lateral. |
| `tibMedPlateauAnt` | Borde anterior del platillo medial, en el corte sagital que pasa por su centro. |
| `tibMedPlateauPost` | Borde posterior del platillo medial, en el mismo corte sagital. |
| `tibMedPlateauMed` | Punto más medial del borde del platillo medial. |
| `tibLatPlateauAnt` | Borde anterior del platillo lateral, en el corte sagital que pasa por su centro. |
| `tibLatPlateauPost` | Borde posterior del platillo lateral, en el mismo corte sagital. |
| `tibLatPlateauLat` | Punto más lateral del borde del platillo lateral. |
| `tibMedSpine` | Punta del tubérculo intercondíleo medial (espina tibial medial). |
| `tibLatSpine` | Punta del tubérculo intercondíleo lateral (espina tibial lateral). |
| `tibTubercle` | Punto más prominente de la tuberosidad tibial anterior. |

### Patella

| Landmark | Definición operativa |
|---|---|
| `patSup` | (*) Punto más superior de la base de la rótula. |
| `patInf` | (*) Punto más inferior del ápice de la rótula. |
| `patMed` | (*) Punto más medial de la rótula. |
| `patLat` | (*) Punto más lateral de la rótula. |

Orden de marcado: fémur, tibia, rótula. Primero los 2 puntos de los cóndilos (femoral y de los platillos), que definen los ejes.

## 6. Sistemas de ejes

| | Origen | Eje Y (superior) | Eje Z (lateral) | Eje X (anterior) |
|---|---|---|---|---|
| Fémur | Punto medio de `femMedCond` y `femLatCond` | Hacia el centroide de los 10 mm más proximales de la malla | De medial a lateral (ortogonalizado con Y) | Y × Z (invertido en rodilla izquierda) |
| Tibia | Punto medio de los centros de los platillos | Desde el centroide de los 10 mm más distales de la malla hasta el origen | De medial a lateral (ortogonalizado con Y) | Y × Z (invertido en rodilla izquierda) |

## 7. Descriptores (v0.1)

| Descriptor | Cálculo | Unidad |
|---|---|---|
| `fem_anchura_epicondilea` | Distancia `femMedCond`–`femLatCond` | mm |
| `fem_radio_condilo_med/lat` | Radio de la esfera ajustada a la malla en 15 mm alrededor de `femMedPostCond` / `femLatPostCond` | mm |
| `fem_condilos_distal_asimetria` | Diferencia entre `femMedDistCond` y `femLatDistCond` a lo largo de Y (medial − lateral) | mm |
| `fem_condilos_posterior_asimetria` | Diferencia entre los puntos posteriores a lo largo de X | mm |
| `fem_surco_troclear_a_escotadura` | Distancia `femNotchRoof`–`femTrochDistal` | mm |
| `tib_anchura_platillo` | Distancia en Z entre `tibMedPlateauMed` y `tibLatPlateauLat` | mm |
| `tib_distancia_centros_platillos` | Distancia entre los centros de los platillos | mm |
| `tib_distancia_espinas` | Distancia entre las espinas tibiales | mm |
| `tib_profundidad_AP_platillo_med/lat` | Distancia en X entre el borde anterior y el posterior | mm |
| `tib_pendiente_posterior_med/lat` | Ángulo de la línea borde posterior-borde anterior respecto al plano perpendicular al eje de la tibia (positivo si el borde posterior es más bajo) | grados |
| `rot_altura`, `rot_anchura` | `patSup`–`patInf` y `patMed`–`patLat` | mm |
| `rot_insall_salvati` | Distancia `patInf`–`tibTubercle` dividida por la altura de la rótula | – |
| `rel_flexion_estimada` | Ángulo entre los ejes Y de tibia y fémur en el plano sagital del fémur (0 = extensión) | grados |
| `rel_varo_proxy` | Ángulo equivalente en el plano frontal (positivo = varo) | grados |
| `rel_rotacion_interna_tibia` | Giro del eje lateral de la tibia respecto al del fémur alrededor de Y (positivo = rotación interna) | grados |
| `rel_tibia_AP`, `rel_tibia_ML`, `rel_tibia_SI` | Posición del origen de la tibia respecto al del fémur, en ejes del fémur | mm |
| `rel_espacio_articular_med/lat` | Distancia mínima hueso–hueso entre fémur y tibia en cada compartimento (divididos por las espinas) | mm |

**Cautelas:** (1) los descriptores `rel_*` dependen de la postura durante la resonancia (tumbada, sin carga), y la flexión es una estimación porque la diáfisis es corta; (2) el espacio articular se mide entre huesos, **no** entre cartílagos, así que no es comparable con el de Willems 2024; (3) sin cartílago segmentado no se puede medir su grosor.

## 7b. Landmarks del pipeline (alineación) frente a los de morfometría

- **Pipeline del grupo (6 landmarks, marcados con *):** `femMedCond`, `femLatCond`, `patSup`, `patInf`, `patMed`, `patLat`. Más los puntos de orientación de ejes (xPos…zNeg) que se marcan en la herramienta del grupo. **Entran en el modelo**: definen el centro de la rodilla (KJC = punto medio de los cóndilos), los marcos locales y las articulaciones tibiofemoral y femororrotuliana. Un error aquí cambia la cinemática y el contacto de COMAK.
- **Morfometría (los otros 17):** **no entran en el modelo**. Describen la forma (radios, pendiente tibial, espacio articular, altura rotuliana…) y se relacionan con las salidas de COMAK **por análisis estadístico** (o por comparar genérico vs personalizado).
- Se comparten `femMedCond` y `femLatCond` (anchura epicondílea, KJC) y los 4 puntos de la rótula (tamaño y marco).
- Hipótesis a contrastar (WP-A/WP-B), no resultados: radios y asimetría de cóndilos → localización del contacto y reparto medial/lateral; pendiente tibial y posición AP → traslación AP y tensión de ligamentos cruzados; espacio articular medial y varo → carga medial (Willems 2024); altura rotuliana y surco troclear → contacto y cinemática femororrotuliana. Falta en el protocolo: TT-TG / ángulo Q y cabeza del peroné.

## 8. Plan de fiabilidad

1. Marcar 2 pilotos (HOLOA_002 y HOLOA_045). Repetir yo, con al menos una semana de separación si el calendario lo permite.
2. Un segundo observador marca los mismos pilotos.
3. Por landmark: distancia entre series (media y máximo) y CCI de los descriptores. Los landmarks con un error mayor que el umbral (a fijar con los supervisores) se redefinen o se eliminan.
4. Protocolo v1.0 congelado antes de marcar al resto.

## 9. Decisiones para los supervisores

1. ¿Se aprueban los 23 landmarks y los descriptores, o se reduce la lista (23 landmarks son unos 20–30 min por rodilla)?
2. ¿Qué definiciones de Willems 2024 queremos replicar exactamente (anchura femoral, tamaño del cóndilo, anchura intercondílea, espacio articular)? Habría que confirmarlas con él.
3. Umbral de error de landmark aceptable.
4. ¿Se marca también el peroné (por ejemplo, la cabeza del peroné)? No se necesita para los descriptores actuales.
5. Una vez marcados los pilotos, probar si el eje estimado con 10 mm de diáfisis es estable.
