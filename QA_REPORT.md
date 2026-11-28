# Render evidence
Blender 4.3.2 Cycles CPU, two threads, denoiser disabled. Python 3.12.14, Pillow 13.0.0, FFmpeg 7.1.5. python -c "from engine.doctor import doctor; doctor()" produced outputs/doctor-{flat_2d,clay_stopmotion}.mp4. ffprobe reported 360x640 H.264 and 90 frames each.
Four-column comparison shows distinct matte spheres, faceted solids, offset paper edges and flat discs. Both labels and explanation fit. The camera framing remains diagrammatic in all styles.
44587810966d4d03a919261d28d25cce clay_stopmotion 35 seconds 1151289 bytes 35.1 s wall time
c583621ad818444c866a27710bd58147 paper_cutout 35 seconds 460190 bytes 6.9 s wall time
