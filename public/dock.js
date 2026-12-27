// The player and focus clock stay mounted while the foreground view changes.
const views={home:null,radio:'station',post:'mail',more:'tools'}
let currentView='home'
function navigateTo(view){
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
  if(view==='post')openMail()
  if(view==='radio')syncStation()
}
for(const key of Object.keys(views)){
  $(key).onclick=()=>navigateTo(key)
}
$('shade').onclick=()=>navigateTo('home')
$('tools').addEventListener('click',e=>{
  const button=e.target.closest('button')
  if(!button)return
  navigateTo('home')
  if(button.dataset.open){
    const trigger=$(button.dataset.open)
    trigger.focus()
    trigger.click()
  }
})
document.addEventListener('keydown',e=>{
  if(e.key==='Escape' && !document.querySelector('dialog[open]') && currentView!=='home'){
    if(!$('room').hidden){leaveRoom();return}
    navigateTo('home')
    $('home').focus()
  }
})

const descriptions=['달빛 아래의 피아노','노을빛 재즈 기타','새벽의 앰비언트']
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
      picture.getContext('2d').drawImage(artwork(i),105,0,270,270,0,0,96,96)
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
  const ready=!synthMode && Number.isFinite(player.duration)
  $('seek').disabled=!ready
  $('seek').max=ready?player.duration:64
  $('seek').value=ready?player.currentTime:0
  $('elapsed').textContent=formatTime(+$('seek').value)
  $('length').textContent=synthMode?'∞':formatTime(+$('seek').max)
}
$('seek').oninput=()=>{player.currentTime=+$('seek').value}
player.addEventListener('timeupdate',updatePosition)
player.addEventListener('durationchange',updatePosition)
song(0)
