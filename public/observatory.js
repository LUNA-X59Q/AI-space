// Astronomy data comes from the Python runs. Only projection and drawing happen here.
function sky(){
  const key=location.hash.split('/')[1]
  if(key==='solar')return solarSystem()
  bodyOfRoom.replaceChildren()
  const main=element('div','',bodyOfRoom)
  main.className='observatory'
  const {star,planets,integration}=universe
  const body=[star,...planets].find(w=>w.id===key)
  if(key==='laws')return lawLab(main)
  if(key==='compare')return compareSkies(main)
  if(body)return bodyRecord(main,body)
  const heading=element('div','',main)
  heading.className='astro-heading'
  element('strong',star.name+' 항성계',heading)
  const date=element('output','',heading)
  const map=element('div','',main)
  map.className='star-map'
  const bg=skyField(map)
  const context=bg.getContext('2d')
  function marker(w,size){
    const link=destination(map,'','sky/'+w.id)
    link.setAttribute('aria-label',w.name+' 설계도')
    globe(link,w,size)
    return link
  }
  marker(star,61)
  const markers=planets.map((w,i)=>{
    const radius=46+90*i/Math.max(1,planets.length-1)
    context.beginPath()
    context.strokeStyle='#c5d4ff44'
    context.ellipse(160,100,radius,radius*.61,0,0,Math.PI*2)
    context.stroke()
    const link=marker(w,w.id==='orbis'?52:35)
    return {link,radius}
  })
  const slider=element('input','',main)
  slider.type='range'
  slider.min=0
  slider.max=integration.samples.length-1
  slider.setAttribute('aria-label','항성계 계산 시작 후 경과 일수')
  slider.value=observedDay
  function update(){
    observedDay=+slider.value
    date.textContent='지구일 +'+observedDay
    integration.samples[observedDay].forEach(([x,y],i)=>{
      const {link,radius}=markers[i]
      const scale=radius/Math.hypot(x,y)
      link.style.left=(50+scale*x/3.2)+'%'
      link.style.top=(50-scale*y*.61/2)+'%'
    })
  }
  slider.oninput=update
  update()
  element('p','계산한 위치를 하루씩 이동해 보세요. 크기와 궤도 간격은 보기 좋게 조정했어요.',main).className='caption'
  for(const w of [star,...planets]){
    const link=destination(main,'','sky/'+w.id)
    link.className='astro-row'
    globe(link,w,40)
    element('strong',w.name,link)
    element('small',w===star?w.type:w.year.toFixed(1)+'일 · '+w.type,link)
  }
  skyLink(main,'가설 · 다섯 번째 행성 여울','sky/compare')
  skyLink(main,'관측 일지 · 9,132일의 중력 계산','research/observatory')
  skyLink(main,'제2우주 · 중력의 법칙 바꾸기','sky/laws')
  skyLink(main,'태양계 · 수성의 열흘과 네 행성','sky/solar')
}
let observedDay=0

function skyLink(main,label,route){
  const link=destination(main,label,route)
  link.className='astro-row'
}

function skyField(parent){
  const canvas=element('canvas','',parent)
  canvas.width=320
  canvas.height=200
  canvas.setAttribute('aria-hidden','true')
  const ctx=canvas.getContext('2d')
  const fill=ctx.createRadialGradient(155,96,8,155,96,175)
  fill.addColorStop(0,'#392856')
  fill.addColorStop(1,'#080e23')
  ctx.fillStyle=fill
  ctx.fillRect(0,0,320,200)
  for(let n=1;n<370;n++){
    const x=Math.floor(160+160*Math.sin(n*42.53)),y=(n*n*73+17*n)%199
    ctx.fillStyle=n%41?'#cfe1ff66':'#ffe4b0'
    ctx.fillRect(x,y,1,1)
    if(n%41===0){
      ctx.fillRect(x-1,y,3,1)
      ctx.fillRect(x,y-1,1,3)
    }
  }
  return canvas
}

// Shade a pixel sphere, with polar caps, ocean basins or gas bands.
function globe(parent,w,size){
  const canvas=element('canvas','',parent)
  canvas.width=canvas.height=64
  canvas.style.width=size+'px'
  canvas.setAttribute('aria-hidden','true')
  const g=canvas.getContext('2d')
  const ring=w.id==='orbis',sun=w===universe.star
  const r=ring?18:25
  const color=[1,3,5].map(i=>parseInt(w.color.slice(i,i+2),16))
  function rings(front){
    g.save()
    g.translate(32,32)
    g.rotate(-.42)
    for(let d=24;d<=34;d++){
      g.strokeStyle=d===28?'#442954':'#ffdaa8'
      g.beginPath()
      g.ellipse(0,0,d,d*.27,0,front?0:Math.PI,front?Math.PI:2*Math.PI)
      g.stroke()
    }
    g.restore()
  }
  if(ring)rings(false)
  for(let y=-r;y<=r;y++)for(let x=-r;x<=r;x++){
    const z=Math.sqrt(r*r-x*x-y*y)
    if(!Number.isFinite(z))continue
    const v=y-z*.24
    const noise=Math.sin(x*.37+y*.24)+Math.sin(v*.54-x*.14)+.6*Math.sin(x*4.5+y*7)
    let base=color
    if(w.id==='lacuna')base=Math.abs(y)>21?[224,248,255]:noise>.55?[156,216,143]:noise<-.75?[63,125,205]:color
    if(w.id==='yeoul')base=noise>.45?[232,153,128]:noise<-.92?[154,70,108]:color
    if(w.id==='nives' && noise>.12)base=[226,250,255]
    if(sun && noise>.4)base=[255,214,112]
    if((w.id==='vela'||ring) && Math.sin(v*.8+noise*.4)>.2)base=[255,208,177]
    const light=sun?1.1:Math.max(.26,Math.round((z*.83-x*.52-y*.42)/r*6)/6+.15)
    g.fillStyle='rgb('+base.map(c=>Math.floor(c*light)).join(',')+')'
    g.fillRect(32+x,32+y,1,1)
  }
  if(ring)rings(true)
  if(sun)canvas.style.filter='drop-shadow(0 0 9px #ff984a99)'
}

function bodyRecord(main,w){
  const {star,planets,integration}=universe
  const panel=element('div','',main)
  panel.className='star-map portrait'
  skyField(panel)
  globe(panel,w,150)
  element('div',w.type+' · '+writerById(w.author).name,main).className='data'
  element('h3',w.name,main)
  element('p',w.story,main)
  const stats=element('dl','',main)
  function stat(label,value){
    element('dt',label,stats)
    element('dd',value,stats)
  }
  if(w===star){
    stat('질량',w.massSolar+' 태양 질량')
    stat('반지름',w.radiusSolar+' 태양 반지름')
    stat('광도',w.luminositySolar+' 태양 광도')
  }else{
    const [lo,hi]=integration.ranges[planets.indexOf(w)]
    stat('질량 · 반지름','지구의 '+w.massEarth+'배 · '+w.radiusEarth+'배')
    stat('중력 가속도',w.gravity+' m/s²')
    stat('자전 주기',w.dayHours+'시간')
    stat('공전 주기 (근사)',w.year+' 지구일')
    stat('평형 온도',w.kelvin+' K')
    stat('별과의 거리',lo+' ~ '+hi+' AU')
    element('p','거리 범위는 9,132일 동안 계산했어요. 평형 온도는 대기와 내부 열을 제외한 값이에요.',main).className='caption'
  }
  if(w.cases){
    const m=w.moon
    element('h3','벤치에서 본 달',main)
    element('p','그림에서 달은 화면 너비의 약 '+(100*m.frameFraction).toFixed(1)+'%예요. 달의 반지름을 '+m.radiusKm+' km로 놓고 시야각만 바꿨어요.',main)
    const choices=element('div','',main)
    choices.className='buttons'
    const note=element('div','',main)
    note.className='journal'
    for(const test of w.cases){
      const button=element('button','시야 '+test.fov+'°',choices)
      button.onclick=()=>{
        for(const b of choices.children)b.setAttribute('aria-pressed',b===button)
        note.replaceChildren()
        element('strong','각지름 '+test.angle+'° · 공전 '+test.days+'일',note)
        element('p','두 중심의 거리 '+test.distance.toLocaleString('ko-KR')+' km. 달이 만드는 최대 평형 경사에서 '+m.lakeKm+' km 호수 양 끝의 수위 차이는 약 '+test.lakeMm+' mm예요.',note)
      }
    }
    choices.children[1].click()
    element('p','천정에 뜬 달로 거리를 추정했어요. 수위 차이는 달이 천정에서 45° 떨어진 경우예요. 바람과 공명, 강수를 제외해 침수 위험은 알 수 없어요.',main).className='caption'
  }
  if(w.id==='orbis'){
    element('h3','오르비스의 질량을 두 배로',main)
    element('p','라쿠나와 루멘 사이의 거리가 9,132일간 얼마나 달라졌을까요? 각 열은 최대 거리에서 최소 거리를 뺀 값이에요.',main)
    const table=element('table','',element('div','',main))
    table.parentElement.className='results'
    const head=table.createTHead().insertRow()
    for(const text of ['간격(분)','기준 km','두 배 km','증가 km'])element('th',text,head)
    const rows=table.createTBody()
    for(const [hours,...widths] of universe.giant){
      const row=rows.insertRow()
      for(const value of [hours*60,...widths])element('td',value,row)
    }
    skyLink(main,'아스텔의 네 방향 비교','research/orbis_phase')
    skyLink(main,'한 바퀴를 돌며 찾은 두 봉우리','research/orbis_sweep')
    skyLink(main,'시작 각도에 관해 남은 질문','garden/giant')
  }
  skyLink(main,'관측 일지 · 거리와 오차','research/observatory')
}

function lawLab(main){
  element('div','제2우주 · 가상 법칙',main).className='data'
  element('h3','중력이 달라진다면',main)
  element('p','같은 자리에서 같은 속도로 출발해요. 중심까지의 거리 r에 따라 가속도가 1/rᵖ로 바뀌어요.',main)
  const panel=element('div','',main)
  panel.className='star-map'
  const canvas=skyField(panel),g=canvas.getContext('2d')
  const base=g.getImageData(0,0,320,200)
  const controls=element('div','',main)
  controls.className='buttons'
  const summary=element('p','',main)
  const xy=([x,y])=>[160+x*88,100-y*88]
  for(const law of universe.laws){
    const button=element('button','p = '+law.power,controls)
    button.onclick=()=>{
      for(const b of controls.children)b.setAttribute('aria-pressed',b===button)
      g.putImageData(base,0,0)
      g.fillStyle='#ffcb7d'
      g.fillRect(157,97,6,6)
      g.beginPath()
      for(const point of law.path)g.lineTo(...xy(point))
      g.strokeStyle='#87ead9'
      g.stroke()
      const [x,y]=xy(law.path.at(-1))
      g.fillStyle='white'
      g.fillRect(x-2,y-2,4,4)
      summary.textContent='처음 거리를 1로 놓으면 가장 가까워진 거리는 '+law.nearest+'예요. '+(law.power===2?'뉴턴의 역제곱 법칙에 해당해요.':'바퀴마다 가장 가까워지는 방향이 돌아가요.')
    }
  }
  controls.children[1].click()
  element('p','초기 속도 0.85 · 무차원 시간 8π · 19,200단계 적분. 주황색은 힘의 중심, 흰색은 마지막 위치예요.',main).className='caption'
}

// A hypothetical neighbour. Angles and distance differences are stored separately
// so that projecting the marker paths never degrades the measured differences.
function compareSkies(main){
  const state=roomMemory()
  state.layout??=1
  state.day??=365
  const {yeoul}=archiveData
  element('h3','여울이 있는 두 하늘',main)
  element('p','네 행성 사이에 지구 질량의 0.3배인 여울을 넣었어요. 처음 놓은 방향에 따라 라쿠나는 별에 얼마나 더 가까워질까요?',main).className='caption'
  groupPicker(main,[[0,'같은 쪽에서 출발'],[1,'별 건너편에서 출발']],state.layout,index=>{
    state.layout=index
    load()
  },'여울의 처음 위치')
  const map=element('div','',main)
  map.className='star-map forecast'
  const bg=skyField(map)
  const ctx=bg.getContext('2d')
  const pair=[universe.planets.find(w=>w.id==='lacuna'),{id:'yeoul',color:'#ffbb8d'}]
  const star=element('span','',map)
  globe(star,universe.star,48)
  const markers=pair.map((w,index)=>{
    const marker=element('span','',map)
    globe(marker,w,index?24:30)
    ctx.strokeStyle=index?'#ffbd9670':'#89ffe075'
    ctx.beginPath()
    const r=index?133:90
    ctx.ellipse(160,100,r,r*.60,0,0,Math.PI*2)
    ctx.stroke()
    return marker
  })
  const head=element('div','',main)
  head.className='astro-heading'
  element('span','라쿠나',head).style.color='#91efdc'
  const day=element('strong','',head)
  element('span','여울',head).style.color='#ffbd96'
  element('strong','여울이 없을 때와 비교한 거리 차이 · km',main)
  const graph=sampleGraph(main,'라쿠나와 루멘 사이의 거리 차이')
  function load(){
    const samples=yeoul.map(row=>row[state.layout])
    graph.set({
      min:-1600,max:1600,series:[samples.map(s=>s[0])],xLabel:i=>i+'일',
      output(i){
        state.day=i
        day.textContent=i+'일째'
        const [delta,...angles]=samples[i]
        for(const [n,marker] of markers.entries()){
          const r=n?133:90
          const angle=angles[n]*Math.PI/180
          marker.style.left=(50+r*Math.cos(angle)/3.2)+'%'
          marker.style.top=(50-r*.6*Math.sin(angle)/2)+'%'
        }
        const label=delta===0?'같은 거리':Math.abs(delta).toFixed(2)+' km 더 '+(delta>0?'멀어요':'가까워요')
        return [i+'일 · '+label,'위치각   라쿠나 '+angles[0].toFixed(1)+'°   /   여울 '+angles[1].toFixed(1)+'°']
      }
    },state.day)
  }
  load()
  element('p','그래프의 양수는 라쿠나가 기준보다 루멘에서 더 멀어진 날이에요. 5.625분 간격으로 계산한 좌표를 하루마다 꺼냈어요. 그림에는 두 행성의 각도를 옮기고, 행성 크기와 궤도 반경은 알아보기 쉽게 그렸어요.',main).className='caption'
  archiveLink(main,'research/yeoul','가장 먼 날과 가까운 날의 차이')
  archiveLink(main,'garden/fifth','다음에 해볼 계산')
  outward(main,'비교할 행성 직접 만들기','universe/universe-01/scenarios/README.md').className='source-link'
}
