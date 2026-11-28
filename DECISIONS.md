# Decisions
Bake original 3D model rotations with Blender, then composite at native output size with Pillow and FFmpeg. This avoids rendering a full Cycles scene for every production frame.

Use stdlib HTTP on loopback, job subprocesses and atomic JSON to avoid mandatory web runtime dependencies. Each scene has a process timeout and a content-addressed checkpoint. OS locks release after a worker crash. Use FFmpeg's bundled Flite SLT voice and measured WAV lengths for caption timing. Music is synthesized locally. No separate model weights are required. Blender and FFmpeg run as external executables; dependencies and fonts are not redistributed.

Source verification: https://www.blender.org/about/license/ (GPL Blender), https://ffmpeg.org/legal.html (build options affect licence), https://ffmpeg.org/ffmpeg-filters.html#flite, https://pillow.readthedocs.io/en/stable/about.html (Pillow), https://docs.ollama.com/capabilities/structured-outputs and https://ai.google.dev/gemini-api/docs/structured-output. Debian's libflite1 copyright file details Flite and voice component terms. Native Pillow composition removes the need to ship a browser with the production renderer.
Balanced and Quality render geometry, poses, lights and a camera in Blender Cycles CPU. Fast retains the pass-one compositor. Each native scene writes its versioned manifest and Blender log.
