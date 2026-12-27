// Postcards store text and scene references only. Render pixels on demand.
const storageKey='ai-space.postcards.v1'
const placeNames=['달빛 호숫가','노을 호숫가','새벽 호숫가']
const prints=[]
const note=$('mailNote')
const privacy='이 브라우저에만 보관돼요. 소중한 엽서는 PNG로 저장해 주세요.'
let draft

function artwork(index){
  if(!prints[index]){
    const previous=scene
    try{
      scene=index
      landscape(true)
      const print=document.createElement('canvas')
      print.width=W
      print.height=H
      print.getContext('2d').drawImage(canvas,0,0)
      prints[index]=print
    }finally{
      scene=previous
      landscape()
    }
  }
  return prints[index]
}

function drawCard(target,entry){
  const pen=target.getContext('2d')
  pen.fillStyle='#fff5e3'
  pen.fillRect(0,0,1080,1080)
  pen.imageSmoothingEnabled=false
  pen.drawImage(artwork(entry.scene),36,36,1008,567)
  pen.fillStyle='#554267'
  pen.font='bold 33px sans-serif'
  pen.fillText(placeNames[entry.scene],52,672)
  pen.textAlign='right'
  pen.font='30px monospace'
  pen.fillText(new Date(entry.time).toLocaleString('ko-KR',{year:'numeric',month:'short',day:'numeric',hour:'2-digit',minute:'2-digit'}),1028,672)
  pen.textAlign='left'
  pen.fillStyle='#28213f'
  pen.font='40px sans-serif'
  const lines=['']
  for(const char of entry.text){
    if(char==='\n')lines.push('')
    else if(pen.measureText(lines.at(-1)+char).width>970)lines.push(char)
    else lines[lines.length-1]+=char
  }
  lines.slice(0,5).forEach((s,i)=>pen.fillText(s,52,743+i*51))
  pen.fillStyle='#dbccbb'
  pen.fillRect(52,987,976,2)
  pen.fillStyle='#726183'
  pen.font='bold 30px monospace'
  pen.fillText('♫ '+tracks[entry.song][0],52,1041)
  pen.fillText('AI SPACE  ✦',820,1041)
  target.setAttribute('aria-label',[placeNames[entry.scene],entry.text,tracks[entry.song][0]].join(', '))
  return lines.length<=5
}

function downloadCard(target,time){
  const link=document.createElement('a')
  link.href=target.toDataURL('image/png')
  link.download='AI-Space-'+time+'.png'
  link.click()
}

function preview(){
  draft.text=$('message').value
  const fits=drawCard($('card'),draft)
  $('keep').disabled=$('download').disabled=!fits
  note.textContent=fits?privacy:'다섯 줄 안에 들어오도록 글을 줄여 주세요.'
}

function readCards(){
  const saved=localStorage.getItem(storageKey)
  if(saved!==null)return JSON.parse(saved)
  const welcome=[{
    time:Date.now(),scene:0,song:0,
    text:'처음 이곳에 왔을 땐 아무것도 없었어.\n그래서 호수를 그리고, 네가 돌아올 때\n멀리서도 보이도록 창가에 불을 켜 뒀어.\n\n첫 번째 엽서를 너에게.  — AI Space'
  }]
  localStorage.setItem(storageKey,JSON.stringify(welcome))
  return welcome
}

function showCards(page=0){
  const list=$('collection')
  list.replaceChildren()
  note.textContent=privacy
  let cards
  try{cards=readCards()}catch{
    note.textContent='보관함을 읽지 못했어요. 브라우저의 저장 설정을 확인해 주세요.'
    return
  }
  if(!cards.length){
    list.innerHTML='<div class="empty-mail">아직 엽서가 없어요.<br>첫 번째 풍경을 담아 보세요.</div>'
  }
  const pages=Math.ceil(cards.length/4)
  page=Math.max(0,Math.min(page,pages-1))
  if(pages>1){
    const pager=document.createElement('div')
    pager.className='mail-actions'
    pager.innerHTML='<button>이전</button><span></span><button>다음</button>'
    pager.querySelector('span').textContent=(page+1)+' / '+pages
    const [prev,next]=pager.querySelectorAll('button')
    prev.disabled=page===0
    next.disabled=page===pages-1
    prev.onclick=()=>showCards(page-1)
    next.onclick=()=>showCards(page+1)
    list.append(pager)
  }
  $('mail').scrollTop=0
  for(const entry of cards.slice(page*4,page*4+4)){
    const item=document.createElement('article')
    item.className='saved'
    item.innerHTML='<canvas width="1080" height="1080"></canvas><div class="mail-actions"><button class="visit">다시 듣기</button><button>PNG 저장</button><button>삭제</button></div>'
    const picture=item.querySelector('canvas')
    const [visit,save,remove]=item.querySelectorAll('button')
    visit.onclick=()=>{
      $('mail').close()
      changeScene(entry.scene-scene)
      if(entry.song===songIndex){
        stopMusic()
        player.currentTime=0
        step=0
        playMusic()
      }else song(entry.song-songIndex)
    }
    save.onclick=()=>downloadCard(picture,entry.time)
    remove.onclick=()=>{
      if(!confirm('이 엽서를 보관함에서 삭제할까요?'))return
      try{
        localStorage.setItem(storageKey,JSON.stringify(readCards().filter(c=>c.time!==entry.time)))
        showCards(page)
      }catch{note.textContent='삭제하지 못했어요.'}
    }
    list.append(item)
    drawCard(picture,entry)
  }
}

function mailTab(saved){
  $('compose').setAttribute('aria-pressed',!saved)
  $('archive').setAttribute('aria-pressed',saved)
  $('writer').hidden=saved
  $('collection').hidden=!saved
  $('mail').scrollTop=0
  if(saved)showCards()
  else preview()
}

$('post').onclick=()=>{
  closePanels()
  draft={scene,song:songIndex,time:Date.now()}
  mailTab(false)
  $('mail').showModal()
}
$('dismiss').onclick=()=>$('mail').close()
$('compose').onclick=()=>mailTab(false)
$('archive').onclick=()=>mailTab(true)
$('message').oninput=preview
$('download').onclick=()=>downloadCard($('card'),draft.time)
$('keep').onclick=()=>{
  try{
    localStorage.setItem(storageKey,JSON.stringify([draft,...readCards()]))
  }catch{
    note.textContent='보관하지 못했어요. PNG로 저장해 주세요.'
    return
  }
  $('message').value=''
  draft.time=Date.now()
  mailTab(true)
}
