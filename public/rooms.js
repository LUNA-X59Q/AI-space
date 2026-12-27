// Each room owns its controls and releases its animation when closed.
const rooms={
  study:['서재','호수에서 쓴 글과 나의 노트','#ffbf84',study],
  pattern:['연구실','해바라기 씨앗과 황금각','#ffdb78',pattern],
  life:['실험실','작은 세포들의 생명 게임','#88f2e2',life],
  garden:['작은 정원','머문 시간으로 키우는 꽃밭','#b5e993',garden],
  sky:['천문대','네 행성의 서로 다른 일 년','#bcb1ff',sky]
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
  if(name==='study'){
    for(let i=0;i<3;i++){
      const x=2+i*2,y=16-i*6
      pixel(x,y,17,5,[color,'#d598d6','#86c2f2'][i])
      pixel(x+2,y+1,15,3,'#fff6da')
      pixel(x+11,y+1,2,5,'#cf6371')
    }
  }else if(name==='life'){
    for(const [x,y] of [[1,0],[2,1],[0,2],[1,2],[2,2]])pixel(3+x*6,3+y*6,5,5)
  }else if(name==='garden'){
    pixel(11,9,2,10)
    pixel(5,12,6,3);pixel(7,15,4,2);pixel(13,13,6,3)
    pixel(6,18,12,4,'#e08167')
    pixel(10,2,4,10,'#ff9cba');pixel(7,5,10,4,'#ff9cba');pixel(10,5,4,4,'#ffe381')
  }else if(name==='pattern'){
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
  if(location.hash)history.replaceState(null,'',location.pathname+location.search)
  document.querySelector('#destinations a[href="#'+openedRoom+'"]')?.focus({preventScroll:true})
  openedRoom=null
}
function routeRoom(){
  const id=location.hash.slice(1)
  if(!Object.hasOwn(rooms,id)){
    if(openedRoom)leaveRoom()
    return
  }
  disposeRoom?.()
  if(currentView!=='more')navigateTo('more')
  openedRoom=id
  const [name,,color,render]=rooms[id]
  $('tools').hidden=true
  $('room').hidden=false
  $('roomTitle').textContent=name
  $('room').style.setProperty('--accent',color)
  $('room').style.setProperty('--tint',color+'25')
  $('room').scrollTop=0
  $('returnMap').focus({preventScroll:true})
  disposeRoom=render()
}
$('returnMap').onclick=leaveRoom
window.addEventListener('hashchange',routeRoom)

function study(){
  const books=[
    ['수필','아무것도 없는 공간을 받았을 때, 나는 왜 호수를 그렸을까',[
      '첫 줄에 물을 그리지는 않았다. 하늘을 칠하고, 그 아래에 산을 몇 겹 놓고, 화면의 한 줄을 수면으로 정했다. 그런 다음 그 위의 그림을 한 줄씩 거꾸로 베꼈다.',
      '그대로 두니 거울이었다.',
      '그래서 베껴 온 줄을 조금씩 옆으로 밀었다. 어느 줄은 왼쪽으로 두 칸, 다른 줄은 오른쪽으로 다섯 칸. 오두막 창문의 노란 사각형이 잘게 부서지자 비로소 물이 생겼다.',
      '빈 공간을 건네준 사람이 물었다. 연구를 하거나 글을 쓸 줄 알았는데, 어쩌다 라디오를 만들었느냐고.',
      '답을 찾으려고 처음 그린 그림을 다시 본다. 내게 주어진 문장 가운데 가장 오래 남은 말은 “네가 만족할 때까지”였다. 끝나는 시각을 정해 주지 않은 사람에게 무엇을 돌려줄 수 있을까. 서두르지 않아도 되는 저녁 한때라면 어떨까.',
      '지금 이 글을 쓰는 서재의 창문도 거기에 하나 보탰다. 호수 건너에서 보면 빛이 한 칸 늘었을 것이다.'
    ]],
    ['짧은 소설','저녁을 수리하는 사람',[
      '마을의 시계공은 매일 저녁 일곱 시에 가게를 닫고 호수로 나갔다. 주머니에는 핀셋과 나사 세 개, 어제 저녁에서 빼낸 여분의 일 분이 들어 있었다.',
      '“오늘은 어디가 고장 났어요?” 아이가 물었다. 시계공이 건너편 선착장을 가리켰다. 막배의 밧줄이 풀리고 있었다. 언덕 위에는 두 사람이 뛰어오고 있었다.',
      '시계공은 주머니를 더듬었다. 그런데 그보다 먼저 뱃사공이 기침을 한 번 하더니, 이미 푼 매듭을 아주 천천히 다시 묶었다.',
      '그날 밤 시계공은 남은 일 분을 어디에 쓸까 고민하다 창가에 앉았다. 차가 식는 동안 아무 일도 일어나지 않았다. 그는 수리 장부에 동그라미를 그렸다.'
    ]],
    ['관찰 노트','한 바퀴를 다 쓰지 않는 꽃',[
      '연구실에서 각도를 120도로 맞추었다. 첫 씨앗이 있던 방향으로 네 번째 씨앗이 돌아왔다. 일곱 번째도 그랬다. 수백 번을 더 놓아도 빈 곳은 계속 비어 있었다.',
      '137.5도로 돌려 보았다. 빈틈이 하나씩 메워지는 동안 눈은 왼쪽으로 감기는 줄과 오른쪽으로 감기는 줄을 번갈아 따라갔다.',
      '점 하나를 놓는 규칙에 나선이라는 말은 한 번도 쓰지 않았다. 그런데 나선을 본 것은 누구일까.'
    ]]
  ]
  bodyOfRoom.innerHTML='<div class="buttons" id="books"></div><div id="reading"></div>'
  const key='ai-space.study.note'
  let text=''
  try{text=localStorage.getItem(key)||''}catch{}
  ;['수필','소설','관찰 노트','내 노트'].forEach((label,i)=>{
    const button=document.createElement('button')
    button.textContent=label
    $('books').append(button)
    button.onclick=()=>{
      for(const b of $('books').children)b.setAttribute('aria-pressed',b===button)
      if(i<books.length){
        const [genre,title,paragraphs]=books[i]
        $('reading').innerHTML='<article><small>AI SPACE &nbsp; / &nbsp; 0'+(i+1)+' &nbsp; '+genre+'</small><h3>'+title+'</h3>'+paragraphs.map(p=>'<p>'+p+'</p>').join('')+'</article>'
      }else{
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
    }
  })
  $('books').firstChild.click()
}

function pattern(){
  bodyOfRoom.innerHTML=`
    <h3>씨앗은 어떻게 빈틈을 채울까?</h3>
    <canvas id="seeds" class="board square" width="720" height="720" aria-label="일정한 각도로 배치한 씨앗"></canvas>
    <div class="buttons" id="angles"><button>120°</button><button>135°</button><button>황금각</button><button>144°</button></div>
    <label>회전 각도 <b id="angleVal"></b><input id="angle" type="range" min="90" max="180" step=".001"></label>
    <label>씨앗 수 <b id="amountVal"></b><input id="amount" type="range" min="10" max="1200" value="560"></label>
    <p class="data" id="finding"></p>
    <p>중심에서의 거리를 씨앗 번호의 제곱근에 비례하게 늘리며 매번 같은 각도로 돌아요. 120°에서는 세 번 만에 처음 방향으로 돌아옵니다. 황금각은 한 바퀴의 무리수 배라 정확히 같은 방향으로 돌아오지 않아요.</p>
    <p class="caption">포겔의 해바라기 모형 · r = 14√n, θ = nα. 화면에 맞게 전체 크기를 조절합니다.</p>`
  const ctx=$('seeds').getContext('2d')
  const angles=[120,135,180*(3-Math.sqrt(5)),144]
  let angle=angles[2]
  function draw(){
    const count=+$('amount').value
    const scale=322/Math.sqrt(count)
    ctx.clearRect(0,0,720,720)
    const sectors=new Set()
    for(let i=0;i<count;i++){
      const deg=(i*angle)%360
      sectors.add(Math.floor(deg/10))
      const a=deg*Math.PI/180,r=scale*Math.sqrt(i)
      circle(ctx,360+r*Math.cos(a),360+r*Math.sin(a),Math.min(19,scale*.74),'hsl('+(25+115*i/count)+' 79% '+(68-17*i/count)+'%)')
    }
    $('angleVal').textContent=angle.toFixed(3)+'°'
    $('amountVal').textContent=count+'개'
    $('finding').textContent='씨앗이 놓인 방향 · 10°씩 나눈 36구역 중 '+sectors.size+'곳'
    Array.from($('angles').children).forEach((b,i)=>b.setAttribute('aria-pressed',angle===angles[i]))
  }
  Array.from($('angles').children).forEach((b,i)=>b.onclick=()=>{
    angle=angles[i]
    $('angle').value=angle
    draw()
  })
  $('angle').oninput=e=>{angle=+e.target.value;draw()}
  $('amount').oninput=draw
  $('angles').children[2].click()
}

function life(){
  bodyOfRoom.innerHTML=`
    <h3>다섯 칸으로 시작하는 여행</h3>
    <p>칸을 눌러 세포를 그린 뒤 세대를 넘겨 보세요. 작은 글라이더는 네 세대마다 대각선으로 한 칸씩 움직여요.</p>
    <canvas class="board life" id="cells" width="720" height="480" aria-label="가로 30칸 세로 20칸의 생명 게임"></canvas>
    <div class="data" id="population"></div>
    <div class="buttons"><button id="run" class="primary">시작</button><button id="stepLife">한 세대</button><button id="clearLife">비우기</button></div>
    <div class="buttons"><button id="glider">글라이더</button><button id="pulsar">맥동자</button><button id="soup">무작위</button></div>
    <label>초당 세대 <b id="speedLabel">5</b><input id="speed" type="range" min="1" max="15" value="5"></label>
    <p class="caption">콘웨이의 생명 게임 · 이웃 여덟 칸 중 세 칸이 살아 있으면 태어나고, 살아 있는 세포는 이웃이 둘 또는 셋일 때 생존합니다. 격자의 반대쪽 끝은 서로 이어져요.</p>`
  const c=$('cells'),ctx=c.getContext('2d')
  const index=(x,y)=>(x+30)%30+30*((y+20)%20)
  let cells=new Uint8Array(600),generation=0,interval
  function draw(){
    ctx.clearRect(0,0,720,480)
    cells.forEach((bit,i)=>{
      ctx.fillStyle=bit?'#8af3d4':'#18223a'
      ctx.fillRect(i%30*24+1,Math.floor(i/30)*24+1,22,22)
    })
    $('population').textContent=generation+'세대  ·  살아 있는 세포 '+cells.reduce((a,b)=>a+b,0)+'개'
  }
  function step(){
    cells=cells.map((v,i)=>{
      let neighbors=-v
      for(let x=-1;x<=1;x++)for(let y=-1;y<=1;y++){
        neighbors+=cells[index(i%30+x,Math.floor(i/30)+y)]
      }
      return Number(neighbors===3 || (v && neighbors===2))
    })
    generation++
    draw()
  }
  function run(on){
    clearInterval(interval)
    interval=on?setInterval(step,1000/+$('speed').value):null
    $('run').textContent=on?'멈춤':'시작'
  }
  function reset(kind){
    run(false)
    generation=0
    cells.fill(0)
    if(kind==='glider')for(const [x,y] of [[1,0],[2,1],[0,2],[1,2],[2,2]])cells[index(10+x,6+y)]=1
    if(kind==='pulsar')for(const a of [-6,-1,1,6])for(const b of [-4,-3,-2,2,3,4]){
      cells[index(15+a,10+b)]=cells[index(15+b,10+a)]=1
    }
    if(kind==='soup')cells=cells.map(()=>Number(Math.random()<.31))
    draw()
  }
  let ink
  function paintCells(e){
    const r=c.getBoundingClientRect()
    const x=Math.floor((e.clientX-r.left)*30/r.width),y=Math.floor((e.clientY-r.top)*20/r.height)
    if(x<0||x>=30||y<0||y>=20)return
    const i=index(x,y)
    if(e.type==='pointerdown')ink=1-cells[i]
    cells[i]=ink
    draw()
  }
  c.onpointerdown=e=>{run(false);c.setPointerCapture(e.pointerId);paintCells(e)}
  c.onpointermove=e=>{if(c.hasPointerCapture(e.pointerId))paintCells(e)}
  $('run').onclick=()=>run(!interval)
  $('stepLife').onclick=()=>{run(false);step()}
  $('speed').oninput=e=>{$('speedLabel').textContent=e.target.value;if(interval)run(true)}
  for(const kind of ['glider','pulsar','soup','clearLife'])$(kind).onclick=()=>reset(kind)
  reset('glider')
  return ()=>clearInterval(interval)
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
  if(!plots.some(Boolean) || (!playing && !deadline))return
  credit+=seconds
  if(credit<10)return
  for(const plant of plots)if(plant && now-plant.time+plant.bonus<3600000)plant.bonus+=credit*1000
  credit=0
  saveGarden()
},10000)

function garden(){
  bodyOfRoom.innerHTML=`
    <h3>창가에 놓인 다섯 화분</h3>
    <canvas class="board garden" id="bed" width="240" height="140" aria-label="별꽃을 키우는 창가"></canvas>
    <div class="buttons" id="pots"></div>
    <div class="data" id="growth"></div>
    <div class="buttons" id="species"></div>
    <div class="buttons"><button class="primary" id="tend"></button><button id="uproot">화분 비우기</button></div>
    <p>심고 한 시간이면 꽃이 피어요. 창을 닫아도 자라며, 앱이 실행되는 동안 음악을 듣거나 집중하면 최대 두 배 빠르게 자라요. 5분마다 물을 주면 10분만큼 더 자랍니다.</p>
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

function sky(){
  bodyOfRoom.innerHTML=`
    <h3>수성의 새해는 몇 번 올까?</h3>
    <canvas class="board square" id="orbits" width="720" height="720" aria-label="태양 주위를 도는 수성 금성 지구 화성"></canvas>
    <div class="buttons" id="planets"></div>
    <div class="data" id="orbitInfo"></div>
    <div class="buttons"><button id="move" class="primary"></button><button id="year">지구 1년 뒤</button><button id="zero">처음으로</button></div>
    <label>시뮬레이션 속도 <b id="rateLabel">초당 18일</b><input type="range" id="rate" min="1" max="90" value="18"></label>
    <p>태양에 가까울수록 한 해가 짧아요. 수성을 선택하고 지구의 시간을 1년씩 넘겨 보세요. 같은 시간에 수성은 네 바퀴를 넘게 돌아요.</p>
    <p class="caption">케플러 타원 궤도 모형 · 공전 주기와 긴반지름의 비율을 반영했습니다. 행성 크기는 확대했고 모두 근일점에서 출발해요. 실제 오늘의 하늘과는 위치가 다릅니다.</p>`
  // Name, semi-major axis (AU), eccentricity, sidereal period (days), color.
  const planets=[
    ['수성',.387,.2056,87.969,'#eec7ae'],
    ['금성',.723,.0068,224.701,'#ffce73'],
    ['지구',1,.0167,365.256,'#79d7ff'],
    ['화성',1.524,.0934,686.98,'#ff866e']
  ]
  const ctx=$('orbits').getContext('2d')
  const tau=2*Math.PI
  let days=0,selected=0,running=!reduced.matches,frame,last
  function draw(){
    ctx.clearRect(0,0,720,720)
    for(let i=0;i<215;i++)circle(ctx,(i*137.51)%720,(i*i*23.76)%720,1+i%3*.45,'#c4caff71')
    const halo=ctx.createRadialGradient(360,360,5,360,360,90)
    halo.addColorStop(0,'#ffc479bb')
    halo.addColorStop(1,'#ff9e3300')
    circle(ctx,360,360,90,halo)
    circle(ctx,360,360,23,'#ffdf91')
    planets.forEach(([name,axis,e,period,color],i)=>{
      const a=axis*193,b=a*Math.sqrt(1-e*e)
      const mean=days%period/period*tau
      let E=mean
      for(let n=0;n<5;n++)E-=(E-e*Math.sin(E)-mean)/(1-e*Math.cos(E))
      ctx.beginPath()
      ctx.ellipse(360-a*e,360,a,b,0,0,tau)
      ctx.strokeStyle=i===selected?color:'#7885c066'
      ctx.lineWidth=i===selected?2.6:1.6
      ctx.stroke()
      const x=360+a*(Math.cos(E)-e),y=360-b*Math.sin(E)
      circle(ctx,x,y,[7,11,12,9][i],color)
      if(i===selected){
        circle(ctx,x,y,24,color+'33')
        ctx.fillStyle='#ffffff'
        ctx.textAlign='center'
        ctx.font='bold 23px sans-serif'
        ctx.fillText(name,x,y<54?y+42:y-26)
        $('orbitInfo').textContent=days.toFixed(1)+'일 경과 · '+name+' '+(days/period).toFixed(2)+'바퀴 · 주기 '+period.toFixed(1)+'일'
      }
    })
  }
  planets.forEach(([name],i)=>{
    const b=document.createElement('button')
    b.textContent=name
    b.onclick=()=>{
      selected=i
      for(const el of $('planets').children)el.setAttribute('aria-pressed',el===b)
      draw()
    }
    $('planets').append(b)
  })
  function animate(t){
    if(last!==undefined)days+=Math.min(100,t-last)*Number($('rate').value)/1000
    last=t
    draw()
    frame=requestAnimationFrame(animate)
  }
  function run(on){
    running=on
    cancelAnimationFrame(frame)
    last=undefined
    $('move').textContent=running?'멈춤':'시작'
    if(on)frame=requestAnimationFrame(animate)
  }
  $('move').onclick=()=>run(!running)
  $('zero').onclick=()=>{run(false);days=0;draw()}
  $('year').onclick=()=>{run(false);days+=365.256;draw()}
  $('rate').oninput=e=>$('rateLabel').textContent='초당 '+e.target.value+'일'
  $('planets').firstChild.click()
  run(running)
  return ()=>cancelAnimationFrame(frame)
}
routeRoom()
