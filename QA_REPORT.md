# Render evidence
Blender 4.3.2 Cycles CPU, two threads, denoiser disabled. Python 3.12.14, Pillow 13.0.0, FFmpeg 7.1.5. python -c "from engine.doctor import doctor; doctor()" produced outputs/doctor-{flat_2d,clay_stopmotion}.mp4. ffprobe reported 360x640 H.264 and 90 frames each.
Four-column comparison shows distinct matte spheres, faceted solids, offset paper edges and flat discs. Both labels and explanation fit. The camera framing remains diagrammatic in all styles.
44587810966d4d03a919261d28d25cce clay_stopmotion 35 seconds 1151289 bytes 35.1 s wall time
c583621ad818444c866a27710bd58147 paper_cutout 35 seconds 460190 bytes 6.9 s wall time

Holdout freeze 6c32c3f. Jobs in execution order:
- How DNS finds an address 5857741c7ba94641ad3eb121c752bd3f flat_2d 8.6 s elapsed, 343086 bytes
- How compound interest works 69cdd7e43951479d90e6d2a80c7852b3 lowpoly_3d 9.2 s elapsed, 172612 bytes
- How a message travels by relay a3f361905e0c4361b43260d75b94fda0 paper_cutout 6.5 s elapsed, 262456 bytes
- Sediment can settle in layers at… 75a9b6732d434e71aa5af02f49e5986a clay_stopmotion 6.5 s elapsed, 128358 bytes
- A binary decision tree begins with… 312b7d8d8e194da1bde9a988e3da6de1 flat_2d 6.2 s elapsed, 263793 bytes
Reference sampled at 3-second intervals; used for general portrait pacing only. All educational scene geometry, copy and audio generated independently.
