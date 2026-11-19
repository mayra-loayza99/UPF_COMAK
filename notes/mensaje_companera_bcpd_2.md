# Respuesta a la compañera que ejecuta BCPD (en inglés)

Hi, and thanks a lot for the detailed answers! This helps me a lot.

Since your source template is the Open-knee model and the OpenSim/COMAK model I use is the Lenhart one, the vertex correspondences won't transfer directly. So my idea is to run your adjusted BCPD myself, but using the **Lenhart meshes as the source** (bone and cartilage) and the **muscle/ligament attachment points as extra points**. In my stay proposal, applying BCPD to the COMAK model is part of what I'm supposed to do, so ideally I would learn to run your version of the algorithm instead of asking you to run it for me every time.

Would you be willing to share it (code, the parameter values you use, and a quick demo)? Of course I would use it with your agreement, and I'd be happy to acknowledge your work in whatever way you and our supervisor think appropriate. If it is not possible to share it yet because it is unpublished or you are still changing it, a second option is that you run it for a couple of pilot subjects (HOLOA_002 and HOLOA_045, right knees with all four bones segmented), and I would prepare the input package so it costs you little effort:

- Source meshes: the Lenhart femur, tibia and patella (bone and cartilage), in mm, each expressed in its own body frame.
- A CSV of extra points (muscle and ligament attachments and wrap centres), in the same frames and units.

A few things I would need to know in either case:
1. Your outputs are in the target (scanner) coordinates. Do you align the source to the target yourself (rigid + scale)? I need the transformation to go back to the model frame.
2. For left knees: which plane do you mirror across (scanner x?), and do you return the results mirrored or in the original side? In my pipeline, left knees are mirrored to right, so ideally we use the same convention.
3. The values of the parameters you use (ω, λ, β, γ, downsampling), at least for a representative subject.
4. Whenever you have a moment, the old-template results for one subject (even if imperfect), so I can test reading your files and putting them back in a model.

I'd love to see your adjusted BCPD in person. Would you be free for 30 minutes this week or next? If it helps, we could include our supervisor, since the plan is to apply your morphing to the OpenSim model.

Thanks again!
