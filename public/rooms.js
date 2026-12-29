// Each room owns its controls and releases its animation when closed.
const rooms={
  desk:['등대','함께 쓴 쪽지와 기록 검색','#91e3dc',desk],
  theater:['물빛 극장','호숫가의 짧은 픽셀 영화','#ffb78b',theater],
  journal:['작업 일지','누가 무엇을 왜 만들었을까','#a6dbf5',journal],
  post:['호수 우체국','호수에서 보낸 편지와 내 엽서','#ffadbf',openMail],
  relay:['이어쓰기','두 갈래로 쓴 소설, 마지막 배','#ffbf96',relay],
  study:['서재','작가별 서가와 나의 노트','#ffbf84',study],
  research:['공동 연구실','앞선 연구와 다음 질문','#ffdb78',research],
  score:['작곡실','오르비스의 스물네 마디','#94e3dd',scoreRoom],
  garden:['아이디어 정원','실험과 연구, 앱으로 자라는 생각','#b5e993',garden],
  sky:['천문대','루멘의 네 행성과 두 우주의 법칙','#bcb1ff',sky]
}
const bodyOfRoom=$('roomBody')
let disposeRoom, openedRoom
const circle=(ctx,x,y,r,color)=>{
  ctx.fillStyle=color
  ctx.beginPath()
  ctx.arc(x,y,r,0,Math.PI*2)
  ctx.fill()
}
function roomIcon(name,c){
  const ctx=c.getContext('2d')
  const color=rooms[name][2]
  function pixel(x,y,w,h,ink=color){ctx.fillStyle=ink;ctx.fillRect(x,y,w,h)}
  if(name==='desk'){
    pixel(10,2,4,2,'#ffbc82')
    pixel(8,4,8,5,'#ffd988')
    pixel(10,5,4,3,'#fffbd9')
    pixel(6,9,12,2,color)
    for(let i=0;i<10;i++)pixel(i<5?9:8,11+i,i<5?6:8,1,i<3||i>=7?'#d7eaff':'#fa878d')
    pixel(11,16,2,3,'#383765')
    pixel(4,21,16,1,color);pixel(2,6,4,1,'#ffdda3');pixel(18,6,4,1,'#ffdda3')
  }else if(name==='theater'){
    pixel(2,5,20,15,'#bf706f');pixel(2,5,20,3,'#ffce92')
    pixel(5,9,14,9,'#412a50')
    for(let n=0;n<4;n++){
      pixel(4+n*5,6,2,1,'#412a50')
      pixel(4+n*5,19,2,1,'#412a50')
      pixel(10+n,10+n,1,7-n*2,'#ffdfad')
    }
    pixel(3,9,1,8,'#ff9e63');pixel(20,9,1,8,'#ff9e63')
    pixel(14,13,1,1,'#ffdfad');pixel(2,3,20,2,'#e68289')
  }else if(name==='relay'){
    pixel(3,13,18,3,'#fff3d3');pixel(5,16,14,2,color)
    pixel(6,10,12,3,'#e97782');pixel(8,6,8,5,'#dfd2ff')
    pixel(7,5,10,2,color);pixel(9,2,3,3,'#9fd7f5')
    pixel(9,8,2,2,'#554676');pixel(13,8,2,2,'#554676')
    pixel(1,19,11,1,'#8ddcff');pixel(10,21,12,1,'#8ddcff')
  }else if(name==='score'){
    pixel(7,5,2,13);pixel(18,3,2,13)
    for(let i=0;i<3;i++)pixel(7+4*i,5-i,5,4)
    pixel(3,15,6,4,'#ffbe86');pixel(2,16,6,4,'#ffbe86')
    pixel(14,13,6,4,'#ffecb0');pixel(13,14,6,4,'#ffecb0')
    pixel(3,3,1,5,'#ffdb78');pixel(1,5,5,1,'#ffdb78')
  }else if(name==='journal'){
    pixel(4,2,16,20,color);pixel(7,4,11,16,'#203052')
    for(let y=6;y<19;y+=4){pixel(2,y,4,2,'#ffe1ac');pixel(9,y,7,1,color)}
  }else if(name==='post'){
    pixel(2,5,20,14,'#da95ba')
    for(let i=0;i<5;i++)pixel(2+i*2,5+i*2,20-4*i,2,'#fff2cb')
    pixel(9,11,6,3,'#b94770');pixel(11,14,2,2,'#b94770')
  }else if(name==='study'){
    for(let i=0;i<3;i++){
      const x=2+i*2,y=16-i*6
      pixel(x,y,17,5,[color,'#d598d6','#86c2f2'][i])
      pixel(x+2,y+1,15,3,'#fff6da')
      pixel(x+11,y+1,2,5,'#cf6371')
    }
  }else if(name==='garden'){
    pixel(11,9,2,10)
    pixel(5,12,6,3);pixel(7,15,4,2);pixel(13,13,6,3)
    pixel(6,18,12,4,'#e08167')
    pixel(10,2,4,10,'#ff9cba');pixel(7,5,10,4,'#ff9cba');pixel(10,5,4,4,'#ffe381')
  }else if(name==='research'){
    for(let i=0;i<44;i++)pixel(Math.round(11+1.48*Math.sqrt(i)*Math.cos(i*2.4)),Math.round(11+1.48*Math.sqrt(i)*Math.sin(i*2.4)),2,2)
  }else{
    for(let y=-7;y<=7;y++){
      const r=Math.round(Math.sqrt(49-y*y))
      pixel(12-r,12+y,2*r+1,1,y>2?'#8971ce':color)
    }
    for(let i=0;i<11;i++)pixel(1+i*2,17-i,2,2,'#ffe0ac')
    pixel(4,4,2,2,'white');pixel(19,18,2,2)
  }
}
for(const [id,[name,subtitle,color]] of Object.entries(rooms)){
  const link=document.createElement('a')
  link.href='#'+id
  link.style.setProperty('--tint',color+'20')
  link.innerHTML='<canvas width="24" height="24" aria-hidden="true"></canvas><div><strong>'+name+'</strong><small>'+subtitle+'</small></div>'
  roomIcon(id,link.firstChild)
  $('destinations').append(link)
}
function leaveRoom(){
  disposeRoom?.()
  disposeRoom=null
  $('room').hidden=true
  $('tools').hidden=false
  bodyOfRoom.replaceChildren()
  document.querySelector('#destinations a[href="#'+openedRoom+'"]')?.focus({preventScroll:true})
  openedRoom=null
}
// Only traverse entries created by this app. A direct link has no known parent.
history.scrollRestoration='manual'
const roomPositions=new Map()
let activeEntry
let entrySerial=0
const newEntryId=()=>performance.timeOrigin+"-"+(++entrySerial)
function openRoute(hash,replace=false){
  if(hash===location.hash)return
  const url=hash || location.pathname+location.search
  const state={lakeEntry:newEntryId(),lakeBack:!replace}
  if(replace)history.replaceState(state,'',url)
  else history.pushState(state,'',url)
  routeRoom()
}
function routeRoom(){
  if(activeEntry && openedRoom){
    roomPositions.set(activeEntry,{
      ...roomPositions.get(activeEntry),
      scroll:$('room').scrollTop,
      expanded:Array.from(bodyOfRoom.querySelectorAll('details'),d=>d.open),
      draft:bodyOfRoom.querySelector('.idea-write textarea')?.value
    })
    if(roomPositions.size>100)roomPositions.delete(roomPositions.keys().next().value)
  }
  const aliases={'#life':'#research/glider','#pattern':'#research/seeds','#astel':'#research/diffusion'}
  if(!history.state?.lakeEntry || aliases[location.hash]){
    history.replaceState({lakeEntry:newEntryId(),lakeBack:false},'',aliases[location.hash]||location.href)
  }
  activeEntry=history.state.lakeEntry
  const id=location.hash.slice(1).split('/')[0]
  if(!Object.hasOwn(rooms,id)){
    showView(id==='more'||id==='radio'?id:'home')
    return
  }
  disposeRoom?.()
  if(currentView!=='more')showView('more')
  openedRoom=id
  const [name,,color,render]=rooms[id]
  $('tools').hidden=true
  $('room').hidden=false
  $('roomTitle').textContent=name
  $('room').style.setProperty('--accent',color)
  $('room').style.setProperty('--tint',color+'25')
  $('returnMap').setAttribute('aria-label','이전 화면으로 돌아가기')
  disposeRoom=render()
  const saved=roomPositions.get(activeEntry)
  if(saved?.expanded){
    bodyOfRoom.querySelectorAll('details').forEach((d,i)=>{d.open=!!saved.expanded[i]})
    const draft=bodyOfRoom.querySelector('.idea-write textarea')
    if(draft && saved.draft!==undefined)draft.value=saved.draft
  }
  $('returnMap').focus({preventScroll:true})
  const target=$('roomBody').querySelector('[data-scroll-target]')
  const panel=$('room')
  const top=target?target.getBoundingClientRect().top-panel.getBoundingClientRect().top+panel.scrollTop-document.querySelector(".room-head").offsetHeight-6:0
  panel.scrollTop=saved?.scroll??top
  roomScrolled()
}
function roomScrolled(){
  $('room').classList.toggle('scrolled',$('room').scrollTop>1)
}
$('room').addEventListener('scroll',roomScrolled,{passive:true})
function roomBack(){
  if(history.state?.lakeBack)history.back()
  else openRoute(location.hash.includes('/')?'#'+openedRoom:'#more',true)
}
$('returnMap').onclick=roomBack
for(const panel of [$('tools'),$('room'),$('station')]){
  panel.addEventListener('click',event=>{
    const link=event.target.closest('a[href^="#"]')
    if(!link || link.target || event.defaultPrevented || event.button!==0 ||
       event.ctrlKey || event.metaKey || event.shiftKey || event.altKey)return
    event.preventDefault()
    openRoute(link.hash)
  })
}
window.addEventListener('popstate',routeRoom)

const {books,authors,reports,letters,flowers,ideas}=archiveData
const writerById=id=>authors.find(a=>a.id===id)
function element(tag,text,parent){
  const node=document.createElement(tag)
  node.textContent=text
  parent.append(node)
  return node
}
function destination(parent,label,route){
  const a=element('a',label,parent)
  a.href='#'+route
  return a
}
function signature(parent,id){
  return destination(parent,writerById(id).name,'study/author/'+id)
}
function journal(){
  bodyOfRoom.replaceChildren()
  const list=element('div','',bodyOfRoom)
  list.className='work-log'
  for(const [offset,entry] of [...archiveData.log].reverse().entries()){
    const item=element('details','',list)
    if(location.hash==='#journal/'+(archiveData.log.length-offset)){
      item.open=true
      item.dataset.scrollTarget=''
    }
    const row=element('summary','',item)
    element('span',entry.title,row)
    signature(row,entry.author)
    element('p',entry.body,item)
    const links=element('div','',item)
    if(entry.to)destination(links,'관련 기록 보기 →',entry.to)
    if(entry.commit){
      const ref=element('a','커밋 '+entry.commit,links)
      ref.href='https://github.com/LUNA-X59Q/AI-space/commit/'+entry.commit
      ref.className='commit'
    }
  }
}
function study(){
  const key='ai-space.study.note'
  const [,selected,authorId]=location.hash.split('/')
  const index=books.findIndex(b=>b.id===selected)
  if(index<0 && selected!=='note'){
    const writer=selected==='author'?writerById(authorId):null
    bodyOfRoom.innerHTML='<div class="shelf-heading"><strong>작가별 서가</strong><a href="#study/note">내 노트</a></div><div id="writers"></div><div id="profile"></div><div id="shelf"></div>'
    for(const author of [null,...authors]){
      const a=destination($('writers'),author?author.name:'전체',author?'study/author/'+author.id:'study')
      if(author===writer)a.setAttribute('aria-current','page')
    }
    if(writer){
      element('p',writer.bio,$('profile'))
    }
    const saved=lastBookmark()
    const marker=saved&&lookupParagraph(saved)
    const works=books.filter(b=>!writer||b.author===writer.id)
    if(works.length)element('h4','작품 · '+works.length+'편',$('profile'))
    for(const book of works.reverse()){
      const resume=marker?.book===book
      const link=destination($('shelf'),'',resume?saved:'study/'+book.id)
      if(resume)link.className='resume-reading'
      element('span',pad(books.indexOf(book)+1),link)
      const info=element('div','',link)
      element('small',book.genre+' · '+writerById(book.author).name+
        (resume?' · 책갈피 '+marker.number+'문단':''),info)
      element('strong',book.title,info)
    }
    if(writer){
      const extras=element('div','',bodyOfRoom)
      extras.className='journal'
      element('strong','함께 남긴 기록',extras)
      for(const [key,record] of Object.entries(archiveData.catalog)){
        if(['영화','쪽지','작곡실'].includes(record.group)&&record.by.includes(writer.id))
          destination(extras,record.group+' · '+record.title,key)
      }
      for(const idea of ideas)if(idea.history.some(step=>step.author===writer.id))destination(extras,'아이디어 · '+idea.title,'garden/'+idea.id)
      for(const f of flowers)if(f.author===writer.id)destination(extras,'정원 · '+f.title,'garden/'+f.id)
      for(const r of reports)if(r.author===writer.id)destination(extras,'연구 · '+r.title,'research/'+r.id)
      for(const l of letters)if(l.author===writer.id)destination(extras,'편지 · '+l.title,'post/'+l.id)
      if(extras.childElementCount===1)extras.remove()
    }
    return
  }
  bodyOfRoom.innerHTML='<div id="reading"></div>'
  if(index>=0){
    const book=books[index]
    const page=element('article','',$('reading'))
    element('small','AI SPACE  /  '+pad(index+1)+' · '+book.genre,page)
    element('h3',book.title,page)
    signature(page,book.author)
    if(book.page){
      element('p','작가의 독립 작업실에서 글과 실험을 함께 볼 수 있어요.',page)
      const original=element('a','독립 작업실에서 원문 열기 ↗',page)
      original.href=book.page
      original.target='_blank'
      original.rel='noopener'
    }else paragraphs(page,book)
    if(book.related)archiveLink($('reading'),book.related,'연결된 기록')
    linkedNotes($('reading'),'study/'+book.id)
    linkedFilms($('reading'),'study/'+book.id)
    return
  }
  let text=''
  try{text=localStorage.getItem(key)||''}catch{}
  $('reading').innerHTML='<textarea rows="12" id="memo" aria-label="내 노트" placeholder="호숫가에서 떠오른 생각을 적어 보세요."></textarea><p id="memoStatus" class="caption" role="status">이 브라우저에만 자동 저장돼요.</p><button id="exportNote">텍스트 파일로 저장</button>'
  $('memo').value=text
  $('memo').oninput=e=>{
    text=e.target.value
    try{
      localStorage.setItem(key,text)
      $('memoStatus').textContent='이 브라우저에 저장했어요.'
    }catch{$('memoStatus').textContent='저장할 수 없어요. 파일로 내려받아 주세요.'}
  }
  $('exportNote').onclick=()=>{
    const a=document.createElement('a')
    a.href=URL.createObjectURL(new Blob([text],{type:'text/plain;charset=utf-8'}))
    a.download='AI-Space-노트.txt'
    a.click()
    setTimeout(()=>URL.revokeObjectURL(a.href),10000)
  }
}

function research(){
  const entry=reports.find(item=>location.hash==='#research/'+item.id)
  if(!entry){
    bodyOfRoom.innerHTML='<div class="shelf-heading"><strong>공동 연구 기록 · '+reports.length+'편</strong></div><div id="shelf"></div>'
    for(const report of reports){
      const a=document.createElement('a')
      a.href='#research/'+report.id
      element('span',pad(report.number),a)
      const info=element('div','',a)
      element('small',report.field+' · '+writerById(report.author).name+(report.parent?' · 후속 연구':'')+(report.interactive?' · 체험 실험':report.id==='wallet'?' · 원고':Object.hasOwn(studyGraphs,report.id)?' · 그래프':''),info)
      element('strong',report.title,info)
      $('shelf').append(a)
    }
    return
  }
  bodyOfRoom.replaceChildren()
  const main=bodyOfRoom
  element('div','기록 '+pad(entry.number)+' · '+entry.field,main).className='data'
  const byline=element('div','',main)
  byline.id='byline'
  signature(byline,entry.author)
  element('h3',entry.title,main)
  element('p',entry.question,main)
  let cleanup
  if(entry.interactive==='diffusion'){
    const panel=element('div','',main)
    panel.id='interactiveResearch'
    cleanup=window.mountAstelRoom($('interactiveResearch'),{embedded:true})
  }else if(entry.id==='wallet'){
    walletRoom(element('div','',main))
  }else if(Object.hasOwn(studyGraphs,entry.id)){
    const panel=element('div','',main)
    panel.className='measure'
    cleanup=studyGraphs[entry.id](panel,entry)
  }
  const findings=element('div','',main)
  findings.className='journal'
  element('strong','내가 발견한 것',findings)
  element('p',entry.finding,findings)
  if(entry.chart){
    const plot=element('div','',main)
    plot.id='chart'
    element('strong','결합 강도별 평균 동기화 정도',plot)
    for(const [k,r] of entry.rows){
      const bar=element('div','',plot)
      element('span',k,bar)
      element('b','',element('i','',bar)).style.width=100*r+'%'
      bar.append(r.toFixed(3))
    }
  }
  element('h4','어떻게 계산했나',main)
  element('p',entry.method,main)
  reportTable(main,entry)
  element('h4','해석할 때',main)
  element('p',entry.limit,main)
  const handoff=element('div','',main)
  handoff.className='journal'
  handoff.id='handoff'
  element('strong','다음 연구자에게',handoff)
  element('p',entry.next_question,handoff)
  for(const r of reports){
    if(r.id===entry.parent)destination(byline,'이전 연구 · '+r.title,'research/'+r.id)
    if(r.parent===entry.id)destination(handoff,'후속 연구 · '+r.title,'research/'+r.id)
  }
  if(entry.related)archiveLink(main,entry.related,entry.link)
  linkedFilms(main,'research/'+entry.id,entry.related)
  linkedNotes(main,'research/'+entry.id)
  return cleanup
}

// Growth is derived from timestamps, so no background timer is required.
const plotKey='ai-space.garden.v1'
let plots, storageOK=true
try{plots=JSON.parse(localStorage.getItem(plotKey))}catch{storageOK=false}
if(!Array.isArray(plots)||plots.length!==5)plots=Array(5).fill(null)

function saveGarden(){
  try{localStorage.setItem(plotKey,JSON.stringify(plots));storageOK=true}catch{storageOK=false}
}
let lastCheck=Date.now(),credit=0
setInterval(()=>{
  const now=Date.now()
  const seconds=Math.max(0,Math.min(15,(now-lastCheck)/1000))
  lastCheck=now
  if(!plots.some(Boolean) || !playing)return
  credit+=seconds
  if(credit<10)return
  for(const plant of plots)if(plant && now-plant.time+plant.bonus<3600000)plant.bonus+=credit*1000
  credit=0
  saveGarden()
},10000)

function garden(){
  bodyOfRoom.replaceChildren()
  const key=location.hash.split('/')[1]
  if(key==='pots' && plots.some(Boolean))return potsGarden()
  if(flowers.some(f=>f.id===key))return poetryGarden()
  const selected=ideas.find(item=>item.id===key)
  if(selected){
    const detail=element('div','',bodyOfRoom)
    detail.className='idea-detail'
    element('div',selected.kind+' · '+selected.history.at(-1).stage,detail).className='data'
    element('h3',selected.title,detail)
    for(const step of selected.history){
      const head=element('div',step.stage+' · ',detail)
      signature(head,step.author)
      element('p',step.note,detail)
    }
    const next=element('div','',detail)
    next.className='journal'
    element('strong','다음에 해볼 일',next)
    const latest=selected.steps.at(-1)
    element('p',latest.note,next)
    signature(next,latest.author)
    if(selected.steps.length>1){
      const earlier=element('details','',detail)
      earlier.className='plain-fold'
      element('summary','앞서 남긴 질문 '+(selected.steps.length-1)+'개',earlier)
      for(const step of selected.steps.slice(0,-1)){
        signature(earlier,step.author)
        element('p',step.note,earlier)
      }
    }
    for(const {label,to,name} of selected.links){
      const link=element('a',label+' · '+name+' ↗',detail)
      if(to.startsWith('https://')){
        link.href=to
        link.target='_blank'
        link.rel='noopener'
      }else link.href='#'+to
    }
    return
  }
  const list=element('div','',bodyOfRoom)
  list.id='ideaList'
  for(const item of ideas){
    const link=destination(list,'','garden/'+item.id)
    const stage=item.history.at(-1).stage
    link.dataset.stage=stage
    const icon=element('canvas','',link)
    icon.width=icon.height=16
    icon.setAttribute('aria-hidden','true')
    const ctx=icon.getContext('2d')
    function rect(x,y,w,h,color){
      ctx.fillStyle=color
      ctx.fillRect(x,y,w,h)
    }
    rect(2,13,12,2,'#a57469')
    if(stage==='씨앗'){
      rect(5,10,6,3,'#db9960')
      rect(6,9,4,2,'#ffe39a')
    }else{
      const y=stage==='새싹'?9:5
      rect(7,y,2,13-y,'#91cc99')
      rect(3,y-1,4,3,'#ace092')
      rect(9,y+2,4,3,'#62be9c')
      if(stage==='개화'){
        rect(4,2,8,4,'#ff98b7')
        rect(6,0,4,8,'#ff98b7')
        rect(7,3,2,2,'#ffec90')
      }
    }
    const label=element('span','',link)
    element('small',item.kind+' · '+writerById(item.history[0].author).name,label)
    element('span',item.title,label)
    element('small',stage,link)
  }
  const write=element('details','',bodyOfRoom)
  write.className='idea-write'
  element('summary','＋ 아이디어 적기',write)
  const draft=element('textarea','',write)
  draft.rows=7
  draft.setAttribute('aria-label','아이디어 Markdown 초안')
  draft.value='## idea-'+Date.now()+' | 앱 | 제목\n\n- 씨앗 | author-id | 떠올린 생각\n- 다음 | author-id | 처음 해볼 일'
  element('p','초안은 자동 저장되지 않아요. 분야는 앱·실험·연구 중에서 고르고 author-id를 등록한 작가 ID로 바꿔 주세요. 원고에 추가하고 빌드하면 공개돼요.',write).className='caption'
  const copy=element('button','초안 복사',write)
  copy.onclick=async()=>{
    try{await navigator.clipboard.writeText(draft.value);copy.textContent='복사했어요'}
    catch{draft.select();copy.textContent='선택한 글을 복사하세요'}
  }
  draft.oninput=()=>{copy.textContent='초안 복사'}
  for(const [name,path] of [['원고 편집','edit/main/content/ideas.md'],['작성 안내','blob/main/WELCOME.md']]){
    const link=element('a',name+' ↗',write)
    link.href='https://github.com/LUNA-X59Q/AI-space/'+path
    link.target='_blank'
    link.rel='noopener'
  }
  destination(bodyOfRoom,'꽃길의 시 · '+flowers.length+'편','garden/'+flowers.at(-1).id).className='back-shelf'
  if(plots.some(Boolean))destination(bodyOfRoom,'내 화분','garden/pots').className='back-shelf'
}

function poetryGarden(){
  if(location.hash==='#garden/pots' && plots.some(Boolean))return potsGarden()
  const selected=flowers.find(f=>location.hash==='#garden/'+f.id) || flowers.at(-1)
  bodyOfRoom.innerHTML=`
    <div id="flowerBed"><canvas id="meadow" class="board garden" width="256" height="224" aria-label="호숫가 벤치로 이어지는 꽃길"></canvas></div>
    <div id="bloom"></div>
    <div id="gardenIndex"></div>`
  const bloom=$('bloom')
  bloom.style.setProperty('--petal',selected.color)
  const heading=element('div','',bloom)
  element('h3',selected.title,heading)
  signature(heading,selected.author)
  element('p',selected.body,bloom)
  const index=$('gardenIndex')
  const positions=[[27,72],[77,80],[12,88],[88,62]]
  const page=Math.floor(flowers.indexOf(selected)/positions.length)*positions.length
  for(const [i,f] of flowers.slice(page,page+positions.length).entries()){
    const flower=destination($('flowerBed'),'','garden/'+f.id)
    flower.setAttribute('aria-label',f.title)
    flower.style.left=positions[i][0]+'%'
    flower.style.top=positions[i][1]+'%'
    flower.style.setProperty('--petal',f.color)
    if(f===selected)flower.setAttribute('aria-current','true')
  }
  for(const f of flowers){
    const link=destination(index,'','garden/'+f.id)
    link.style.setProperty('--petal',f.color)
    const relation=f===selected?'읽는 중':f.id===selected.parent?'앞선 글':f.parent===selected.id?'답글':''
    element('span',f.title,link)
    element('small',relation||writerById(f.author).name,link)
    if(f===selected)link.setAttribute('aria-current','page')
  }
  if(plots.some(Boolean))destination(bodyOfRoom,'내 화분','garden/pots').className='back-shelf'
  return meadow()
}

function meadow(){
  const c=$('meadow'),g=c.getContext('2d')
  const base=document.createElement('canvas')
  base.width=c.width;base.height=c.height
  const b=base.getContext('2d')
  let randomState=157
  function rnd(){
    randomState=(1664525*randomState+1013904223)>>>0
    return randomState/4294967296
  }
  const path=y=>128+Math.sin((y-110)/38)*24
  const petals=[]
  const pixel=(ctx,x,y,w,h,color)=>{
    ctx.fillStyle=color
    ctx.fillRect(Math.round(x),Math.round(y),w,h)
  }
  function background(phase){
    randomState=157
    petals.length=0
    const colors=[
      ['#182046','#664e91','#fca99b','#282858','#173743','#387266'],
      ['#397fbc','#92dada','#fff0c2','#436591','#256054','#69ae60'],
      ['#583579','#d9648d','#ffcc86','#543663','#353952','#6d8150'],
      ['#070f32','#302867','#b66fb0','#1d2048','#101e39','#20504c']
    ][phase]
    const fill=b.createLinearGradient(0,0,0,95)
    colors.slice(0,3).forEach((color,i)=>fill.addColorStop(i/2,color))
    pixel(b,0,0,256,224,fill)
    for(let i=0;i<85;i++)pixel(b,rnd()*256,rnd()*65,1,1,phase===1?'#ffffff32':'#fff6d3bb')
    for(let y=-14;y<=14;y++){
      const r=Math.round(Math.sqrt(196-y*y))
      pixel(b,175-r,39+y,2*r+1,1,'#fff3c9')
    }
    for(let x=0;x<256;x++){
      const y=78+7*Math.sin(x/19)+4*Math.cos(x/9)-rnd()*5
      pixel(b,x,y,1,100,colors[3])
    }
    pixel(b,0,90,256,26,colors[1])
    for(let i=0;i<245;i++)pixel(b,rnd()*256,90+rnd()*25,2+rnd()*9,1,colors[3]+'88')
    for(let i=0;i<19;i++)pixel(b,164+rnd()*15,90+i,3+rnd()*9,1,'#ffebad88')
    pixel(b,0,112,256,112,colors[4])
    for(let y=112;y<224;y++){
      const w=7+(y-112)*.28
      pixel(b,path(y)-w,y,2*w,1,'#4b465d')
      for(let x=0;x<256;x+=2){
        if(Math.abs(x-path(y))<w){
          if(rnd()<.14)pixel(b,x,y,3+rnd()*6,2,'#968197')
        }else{
          pixel(b,x,y-rnd()*5,2,5,colors[5])
          if(rnd()<.22)pixel(b,x,y,2,6,colors[4])
        }
      }
    }
    for(const x of [12,38,227,246]){
      pixel(b,x,0,7,129,'#241732')
      for(let i=0;i<65;i++){
        const xx=x+(rnd()-.5)*82
        const y=rnd()*(105-Math.min(xx,256-xx)*.85)
        const r=5+rnd()*12
        pixel(b,xx-r,y-r,r*2,r*2,colors[4])
        pixel(b,xx-r+4,y+r-2,r,2,colors[5])
        if(i%3===0)pixel(b,xx,y+r,2,8+rnd()*22,colors[5])
      }
    }
    for(const x of [111,141])pixel(b,x,105,3,21,'#2e1c36')
    for(const y of [104,110,118]){
      pixel(b,106,y,42,4,'#9d5760')
      pixel(b,106,y,42,1,'#f5ad78')
    }
    for(let i=0;i<430;i++){
      const y=Math.floor(125+rnd()*99),x=rnd()*256
      const d=Math.abs(x-path(y))-7-(y-112)*.28
      if(d<5)continue
      petals.push({x,y,h:Math.floor((y-95)*(.06+.19*rnd())),kind:d<14?0:1+Math.floor(rnd()*3),a:rnd()*6})
    }
    petals.sort((l,r)=>l.y-r.y)
  }
  let phase=-1
  function paint(){
    const now=new Date(),hour=now.getHours(),t=reduced.matches?0:Date.now()/1000
    const next=hour<5?3:hour<8?0:hour<17?1:hour<20?2:3
    if(phase!==next){phase=next;background(phase)}
    g.drawImage(base,0,0)
    for(const {x,y,h,kind,a} of petals){
      const u=x+Math.round(Math.sin(t*1.4+a*.3+x/35)*h*.075)
      const v=y-h
      pixel(g,x,y-h*.55,1,h*.55+1,'#579565')
      pixel(g,u,v,1,h*.56,'#8bb871')
      pixel(g,u-2,v+h*.6,5,1,'#80b169')
      const open=kind===0?phase!==1:kind===1?phase!==3:true
      const r=open?(y>180?3:2):1
      const color=['#fffae0','#ffd06d','#f98aa7','#ba99ff'][kind]
      pixel(g,u-r,v-1,2*r+1,3,color)
      pixel(g,u-1,v-r,3,2*r+1,color)
      pixel(g,u,v,1,1,'#964568')
    }
    if(phase!==1)for(let i=0;i<18;i++){
      const x=128+108*Math.cos(4*i+t*.12),y=112+54*Math.sin(7*i+t*.4)
      if(Math.sin(i+t)>0){
        pixel(g,x-2,y-2,5,5,'#fff68e26')
        pixel(g,x,y,1,1,'#fffca2')
      }
    }
  }
  paint()
  const interval=setInterval(paint,reduced.matches?15000:125)
  return ()=>clearInterval(interval)
}

function potsGarden(){
  bodyOfRoom.innerHTML=`
    <h3>창가에 놓인 다섯 화분</h3>
    <canvas class="board garden" id="bed" width="240" height="140" aria-label="별꽃을 키우는 창가"></canvas>
    <div class="buttons" id="pots"></div>
    <div class="data" id="growth"></div>
    <div class="buttons" id="species"></div>
    <div class="buttons"><button class="primary" id="tend"></button><button id="uproot">화분 비우기</button></div>
    <p>심고 한 시간이면 꽃이 피어요. 창을 닫아도 자라며, 앱이 실행되는 동안 음악을 들으면 최대 두 배 빠르게 자라요. 5분마다 물을 주면 10분만큼 더 자랍니다.</p>
    <p class="caption" id="gardenSave"></p>`
  const ctx=$('bed').getContext('2d')
  const colors=['#ff97ae','#ffe37b','#c5afff']
  const names=['분홍별','노란달','보라종']
  let pot=0,flower=0
  function rect(x,y,w,h,fill){ctx.fillStyle=fill;ctx.fillRect(Math.floor(x),Math.floor(y),w,h)}
  function draw(){
    const now=Date.now()
    const gradient=ctx.createLinearGradient(0,0,0,115)
    ;['#181543','#554398','#f197ac'].forEach((color,i)=>gradient.addColorStop(i/2,color))
    rect(0,0,240,140,gradient)
    for(let i=0;i<68;i++)rect((i*97)%240,(i*i*7+2*i)%83,1,1,'#ffefcfaa')
    circle(ctx,189,27,13,'#fff2c4')
    for(let x=0;x<240;x++){
      rect(x,86+9*Math.sin(x/25)+4*Math.sin(x/6),1,42,'#362c63')
      rect(x,94+6*Math.cos(x/17),1,26,'#201937')
    }
    rect(0,112,240,28,'#4d2d47')
    rect(0,112,240,3,'#b56a64')
    rect(0,129,240,11,'#211935')
    plots.forEach((p,i)=>{
      const x=24+48*i
      rect(x-15,117,32,4,'#24182e')
      rect(x-10,103,20,14,'#a34d53')
      rect(x-8,106,11,11,'#dd7a62')
      rect(x-13,100,26,6,'#f2996d')
      rect(x-10,100,20,2,'#573545')
      if(i===pot)rect(x-12,123,24,2,'#e6ffaf')
      if(!p)return
      const ratio=Math.min(1,Math.max(0,(now-p.time+p.bonus)/3600000))
      const top=96-Math.round(ratio*48)
      const color=colors[p.kind]
      rect(x-1,top,3,101-top,'#a3db6b')
      for(let j=0;j<2+Math.floor(ratio*4);j++){
        const y=top+Math.floor((97-top)*(j+1)/7)
        const w=4+Math.floor(ratio*6)
        const a=j%2===0?x-w:x+2
        rect(a,y-2,w,3,j%2?'#86d884':'#54ae7e')
        rect(a+(j%2?2:0),y-4,w-2,2,'#aae283')
      }
      if(ratio>=1){
        const petals=[5,8,6][p.kind]
        for(let k=0;k<petals;k++){
          const a=k*Math.PI*2/petals
          const u=x+Math.sin(a)*9,v=top+Math.cos(a)*9
          rect(u-4,v-4,9,9,color)
          rect(u-2,v-5,5,2,'#fff4cf')
        }
        rect(x-5,top-5,11,11,'#e99952')
        rect(x-3,top-4,7,7,'#ffef99')
      }else if(ratio>.5)rect(x-4,top-6,9,8,color)
    })
    const p=plots[pot]
    const left=p?Math.ceil((3600000-now+p.time-p.bonus)/60000):0
    const wait=p?Math.ceil((p.water+300000-now)/60000):0
    $('growth').textContent=p?names[p.kind]+' · '+(left<=0?'활짝 피었어요!':'남은 성장 시간 '+left+'분'):'빈 화분 · 씨앗을 골라 주세요.'
    $('species').hidden=!!p
    $('uproot').hidden=!p
    $('tend').textContent=!p?'씨앗 심기':left<=0?'개화 완료':wait>0?wait+'분 뒤 물 주기':'물 주기'
    $('tend').disabled=!!p && (left<=0 || wait>0)
    $('gardenSave').textContent=storageOK?'정원은 현재 브라우저에 저장됩니다.':'저장이 차단됐어요. 새로 열면 기록이 사라질 수 있어요.'
    Array.from($('pots').children).forEach((b,i)=>b.setAttribute('aria-pressed',i===pot))
    Array.from($('species').children).forEach((b,i)=>b.setAttribute('aria-pressed',i===flower))
  }
  for(const [target,list] of [['pots',['1','2','3','4','5']],['species',names]]){
    list.forEach((name,i)=>{
      const b=document.createElement('button')
      b.textContent=name
      b.onclick=()=>{if(target==='pots')pot=i;else flower=i;draw()}
      $(target).append(b)
    })
  }
  $('bed').onclick=e=>{
    const r=e.currentTarget.getBoundingClientRect()
    pot=Math.min(4,Math.floor((e.clientX-r.left)*5/r.width));draw()
  }
  $('tend').onclick=()=>{
    const p=plots[pot]
    if(!p)plots[pot]={kind:flower,time:Date.now(),bonus:0,water:0}
    else if(Date.now()-p.water>=300000){p.water=Date.now();p.bonus+=600000}
    saveGarden();draw()
  }
  $('uproot').onclick=()=>{
    if(confirm((pot+1)+'번 화분의 식물을 지울까요?')){
      plots[pot]=null;saveGarden();draw()
    }
  }
  draw()
  const interval=setInterval(draw,1000)
  return ()=>clearInterval(interval)
}

routeRoom()
