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

## Final execution

Debian 13 / x86-64 CPU-only execution on an AMD EPYC 7763 host with nine logical CPUs exposed. Native Cycles used two threads. Doctor rendered a genuine camera sequence with 90 Blender frames at 160×240 and composed a three-second MP4. The separate smoke renders are 360×640. The orbit comparison holds the same content and camera layout across four 300-frame videos.

Frozen teaching engine 050cb31. Five new evaluation jobs covered computing, transport history, finance, genealogy and painting. The latter two scripts were supplied only after the freeze. Two additional script runs covered cell lineage and additive fabrication. No editing followed generation. Checked first-to-last frame sequences via six-frame contact sheets, validated all streams, decoded every completed file, and measured audio peak, pauses, blackness and motion. Delivery includes each job's own reports. Author scores below are subjective; independent listening and owner approval are open.

| Episode | Clarity | Visual relevance | Style | Motion/composition | Text/audio coherence | Observation |
|---|---:|---:|---:|---:|---:|---|
| Ice density, narrated full | 2 | 2 | 1 | 1 | 2 | Constant molecule count and changing spacing are legible. Flat surface/cube insert differs from the clay molecule shot. |
| DNS | 2 | 2 | 2 | 1 | 2 | Cache response and authority lookup take different paths. Root and TLD referrals are compressed. |
| Courier relay | 2 | 2 | 1 | 1 | 2 | Three labelled stations explain handoff. Paper shadows are restrained and silhouettes simple. |
| Compound interest | 2 | 2 | 1 | 1 | 2 | Increasing bar increments communicate reinvestment. The graph is qualitative. |
| Family tree | 2 | 2 | 2 | 1 | 2 | Tree expands to eight positions. Shared ancestors are described only in captions. |
| Paint layers | 2 | 2 | 1 | 1 | 2 | Cross section conveys application order. The accumulating stack stays in one camera framing. |
| Cell lineage | 2 | 2 | 2 | 1 | 2 | Equal rounds of division are explicit in the narration; the tree represents lineage, not physical cell division. |
| Printed layers | 2 | 2 | 1 | 1 | 2 | Layer sequence is clear; nozzle is a symbolic moving marker. |

### CPU benchmarks

Peak RSS is the Linux child-process high-water mark across the benchmark invocation. This is neither combined concurrent memory nor a GPU measurement. CPU seconds sum child user and system time. Jobs may overlap the independent holdout run.

| Job | Output | Wall seconds | CPU seconds | Peak child RSS MiB | MP4 bytes |
|---|---|---:|---:|---:|---:|
| 1b149cce56c042b78529207cd6befe7d | 1080×1920, 35 s | 48.43 | 73.98 | 213.1 | 982931 |
| 31688855987744cbb7edf3c9e0f64953 | 360×640, 35 s | 15.98 | 19.52 | 213.1 | 471870 |
| 9c8b472b1a234448984290d65dd2829b | 360×640, 35 s | 9.08 | 12.59 | 213.1 | 169633 |

Narrated full sample has 1,050 H.264 yuv420p frames, 30 fps, AAC mono, peak −1.8 dBFS and zero detected black intervals. Speech pauses are recorded in quality.json. Low-motion pose holds and static parts of diagrams can trigger the freeze detector. Closed-loop audio timing and engineering measurements do not establish naturalness of voice. The camera and poses are deliberately limited; these samples look like animated educational diagrams. The 3D styles use pre-rendered Blender views in the production compositor. No paid generation requests.


Supplemental voice-plus-music orbit job 5ce614e5f7ab4785962ebc26ea5ce7f9 passed at 40 seconds with peak −2.8 dBFS. Auto job a810e826530d48e98ab0ecf001d0b943 used a seeded 200-unit example at five percent.

## Verified Ubuntu delivery

GitHub Actions run [46164389596](https://github.com/Manas236/Animation/actions/runs/46164389596) passed at checkout 14660f56bb294be145601dd2a465d0fef7dd2fdf on the standard Ubuntu 24.04 runner. The workflow installed system packages, ran the unit suite, executed doctor and all four style comparisons, generated a full narrated ice video, five frozen-suite episodes and a seeded Auto preview, then packaged source, sample MP4s, contact sheets, technical evidence and SHA256SUMS. The Ubuntu run used distro Pillow. Windows/RTX and live model checks remain open.

[Verified sample package](https://github.com/Manas236/Animation/actions/runs/46164389596/artifacts/15271330556), 2,564,794 bytes. Archive SHA-256: f41c1c7e1d73ab1b32b654850b216580c338284a83766ee7b599caf95f9dfae7. GitHub reports expiration on 26 February 2027.

Pass 2 baseline 386027a. Fresh fast narrated ice preview took 18.47 s. Initial native preview completed at 360×640 and 35 s. Review exposed noise on the tabletop and a slab-like water surface. Added spatial filtering, water volume and edge walls. An initial voiced mix ended 0.27 s early; explicit resampling, sample trimming and final padding address that defect. A real Piper LJSpeech High orbit/music run completed at 40 s. Piper 1.8.0 synthesized the WAVs on CPU, each timed separately.

## 22 December 2026 · Cartoon Shorts on Linux CPU

Keep the Next Fifteen used 13 shots and one Kokoro voice. The production file decoded successfully with 718 H.264 frames at 30 fps, 1080 × 1920, 48 kHz AAC and duration 23.93 seconds. Audio peaked at −2.1 dBFS. The checks found no black intervals, holds over two seconds or silence over 1.5 seconds. Reviewed audio and sampled frames throughout the cut.

On this host, a prepared episode took 67.16 seconds from voice synthesis through quality checks. Voice took 11.95 seconds, animation and encoding 46.93 seconds, mixing and checks 8.28 seconds. This single observation excludes installation, writing, artwork and human review. Windows performance is unmeasured.

The 27-test suite includes a motion check for every registered shot with cartoon dependencies installed. The two-input CLI preview batch completed Keep the Next Fifteen and The Quiet Bet in separate job directories. Chromium exercised the dashboard, invalid data, JSON import and export, a real worker and a downloaded 249-frame preview. To repeat the browser check, install Playwright and Chromium, set KOKORO_DIR and a fresh STUDIO_OUTPUT, then run `python -m tests.episode_browser`.
