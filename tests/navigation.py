"""Run with Python Playwright + Chromium: python tests/navigation.py http://localhost:3000/"""
from shutil import which
import sys
from playwright.sync_api import sync_playwright


def check(page, url):
    errors = []
    page.on('pageerror', lambda error: errors.append(error))
    page.set_default_timeout(5000)
    page.goto(url)
    page.wait_for_function('!!navigator.serviceWorker.controller', timeout=30000)
    page.context.set_offline(True)
    page.reload()

    def at(route):
        page.wait_for_url(url + '#' + route)
        page.wait_for_function('route => location.hash === "#" + route && activeEntry === history.state.lakeEntry', arg=route)

    def follow(route):
        page.locator(f'a[href="#{route}"]:visible').first.click()
        at(route)

    def back(route):
        page.click('#returnMap')
        at(route)

    page.click('#more')
    follow('garden')
    page.click('.idea-write summary')
    page.fill('.idea-write textarea', '이어 쓸 초안')
    follow('garden/long-night')
    follow('research/phase_spread')
    page.eval_on_selector('#room', 'room => room.scrollTop = 40')
    scroll = page.eval_on_selector('#room', 'room => room.scrollTop')
    assert scroll > 0
    follow('research/fireflies')
    back('research/phase_spread')
    assert page.eval_on_selector('#room', 'room => room.scrollTop') == scroll
    page.go_back()
    at('garden/long-night')
    page.go_forward()
    at('research/phase_spread')
    back('garden/long-night')
    back('garden')
    assert page.locator('.idea-write textarea').is_visible()
    assert page.input_value('.idea-write textarea') == '이어 쓸 초안'
    back('more')
    follow('journal')
    page.locator('.work-log summary span',has_text='아이디어 정원에서 첫 실험을 마치다').click()
    follow('garden/long-night')
    page.keyboard.press('Escape')
    at('journal')
    assert page.locator('details[open]').count() == 1
    back('more')
    follow('post')
    page.click('#compose')
    page.click('#archive')
    back('post/compose')
    assert page.locator('#message').is_visible()
    back('post')
    page.locator('#letters button').first.click()
    letter = page.url.split('#')[1]
    page.click('#letters article a')
    back(letter)
    back('post')
    page.click('#radio')
    page.go_back()
    at('post')
    assert not errors, errors

    direct = page.context.new_page()
    direct.goto(url + '#research/phase_spread')
    direct.click('#returnMap')
    direct.wait_for_url(url + '#research')
    direct.click('#returnMap')
    direct.wait_for_selector('#destinations a')


if __name__ == '__main__':
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=which('chromium'))
        check(browser.new_context(viewport={'width': 360, 'height': 620}, has_touch=True).new_page(), sys.argv[1])
        browser.close()
        print('Navigation checks passed offline')
