"""Exercise the films and the wake viewer on a clean offline installation.

Add --full after the base URL to watch the shorts from start to finish at 1×.
"""
from shutil import which
import sys
from playwright.sync_api import expect, sync_playwright


def check(page, url):
    errors=[]
    page.on('pageerror',lambda err:errors.append(str(err)))
    page.set_default_timeout(9000)
    # Observe the native media clock across full reloads in this isolated page.
    page.add_init_script("""(()=>{
      const play=HTMLMediaElement.prototype.play
      HTMLMediaElement.prototype.play=function(){
        if(this.src.includes('/films/'))window.filmTrack=this
        return play.call(this)
      }
    })()""")
    page.goto(url)
    page.wait_for_function('!!navigator.serviceWorker.controller',timeout=60000)
    page.context.set_offline(True)
    page.reload()

    def at(route):
        page.wait_for_url(url+'#'+route)
        page.wait_for_function('activeEntry===history.state.lakeEntry')
        assert not errors,errors

    def visit(route):
        page.goto(url+'#'+route)
        at(route)

    def follow(route):
        page.locator(f'a[href="#{route}"]:visible').first.tap()
        at(route)

    def button(label):
        return page.get_by_role('button',name=label,exact=True)

    def back(route):
        page.locator('#returnMap').tap()
        at(route)

    def fits(selector):
        return page.locator(selector).evaluate(
            'x=>x.scrollWidth<=x.clientWidth+1 && x.getBoundingClientRect().right<=innerWidth+1')

    page.locator('#more').tap()
    follow('theater')
    assert page.locator('.cinema-list a canvas').count()>=3
    page.set_viewport_size(dict(width=1200,height=740))
    posters=page.locator('.cinema-list a canvas')
    first=posters.nth(0).bounding_box()
    last=posters.nth(2).bounding_box()
    assert abs(first['x']-(1200-last['x']-last['width']))<3,(first,last)
    page.set_viewport_size(dict(width=360,height=724))
    follow('theater/transfer')
    expect(page.locator('.film-logline')).to_be_visible()
    seek=page.locator('.film-time input')
    line=page.locator('.film-captions [role="status"]')
    button('영화 재생').tap()
    page.wait_for_function('window.filmTrack && !filmTrack.paused && filmTrack.currentTime>0.9')
    expect(line).to_contain_text('매표소')
    expect(page.locator('.film-logline')).to_be_hidden()
    assert page.evaluate("!session || session.metadata.title==='막배' && session.playbackState==='playing'")
    button('영화 일시 정지').tap()
    assert page.evaluate('filmTrack.paused')
    assert page.evaluate("!session || session.playbackState==='paused'")
    button('다음 장면').tap()
    expect(seek).to_have_value('8')
    seek.fill('39')
    expect(line).to_contain_text('다녀왔어')
    expect(page.locator('.film-index span')).to_contain_text('손을 떼자')
    # Direct seeking persists across a research detour, including the transcript.
    page.locator('.film-script summary').tap()
    follow('research/wake')
    readout=page.locator('.wake .reading-out')
    expect(readout).to_contain_text('16.64°')
    button('7 m/s').tap()
    expect(readout).to_contain_text('14.46°')
    button('켈빈 선 19.47°').tap()
    expect(readout).to_contain_text('41.1%')
    page.locator('.wake .plain-fold summary').tap()
    diagram=page.locator('.wake>canvas')
    diagram.tap(position=dict(x=25,y=diagram.bounding_box()['height']*126/270))
    expect(readout).to_contain_text('0.00°')
    expect(button('각도 줄이기')).to_be_disabled()
    page.locator('.wake input').fill('30')
    expect(button('각도 늘리기')).to_be_disabled()
    button('3 m/s').tap()
    button('켈빈 선 19.47°').tap()
    expect(readout).to_contain_text('80.0%')
    follow('theater/underwater')
    expect(page.locator('.film-notice')).to_have_text('무성 영화')
    button('영화 재생').tap()
    page.wait_for_function("document.querySelector('.film-time input').valueAsNumber>0.8")
    expect(line).to_contain_text('등대지기')
    assert page.evaluate('filmTrack.paused')
    back('research/wake')
    expect(readout).to_contain_text('80.0%')
    expect(page.locator('.wake details[open]')).to_have_count(1)
    back('theater/transfer')
    expect(seek).to_have_value('39')
    expect(page.locator('.film-script[open]')).to_have_count(1)
    page.locator('.film-script button').last.tap()
    expect(seek).to_have_value('50.5')
    button('크게 보기').tap()
    for w,h in [(360,680),(640,320),(1024,640)]:
        page.set_viewport_size(dict(width=w,height=h))
        expect(page.locator('.film-dialog')).to_be_visible()
        assert fits('.film-dialog') and fits('.film-deck'),(w,h)
        box=page.locator('.film-controls').bounding_box()
        assert 0<=box['y'] and box['y']+box['height']<=h+1,(box,w,h)
    page.keyboard.press('Escape')
    expect(page.locator('.film-dialog')).to_be_hidden()
    at('theater/transfer')
    seek.fill('55.4')
    button('영화 재생').tap()
    expect(button('처음부터 재생')).to_be_visible()
    expect(seek).to_have_value('56')
    button('처음부터 재생').tap()
    page.wait_for_function('!filmTrack.paused && filmTrack.currentTime<3')
    page.click('#home')
    assert page.evaluate('filmTrack.paused && !filmTrack.hasAttribute("src")')
    assert page.evaluate("!session || session.metadata.album==='AI Space Radio'")

    # A radio that was already playing stays on. Sound is an explicit hand-off.
    page.set_viewport_size(dict(width=320,height=640))
    page.click('#play')
    page.wait_for_function('playing && !player.paused')
    page.click('#more')
    follow('theater')
    follow('theater/transfer')
    expect(page.locator('.film-notice')).to_contain_text('라디오')
    button('영화 재생').tap()
    page.wait_for_function("document.querySelector('.film-time input').valueAsNumber>0.4")
    assert page.evaluate('!player.paused && filmTrack.paused')
    button('영화 소리 켜기').tap()
    page.wait_for_function('player.paused && !filmTrack.paused && filmTrack.currentTime>0.4')
    assert page.evaluate("!session || session.metadata.title==='막배'")
    page.evaluate('playMusic()')
    page.wait_for_function('!player.paused && filmTrack.paused')
    assert page.evaluate("!session || session.metadata.album==='AI Space Radio'")
    button('영화 일시 정지').tap()
    assert fits('#room') and fits('.film-deck')
    visit('study/author/matson')
    follow('desk/hands')
    follow('theater/transfer')
    follow('study/carbon/p9')
    expect(page.locator('.numbered [aria-pressed=true]')).to_have_text('09')
    visit('theater/transfer/print')
    page.reload()
    expect(line).to_contain_text('다녀왔어')
    expect(seek).to_have_value('37.5')
    assert fits('#room')
    visit('theater/underwater/stripe')
    seek.fill('24')
    expect(line).to_contain_text('한 칸만')
    page.locator('.film-script summary').tap()
    assert fits('#room')
    follow('theater/vigil')
    expect(page.locator('.film-index')).to_contain_text('지척')
    # The reload above stopped the radio, so this film starts with sound enabled.
    expect(button('영화 소리 끄기')).to_be_visible()
    seek.fill('15.25')
    button('영화 재생').tap()
    page.wait_for_function("window.filmTrack && filmTrack.src.endsWith('/films/vigil.mp3') && filmTrack.currentTime>15.5")
    button('영화 일시 정지').tap()
    assert fits('#room')
    back('theater/underwater/stripe')
    expect(seek).to_have_value('24')
    # MP3 partial responses remain usable while offline.
    assert page.evaluate("""async()=>{
      const response=await fetch('public/films/transfer.mp3',{headers:{Range:'bytes=43-106'}})
      return response.status===206&&(await response.arrayBuffer()).byteLength===64
    }""")
    assert not errors,errors


def continuous(page,url):
    """Compare the actual projected subtitles and frames with the published scripts."""
    errors=[]
    page.on('pageerror',lambda err:errors.append(str(err)))
    page.set_viewport_size(dict(width=390,height=844))
    page.locator('#home').tap()
    if page.evaluate('playing'):
        page.locator('#play').tap()
    page.wait_for_function('!playing')
    for name in ('transfer','underwater','vigil'):
        page.goto(url+'#theater/'+name)
        page.wait_for_function('activeEntry===history.state.lakeEntry')
        data=page.evaluate('name=>archiveData.films.find(f=>f.id===name)',name)
        page.evaluate("""()=>{
          const screen=document.querySelector('.film-deck')
          const shot=screen.querySelector('canvas')
          const line=screen.querySelector('.film-captions [role=status]')
          window.projected={lines:[],shots:[]}
          const record=(key,value)=>{
            if(value&&projected[key].at(-1)!==value)projected[key].push(value)
          }
          const collect=()=>{
            record('shots',shot.getAttribute('aria-label'))
            record('lines',line.textContent)
          }
          window.monitor=new MutationObserver(collect)
          monitor.observe(screen,{attributes:true,attributeFilter:['aria-label'],childList:true,subtree:true})
          collect()
        }""")
        page.locator('.film-controls .primary').tap()
        page.wait_for_function("""()=>{
          const seek=document.querySelector('.film-time input')
          return seek.valueAsNumber===Number(seek.max)
        }""",timeout=round((data['duration']+15)*1000))
        watched=page.evaluate('()=>{monitor.disconnect();return projected}')
        assert watched['shots']==[s['alt'] for s in data['shots']],watched
        assert watched['lines']==[t for s in data['shots'] for _,t in s['cues'] if t],watched
        expect(page.locator('.film-notice')).to_have_text('' if data.get('sound') else '무성 영화')
        assert not errors,errors
        print(data['title'],'·',len(watched['shots']),'shots and',len(watched['lines']),'subtitles passed.',flush=True)


if __name__=='__main__':
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=which('chromium'))
        try:
            page=browser.new_page(viewport=dict(width=360,height=724),has_touch=True,reduced_motion='reduce')
            check(page,sys.argv[1])
            if '--full' in sys.argv:
                continuous(page,sys.argv[1])
        finally:
            browser.close()
        print('Cinema, silent and audible playback, soundtrack switch and wake controls passed offline.')
