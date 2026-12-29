"""Upgrade an installed v22 or v23 copy, with a missing asset on the first attempt.

Run in a clone with both commits available. No external server, accounts or profiles.
"""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
from pathlib import Path
from shutil import which
import subprocess
from tempfile import TemporaryDirectory
from threading import Thread
from zipfile import ZipFile

from playwright.sync_api import expect, sync_playwright


ROOT=Path(__file__).resolve().parents[1]
RELEASES={'v22':'b7fb847','v23':'70674ac'}


class Site(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,directory=self.source,**kwargs)

    def do_GET(self):
        if self.fail and self.path=='/public/films/transfer.mp3':
            self.send_error(503)
            return
        try:
            super().do_GET()
        except (BrokenPipeError, ConnectionResetError):
            # Chromium cancels outstanding requests when one install asset fails.
            pass

    def end_headers(self):
        self.send_header('Cache-Control','no-store')
        super().end_headers()

    def log_message(self,*args):
        pass


def test(page,url,version):
    page.set_default_timeout(15000)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(url)
    page.wait_for_function('!!navigator.serviceWorker.controller')
    initial=page.evaluate('caches.keys()')
    assert initial==['ai-space-lake-'+version],initial
    if version=='v23':
        page.goto(url+'#study/carbon/p6')
        page.get_by_text('책갈피 꽂기',exact=True).click()
    page.goto(url+'#study/note')
    page.fill('#memo','창가에 남긴 개인 메모')
    page.goto(url+'#post/compose')
    page.fill('#message','나에게 보낸 엽서')
    page.click('#keep')
    page.wait_for_url(url+'#post/archive')
    page.click('#home')
    private=page.evaluate('({...localStorage})')
    assert '나에게 보낸 엽서' in private['ai-space.postcards.v1']
    assert private['ai-space.study.note']=='창가에 남긴 개인 메모'

    # A partial install must not take control or evict the old page.
    Site.fail=True
    Site.source=ROOT
    page.click('#refresh')
    expect(page.locator('#refreshStatus')).to_contain_text('실패',timeout=32000)
    assert initial[0] in page.evaluate('caches.keys()')
    page.context.set_offline(True)
    page.reload()
    expect(page.locator('#destinations a[href="#theater"]')).to_have_count(0)
    assert page.evaluate('({...localStorage})')==private

    # Retry using the previous release's refresh button.
    page.context.set_offline(False)
    with page.expect_navigation(wait_until='load',timeout=32000):
        Site.fail=False
        page.click('#refresh')
    page.wait_for_function('!!navigator.serviceWorker.controller')
    versions=page.evaluate('caches.keys()')
    assert len(versions)==1 and initial[0] not in versions,versions
    page.context.set_offline(True)
    page.reload()
    expect(page.locator('#destinations a[href="#desk"]')).to_have_count(1)
    expect(page.locator('#destinations a[href="#theater"]')).to_have_count(1)
    if version=='v23':
        page.goto(url+'#study')
        expect(page.locator('.resume-reading')).to_have_attribute('href','#study/carbon/p6')
    page.goto(url+'#study/note')
    expect(page.locator('#memo')).to_have_value(private['ai-space.study.note'])
    page.goto(url+'#post/archive')
    expect(page.locator('#collection canvas')).to_have_count(1)
    assert page.evaluate('readCards()[0].text')=='나에게 보낸 엽서'
    page.goto(url+'#desk')
    page.locator('.desk input').fill('창가에 남긴 개인 메모')
    expect(page.locator('.list-count')).to_contain_text('0건')
    page.goto(url+'#score')
    page.locator('.score .primary').click()
    page.wait_for_function('!synthMode && !player.paused && player.currentTime>0')
    page.locator('.score .primary').click()
    page.goto(url+'#theater/transfer')
    page.locator('.film-controls .primary').click()
    page.wait_for_function("document.querySelector('.film-time input').valueAsNumber>1")
    expect(page.locator('.film-notice')).to_have_text('')
    assert not errors,errors
    print(initial[0],'→',versions[0],'· incomplete release, offline retry, private data and music passed')


def check_release(pw,version,commit):
    with TemporaryDirectory() as tmp:
        release=subprocess.check_output(
            ['git','archive','--format=zip',commit,'index.html','sw.js','manifest.webmanifest','public','astel'],
            cwd=ROOT)
        with ZipFile(BytesIO(release)) as packaged:
            packaged.extractall(tmp)
        Site.source=tmp
        Site.fail=False
        with ThreadingHTTPServer(('127.0.0.1',0),Site) as server:
            Thread(target=server.serve_forever,daemon=True).start()
            browser=pw.chromium.launch(executable_path=which('chromium'))
            try:
                test(browser.new_page(viewport=dict(width=360,height=720),has_touch=True),
                     f'http://127.0.0.1:{server.server_port}/',version)
            finally:
                browser.close()
                server.shutdown()


if __name__=='__main__':
    with sync_playwright() as pw:
        for version,commit in RELEASES.items():
            check_release(pw,version,commit)
