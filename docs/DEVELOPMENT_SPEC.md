# Animated Education Studio — ChatGPT Work development brief
**Date:** 28 November 2026 | **Status:** Build specification, not an implemented system.

## 1. Mission and operating instructions
Build a reusable, locally runnable application that autonomously creates original 30–40 second educational animated vertical videos. Two primary user paths: (A) press Start with no script, and receive a completed video; (B) paste a script, press Generate, and receive a completed video. A topic-only input is also supported. Both paths must run through the same real production engine. No manual modelling, editing, timeline manipulation or copy/pasting AI code for each episode. Deliver MP4 files for download only; do not implement posting, scheduling, social analytics or growth optimisation in this pass.

This is not a request for a planning document, screenshots, mock dashboard or a one-off hand-authored video. Implement, execute, test and inspect the software and actual generated videos. Work through the milestones continuously, committing tested units locally. Ask the owner only for material decisions, credentials, or machine access that cannot be supplied in the environment. Finish everything independent of such blockers. Do not claim success for unexecuted steps or mock outputs. Do not assume an existing repository or permission to push anywhere: use a new local Git repository (proposed name `motion-engine`), unless the owner supplies an authorised remote. Hand back source, docs and real output evidence, not merely a plan.

## 2. Owner decisions (binding)
- Multiple styles **from the start**, not a single style hardcoded into the renderer. At minimum implement clay-inspired 3D stop-motion, low-poly 3D, layered paper cutout, and flat 2D motion graphics. Each must genuinely render; no cosmetic dropdown with unimplemented choices. Default clay-inspired style (implementation choice, configurable).
- Support voiceover plus synchronised captions, and narration-free videos with explanatory on-screen captions and optional music. Both must convey a complete explanation.
- Any educational concept, not science-only. First build proof across several domains, not merely variations on a science experiment. No claim that every arbitrary concept is automatically expressible yet.
- Free by default, optional paid APIs via providers and explicit opt-in. No mandatory subscription, paid video API, or silent paid fallback. Free-tier cloud services may have quotas or require a key; local/credential-free route must be demonstrated separately.
- Develop locally for Windows 11, Python 3.11+, Node LTS and RTX 3050/16 GB RAM; portable to Ubuntu 24.04 server later. Work environment may be CPU-only. Do not require a GPU for basic functionality.
- Hybrid creative engine: reusable scene primitives plus validated custom scene extensions.
- Generate/download only. English default; leave language configurable. 9:16 1080×1920, 30 fps, 30–40 s default; configurable lower-resolution preview.
- Reference video 1000116308.mp4, if available, is inspiration only for pacing, stepped pose movement, composition and visual impact. No copying its characters, assets, narration, text, branding or ranking format. If absent, proceed with original style samples; record missing reference, do not pretend to have inspected it.

## 3. Minimum user experience
Local dashboard, accessible on localhost; simple CLI equivalent. Inputs: Auto / Topic / Script, style selector, voice toggle, optional musical bed, duration target (30/35/40), preview/full resolution, model provider (free default). Advanced options behind an expandable panel. Script mode preserves user wording unless they explicitly choose rewrite; if text cannot fit duration at intelligible speech speed, show a clear validation message or explicit adaptation option. Auto mode should select a concept from a seeded extensible topic catalogue (later provider-driven expansion), avoid recently used concepts, and independently plan the episode. No hardcoded final video per topic.

One click starts a background job. Show job ID, current stage, per-scene render progress, elapsed time, error reason, retry/cancel actions, and preview/download upon completion. UI disconnect must not kill the worker; refresh shows true progress. Keep jobs isolated. Do not mark complete until final output passes validation. Store generated scripts, storyboard, source evidence, scene plans, logs, assets, previews and video under job-specific output directories. Never expose keys in UI, artifacts or logs.

## 4. Recommended architecture (verify compatibility during setup)
Python orchestration and local FastAPI application with a simple React/TypeScript dashboard (or lightweight server-rendered UI if faster). Use a subprocess worker and durable per-job manifest; SQLite optional for queue/index once needed, not mandatory for initial CLI. Blender standalone executable with bpy Python scripts for 3D scenes; prefer EEVEE if real headless rendering works; support CPU Cycles and low-cost settings as fallback. Remotion/React/TypeScript for 2D scenes, compositing, timed captions and transitions, using @remotion/renderer and browser dependencies. If Remotion licensing for intended use or runtime constraints prevent free deployment, document and provide free SVG/Canvas/Playwright + FFmpeg composition alternative with equivalent functionality. FFmpeg and ffprobe for audio, final assembly and validation. Use Pydantic or JSON Schema for structured contracts. pytest plus appropriate TypeScript unit tests. Optional Three.js, Manim and Motion Canvas adapters only if a milestone demonstrates a need; no framework shopping.

Use official upstream projects for dependency verification: blender/blender, remotion-dev/remotion, FFmpeg/FFmpeg, fastapi/fastapi, pydantic/pydantic, ollama/ollama, rhasspy/piper or its maintained successor, and ggml-org/whisper.cpp if needed for alignment. Verify actual repository names, licences, supported releases, model terms and install instructions at implementation time; these names are pointers, not a guarantee of current compatibility. Pin tested versions and lockfiles. Document binary/model downloads and disk requirements. No unreviewed dependency scripts or assets from unknown sources.

### Pipeline boundaries
1. Intake: validated job request, stable seed, provider configuration.
2. Research: approved public sources or local curated evidence; collect claim/source pairs.
3. Script: educational hook, explanation, payoff, roughly 75–95 words for narration; adjust against measured TTS duration. In script mode preserve text, flag unsupported factual claims and distinguish user assertions.
4. Director: 6–9 visual beats with concrete semantic goals; derive timing from audio or reading time. Visuals must teach the concept rather than merely decorate captions.
5. Scene planner: validated data describing assets, transformations, motion, camera, layout, layer order, labels, beat timing and style. Decide renderer per scene.
6. Asset compiler: resolve primitives, materials, procedural models, vector drawings, font assets and licensed optional media; cache reproducibly.
7. Renderer: isolated per-scene process producing image sequences or scene MP4s, plus thumbnails. Preserve diagnostics.
8. Audio: TTS (optional), sound effects/music (optional), normalisation/ducking, silence or purposeful soundscape for no-voice mode.
9. Composer: join scenes, sync captions/labels, transitions and audio; encode MP4.
10. QC: technical and semantic checks, bounded retries, clear failure or human review flags; publish local ready artifact only after success.

## 5. Multi-style system and motion
Keep content semantics independent of style. Style profiles specify material palette, textures, light rig, camera conventions, typography, background, motion cadence, easing and transitions. Define a common profile contract, version profiles and test the same storyboard through every style. Styles may use different renderer adapters.
- clay_stopmotion: procedural clay-like matte roughness, subtle surface variation, rounded geometry, miniature sets, soft shadows and 6–12 unique poses/sec held within 30 fps output. Add restrained, deterministic pose jitter, not random flicker.
- lowpoly_3d: simplified meshes, coherent palette, clean silhouettes, expressive smooth or stepped motion.
- paper_cutout: layered cut shapes with visible edges and restrained depth/shadows; stepped movement; renderer may be 2D or 3D.
- flat_2d: vector illustrations, diagrams, icons, animated shapes, typography, clear hierarchy.

All four should be visibly distinguishable in a comparison contact sheet. No requirement to solve photorealism, lifelike human characters or arbitrary 3D mesh synthesis in the first pass.

Build reusable primitives: sphere, cube, cylinder, cone, arrows, lines, pathways, labels, grids, axes, charts, text, SVG shapes, groups, simple procedural educational models. Actions: appear, fade, translate, rotate, scale, morph where supported, follow path, point/highlight, repeat, particle-like motion, compare and camera move. Compose primitives into new scenes with namespaced IDs, timing and constraints. Implement enough to express examples such as orbit, collision, flow, process diagram, ordering, timeline, classification, comparison and abstract relationships. Keep style-specific geometry details outside the semantic storyboard.

### Hybrid custom scenes
Stage 1: author several high-quality exemplar scenes programmatically to establish quality and prove adapters. Stage 2: planner outputs a validated scene DSL (JSON), compiled into reusable renderer operations. Stage 3: reviewed/tested extension interface for new primitives or scene plugins; AI can propose code but production jobs must not execute unrestricted model-generated code. No shell injection, arbitrary paths, network access or secrets in generated scenes. If experimental generated plugins are enabled, use an explicitly opt-in isolated process/container with strict resource limits, allowlisted resources and no credentials/network; otherwise require review and registration outside the job. Unsupported content produces actionable failure/alternative scene plan, not a meaningless generic slideshow.

Example contract (illustrative; final schema must be versioned and validated):
```json
{
  "schema_version": "1",
  "topic": "Why ice floats",
  "style": "clay_stopmotion",
  "duration_s": 35,
  "beats": [
    {
      "id": "b1",
      "start_s": 0,
      "end_s": 5,
      "narration": "Ice floats because its molecular structure takes up more space.",
      "claim_ids": ["c1"],
      "visual_goal": "Compare dense liquid with open crystal structure",
      "renderer": "blender",
      "objects": [
        {"id": "molecules", "primitive": "sphere_group", "count": 18}
      ],
      "actions": [
        {"target": "molecules", "type": "arrange_lattice", "start_s": 1, "end_s": 4}
      ],
      "camera": {"preset": "macro_three_quarter"},
      "labels": ["Liquid", "Ice"]
    }
  ]
}
```
 Validate types, IDs, finite values, duration bounds, referenced assets, supported actions, camera visibility, text limits, object count and resource budgets. Return schema errors to planner with bounded retries. This one partial beat is not a complete episode.

## 6. Free-first model/provider design
A provider interface for planning (topic, research synthesis, script, storyboard, scene DSL), separate from renderer and TTS. Support a deterministic credential-free local baseline that can select from a curated educational catalogue and compile unseen combinations or supplied supported scripts via rule-based semantic planning. Baseline is not evidence of arbitrary-topic AI capability; explicitly label coverage limits. Integrate configurable local LLM (e.g. Ollama) and optional cloud provider (e.g. Gemini with owner's existing free-tier access); choose verified compatible models at implementation, don't hardcode stale model IDs. Paid providers opt-in only, configurable endpoint/model and request budget; no costs without owner approval. Keys in .env or environment, .env.example only in Git. Automatic path cannot prompt for editorial choices mid-job.

Use structured output and validation rather than trusting generated Python/JS. Timeouts, rate-limit handling, bounded retry/backoff, clear missing-key/model messages, recorded provider/model/version/seed and token/cost metadata where available. No embedding API keys in bundled example data. Free route should run without internet after required dependencies/models/assets are installed. If local LLM isn't available in Work, implement adapter and prove deterministic route; record actual AI-driven test as blocked separately, never substitute mocked calls as proof.

TTS adapter: prefer a compatible offline engine/voice (Piper-family or equivalent verified licence), allow optional cloud voices. Speech must be intelligible. Generate timed captions from provider timestamps, offline alignment, or verified timing of segmented speech; do not assume word timing equals character count. No-narration mode retains readable instructional text and timing. Use original/procedural or properly licensed music and SFX with provenance; if no music available output silence rather than fetching copyrighted media.

## 7. Reliability and platform
- Doctor command probes Python, Node, Blender, FFmpeg/ffprobe, Chromium, fonts, GPU/CPU rendering, TTS/model availability and writable space; actionable setup errors. Actually attempt tiny headless render in diagnostics; executable detection alone isn't enough.
- Install scripts for Windows PowerShell and Ubuntu Bash; tested commands, CPU fallback, model/asset setup. Use pathlib and argument lists; no shell interpolation; paths with spaces supported.
- Preview quality e.g. 540×960 or 360×640, final 1080×1920; both use same scene path. Render frame chunks with bounded concurrency, memory budget, adjustable CPU threads, logs, and timeouts. Never promise arbitrary render throughput on RTX 3050 or cloud CPU; measure actual timings.
- Atomic job state persistence, checkpoints, restart/resume per completed scene, idempotent outputs, cache keys including scene/style/engine/version/seed, bounded retries and cancellation. Preserve previous good output if retry fails. Disallow concurrent writes to same job ID.
- Local UI bind loopback by default. Future server deployment requires auth, TLS, resource quotas, job isolation; do not implement public remote access now. No credentials, output binaries, model weights, caches or venvs in Git.
- Job input validation and path traversal defence; reject oversized requests; prevent arbitrary executable invocation and SSRF in any optional source retrieval; treat external text as data, not instructions.
- Asset manifest records creator/source/licence and file hash. Use original procedural assets or verified permissively licensed ones. No unauthorised copyrighted audio/video.

## 8. Proposed repository
```text
motion-engine/
  README.md
  DECISIONS.md
  PROGRESS.md
  NEEDS_MANAS.md
  QA_REPORT.md
  pyproject.toml
  .env.example
  .gitignore
  config/
  schemas/
  engine/
    cli.py
    jobs/
    providers/
    research/
    director/
    scenes/
    styles/
    renderers/
    audio/
    compose/
    qc/
  blender/
  remotion/
  dashboard/
  assets/
    manifest.json
  examples/
    topics/
    scripts/
  scripts/
    setup.ps1
    setup.sh
  tests/
  outputs/              # ignored generated jobs
```
Adapt structure if simpler; retain clear contracts and tests. Provide documented CLI with equivalent behaviour (names illustrative):
```bash
python -m engine doctor
python -m engine generate --auto --style clay_stopmotion --duration 35
python -m engine generate --topic "Why seasons change" --style paper_cutout --no-voice
python -m engine generate --script examples/scripts/example.txt --style flat_2d
python -m engine generate --topic "How compound interest works" --style lowpoly_3d --preview
python -m engine resume JOB_ID
python -m engine serve
```

## 9. Mandatory execution milestones
M0 — Environment and renderer. Inspect environment, pin deps, create repo and docs, implement doctor. Execute real Blender headless PNG and 3-second motion MP4, plus real 2D render and composition. Verify via ffprobe and frame inspection. Record engine, actual command, hardware, durations and fallback. If a renderer cannot execute, continue independent work but do not mark it passing.

M1 — Four styles. Create same 8–12-second educational beat in clay, low-poly, paper and flat 2D. Render all four with real motion, compare contact sheets, ensure style identity and readable labels. Improve any visibly broken result. Deliver all four actual MP4 previews plus contact sheet. Test a custom registered primitive.

M2 — Script-to-video. Run complete 30–40-second episode through real intake, director, scene plan, compiler, render, audio, compose and QC with voice. Run same pipeline with captions-only/no voice. At least one final full-resolution 1080×1920 video; preview-only does not close this gate. No manual timeline adjustments after generation.

M3 — Generalisation. Freeze the engine before running a holdout topic suite; generate at least five complete 30–40-second episodes across distinct domains and all four styles, including unseen user-provided scripts/topics. Example domains: ice density (physics), photosynthesis (biology), compound interest (math/economics, generic educational not advice), printing press (history), how DNS resolves a domain (computing). Include at least two holdouts not used to author primitives; no topic-specific code modifications during holdout. If failures reveal gaps, improve generic capabilities, freeze again, rerun on new holdouts. Validate scientific/educational correctness and how visuals support narration. Do not claim unrestricted coverage from five examples.

M4 — One-click automatic generation. Implement dashboard and durable jobs. Run auto mode from clean state to completed video without user input, and run script mode through same backend. Verify refresh, restart/resume, cancellation, failure display and download. Run real free-provider generation where available; distinguish credential-free baseline from local/cloud LLM integration. Explicitly record missing keys/models in NEEDS_MANAS.md, including exact commands to verify once supplied. No hidden manual per-video code or prerecorded clip substitutions.

M5 — Delivery and deployment readiness. Run all tests, package source and evidence, document Windows setup/run and Ubuntu CPU deployment. Test actual platforms available, clearly label Windows/GPU/server tests not run. Benchmark preview and full render CPU time, peak RAM if measurable, disk and provider usage. No posting integration.

## 10. Acceptance tests and visual quality gates
Technical checks for every completed job:
- ffprobe confirms playable H.264 MP4, yuv420p, 1080×1920 final resolution, 30 fps, requested duration 30–40 seconds (allow practical frame/audio rounding; document threshold), AAC audio if enabled.
- Decode entire file without errors; no missing frames, unexpected black frames, frozen motion outside planned holds, clipped/out-of-bounds captions, missing glyphs, visible placeholders or debug overlays. Intentional static holds not mistaken for failure.
- Check luminance/blackness, frame similarity/motion, A/V duration, audio peak and silence intervals; flag suspicious results for inspection. Validate all intermediate streams and final output, not extension alone.
- Captions in configurable portrait safe area (conservative initial margins; verify actual output), readable font/contrast/size, not excessive lines; timing corresponds to spoken content or meaningful reading time.
- Per-beat review: action clearly represents claim, object visibility, continuity, label correctness, scientific accuracy and factual sources. Review representative frames and actual playback/sequence where possible; report what was visually inspected. Automated pixel checks cannot establish artistic quality or truth.
- Audio intelligible, background music below narration, no hard clipping, captions aligned. Narration-free mode explains concept using dynamic visuals and text.
- Quality rubric per sample 0–2 points each: conceptual clarity, visual relevance, style consistency, motion/composition, text/audio coherence. Target ≥8/10 with no zero; record rationale and evidence, and don't exaggerate subjective scores. Owner's eventual visual approval separate from engineering pass.

Required tests: schema validation including malformed output; provider timeout/quota/missing credentials; code/path injection rejection; style resolution/renderer routing; job state transitions; cancellation/resume/idempotence; asset provenance; timing/captions; cache invalidation; ffprobe QC rejection of broken artifacts; UI/API integration including real MP4 download. Unit mocks permitted for failure branches only, never for end-to-end evidence. Test fresh installation where environment permits. Keep a single test command and explicit integration/slow target.

## 11. Evidence and handoff protocol
Maintain README (setup, run, known limitations), DECISIONS (architecture and changes), PROGRESS (milestone checklist with command, exit status, artifact path and commit), NEEDS_MANAS (only true external blockers with exact commands and expected output), QA_REPORT (per-video evidence and defects). Commit completed units locally; no remote push unless explicitly authorised. If owner later gives a repo, honour their branch/push constraints. Never commit secrets/media caches.

For each real generation retain request JSON, script, sources, validated scene plan, style manifest, job stage logs, ffprobe JSON, contact sheet and MP4. Provide a manifest of deliverables with sizes/hashes. Include sample generated (not manually assembled) episodes, style comparison previews, actual measured timings and test results; separate full resolution from previews and mocks from real. Package source with dependency lock files and README; exclude environment-specific binaries and weights unless licence and delivery explicitly permit. Provide owner access to representative MP4s and source archive, not only remote paths.

Definition of done: both automatic and supplied-script paths produce real, validated, original educational MP4s using the same engine; four actual styles and two audio modes function; diverse held-out educational examples pass; owner can run documented local commands/dashboard and download results without manual editing. If any criterion cannot be verified, report partial status accurately and give exact blocker. Do not treat a single hand-coded demo as a generalised pipeline.

Start now with M0. Build first, then show evidence. Defer optional framework expansion, server/public deployment, publishing and analytics until core video generation is proven.
