"""Slow target. Real Chromium, workers, cancel/resume, restart, and MP4 download."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import urllib.request
from playwright.sync_api import sync_playwright
from engine.jobs import qc

def main():
    url='http://127.0.0.1:18765'
    def server():
        proc=subprocess.Popen([sys.executable,'-m','engine','serve','--port','18765'])
        for _ in range(50):
            try:
                urllib.request.urlopen(url,timeout=1).close()
                return proc
            except OSError: time.sleep(.1)
        raise RuntimeError('Server did not start')
    proc=server()
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH') or shutil.which('chromium') or None,args=['--no-sandbox'])
            page=browser.new_page()
            page.goto(url)
            page.locator('summary').click()
            page.locator('#preview').check()
            page.locator('#start').click()
            page.locator('article').first.wait_for()
            job=page.locator('article').first.get_attribute('id')
            row=page.locator('[id="'+job+'"]')
            row.get_by_role('button',name='Cancel').click()
            row.get_by_text('cancelled',exact=True).wait_for(timeout=120000)
            row.get_by_role('button',name='Resume').click()
            proc.terminate();proc.wait()
            proc=server()
            page.reload()
            row.get_by_text('Download MP4').wait_for(timeout=240000)
            with page.expect_download() as result: row.get_by_text('Download MP4').click()
            qc(result.value.path(),1050,360,True)
            page.locator('#mode').select_option('script')
            page.locator('#input').fill(Path('examples/scripts/decision.txt').read_text())
            page.locator('summary').click()
            page.locator('#preview').check()
            page.locator('#voice').uncheck()
            page.locator('#music').check()
            page.locator('#style').select_option('flat_2d')
            page.locator('#start').click()
            page.wait_for_function('document.querySelectorAll("article").length>=2')
            second=page.locator('article').first
            second.get_by_text('Download MP4').wait_for(timeout=120000)
            with page.expect_download() as result: second.get_by_text('Download MP4').click()
            qc(result.value.path(),1050,360,True)
            page.locator('#input').fill('Unsupported abstract subject.')
            page.locator('#start').click()
            page.get_by_text('failed',exact=True).first.wait_for(timeout=30000)
            print('PASS auto, cancel, resume, server restart, refresh, script with music, download, failure display')
    finally:
        proc.terminate();proc.wait()

if __name__=='__main__': main()
