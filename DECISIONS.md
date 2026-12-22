# Decisions
Bake original 3D model rotations with Blender, then composite at native output size with Pillow and FFmpeg. This avoids rendering a full Cycles scene for every production frame.

Use stdlib HTTP on loopback, job subprocesses and atomic JSON to avoid mandatory web runtime dependencies. Each scene has a process timeout and a content-addressed checkpoint. OS locks release after a worker crash. Use FFmpeg's bundled Flite SLT voice and measured WAV lengths for caption timing. Music is synthesized locally. No separate model weights are required. Blender and FFmpeg run as external executables; dependencies and fonts are not redistributed.

Source verification: https://www.blender.org/about/license/ (GPL Blender), https://ffmpeg.org/legal.html (build options affect licence), https://ffmpeg.org/ffmpeg-filters.html#flite, https://pillow.readthedocs.io/en/stable/about.html (Pillow), https://docs.ollama.com/capabilities/structured-outputs and https://ai.google.dev/gemini-api/docs/structured-output. Debian's libflite1 copyright file details Flite and voice component terms. Native Pillow composition removes the need to ship a browser with the production renderer.
Balanced and Quality render geometry, poses, lights and a camera in Blender Cycles CPU. Fast retains the pass-one compositor. Each native scene writes its versioned manifest and Blender log.

Pass 2 directs local and cloud models with a bounded six-beat intent schema. The compiler selects reviewed mesh/graphic operations and records each goal and claim. Unsupported relations are rejected. Per-voice selection stays local: a configured Piper model is preferred and Flite is the zero-install option. Each spoken beat is resampled and padded to an exact frame-derived sample count. Music-side sidechain compression follows the actual narration waveform. CPU remains the measured native configuration; explicitly selected Blender GPU backends are used only when Cycles enumerates a matching device and a production render succeeds.

## 22 December 2026 · Direct motivation

Keep the existing illustrated characters and narrator. Lead with a direct exercise prompt and let physical actions carry the edit. The default cartoon example has no dialogue or plot. The two story examples remain available for testing different voices.

Authors supply the words and shots in editable JSON. Local Kokoro, Skia, synthesized sound and FFmpeg handle the rest. Measure the voice takes before animating so script edits change the timing automatically. Keep weights, generated media and third-party fonts outside the repository. The dashboard exports files locally. It does not publish them.
