const $=id=>document.getElementById(id)
const icons={
  silent:'M3 9h4l5-4v14l-5-4H3zM16 10l5 5m-5 0l5-5',
  expand:'M4 9V4h5M15 4h5v5M4 15v5h5M15 20h5v-5',
  shrink:'M4 9h5V4M15 4v5h5M4 15h5v5M15 20v-5h5',
  lake:'M2 15l7-10 5 7 3-4 5 7H2zM5 19h14M16 4h.1',
  radio:'M3 8h18v12H3zM4 8l13-5M7 12h3m-3 4h2M18 14a2.5 2.5 0 1 1-5 0 2.5 2.5 0 1 1 5 0',
  grid:'M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h6v6h-6z',
  refresh:'M20 10a8 8 0 1 0 0 5M20 4v6h-6',
  wind:'M3 8h10a3 3 0 1 0-3-3M2 12h17a3 3 0 1 0-3-3M5 16h9a3 3 0 1 1-3 3',
  prev:'M6 5v14M18 6L9 12l9 6z',next:'M18 5v14M6 6l9 6-9 6z',
  play:'M7 5v14l12-7z',pause:'M6 5h3v14H6zM15 5h3v14h-3z',
  volume:'M3 9h4l5-4v14l-5-4H3zM16 8q4 4 0 8M19 5q6 7 0 14',
  left:'M14 6l-6 6 6 6',right:'M10 6l6 6-6 6'
}
function icon(el,key,label){
  el.innerHTML=`<svg viewBox="0 0 24 24" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8" fill="${['play','pause','next','prev'].includes(key)?'currentColor':'none'}"><path d="${icons[key]}"/></svg>`
  if(label)el.setAttribute('aria-label',label)
  el.title=el.getAttribute('aria-label')
}
document.querySelectorAll('[data-icon]').forEach(b=>icon(b,b.dataset.icon))
const digits=[
  '1e3f33333333333f1e','0c1c3c0c0c0c0c3f3f','1e3f3303060c183f3f',
  '3e3f030e0f03333f1e','060e1e36363f3f0606','3f3f303e3f03033f3e',
  '1e3f303e3f33333f1e','3f3f0303060c0c1818','1e3f331e3f33333f1e','1e3f33333f1f033f1e'
]
function glyph(char){
  const width=char===':'?2:6
  let d=''
  const rows=char===':'?[0,0,3,3,0,3,3,0,0]:digits[char].match(/../g).map(s=>parseInt(s,16))
  rows.forEach((row,y)=>{
    for(let x=0;x<width;x++)if(row&(1<<(width-x-1)))d+=`M${x} ${y}h1.04v1.04H${x}z`
  })
  return `<svg viewBox="0 0 ${width} 9" shape-rendering="crispEdges"><path d="${d}"/></svg>`
}
const pad=n=>String(n).padStart(2,'0')
function tick(){
  const now=new Date()
  const value=pad(now.getHours())+':'+pad(now.getMinutes())
  if($('clock').dateTime!==value){
    $('clock').dateTime=value
    $('clock').setAttribute('aria-label',value)
    $('clock').innerHTML=[...value].map(glyph).join('')
  }
  $('date').textContent=now.toLocaleDateString('ko-KR',{month:'long',day:'numeric',weekday:'long'})
}
tick()
setInterval(tick,1000)
const panels={sound:'mix',volume:'level'}
function closePanels(){
  for(const [id,panel] of Object.entries(panels)){
    $(panel).hidden=true
    $(id).setAttribute('aria-expanded','false')
  }
}
for(const [id,panel] of Object.entries(panels)){
  $(id).onclick=()=>{
    const closed=$(panel).hidden
    closePanels()
    $(panel).hidden=!closed
    $(id).setAttribute('aria-expanded',String(closed))
  }
}

document.addEventListener('click',e=>{
  if(!e.target.closest('.panel,#sound,#volume'))closePanels()
})

let hintTimer
function sceneryOnly(on){
  closePanels()
  document.body.classList.toggle('scenery',on)
  for(const el of document.querySelectorAll('header,footer,main'))el.inert=on
  clearTimeout(hintTimer)
  $('viewHint').textContent=on?'화면을 누르면 메뉴가 돌아와요':''
  if(on)hintTimer=setTimeout(()=>$('viewHint').textContent='',2400)
}
$('world').onclick=()=>{
  if(document.querySelector('.panel:not([hidden])'))return
  sceneryOnly(!document.body.classList.contains('scenery'))
}
document.addEventListener('keydown',e=>{
  if(e.key==='Escape'){
    if(document.querySelector('dialog[open]'))return
    const restoreFocus=document.body.classList.contains('scenery')
    sceneryOnly(false)
    if(restoreFocus)$('home').focus()
  }
})
function changeScene(dir){
  scene=(scene+dir+3)%3
  $('place').textContent=['달빛 호숫가','노을 호숫가','새벽 호숫가'][scene]
  document.title='AI Space · '+$('place').textContent
  landscape()
}
$('left').onclick=()=>changeScene(-1)
$('right').onclick=()=>changeScene(1)
changeScene(0)
requestAnimationFrame(animate)
function song(dir,startAt=0){
  if(dir)stopMusic()
  songIndex=(songIndex+dir+tracks.length)%tracks.length
  step=0
  updateMetadata()
  $('track').textContent=tracks[songIndex][0]
  drawAlbum($('cover'),songIndex)
  if(dir)playMusic(startAt)
}
$('prev').onclick=()=>song(-1)
$('next').onclick=()=>song(1)
$('play').onclick=()=>playing?stopMusic():playMusic()
$('gain').oninput=e=>{
  player.volume=e.target.value/100
  if(music)music.gain.value=e.target.value/100
}
for(const el of document.querySelectorAll('#mix input'))el.oninput=()=>{
  ambience(el.id,el.value)
  $('sound').classList.toggle('active',Array.from(document.querySelectorAll('#mix input')).some(v=>+v.value))
}
