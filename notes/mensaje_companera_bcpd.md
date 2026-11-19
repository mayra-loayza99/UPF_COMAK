# Mensaje para la compañera que ejecuta BCPD (en inglés)

Hi! I'm planning to reuse your BCPD morphing to personalise the OpenSim/COMAK knee model (bones, cartilage, and then the muscle/ligament attachment points), so I'd like to make sure I use your outputs in the right way without duplicating your work. A few questions:

1. What is your **source (template) mesh**? Is it the COMAK/Lenhart bone STLs, or another template? Do the morphed meshes keep the template's vertex order and connectivity?
2. Do you also **morph cartilage** (needed for FE)? From which template, and how do you check that it sits on the bone without overlaps?
3. What do you save from BCPD: only the deformed mesh, or also the displacement field / parameters? Could the same transformation be applied to extra points (the attachment points)?
4. Which **parameters and preprocessing** do you use (downsampling, ω, λ, β, initial alignment)? In which coordinate system and units are your outputs?
5. How do you handle **left knees** (mirroring before BCPD)? For which subjects do you already have results?
6. When do you expect to have results for a few pilot subjects? I'd suggest HOLOA_002 and HOLOA_045, as both have all four bones segmented. Could you share one example so I can test applying it to the OpenSim model?

I made an inventory of the segmentations against our subject status table (69 subjects have all four bones for the affected knee; 56 of the 129 still have none, mostly STRATO), and I measured three pilot meshes: they are in mm and the shaft coverage is almost the same as the COMAK model meshes. I'm happy to share the tables and the script.

---
Archivos a compartir si los pide:
- `morpho/output/segmentation_coverage_by_subject.csv` (cobertura por sujeto)
- `morpho/output/segmentation_inventory.csv` (inventario por archivo)
- `morpho/inventory_segmentations.py` (script, solo lectura)
