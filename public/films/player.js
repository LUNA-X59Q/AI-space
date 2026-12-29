// Room-local film transport. The radio retains its own clock, source and volume.
function locateShot(route){
  const [kind,id,key]=route.split('/')
  if(kind!=='theater'||!key)return null
  const film=archiveData.films.find(f=>f.id===id)
  const shot=film?.shots.find(s=>s.id===key)
  if(shot)return {film,shot}
}
function cinemaList(main){
  main.className='cinema-list'
  for(const film of archiveData.films){
    const link=destination(main,'','theater/'+film.id)
    const poster=PixelFilm.surface()
    poster.setAttribute('aria-hidden','true')
    PixelFilm.draw(poster,film,(film.shots[1]?.start??film.duration)*.62)
    link.append(poster)
    const name=element('div','',link)
    element('strong',film.title,name)
    element('small',writerById(film.author).name,name)
    element('time',formatTime(film.duration),name)
    element('span',film.description,link)
  }
  const info=element('details','',main)
  info.className='plain-fold'
  element('summary','다음 작품 올리기',info)
  element('p','장면과 대사를 Markdown 한 파일에 쓰면 픽셀로 그린 호숫가에서 짧은 영화를 상영할 수 있어요.',info)
  outward(info,'대본 쓰는 법','atelier/films/README.md')
}

function theater(){
  bodyOfRoom.replaceChildren()
  const main=element('div','',bodyOfRoom)
  const [,id,name]=location.hash.split('/')
  const film=archiveData.films.find(f=>f.id===id)
  if(!film)return cinemaList(main)
  const {shots,duration}=film
  const path='theater/'+film.id
  const memory=roomMemory()
  memory.at??=shots.find(shot=>shot.id===name)?.start??0
  memory.muted??=!!playing
  // When arriving from a remembered position with the radio running, do not take it over.
  if(playing)memory.muted=true
  main.className='screening'
  const top=element('div','',main)
  top.className='record-by'
  element('h3',film.title,top)
  for(const key of [film.author,...film.guests])signature(top,key)

  const dock=element('div','',main)
  const wide=element('dialog','',main)
  wide.className='film-dialog'
  wide.setAttribute('aria-label',film.title+' 크게 보기')
  const stage=element('div','',dock)
  stage.className='film-deck'
  const frame=PixelFilm.surface()
  frame.setAttribute('role','img')
  stage.append(frame)
  // Keep the transport stationary as one-line and multi-line subtitles alternate.
  const captions=element('div','',stage)
  captions.className='film-captions'
  for(const shot of shots)for(const [,text] of shot.cues)if(text){
    const reserve=element('span',text,captions)
    reserve.setAttribute('aria-hidden','true')
  }
  const line=element('span','',captions)
  line.setAttribute('role','status')
  const logline=element('span',film.description,captions)
  logline.className='film-logline'
  logline.hidden=true
  const time=element('div','',stage)
  time.className='film-time'
  const current=element('span','',time)
  const seek=element('input','',time)
  seek.type='range'
  seek.min=0;seek.max=duration;seek.step=.01
  seek.setAttribute('aria-label','영화 재생 위치')
  element('span',formatTime(duration),time)
  const controls=element('div','',stage)
  controls.className='film-controls'
  const toggle=element('button','',controls)
  const prev=element('button','',controls)
  const play=element('button','',controls)
  const next=element('button','',controls)
  const expand=element('button','',controls)
  icon(prev,'prev','이전 장면')
  icon(next,'next','다음 장면')
  icon(expand,'expand','크게 보기')
  play.className='primary'
  const notice=element('div','',stage)
  notice.setAttribute('role','status')
  notice.className='film-notice'
  const section=element('div','',main)
  section.className='film-index'
  const active=element('span','',section)
  const copy=element('button','장면 주소 복사',section)
  const feedback=element('div','',main)
  feedback.setAttribute('role','status')
  feedback.className='caption'
  const script=element('details','',main)
  script.className='plain-fold film-script'
  element('summary','장면과 대사 · '+shots.length+'장면',script)
  const steps=shots.map((shot,i)=>{
    const group=element('div','',script)
    const pick=element('button','',group)
    element('time',formatTime(shot.start),pick)
    element('strong',shot.title,pick)
    pick.onclick=()=>{
      seekTo(shot.start)
      if(!wide.open){
        dock.scrollIntoView({block:'nearest'})
        play.focus({preventScroll:true})
      }
    }
    element('p',shot.alt,group).className='caption'
    if(shot.effect)element('p','소리 · '+shot.effect,group).className='caption'
    for(const [,text] of shot.cues)if(text)element('div',text,group)
    return pick
  })
  if(film.links.length){
    element('h4','이 영화와 이어지는 기록',main)
    for(const key of film.links)archiveLink(main,key)
  }
  linkedNotes(main,path)
  linkedFilms(main,path)
  const credits=element('details','',main)
  credits.className='plain-fold'
  element('summary','만든 이와 원고',credits)
  const byline=element('div','',credits)
  byline.append('연출 · ')
  signature(byline,film.author)
  if(film.guests.length){
    const guests=element('div','참여 · ',credits)
    for(const key of film.guests)signature(guests,key)
  }
  if(film.sound==='transfer'){
    element('p','물가와 매표소 효과음 · AudioGen\n네 음의 피아노와 믹스 · ChatGPT',credits).className='caption'
    outward(credits,'소리 설계','atelier/films/soundtrack.py')
  }
  if(film.sound==='vigil'){
    element('p','로봇과 방울 그림 · ChatGPT\n대본 속 섬광에 맞춰 방울 소리를 합성했어요.',credits).className='caption'
    outward(credits,'방울 소리 만들기','atelier/films/chimes.py')
  }
  outward(credits,'대본 원문','atelier/films/'+film.id+'.md')
  outward(credits,'제작 안내','atelier/films/README.md')

  let position,clock=0,running=false,dead=false,raf=0,lastTick=-1,version=0
  let sound=null,failed=false
  const transport={
    title:film.title,artist:[film.author,...film.guests].map(id=>writerById(id).name).join(' · '),
    isPlaying:()=>running,
    actions:{
      play:()=>{if(!document.hidden&&!running)togglePlay()},
      pause,stop:()=>{pause();seekTo(0)},
      nexttrack:()=>next.click(),previoustrack:()=>prev.click(),
      seekto:({seekTime})=>{if(Number.isFinite(seekTime))seekTo(seekTime)}
    }
  }
  function audible(){return film.sound&&!memory.muted&&!failed}
  function updateControls(){
    if(filmSession===transport){
      if(dead||!audible())setMediaControls()
      else session.playbackState=running?'playing':'paused'
    }else if(!dead&&running&&audible())setMediaControls(transport)
    icon(play,running?'pause':'play',running?'영화 일시 정지':memory.at>=duration?'처음부터 재생':'영화 재생')
    logline.hidden=running||memory.at!==0||!!position?.caption
    icon(toggle,audible()?'volume':'silent',audible()?'영화 소리 끄기':'영화 소리 켜기')
    toggle.disabled=!film.sound||failed
    notice.textContent=failed?'음향을 불러오지 못해 자막으로 상영해요.':
      !film.sound?'무성 영화':playing?'영화 소리를 켜면 라디오가 잠시 멈춰요.':''
  }
  function draw(at){
    memory.at=Math.min(duration,Math.max(0,at))
    const state=PixelFilm.draw(frame,film,memory.at)
    const {shot,index,caption}=state
    if(position?.index!==index){
      if(position)steps[position.index].removeAttribute('aria-current')
      steps[index].setAttribute('aria-current','true')
      frame.setAttribute('aria-label',shot.alt)
      active.textContent=pad(index+1)+'   '+shot.title
      feedback.textContent=''
      prev.disabled=index===0
      next.disabled=index===shots.length-1
    }
    if(position?.caption!==caption)line.textContent=caption
    position=state
    current.textContent=formatTime(memory.at)
    seek.value=memory.at
    seek.setAttribute('aria-valuetext',current.textContent+' · '+shot.title)
  }
  function pause(){
    version++
    running=false
    cancelAnimationFrame(raf)
    if(sound)sound.pause()
    updateControls()
  }
  function tick(now){
    if(!running)return
    if(now-lastTick>=1000/16){
      lastTick=now
      draw(audible()?sound.currentTime:(now-clock)/1000)
      if(memory.at>=duration){pause();return}
    }
    raf=requestAnimationFrame(tick)
  }
  function failedSound(){
    if(failed||dead)return
    failed=true
    sound?.pause()
    clock=performance.now()-memory.at*1000
    updateControls()
  }
  function startClock(){
    clock=performance.now()-memory.at*1000
    const request=++version
    if(audible()){
      if(!sound){
        sound=new Audio('public/films/'+film.sound+'.mp3')
        sound.onerror=failedSound
        sound.onended=()=>{
          if(audible()&&running){
            draw(duration)
            pause()
          }
        }
      }
      sound.currentTime=memory.at
      sound.play().catch(()=>{if(version===request)failedSound()})
    }else sound?.pause()
    updateControls()
  }
  function seekTo(at){
    draw(at)
    if(memory.at>=duration)pause()
    else if(running)startClock()
    else updateControls()
  }
  function togglePlay(){
    if(running){pause();return}
    if(memory.at>=duration)draw(0)
    running=true
    startClock()
    raf=requestAnimationFrame(tick)
  }
  function radioChanged(){
    if(playing&&audible()){
      memory.muted=true
      if(running)startClock()
    }
    updateControls()
  }
  toggle.onclick=()=>{
    if(memory.muted&&playing)stopMusic()
    memory.muted=!memory.muted
    if(running)startClock()
    else updateControls()
  }
  prev.onclick=()=>seekTo(shots[position.index-1].start)
  next.onclick=()=>seekTo(shots[position.index+1].start)
  seek.oninput=()=>seekTo(+seek.value)
  play.onclick=frame.onclick=togglePlay
  copy.onclick=async()=>{
    const route=path+'/'+position.shot.id
    await copyPublicAddress(route,feedback,'장면 주소를 복사했어요.')
  }
  expand.onclick=()=>{
    if(wide.open){wide.close();return}
    wide.append(stage)
    wide.showModal()
    icon(expand,'shrink','작게 보기')
    play.focus({preventScroll:true})
  }
  wide.onclose=()=>{
    if(dead)return
    dock.append(stage)
    icon(expand,'expand','크게 보기')
    expand.focus({preventScroll:true})
  }
  function hide(){if(document.hidden&&running)pause()}
  document.addEventListener('visibilitychange',hide)
  player.addEventListener('lake-playback',radioChanged)
  draw(memory.at)
  updateControls()
  return ()=>{
    dead=true
    pause()
    if(wide.open)wide.close()
    if(sound){
      sound.onended=sound.onerror=null
      sound.removeAttribute('src')
      sound.load()
    }
    document.removeEventListener('visibilitychange',hide)
    player.removeEventListener('lake-playback',radioChanged)
  }
}
