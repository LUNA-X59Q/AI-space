"""Offline UI regressions: python tests/observatory.py http://localhost:3000/"""
import sys
from shutil import which
from playwright.sync_api import sync_playwright


def check(page, url):
    errors = []
    page.on('pageerror', lambda error: errors.append(error))
    page.set_default_timeout(6000)
    page.goto(url + '#sky')
    page.wait_for_function('!!navigator.serviceWorker.controller', timeout=30000)
    page.context.set_offline(True)
    page.reload()
    page.wait_for_selector('.star-map')
    page.locator('.observatory input').fill('222')
    for key in ('lumen','vela','lacuna','nives','orbis','laws','solar'):
        page.click(f'.astro-row[href="#sky/{key}"]')
        if key == 'lacuna':
            assert '15.36' in page.inner_text('.journal')
            page.click('text=시야 24°')
            assert '103.09' in page.inner_text('.journal')
        if key == 'laws':
            page.click('text=p = 2.5')
            assert '0.3625' in page.inner_text('#room')
        if key == 'solar':
            page.wait_for_selector('#inkOrbit')
        if key == 'orbis':
            assert '1060.3' in page.inner_text('.results')
        assert page.eval_on_selector('#room','e=>e.scrollWidth<=e.clientWidth'), key
        assert page.locator('#room a[href="#sky"]').count() == 0
        page.click('#returnMap')
        page.wait_for_selector('.astro-heading')
        assert page.locator('.observatory input').input_value() == '222'
    page.click('a[href="#research/observatory"]')
    page.wait_for_selector('.results')
    assert not errors, errors


if __name__ == '__main__':
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=which('chromium'))
        for width in (320, 1024):
            check(browser.new_page(viewport=dict(width=width,height=670)), sys.argv[1])
        browser.close()
        print('Observatory checks passed offline')
