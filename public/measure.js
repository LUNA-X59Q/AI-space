// Inspect archived samples, never interpolate an observation between them.
// The range is the keyboard/touch equivalent of tapping a discrete point.
function sampleGraph(root,label){
  const plot=element('canvas','',root)
  plot.width=1080
  plot.height=486
  plot.className='sample-plot'
  plot.setAttribute('role','img')
  plot.setAttribute('aria-label',label)
  const ctx=plot.getContext('2d')
  ctx.scale(3,3)
  const left=51,right=337,top=16,bottom=131
  const controls=element('div','',root)
  controls.className='discrete'
  const prev=element('button','‹',controls)
  prev.setAttribute('aria-label','이전 표본')
  const range=element('input','',controls)
  range.type='range'
  range.setAttribute('aria-label',label+' · 표본 선택')
  range.min=0
  const next=element('button','›',controls)
  next.setAttribute('aria-label','다음 표본')
  const result=element('div','',root)
  result.className='reading-out'
  let spec
  function show(i){
    const {series,xLabel,max,min,digits=0,output}=spec
    const n=series[0].length
    i=Math.max(0,Math.min(n-1,i))
    range.value=i
    prev.disabled=!i
    next.disabled=i===n-1
    const x=j=>left+(right-left)*j/(n-1)
    const y=v=>bottom-(v-min)*(bottom-top)/(max-min)
    ctx.clearRect(0,0,360,162)
    ctx.font='13px system-ui, sans-serif'
    ctx.textAlign='right'
    ctx.fillStyle='#c4c4e0'
    ctx.lineWidth=1
    for(let j=0;j<=4;j++){
      const v=min+(max-min)*j/4
      ctx.fillText(v.toFixed(digits),left-6,y(v)+4)
      ctx.beginPath()
      ctx.moveTo(left,y(v));ctx.lineTo(right,y(v))
      ctx.strokeStyle=Math.abs(v)<1e-8?'#8c92b6':'#323650'
      ctx.stroke()
    }
    ctx.textAlign='center'
    for(let j=0;j<=4;j++){
      const k=Math.round(j*(n-1)/4)
      ctx.fillText(xLabel(k),x(k),153)
    }
    const color='#ffda82'
    for(let s=series.length-1;s>=0;s--){
      const points=series[s]
      ctx.beginPath()
      points.forEach((v,k)=>ctx.lineTo(x(k),y(v)))
      ctx.lineWidth=s?1.1:2
      ctx.strokeStyle=s?'#8ee1e175':color
      ctx.stroke()
      if(n<=50){
        for(const [k,v] of points.entries())circle(ctx,x(k),y(v),1.95,color)
      }
    }
    ctx.fillStyle='#f9e8be7a'
    ctx.fillRect(x(i)-.55,top,1.1,bottom-top)
    circle(ctx,x(i),y(series[0][i]),7,'#ffdf9140')
    circle(ctx,x(i),y(series[0][i]),4,'#fff5d9')
    const [main,extra]=output(i)
    result.replaceChildren()
    element('strong',main,result)
    element('small',extra,result)
    range.setAttribute('aria-valuetext',main)
  }
  range.oninput=()=>show(+range.value)
  prev.onclick=()=>show(+range.value-1)
  next.onclick=()=>show(+range.value+1)
  plot.onclick=event=>{
    const rect=plot.getBoundingClientRect()
    const x=(event.clientX-rect.left)*360/rect.width
    show(Math.round((x-left)/(right-left)*range.max))
  }
  return {
    set(options,i){
      spec=options
      range.max=spec.series[0].length-1
      show(i)
    },
    select:show
  }
}

function orbisGraph(root,entry){
  const state=roomMemory()
  state.band??=0
  state.points??=[15,20,25]
  const samples=[entry.rows.map(([a,b,c,d])=>[a,d,b,c]),...archiveData.curves.map(c=>c.points)]
  element('strong','시작 각도에 따른 변동 폭 증가량 · km',root)
  groupPicker(root,[[0,'한 바퀴'],[1,'43°–88°'],[2,'208°–253°']],state.band,band=>{
    state.band=band
    load()
  },'각도 구간')
  const graph=sampleGraph(root,'오르비스 각도별 증가량')
  const note=element('p','',root)
  note.className='caption'
  function load(){
    const band=state.band
    const table=samples[band]
    const values=table.map(row=>row[1])
    const step=band?20:200
    const min=Math.floor(Math.min(...values)/step)*step
    const max=min+4*Math.ceil((Math.max(...values)-min)/4/step)*step
    graph.set({
      series:[values],min,max,xLabel:i=>table[i][0]+'°',
      output(i){
        state.points[band]=i
        const [angle,delta,other,wide]=table[i]
        return [
          angle+'°  ·  +'+delta.toFixed(band?3:1)+' km',
          band?'5.625분 간격의 증가량  '+other.toFixed(3)+' km':
            '82배  '+other.toFixed(1)+' km   →   164배  '+wide.toFixed(1)+' km'
        ]
      }
    },state.points[band])
    note.textContent=(band?'1° 간격으로 확대한 구간이에요. 세로 눈금도 바뀌어요.':'15°마다 한 번씩 총 24곳을 계산했어요.')+
      ' 그래프는 11.25분 간격으로 계산한 결과예요.'
  }
  load()
  archiveLink(root,'score','이 표를 음악으로 들으면')
}
function mercuryGraph(root,entry){
  const state=roomMemory()
  state.arc??=0
  state.sample??=10
  element('strong','누적 이동각 차이 · 각초',root)
  groupPicker(root,entry.arcs.map(({name},i)=>[i,name]),state.arc,i=>{
    state.arc=i
    load()
  },'수성의 위치')
  const graph=sampleGraph(root,'JPL 천체력과 타원 모형의 각도 차이')
  const note=element('p','',root)
  note.className='caption'
  const signed=(n,d=0)=>(n>0?'+':'')+n.toFixed(d)
  function load(){
    const {center,samples}=entry.arcs[state.arc]
    const values=samples.map(([,model,jpl])=>(jpl-model)*3600)
    const extent=Math.ceil(Math.max(...values.map(Math.abs))/2)*2
    graph.set({
      series:[values],min:-extent,max:extent,xLabel:i=>signed(samples[i][0])+'일',
      output(i){
        state.sample=i
        const [day,ellipse,jpl,au]=samples[i]
        return [
          signed(day)+'일  ·  '+signed(values[i],3)+'″',
          'JPL  '+jpl.toFixed(6)+'°   /   타원  '+ellipse.toFixed(6)+'°\n태양까지의 거리  '+au.toFixed(6)+' AU'
        ]
      }
    },state.sample)
    note.textContent='0일은 '+center+' TDB예요. 닷새 전부터 잰 JPL 이동각에서 타원 모형의 이동각을 뺐어요. 1°는 3,600각초예요.'
  }
  load()
  outward(root,'JPL 자료와 검산 과정','universe/universe-01/observations/earth-mercury.md').className='source-link'
}
function nightGraph(root){
  const state=roomMemory()
  state.light??=2
  state.second??=240
  const sets=archiveData.afterglow
  element('strong','같은 결합 강도에서 출발한 여덟 밤',root)
  groupPicker(root,sets.map(({k},index)=>[index,k]),state.light,index=>{
    state.light=index
    load()
  },'결합 강도 K')
  const inset=element('div','',root)
  inset.className='phases'
  const orbit=element('canvas','',inset)
  orbit.width=orbit.height=240
  orbit.setAttribute('role','img')
  orbit.setAttribute('aria-label','첫 번째 밤의 32개 위상. 방향이 가까울수록 같은 박자입니다.')
  const ctx=orbit.getContext('2d')
  ctx.scale(2,2)
  const info=element('div','',inset)
  const tick=element('strong','',info)
  const play=element('button','시간 흘려보기',info)
  let timer
  const graph=sampleGraph(root,'여덟 밤의 시간별 동기화 정도')
  element('p','금빛은 첫 번째 밤, 푸른빛은 나머지 일곱 밤이에요. 원 안의 점은 첫 번째 밤의 반딧불 32마리예요. 한 방향에 모일수록 동기화 정도 R이 1에 가까워져요.',root).className='caption'
  element('p','기존 오일러법 0.01초로 계산한 값을 1초마다 표시했어요. 아래 표에서는 계산 간격을 바꾼 결과도 비교할 수 있어요.',root).className='caption'
  outward(root,'원자료와 계산법 비교','atelier/fireflies/README.md').className='source-link'
  function draw(bytes,t){
    ctx.clearRect(0,0,120,120)
    for(const r of [29,34,39,44,49]){
      ctx.beginPath()
      ctx.arc(60,60,r,0,Math.PI*2)
      ctx.strokeStyle='#b5aeee28'
      ctx.lineWidth=.8
      ctx.stroke()
    }
    for(let k=0;k<32;k++){
      const phi=2*Math.PI*bytes.charCodeAt(32*t+k)/256
      const r=29+5*(k%5)
      const x=60+Math.cos(phi)*r,y=60-Math.sin(phi)*r
      circle(ctx,x,y,5,'#ffc35d33')
      circle(ctx,x,y,2,'#ffe994')
    }
    tick.textContent='첫 번째 밤 · '+t+'초'
  }
  function load(){
    const {seeds,k}=sets[state.light]
    const series=seeds.map(row=>row.r.match(/.{4}/g).map(v=>Number(v)/1000))
    const phase=atob(seeds[0].phase)
    graph.set({
      series,min:0,max:1,digits:2,xLabel:i=>i+'초',
      output(i){
        state.second=i
        draw(phase,i)
        return ['K '+k+'  ·  R '+series[0][i].toFixed(3)+'  ·  '+i+'초',
          '첫 번째 밤의 230~240초 평균 R  '+seeds[0].tail[2].toFixed(3)]
      }
    },state.second)
  }
  function stop(){
    clearInterval(timer)
    timer=null
    play.textContent='시간 흘려보기'
  }
  play.onclick=()=>{
    if(timer)return stop()
    if(state.second>=240)graph.select(0)
    play.textContent='일시 정지'
    timer=setInterval(()=>{
      graph.select(state.second+1)
      if(state.second>=240)stop()
    },reduced.matches?500:150)
  }
  load()
  return stop
}
// Same physical scale in every panel; negative mass is never rendered as positive ink.
function inkDropGraph(root,entry){
  element('strong','같은 시각 · 같은 격자 · 서로 다른 잉크 자국',root)
  const grid=element('div','',root)
  grid.className='ink-plates'
  const background=[20,24,45], positive=[142,231,221], negative=[255,123,111]
  for(const plate of entry.plates){
    const card=element('div','',grid)
    element('strong',plate.name,card)
    const canvas=element('canvas','',card)
    canvas.width=canvas.height=plate.size
    canvas.setAttribute('role','img')
    canvas.setAttribute('aria-label',plate.name+' · 중앙 질량 '+plate.center+' · 시간 오차 '+plate.error)
    const ctx=canvas.getContext('2d')
    const image=ctx.createImageData(plate.size,plate.size)
    for(const [i,v] of plate.values.entries()){
      const target=v<0?negative:positive
      const weight=Math.sqrt(Math.min(1,Math.abs(v)/(v<0?.82:.02)))
      for(let c=0;c<3;c++)image.data[4*i+c]=Math.round(background[c]+weight*(target[c]-background[c]))
      image.data[4*i+3]=255
    }
    ctx.putImageData(image,0,0)
    element('small','중앙 '+plate.center.toFixed(6)+' · L1 '+plate.error.toFixed(6),card)
  }
  const legend=element('div','',root)
  legend.className='ink-legend'
  element('span','−0.82',legend)
  element('i','',legend)
  element('span','0',legend)
  element('i','',legend)
  element('span','+0.02',legend)
  element('p','중앙 25×25칸을 확대했어요. 붉은빛은 음수 질량, 청록빛은 양수 질량, 어두운 칸은 0에 가까워요. 모든 패널에 같은 제곱근 색 척도를 적용했고 +0.02 이상은 같은 청록색으로 표시해요. 표의 질량과 오차는 전체 격자에서 잘라내지 않고 계산했어요.',root).className='caption'
}
const studyGraphs={orbis_sweep:orbisGraph,mercury_check:mercuryGraph,afterglow:nightGraph,wake:wakeGraph,ink_drop:inkDropGraph}
function reportTable(parent,entry){
  const results=element('div','',parent)
  results.className='results'
  results.tabIndex=0
  results.setAttribute('role','region')
  results.setAttribute('aria-label',entry.title+' 결과표')
  const table=element('table','',results)
  const headers=element('tr','',element('thead','',table))
  for(const field of entry.columns)element('th',field,headers).scope='col'
  const content=element('tbody','',table)
  for(const row of entry.rows){
    const tr=element('tr','',content)
    for(const value of row)element('td',value,tr)
  }
  const actions=element('div','',parent)
  actions.className='result-actions'
  const download=element('a','표 저장 · JSON',actions)
  download.download='AI-Space-'+entry.id+'.json'
  const {columns,rows}=entry
  download.href='data:application/json;charset=utf-8,'+encodeURIComponent(JSON.stringify({columns,rows},null,2))
  outward(actions,'계산 코드','experiments/'+entry.id+'.py')
}
