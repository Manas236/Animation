"""Optional integration run with Chromium, Kokoro and a fresh STUDIO_OUTPUT."""

import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

from engine.jobs import qc


def main():
    root = Path(os.environ["STUDIO_OUTPUT"])
    url = "http://127.0.0.1:18767"
    p = subprocess.Popen([sys.executable, "-m", "engine", "serve", "--port", "18767"])
    try:
        for i in range(80):
            try:
                with urllib.request.urlopen(url + "/episodes", timeout=1) as src:
                    assert len(json.load(src)) == 3
                    break
            except OSError:
                time.sleep(0.12)
        with sync_playwright() as pw:
            browser = pw.chromium.launch(
                executable_path=os.getenv("CHROMIUM_PATH")
                or shutil.which("chromium")
                or None
            )
            page = browser.new_page()
            page.goto(url)
            page.locator("#examples").select_option(label="The Quiet Bet")
            script = json.loads(page.locator("#episode").input_value())
            assert script["title"] == "The Quiet Bet"
            page.locator("#episode").fill("{}")
            page.locator("#animate").click()
            page.locator("#episodeError").get_by_text(
                "An episode needs", exact=False
            ).wait_for(timeout=5000)
            page.locator("#episodeFile").set_input_files("episodes/quiet-bet.json")
            page.wait_for_function(
                "document.querySelector('#episode').value.includes('The Quiet Bet')"
            )
            with page.expect_download() as result:
                page.locator("#saveEpisode").click()
            assert json.loads(result.value.path().read_text()) == script
            page.locator("#animate").click()
            row = page.locator("article").first
            row.wait_for()
            job = root / row.get_attribute("id")
            row.get_by_text("Download MP4").wait_for(timeout=150000)
            with page.expect_download() as result:
                row.get_by_text("Download MP4").click()
            n = sum(c["frames"] for c in json.loads((job / "cues.json").read_text()))
            qc(result.value.path(), n, 360, True)
            browser.close()
            print(
                "PASS",
                job,
                n,
                "frames, form validation, import, JSON export, worker and MP4 download",
            )
    finally:
        p.terminate()
        p.wait()


if __name__ == "__main__":
    main()
