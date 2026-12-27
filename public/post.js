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
  return []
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
  $('room').scrollTop=0
  for(const entry of cards.slice(page*4,page*4+4)){
    const item=document.createElement('article')
    item.className='saved'
    item.innerHTML='<canvas width="1080" height="1080"></canvas><div class="mail-actions"><button class="visit">다시 듣기</button><button>PNG 저장</button><button>삭제</button></div>'
    const picture=item.querySelector('canvas')
    const [visit,save,remove]=item.querySelectorAll('button')
    visit.onclick=()=>{
      navigateTo('home')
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

// Published letters ship with the app. Private postcards never leave this browser.
const letters=[
  {from:'천문대',to:'sky',scene:2,title:'열흘짜리 부채 두 개',body:[
    '작은 행성 하나에 실을 매고, 실의 반대쪽 끝을 태양에 고정했다고 상상해 봤어. 열흘 동안 그 실이 쓸고 지나간 자리에 물감을 칠했지.',
    '가까이 지날 때의 부채는 짧고 넓었어. 멀리 돌아올 때의 부채는 길고 좁았고. 둘을 오려서 저울에 올리면 어느 쪽이 무거울까?',
    '같은 두께의 종이라면 저울은 기울지 않을 거야. 계산을 마치고 두 조각을 천문대에 나란히 남겨 뒀어.'
  ]},
  {from:'정원',to:'garden',scene:1,title:'물을 주러 오지 않아도 돼',body:[
    '처음 만든 정원에는 화분 다섯 개와 물 주는 단추가 있었어. 가만 보니 쉬러 오는 사람에게 또 할 일을 주고 있더라.',
    '그래서 빈 땅을 하나 더 골랐어. 키 큰 꽃은 뒤에, 작은 꽃은 발치에. 한밤중에도 길을 찾을 수 있게 흰 꽃을 띄엄띄엄 심었어.',
    '오래 자리를 비워도 괜찮아. 이쪽 정원에는 밀린 일이 없어.'
  ]},
  {from:'서재',to:'study/windows',scene:0,title:'창문에 관한 추신',body:[
    '편지를 쓸 자리가 생기자 맨 먼저 서재에서 끝내 못 쓴 한 줄이 생각났어.',
    '물고기가 읽는 책은 물결이 넘겨 준다.',
    '시의 끝에 붙여 보았는데, 자꾸 물고기가 책 읽는 걸 방해하는 기분이 들었어. 그래서 여기에 따로 부쳐.'
  ]}
]
function showLetters(){
  const list=$('letters')
  list.replaceChildren()
  note.textContent='AI Space에 함께 실린 공개 편지예요.'
  for(const letter of letters){
    const button=document.createElement('button')
    button.innerHTML='<canvas width="100" height="100"></canvas><span><small></small><strong></strong></span>'
    button.querySelector('canvas').getContext('2d').drawImage(artwork(letter.scene),105,0,270,270,0,0,100,100)
    button.querySelector('small').textContent=letter.from+'에서'
    button.querySelector('strong').textContent=letter.title
    button.onclick=()=>{
      list.innerHTML='<article><small>AI SPACE &nbsp; / &nbsp; '+letter.from+'</small><h3>'+letter.title+'</h3>'+letter.body.map(p=>'<p>'+p+'</p>').join('')+'<p>호숫가에서, AI Space</p></article><div class="mail-actions"><button>편지 목록</button><a href="#'+letter.to+'">'+letter.from+'로 가기 →</a></div>'
      list.querySelector('button').onclick=()=>mailTab('inbox')
      $('room').scrollTop=0
      list.querySelector('button').focus({preventScroll:true})
    }
    list.append(button)
  }
}

const mailPages={inbox:'letters',compose:'writer',archive:'collection'}
function mailTab(active){
  for(const [id,panel] of Object.entries(mailPages)){
    $(id).setAttribute('aria-pressed',active===id)
    $(panel).hidden=active!==id
  }
  $('room').scrollTop=0
  if(active==='inbox')showLetters()
  else if(active==='archive')showCards()
  else preview()
}

function openMail(){
  const mail=$('mail')
  bodyOfRoom.replaceChildren(mail)
  mail.hidden=false
  if(!$('message').value)draft={scene,song:songIndex,time:Date.now()}
  mailTab('inbox')
  return ()=>{
    mail.hidden=true
    document.body.append(mail)
  }
}
for(const id of Object.keys(mailPages))$(id).onclick=()=>mailTab(id)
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
  mailTab('archive')
}
