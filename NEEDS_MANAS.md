# External verification

The offline catalogue, script path, dashboard and sample downloads work without credentials. The following items require an environment or judgement outside the tested Linux CPU build.

- **Your Windows 11 / RTX 3050 laptop**. From the repository root run scripts/setup.ps1, then .\.venv\Scripts\python.exe -m engine generate --topic "compound interest" --preview. Expect a ready job and a playable MP4. GPU-specific performance is unmeasured; production uses CPU.
- **Ubuntu 24.04 host**. Run bash scripts/setup.sh and .venv/bin/python -m engine doctor. Expect the 90-frame native Blender and composited smoke movies. Linux testing here used Debian 13.
- **Local LLM**. Ollama and model weights were absent in the test machine; an attempted registry fetch timed out. With Ollama running locally, use ollama list, set OLLAMA_MODEL to an installed instruction model with JSON support, then run python -m engine generate --topic "What is a binary search tree?" --provider ollama --preview. Expect a validated storyboard and a ready video, or an explicit validation error. Provider failures are unit-tested; live model output remains unverified.
- **Gemini**. Only if you approve use of your account and its billing terms, set the three variables documented in README and repeat with --provider gemini. No credentials belong in Git. No Gemini calls were made here.
- **Creative acceptance**. Watch the full narrated ice video with sound and compare the four style previews. Naturalness of the Flite voice, pacing and whether these diagram-based visuals meet your publishing standard require your judgement.
