# External verification

The offline catalogue, script path, dashboard and sample downloads work without credentials. The following items require an environment or judgement outside the tested Linux CPU build.

- **Your Windows 11 / RTX 3050 laptop**. From the repository root run scripts/setup.ps1, then .\.venv\Scripts\python.exe -m engine generate --topic "compound interest" --preview. Expect a ready job and a playable MP4. GPU-specific performance is unmeasured; production uses CPU.
- **Gemini**. Only if you approve use of your account and its billing terms, set the three variables documented in README and repeat with --provider gemini. No credentials belong in Git. No Gemini calls were made here.
- **Creative review**. Keep the Next Fifteen is the new baseline for direct motivation. Check whether the switch from scrolling to training lands and whether the last fifteen-second prompt is clear on a phone. The Windows setup for this renderer is under Cartoon series in README.md.

Local Ollama structured generation and Piper LJSpeech have now run on CPU. Gemini live verification requires explicit account authorization. Windows/RTX verification and creative approval remain open.
