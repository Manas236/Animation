# Animated Education Studio

## Cartoon series and motivational Shorts

The **Cartoon series** panel opens with [Keep the Next Fifteen](episodes/next-fifteen.json), a short gym montage with direct narration. [The Little Brass Bell](episodes/brass-bell.json) demonstrates dialogue and silent reaction shots. [The Quiet Bet](episodes/quiet-bet.json) is an eight-second test.

The cartoon renderer uses a local Kokoro model, Skia and FFmpeg. It requires no paid service, cloud key, Blender or GPU. The older educational modes below still use their original dependencies. Hardware, storage and electricity are your own. After setup, the cartoon path makes no network requests. It never posts a video.

### Windows setup

Use 64-bit Python 3.12 and add FFmpeg and ffprobe with libx264 and AAC to PATH. In PowerShell at the repository root, run the following once.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r series/requirements.txt
.\.venv\Scripts\python.exe -m scripts.install_kokoro "$HOME/studio-voices"
```

For each session, start the local dashboard with these commands.

```powershell
$env:KOKORO_DIR = "$HOME/studio-voices"
.\.venv\Scripts\python.exe -m engine serve
```

Open http://127.0.0.1:8765 and scroll to **Cartoon series**. Pick a template or open an episode JSON file. Edit the shot list and save your changes with **Save episode JSON** before switching templates. Click **Render cartoon** to check a preview. Clear the preview checkbox and render again for 1080 × 1920. Each job has its own directory. Download the MP4 from Render jobs.

### Linux and batch rendering

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r series/requirements.txt
export KOKORO_DIR="$HOME/studio-voices"
python -m scripts.install_kokoro "$KOKORO_DIR"
python -m engine episode --check episodes/next-fifteen.json
python -m engine episode --preview episodes/quiet-bet.json episodes/next-fifteen.json
python -m engine episode episodes/next-fifteen.json
```

The installer checks file sizes and SHA-256 for the two [Kokoro release files](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0) before use. Keep the model directory outside Git. Check the [model card](https://huggingface.co/hexgrad/Kokoro-82M) and installed font terms for your use. Set MARKET_FONT to a local bold TrueType font to match your preferred captions. The delivered samples used Poppins Bold. The default looks for DejaVu Sans Bold. Setting KOKORO_DIR also opts the education renderer into neural narration. Unset it to use the existing Piper or Flite selection.

A prepared episode defines the words, shot order, character actions and sounds. The renderer synthesizes the takes, measures each line, animates mouth opening from speech volume and approximates phrase timing. It then scores, mixes, encodes and checks the output. Find video.mp4, script.txt, episode.json, cues.json, timings.json, quality.json, ffprobe.json and sheet.jpg in the printed directory. A stopped cartoon job starts again on Resume. Each input in a batch becomes a new job. The first failure stops the batch.

See the [shot guide](series/README.md) to write an episode. This format still needs a writer and a shot list. A new setting or an action outside the library requires drawing code. For older GitHub samples, sign in and open a successful [workflow run](https://github.com/Manas236/Animation/actions/workflows/render-samples.yml) if an artifact link returns 404. Local exports do not depend on Actions.

## Educational modes

Generate an original 30, 35 or 40 second portrait educational MP4 locally. Start chooses a concept from the offline catalogue. Topic selects a supported lesson. Script preserves your wording and plans six to nine animated beats. Download the finished file from the dashboard or use the CLI. No account or GPU is required for the default engine.

## Install

Use Python 3.11+, Blender with Cycles CPU support, FFmpeg and ffprobe with libx264, AAC and the **flite** speech filter, and DejaVu Sans or Arial. Tested versions are Python 3.12.14, Blender 4.3.2, FFmpeg 7.1.5 and Pillow 13.0.0. Node and Chromium are only needed for optional browser testing. Reserve 1 GB of working space in addition to installed applications. No model downloads for the baseline.

**Windows PowerShell**. Install Python and Blender from their official distributions. Add the folder containing blender.exe to PATH. Install a full FFmpeg build from a distributor linked at ffmpeg.org/download.html and add its bin directory to PATH. Reopen PowerShell, clone the repository, then run these commands from its root.

```powershell
.\scripts\setup.ps1
.\.venv\Scripts\python.exe -m engine serve
```

**Ubuntu 24.04**. The setup script installs system packages with apt, builds a private Python environment and runs diagnostics. On Linux distributions with suitable tools already installed, create a venv, install requirements.txt and run the same diagnostic.

```bash
bash scripts/setup.sh
.venv/bin/python -m engine serve
```

Open **http://127.0.0.1:8765**. Start defaults to a full-quality narrated clay episode. Advanced settings include preview resolution, music and planner. A render survives a closed tab or dashboard server restart. Resume a stopped worker from the job list. Cancel takes effect at the next stage or scene boundary. Optional model adapters read environment variables from the launching shell. The example env file documents names and contains placeholders.

## CLI

Activate the venv or replace python with the venv executable.

```bash
python -m engine doctor
python -m engine generate --auto --preview
python -m engine generate --topic "compound interest" --style lowpoly_3d
python -m engine generate --script examples/scripts/decision.txt --style flat_2d --no-voice --music
python -m engine resume JOB_ID
python -m engine.styles_demo
python -m unittest discover -s tests
```

The output directory printed at startup contains video.mp4, sheet.jpg, timestamps, request, preserved script, storyboard, source records, assets, checkpoints and stream validation. Set STUDIO_OUTPUT to move it. STUDIO_THREADS sets encoder threads (1–8). Full and preview use the same renderer at 1080×1920 and 360×640, both 30 fps.

## Coverage and authoring

The baseline includes ice density, orbits, compound interest, DNS and relay transport. New scripts can use structural diagrams for branching decisions, accumulating layers and staged transfer. Start with a short script of six sentences. Unsupported plans or excessive reading time produce an error. Script words are preserved across captions; factual claims in supplied text need review. Matching keywords can select a diagram that only partially explains a passage. Review the MP4 before use.

The scene contract lives in engine/plan.py. Each beat names its caption, title, labels and an allowlisted action. Styles share the semantic plan. Clay and low-poly use original transparent Cycles model views on a 2D stage. Paper uses offset cut shapes and flat style uses geometric diagrams. To extend the baseline, add sourced catalogue material or a reviewed renderer operation in engine/extensions.py and a corresponding allowed action. Jobs cannot load plugins by arbitrary path. Audio uses the local Flite SLT voice. Captions align to measured utterances, and an optional original two-note bed plays under narration.

Ollama uses a running loopback service with OLLAMA_MODEL. Gemini additionally requires GEMINI_MODEL, GEMINI_API_KEY and STUDIO_ALLOW_CLOUD=yes. Cloud makes at most one request per job and may incur charges under the configured account. Leave cloud disabled unless the operator approves that use. No automatic cloud fallback. English is the implemented language.

## Verification and handoff

Run the slow integration targets as modules from the project root with a fresh STUDIO_OUTPUT for each run.

```bash
python -m tests.api_run
python -m scripts.holdouts
python -m pip install playwright
python -m playwright install chromium
python -m tests.browser_run
```

CHROMIUM_PATH may point to an installed Chromium binary. API and browser tests use loopback ports 18766 and 18765. Keep the production interface on loopback. Deploying a public service requires separate authentication and job quotas.

See [PROGRESS.md](PROGRESS.md), [QA_REPORT.md](QA_REPORT.md), [DECISIONS.md](DECISIONS.md), [NEEDS_MANAS.md](NEEDS_MANAS.md) and the [development specification](docs/DEVELOPMENT_SPEC.md).

The optional custom scene DSL supports normalized object placement, bounded shapes, labels, layers, camera zoom, translation, rotation, scale, opacity, highlighting and paths. See engine/scene_dsl.py and engine/director.py. STUDIO_WORKERS defaults to two concurrent rendering jobs; additional workers wait for a slot. Worker death is detected by the dashboard and orphaned jobs can resume. Run python -m tests.checkpoints_run to exercise worker termination and checkpoint integrity.

## Download generated samples

[Download the verified sample archive](https://github.com/Manas236/Animation/actions/runs/46164389596/artifacts/15271330556). Includes the narrated full-resolution ice episode, four style previews, five evaluation episodes, one seeded Auto episode, source and per-job validation evidence. GitHub may require sign-in. After the artifact expires, run the Render delivery samples workflow manually to create a fresh archive.

## Native 3D and local narration

Choose **Balanced native 3D** in Production settings or pass `--profile balanced` to generate. Quality uses additional Cycles samples. Fast remains the lightweight default. Each native beat renders an animated physical set; captions are composited onto the final portrait frames. Native frames use 8 poses/s for clay and paper and 15 for other styles within the 30 fps MP4. CPU is the default. Advanced users can set STUDIO_BLENDER_DEVICE to OPTIX, CUDA, HIP, METAL or ONEAPI. See the actual backend and render result in the scene log. No RTX measurements are available.

Install the optional offline neural voice into your current environment:

```bash
python -m pip install piper-tts==1.8.0
python -m scripts.install_voice ~/studio-voices
export PIPER_MODEL=~/studio-voices/ljspeech.onnx
python -m engine generate --topic orbit --preview --music
```

On PowerShell use `python -m scripts.install_voice "$env:USERPROFILE/studio-voices"` and `$env:PIPER_MODEL="$env:USERPROFILE/studio-voices/ljspeech.onnx"`. PIPER_BIN can point to the installed piper executable. A configured model must have its adjacent .onnx.json file. With no model configured Flite remains available; FLITE_VOICE can select slt, rms, awb, kal or kal16. Neural voice startup and approximately 109 MiB of weights increase local requirements. Piper is a separate GPL-3.0 executable. The LJSpeech voice card identifies public-domain training data. The downloader verifies both voice files by SHA-256. See [voice terms and provenance](https://huggingface.co/rhasspy/piper-voices/blob/main/en/en_US/ljspeech/high/MODEL_CARD).

For a completed job, `python -m engine regenerate JOB_ID 3` redraws the third scene, validates existing checkpoints and composes another verified MP4. Existing output stays playable until replacement succeeds. Open director-review.json, native-N.json, framing-N.json, timeline.json, quality.json and the per-scene logs for evidence. Frame checks cover actor centres at three poses, so partial occlusion or an unhelpful angle can still require review.
