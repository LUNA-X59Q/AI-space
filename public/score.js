// Sleeve art in the same palette as the night lake. Reuse it for the small player.
let peaksPainting
function twoPeaksPainting(){
  if(peaksPainting)return peaksPainting
  const sheet=document.createElement('canvas')
  sheet.width=288
  sheet.height=96
  peaksPainting=sheet
  const pen=sheet.getContext('2d')
  let state=7331
  function random(){
    state=(Math.imul(state,1664525)+1013904223)>>>0
    return state/4294967296
  }
  function dot(x,y,w,h,shade){
    pen.fillStyle=shade
    pen.fillRect(Math.floor(x),Math.floor(y),w,h)
  }
  const sky=pen.createLinearGradient(0,0,0,90)
  ;['#090e2b','#292063','#775bb0','#f89a94','#fce8b6'].forEach((c,i)=>sky.addColorStop(i/4,c))
  dot(0,0,288,96,sky)
  for(let i=0;i<280;i++){
    const x=random()*288,y=random()*60
    dot(x,y,1,1,'#d2ecff9c')
    if(i%33===0){
      dot(x-1,y,3,1,'#fff6ca')
      dot(x,y-1,1,3,'#fff6ca')
    }
  }
  const glow=pen.createRadialGradient(142,34,6,142,34,48)
  glow.addColorStop(0,'#fad1bc9e');glow.addColorStop(1,'#b59aff00')
  dot(90,0,120,90,glow)
  function ring(from){
    for(let q=0;q<600;q++){
      const a=from+q*Math.PI/600
      const r=33+Math.floor(random()*6),x=r*Math.cos(a),y=r*Math.sin(a)*.18-x*.32
      dot(142+x,34+y,1,1,q<300?'#cdc0fb':'#ffeed4')
      dot(142+1.13*x,34+1.13*y,1,1,'#ffdec491')
    }
  }
  ring(Math.PI)
  for(let y=-21;y<=21;y++){
    const limit=Math.floor(Math.sqrt(450-y*y))
    for(let x=-limit;x<=limit;x++){
      const v=y+.18*x-Math.pow(x*.08,2)+random()*.9
      const light=x+v*.54
      const base=v< -10?'#ffd6ac':v< -6?'#feae98':v< -4?'#ffd0a9':v<1?'#ef8b91':v<5?'#ffc7ad':'#c5789e'
      dot(142+x,34+y,1,1,light>15?'#514382':light>9?'#9964a0':base)
    }
  }
  ring(0)
  for(let i=0;i<24;i++){
    const x=random()*288,y=43+random()*23
    for(let j=0;j<6;j++)dot(x+random()*18,y+random()*4,Math.floor(4+random()*16),1,'#f7bfff47')
  }
  for(const [layer,c] of ['#866095','#42366b','#191d47'].entries()){
    let drift=0
    for(let x=0;x<288;x++){
      const u=x+layer*14
      drift=.8*drift+random()*2-1
      const peak=Math.max(0,23-Math.abs(u-117)*.69,28-Math.abs(u-229)*.64)
      const y=62+layer*10-drift-Math.sin(x*.08+layer)*4-peak
      dot(x,y,1,82-Math.floor(y),c)
      if(peak>12&&random()<.65)dot(x,y,1,1+Math.round(random()*3),layer?'#a87499':'#ffd2ac')
    }
  }
  for(let y=82;y<96;y++){
    pen.drawImage(sheet,0,163-y,288,1,Math.floor((random()-.5)*8),y,288,1)
    dot(0,y,288,1,'#201d56a0')
    for(let i=0;i<20;i++)dot(random()*288,y,Math.floor(2+random()*10),1,'#ffcaec42')
    dot(135+random()*14,y,Math.floor(2+random()*14),1,'#ffe3ac99')
  }
  for(let x=0;x<288;x++){
    const h=Math.max(0,25-Math.min(x,287-x)*.34)+random()*4
    dot(x,96-h,1,Math.ceil(h), '#101636')
    if(h>8&&random()<.4)for(let i=0;i<h;i++){
      const w=Math.floor(i*.18*random())
      dot(x-w,96-2*h+i,w*2+1,1,'#101636')
    }
  }
  return sheet
}
function drawAlbum(target,i){
  const pen=target.getContext('2d')
  pen.imageSmoothingEnabled=false
  if(i===peaksTrack)pen.drawImage(twoPeaksPainting(),96,0,96,96,0,0,target.width,target.height)
  else pen.drawImage(artwork(i),105,0,270,270,0,0,target.width,target.height)
}
function scoreRoom(){
  bodyOfRoom.replaceChildren()
  const main=element('div','',bodyOfRoom)
  main.className='score'
  const {bars,barSeconds,duration,bpm}=archiveData.score
  const memory=roomMemory()
  const scale=[57,59,60,62,64,65,67,69,71,72]
  const name=pitch=>['라','시','도','레','미','파','솔','라','시','도'][scale.indexOf(pitch)]+Math.floor(pitch/12-1)
  const selected=()=>songIndex===peaksTrack
  memory.time??=0
  const art=twoPeaksPainting()
  art.className='harbor'
  art.setAttribute('aria-hidden','true')
  main.append(art)
  const head=element('div','',main)
  head.className='record-by'
  element('h3','두 봉우리',head)
  element('small',bpm+' BPM · '+bars.length+'마디',head)
  element('p','오르비스를 15°씩 옮긴 스물네 번의 실험. 거리 변동 폭이 많이 늘수록 마디의 첫 음도 높아져요.',main).className='caption'
  const chart=element('canvas','',main)
  chart.width=720
  chart.height=260
  chart.className='sample-plot'
  chart.setAttribute('role','img')
  chart.setAttribute('aria-label','한 칸에 한 마디인 피아노 롤. 아래 재생 위치로 마디를 선택할 수 있어요.')
  const pen=chart.getContext('2d')
  pen.scale(2,2)
  const inset=34,barWidth=13
  const slider=element('input','',main)
  slider.type='range'
  slider.min=0
  slider.max=duration-.01
  slider.step=.01
  slider.setAttribute('aria-label','두 봉우리 재생 위치')
  const current=element('div','',main)
  current.className='reading-out'
  const mark=element('strong','',current)
  const value=element('small','',current)
  const buttons=element('div','',main)
  buttons.className='buttons'
  const prev=element('button','‹',buttons)
  prev.setAttribute('aria-label','이전 마디')
  const play=element('button','',buttons)
  play.className='primary'
  const next=element('button','›',buttons)
  next.setAttribute('aria-label','다음 마디')
  const status=element('div','',main)
  status.className='caption'
  function draw(time){
    const index=Math.min(bars.length-1,Math.floor(time/barSeconds+1e-7))
    const [angle,delta,pitch]=bars[index]
    slider.value=time
    pen.clearRect(0,0,360,130)
    pen.font='12px monospace'
    pen.textAlign='right'
    for(let i=0;i<10;i++){
      const y=96-9*i
      pen.fillStyle='#313454'
      pen.fillRect(inset,y+4,barWidth*bars.length,1)
      if(i%3===0){
        pen.fillStyle='#b7bad2'
        pen.fillText('ABCDEFGABC'[i]+Math.floor(scale[i]/12-1),28,y+4)
      }
    }
    pen.textAlign='center'
    for(let i=0;i<bars.length;i++){
      const x=inset+i*barWidth
      if(i%4===0){
        pen.fillStyle='#42445f'
        pen.fillRect(x-1,10,1,91)
        pen.fillStyle='#aeb5d5'
        pen.fillText(i+1,x+5,119)
      }
      const y=96-9*scale.indexOf(bars[i][2])
      if(i===index){
        pen.fillStyle='#f5bd8050';pen.fillRect(x,10,barWidth-1,91)
      }
      pen.fillStyle=i===index?'#fff4cc':bars[i][1]>1100?'#ffaf87':'#91dbdc'
      pen.fillRect(x,y-3,barWidth-2,6)
    }
    pen.fillStyle='#fff4cc'
    pen.fillRect(inset+Math.floor(time/barSeconds*barWidth),7,1,97)
    mark.textContent=(index+1)+'마디 · '+angle+'° · '+name(pitch)
    value.textContent='+'+delta.toFixed(1)+' km   ·   '+formatTime(time)+' / '+formatTime(duration)
    slider.setAttribute('aria-valuetext',mark.textContent)
    prev.disabled=index===0
    next.disabled=index===bars.length-1
  }
  function sync(){
    const here=selected()
    if(here)memory.time=Math.min(duration-.01,scoreTime())
    play.textContent=here&&playing?'일시 정지':'두 봉우리 재생'
    status.textContent=here&&synthMode?'음원 파일을 열 수 없어 각 마디의 첫 음을 피아노로 연주해요. 선택한 마디의 처음부터 들려요.':
      '그래프를 누르면 그 마디로 이동해요. 1,100 km를 넘는 네 마디에는 한 박 뒤 높은 현 소리가 답해요.'
    draw(memory.time)
  }
  function jump(time){
    memory.time=Math.max(0,Math.min(duration-.01,time))
    if(selected()){
      seekScore(memory.time)
      if(synthMode)memory.time=scoreTime()
    }
    draw(memory.time)
  }
  chart.onclick=e=>{
    const rect=chart.getBoundingClientRect()
    const n=Math.floor(((e.clientX-rect.left)*360/rect.width-inset)/barWidth)
    jump(Math.min(bars.length-1,Math.max(0,n))*barSeconds)
  }
  slider.oninput=()=>jump(+slider.value)
  prev.onclick=()=>jump((Math.floor(memory.time/barSeconds+1e-7)-1)*barSeconds)
  next.onclick=()=>jump((Math.floor(memory.time/barSeconds+1e-7)+1)*barSeconds)
  play.onclick=()=>{
    if(!selected())song(peaksTrack-songIndex,memory.time)
    else if(playing)stopMusic()
    else playMusic(memory.time)
    sync()
  }
  const list=element('details','',main)
  list.className='plain-fold'
  element('summary','첫 박의 악보 · 24마디',list)
  for(const [i,[angle,delta,pitch]] of bars.entries()){
    const bar=element('button','',list)
    element('span',pad(i+1)+'   '+angle+'°',bar)
    element('span','+'+delta.toFixed(1)+' km',bar)
    element('strong',name(pitch),bar)
    bar.onclick=()=>{
      jump(i*barSeconds)
      slider.focus()
    }
  }
  archiveLink(main,'research/orbis_sweep','원곡이 된 계산 · 연구 11')
  element('p','작곡과 연주 설계 · ChatGPT 작곡 에이전트',main).className='caption'
  outward(main,'악보와 음원 만드는 법','atelier/music/README.md').className='source-link'
  player.addEventListener('timeupdate',sync)
  player.addEventListener('piano-tick',sync)
  player.addEventListener('lake-playback',sync)
  sync()
  return ()=>{
    player.removeEventListener('timeupdate',sync)
    player.removeEventListener('piano-tick',sync)
    player.removeEventListener('lake-playback',sync)
  }
}
