# External verification

The offline catalogue, script path, dashboard and sample downloads work without credentials. The following items require an environment or judgement outside the tested Linux CPU build.

- **Your Windows 11 / RTX 3050 laptop**. From the repository root run scripts/setup.ps1, then .\.venv\Scripts\python.exe -m engine generate --topic "compound interest" --preview. Expect a ready job and a playable MP4. GPU-specific performance is unmeasured; production uses CPU.
- **Gemini**. Only if you approve use of your account and its billing terms, set the three variables documented in README and repeat with --provider gemini. No credentials belong in Git. No Gemini calls were made here.
- **Creative acceptance**. Watch the full narrated ice video with sound and compare the four style previews. Naturalness of the Flite voice, pacing and whether these diagram-based visuals meet your publishing standard require your judgement.

Local Ollama structured generation and Piper LJSpeech have now run on CPU. Gemini live verification requires explicit account authorization. Windows/RTX verification and creative approval remain open.
