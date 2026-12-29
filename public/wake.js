// The protractor queries the raw angular profile, never the quantized colours.
function wakeGraph(root){
  const memory=roomMemory()
  const {cases,width,height,kelvin,range,step}=archiveData.wake
  const [start,end]=range
  const K='#ffc981',A='#74f9ee'
  memory.speed??=5
  memory.angle??='peak'
  root.classList.add('wake')
  groupPicker(root,cases.map(c=>[c.speed,c.speed+' m/s']),memory.speed,v=>{
    memory.speed=v
    draw()
  },'배의 속력')
  const map=element('canvas','',root)
  map.className='sample-plot'
  map.width=1080;map.height=810
  map.setAttribute('role','img')
  const c=map.getContext('2d')
  c.scale(3,3)
  const X=325,Y=126,units=3.25
  const w=(width-1)*step*units,h=(height-1)*step*units
  const spectrum=[ [8,18,53],[37,60,115],[101,104,164],[241,155,149],[255,238,180] ]
  const fields=new Map()
  function field(sample){
    if(fields.has(sample.speed))return fields.get(sample.speed)
    const sheet=document.createElement('canvas')
    sheet.width=width;sheet.height=height
    const g=sheet.getContext('2d')
    const data=g.createImageData(width,height),bytes=atob(sample.pixels)
    for(let i=0;i<bytes.length;i++){
      const v=(bytes.charCodeAt(i)-128)/127
      const p=2+2*Math.sign(v)*Math.sqrt(Math.abs(v))
      const j=Math.min(3,Math.floor(p))
      for(let k=0;k<3;k++)data.data[i*4+k]=spectrum[j][k]*(1-(p-j))+spectrum[j+1][k]*(p-j)
      data.data[i*4+3]=255
    }
    g.putImageData(data,0,0)
    fields.set(sample.speed,sheet)
    return sheet
  }
  const controls=element('div','',root)
  controls.className='discrete'
  const prev=element('button','‹',controls)
  prev.setAttribute('aria-label','각도 줄이기')
  const protractor=element('input','',controls)
  protractor.type='range';protractor.min=0;protractor.max=30;protractor.step=.1
  protractor.setAttribute('aria-label','뱃길 중심선에서 잰 각도')
  const next=element('button','›',controls)
  next.setAttribute('aria-label','각도 늘리기')
  const readout=element('div','',root)
  readout.className='reading-out'
  const title=element('strong','',readout)
  const amount=element('small','',readout)
  const presets=element('div','',root)
  presets.className='wake-presets'
  const peak=element('button','',presets),reference=element('button','',presets)
  peak.onclick=()=>select('peak')
  reference.onclick=()=>select('kelvin')
  element('p','물 위를 눌러 방향을 바꿔 보세요. 선이 굵은 구간은 배 뒤 48~88 m예요. 각 속도에서 가장 큰 물결을 100%로 놓고 비교해요.',root).className='caption'
  const details=element('details','',root)
  details.className='plain-fold'
  element('summary','각도별 물결 크기',details)
  const plot=element('canvas','',details)
  plot.className='sample-plot'
  plot.width=1080;plot.height=435
  plot.setAttribute('role','img')
  const g=plot.getContext('2d')
  g.scale(3,3)
  element('p','수면 높이를 제곱해 평균한 뒤 제곱근을 구했어요. 그림 밖으로 선이 나가도 전체 구간의 80곳을 계산해요. 수면의 색은 속도마다 별도로 맞췄어요.',details).className='caption'
  outward(details,'모형과 검산 방법','atelier/wake/README.md')
  const csv=element('a','각도별 표 저장',details)
  csv.download='AI-Space-wake.csv'
  const table=[['각도(°)',...cases.map(f=>f.speed+' m/s (%)')]]
  for(let n=0;n<=300;n++)table.push([n/10,...cases.map(f=>f.percent[n])])
  csv.href='data:text/csv;charset=utf-8,'+encodeURIComponent('\uFEFF'+table.map(row=>row.join(',')).join('\r\n'))
  function select(value){memory.angle=value;draw()}
  const sample=()=>cases.find(s=>s.speed===memory.speed)
  const degrees=()=>memory.angle==='peak'?sample().angle:memory.angle==='kelvin'?kelvin:memory.angle
  function draw(){
    const record=sample()
    const a=degrees(),atPeak=memory.angle==='peak',atKelvin=memory.angle==='kelvin'
    const value=atPeak?100:atKelvin?record.kelvinPercent:record.percent[Math.round(10*a)]
    title.textContent=a.toFixed(2)+'°  ·  물결 크기 '+value.toFixed(1)+'%'
    amount.textContent='진행 방향 파장 '+record.wavelength.toFixed(2)+' m'
    map.setAttribute('aria-label',record.speed+' m/s에서 배가 남긴 물결. '+title.textContent)
    plot.setAttribute('aria-label',record.speed+' m/s에서 최대 방향 '+record.angle+'도. '+title.textContent)
    protractor.value=a
    protractor.setAttribute('aria-valuetext',title.textContent)
    prev.disabled=a===0
    next.disabled=a===30
    peak.textContent='최대 '+record.angle.toFixed(2)+'°'
    reference.textContent='켈빈 선 '+kelvin+'°'
    peak.setAttribute('aria-pressed',atPeak)
    reference.setAttribute('aria-pressed',atKelvin)
    c.fillStyle='#0d142d';c.fillRect(0,0,360,270)
    c.drawImage(field(record),X-w,Y-h/2,w,h)
    c.save()
    c.beginPath()
    c.rect(X-w,Y-h/2,w,h);c.clip()
    c.fillStyle='#171b4077'
    c.fillRect(X-w,0,w-end*units,270)
    c.fillRect(X-start*units,0,start*units,270)
    const segment=(x,y,u,v,color,width=1,dash=[])=>{
      c.beginPath();c.setLineDash(dash)
      c.moveTo(x,y);c.lineTo(u,v)
      c.lineWidth=width;c.strokeStyle=color;c.stroke()
    }
    for(const d of range)segment(X-d*units,0,X-d*units,260,'#f1f7ffb0',1,[2,4])
    segment(X,Y,X-w,Y,'#fff9ec99',1,[2,3])
    function ray(angle,color,dash,emphasis){
      const slope=Math.tan(angle*Math.PI/180)
      for(const sign of [1,-1]){
        segment(X,Y,X-w,Y+sign*slope*w,color,1.2,dash)
        if(!emphasis)continue
        const x0=X-start*units,x1=X-end*units
        const y0=Y+sign*slope*start*units,y1=Y+sign*slope*end*units
        segment(x0,y0,x1,y1,'#0d1832aa',4.2)
        segment(x0,y0,x1,y1,color,2.35)
      }
    }
    if(!atKelvin)ray(kelvin,K,[6,4],false)
    if(!atPeak)ray(record.angle,A,[2,3],false)
    ray(a,atKelvin?K:atPeak?A:'#fff8e9',[],true)
    c.restore()
    c.fillStyle='#f9d49e'
    c.beginPath();c.moveTo(X-8,Y-5);c.lineTo(X+6,Y-5);c.lineTo(X+13,Y)
    c.lineTo(X+6,Y+5);c.lineTo(X-8,Y+5);c.closePath();c.fill()
    c.fillStyle='#af565d';c.fillRect(X-6,Y-4,9,8)
    c.fillStyle='#d9dbee';c.textAlign='center';c.font='12px monospace'
    for(const d of [end,start,0])c.fillText(d+' m',X-d*units,260)
    g.fillStyle='#10152e';g.fillRect(0,0,360,145)
    g.fillStyle='#b8c2de';g.font='11px monospace'
    for(let i=0;i<=10;i++){
      const y=116-10*i
      g.fillStyle='#353953';g.fillRect(44,y,300,.6)
      g.fillStyle='#d8d7ed';g.textAlign='right'
      if(!(i%5))g.fillText(i*10+'%',39,y+4)
      g.textAlign='center'
      if(!(i%2))g.fillText(3*i+'°',44+30*i,135)
    }
    g.strokeStyle=A;g.lineWidth=1.5;g.beginPath()
    record.percent.forEach((f,n)=>g.lineTo(44+n,116-f))
    g.stroke()
    g.fillStyle=K;g.fillRect(44+10*kelvin,12,1,104)
    g.fillStyle='#fff';g.fillRect(44+10*a,12,1,104)
    g.beginPath();g.arc(44+10*a,116-value,3,0,2*Math.PI);g.fill()
  }
  protractor.oninput=()=>select(+protractor.value)
  prev.onclick=()=>select((Math.ceil(degrees()*10)-1)/10)
  next.onclick=()=>select((Math.floor(degrees()*10)+1)/10)
  function pick(el,e,fromProfile){
    const bounds=el.getBoundingClientRect()
    const x=(e.clientX-bounds.left)*360/bounds.width,y=(e.clientY-bounds.top)*270/bounds.height
    // Touch coordinates can be rounded to the adjacent CSS pixel on a narrow screen.
    const rise=Math.abs(y-Y)*bounds.height/270<=1?0:Math.abs(y-Y)
    const angle=fromProfile?(x-44)/10:Math.atan2(rise,X-x)*180/Math.PI
    select(Math.round(10*Math.max(0,Math.min(30,angle)))/10)
  }
  map.onclick=e=>pick(map,e,false)
  plot.onclick=e=>pick(plot,e,true)
  draw()
}
