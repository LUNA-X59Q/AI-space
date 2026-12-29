"""Offline UI, radio and history tests. Usage: python3 tests/atelier.py http://127.0.0.1:3000/"""
from shutil import which
import sys

from playwright.sync_api import expect, sync_playwright


def check(page, url):
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.set_default_timeout(8000)
    page.goto(url)
    page.wait_for_function('!!navigator.serviceWorker.controller', timeout=60000)
    page.context.set_offline(True)
    page.reload()
    expect(page.locator('#destinations a[href="#desk"]')).to_have_count(1)

    def step(route):
        page.wait_for_url(url+'#'+route)
        page.wait_for_function('activeEntry === history.state.lakeEntry')
        assert not errors, (route, errors)

    def follow(route):
        page.locator(f'a[href="#{route}"]:visible').first.click()
        step(route)

    def back(route):
        page.click('#returnMap')
        step(route)

    def visit(route):
        page.goto(url+'#'+route)
        step(route)

    # The desk searches across categories. Back retains both term and position.
    page.click('#more')
    follow('desk')
    field = page.locator('.desk input')
    field.fill('아스텔 오르비스')
    follow('research/orbis_phase')
    back('desk')
    expect(field).to_have_value('아스텔 오르비스')
    field.fill('')
    page.get_by_role('button', name='다음 질문', exact=True).click()
    assert page.locator('.question').count() > 2
    assert not page.locator('.desk [href="#research/orbis_phase"]').count()
    page.get_by_role('button', name='쪽지', exact=True).click()
    follow('desk/one-line')
    follow('research/wallet')
    manuscript=page.locator('.wallet-page')
    expect(manuscript).to_contain_text('가족사진')
    expect(manuscript.locator('mark')).to_have_count(2)
    page.get_by_role('button',name='하나',exact=True).click()
    expect(manuscript).to_contain_text('명함')
    page.locator('.wallet-nav button').last.click()
    expect(manuscript).to_contain_text('쪽지')
    expect(manuscript.locator('mark')).to_have_count(0)
    back('desk/one-line')
    follow('desk/folded-summers')
    expect(page.locator('.desk [href="#study/carbon"]')).to_have_count(1)
    follow('desk/two-stubs')
    follow('study/carbon/p6')
    para = page.locator('.numbered [aria-pressed=true]')
    expect(para).to_have_text('06')
    assert page.locator('#room').evaluate('el=>el.scrollTop')>0
    assert page.locator('#returnMap').bounding_box()['y']>=0
    assert para.bounding_box()['y']>=page.locator('.room-head').bounding_box()['height']
    page.get_by_text('책갈피 꽂기',exact=True).click()
    assert page.evaluate('localStorage.getItem(bookKey)')=='study/carbon/p6'
    back('desk/two-stubs')
    page.go_forward()
    step('study/carbon/p6')
    expect(para).to_have_text('06')
    page.set_viewport_size(dict(width=320,height=640))
    visit('study')
    page.reload()
    page.add_style_tag(content='#room article p{font-size:20px!important}')
    follow('study/carbon/p6')
    expect(para).to_have_text('06')
    page.get_by_text('책갈피 빼기',exact=True).click()
    assert not page.evaluate('localStorage.getItem(bookKey)')
    page.reload()

    visit('relay')
    follow('relay/ink')
    page.get_by_text('비교하기', exact=True).click()
    page.get_by_text('5장', exact=True).click()
    expect(page.locator('.parallel-text article')).to_have_count(2)
    expect(page.locator('.detected')).to_have_count(1)
    page.locator('.story details summary').last.click()
    assert page.locator('.story .given').last.inner_text().strip() == page.evaluate(
        'archiveData.stories.paper[3].split("\\n\\n").at(-1)')
    follow('research/relay')
    back('relay/ink')
    expect(page.locator('.scene-picker button[aria-pressed=true]')).to_have_text('5장')
    expect(page.locator('.story details[open]')).to_have_count(1)

    visit('research/mercury_check')
    out = page.locator('.reading-out')
    expect(out).to_contain_text('+17.801″')
    page.get_by_text('원일점', exact=True).first.click()
    expect(out).to_contain_text('-7.565″')
    page.locator('.discrete input').fill('0')
    expect(out).to_contain_text('0.000″')
    follow('sky/solar')
    back('research/mercury_check')
    expect(page.locator('.discrete input')).to_have_value('0')
    visit('research/afterglow')
    expect(out).to_contain_text('0.050')
    expect(out).to_contain_text('0.199')
    page.get_by_text('시간 흘려보기',exact=True).click()
    page.wait_for_function("document.querySelector('.discrete input').valueAsNumber<240")
    page.locator('.phases button').click()
    page.get_by_text('0.528',exact=True).first.click()
    page.locator('.discrete input').fill('240')
    expect(out).to_contain_text('0.803')
    visit('sky/compare')
    expect(out).to_contain_text('985.89')
    page.get_by_text('같은 쪽에서 출발', exact=True).click()
    expect(out).to_contain_text('1322.90')
    page.locator('.discrete input').fill('0')
    expect(out).to_contain_text('같은 거리')
    follow('research/yeoul')
    expect(page.locator('.results')).to_contain_text('1166.092')
    back('sky/compare')
    expect(page.locator('.discrete input')).to_have_value('0')

    visit('research/orbis_sweep')
    expect(out).to_contain_text('238°')
    page.get_by_text('43°–88°', exact=True).click()
    expect(out).to_contain_text('63°')
    page.get_by_text('208°–253°', exact=True).click()
    expect(out).to_contain_text('233°')
    follow('score')
    expect(page.locator('.score details button')).to_have_count(24)
    page.locator('.score input').fill('48')
    expect(out).to_contain_text('238°')
    page.locator('.score .primary').click()
    page.wait_for_function('songIndex===3 && !synthMode && !player.paused && player.currentTime>48 && player.readyState>=2')
    assert abs(page.evaluate('player.duration')-76.8)<.1
    page.locator('.score .primary').click()
    page.wait_for_function('player.paused')
    page.locator('.score .buttons button').first.click()
    expect(out).to_contain_text('223°')
    page.locator('.score input').fill('76.3')
    page.locator('.score .primary').click()
    page.wait_for_function('!synthMode && !player.paused && player.currentTime<5')
    back('research/orbis_sweep')
    expect(out).to_contain_text('233°')
    page.click('#radio')
    step('radio')
    expect(page.locator('#playlist button')).to_have_count(4)
    expect(page.locator('#track')).to_have_text('두 봉우리')
    assert page.evaluate('!player.paused && !synthMode')
    page.click('#next')
    expect(page.locator('#track')).to_have_text('Moonlit Lake')
    page.click('#prev')
    expect(page.locator('#track')).to_have_text('두 봉우리')
    page.wait_for_function('player.readyState>=2 && !synthMode && !player.paused')
    page.click('#play')
    follow('score')
    back('radio')
    for request,status,length in [('0-63',206,64),('-10',206,10),('99999999-',416,0)]:
        response=page.evaluate("""async range=>{
          const r=await fetch('public/music/two-peaks.mp3',{headers:{Range:'bytes='+range}})
          return [r.status,(await r.arrayBuffer()).byteLength]
        }""",request)
        assert response==[status,length],(request,response)

    # Visit every public deep link in the installed cache. Include tooltips,
    # long names and sticky columns while keeping the outer room on-screen.
    for width in (320, 1024):
        page.set_viewport_size(dict(width=width,height=640))
        invalid = page.evaluate("""()=>{
          const problems=[]
          for(const key of [...Object.keys(rooms),...Object.keys(archiveData.catalog)]){
            openRoute('#'+key)
            const pane=document.querySelector('#room')
            if(pane.hidden||!document.querySelector('#roomBody').childElementCount||
                pane.scrollWidth>pane.clientWidth+1)problems.push([key,pane.scrollWidth,pane.clientWidth])
          }
          return problems
        }""")
        assert not invalid,(width,invalid)

    # Only this throwaway, offline browser profile loses the recording.
    # A synthesized first beat must still advance and seek on the same score.
    page.set_viewport_size(dict(width=360,height=680))
    visit('score')
    page.evaluate("""async ()=>{
      const cache=await caches.open((await caches.keys()).find(k=>k.startsWith('ai-space-lake-')))
      await cache.put('public/music/two-peaks.mp3',new Response('invalid',{headers:{'Content-Type':'audio/mpeg'}}))
    }""")
    page.reload()
    page.locator('.score input').fill('48')
    page.locator('.score .primary').click()
    page.wait_for_function('synthMode && playing && scoreTime()>48.2')
    expect(out).to_contain_text('238°')
    page.locator('.score .buttons button').first.click()
    expect(out).to_contain_text('223°')
    page.locator('.score .primary').click()
    expect(out).to_contain_text('223°')
    page.locator('.score .primary').click()
    page.wait_for_function('synthMode && playing && scoreTime()>=44.8 && scoreTime()<48')
    page.click('#radio')
    step('radio')
    page.locator('#seek').fill('20')
    page.wait_for_function('synthMode && scoreTime()>=19.2 && scoreTime()<22.4')
    page.click('#prev')
    page.wait_for_function('!synthMode && !player.paused && player.readyState>=2')
    assert not errors,errors


if __name__=='__main__':
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=which('chromium'))
        page=browser.new_page(viewport=dict(width=360,height=680),has_touch=True,reduced_motion='reduce')
        check(page,sys.argv[1])
        browser.close()
        print('Offline studio, reading, science, music and archive checks passed.')
