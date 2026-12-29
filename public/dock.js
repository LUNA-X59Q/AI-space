// The player stays mounted while the foreground view changes.
const views={home:null,radio:'station',more:'tools'}
let currentView='home'
function navigateTo(view){
  openRoute(view==='home'?'':'#'+view)
}
function showView(view){
  if(!$('room').hidden)leaveRoom()
  closePanels()
  if(currentView===view)return
  currentView=view
  document.querySelector('header').inert=view!=='home' || document.body.classList.contains('scenery')
  document.body.dataset.view=view
  $('shade').hidden=view==='home'
  for(const [key,panel] of Object.entries(views)){
    if(panel)$(panel).hidden=key!==view
    if(key===view)$(key).setAttribute('aria-current','page')
    else $(key).removeAttribute('aria-current')
  }
  if(view==='radio')syncStation()
}
for(const key of Object.keys(views)){
  $(key).onclick=()=>navigateTo(key)
}
$('shade').onclick=()=>navigateTo('home')
document.addEventListener('keydown',e=>{
  if(e.key==='Escape' && !document.querySelector('dialog[open]') && currentView!=='home'){
    if(!$('room').hidden){roomBack();return}
    navigateTo('home')
    $('home').focus()
  }
})

const descriptions=['달빛 아래의 피아노','노을빛 재즈 기타','새벽의 앰비언트','오르비스의 궤도를 옮긴 곡']
const rows=tracks.map(([name],i)=>{
  const row=document.createElement('button')
  row.innerHTML='<canvas width="96" height="96"></canvas><span></span><i></i>'
  const title=row.querySelector('span')
  title.textContent=name
  const subtitle=document.createElement('small')
  subtitle.textContent=descriptions[i]
  title.append(subtitle)
  row.onclick=()=>{
    if(songIndex===i)$('play').click()
    else song(i-songIndex)
    syncStation()
  }
  $('playlist').append(row)
  return row
})
function syncStation(){
  rows.forEach((row,i)=>{
    const selected=i===songIndex
    row.setAttribute('aria-pressed',String(selected))
    const picture=row.querySelector('canvas')
    if(!picture.dataset.drawn){
      drawAlbum(picture,i)
      picture.dataset.drawn='true'
    }
    const active=selected && playing
    icon(row.querySelector('i'),active?'pause':'play',active?'일시 정지':'재생')
  })
  updatePosition()
}
function formatTime(seconds){
  return Math.floor(seconds/60)+':'+pad(Math.floor(seconds%60))
}
function updatePosition(){
  if(currentView!=='radio')return
  const piano=songIndex===peaksTrack && (synthMode||pausedPianoTime!==null)
  const ready=piano||(!synthMode && Number.isFinite(player.duration))
  $('seek').disabled=!ready
  $('seek').max=piano?archiveData.score.duration:ready?player.duration:64
  $('seek').value=piano?scoreTime():ready?player.currentTime:0
  $('elapsed').textContent=formatTime(+$('seek').value)
  $('length').textContent=synthMode&&!piano?'∞':formatTime(+$('seek').max)
}
$('seek').oninput=()=>{
  if(songIndex===peaksTrack)seekScore(+$('seek').value)
  else player.currentTime=+$('seek').value
  updatePosition()
}
player.addEventListener('timeupdate',updatePosition)
player.addEventListener('piano-tick',updatePosition)
player.addEventListener('durationchange',updatePosition)
song(0)
