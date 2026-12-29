function solarSystem(){
  bodyOfRoom.innerHTML=`
    <h3>수성의 서로 다른 열흘</h3>
    <canvas id="inkOrbit" class="board" width="720" height="600" aria-label="수성의 근일점과 원일점 전후 5일씩의 궤도가 쓸고 간 같은 넓이의 두 영역"></canvas>
    <div class="journal"><strong>궤도 일지 01 · 수성</strong>
    <p>태양에 가장 가까울 때와 멀 때, 앞뒤로 닷새씩 잘라 색을 칠했다. 태양에서 본 수성의 이동 각도는 가까운 쪽이 두 배를 넘었다.</p>
    <div class="data" id="inkStats"></div>
    <p>오른쪽은 짧고 넓은 금빛 부채, 왼쪽은 길고 좁은 보랏빛 부채다. 두 조각의 넓이는 같다. 같은 시간에 같은 면적을 쓸고 지나간다는 케플러의 제2법칙을 이렇게 그려 보았다.</p>
    <p class="caption">실제 관측 사진이 아닌 타원 궤도 계산도입니다. 1 AU는 지구와 태양 사이의 대표 거리입니다.</p></div>
    <a class="source-link" href="#research/mercury_check">JPL 천체력과 같은 열흘 비교하기 →</a>
    <h3>네 행성의 일 년</h3>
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
  function eccentric(mean,e){
    let E=mean
    for(let n=0;n<5;n++)E-=(E-e*Math.sin(E)-mean)/(1-e*Math.cos(E))
    return E
  }
  function recordMercury(){
    const [,a,e,period]=planets[0],b=a*Math.sqrt(1-e*e)
    const pen=$('inkOrbit').getContext('2d')
    const x=360+284*e,y=300
    const h=tau*5/period
    pen.beginPath()
    pen.ellipse(360,y,284,284*b/a,0,0,tau)
    pen.strokeStyle='#8884cd'
    pen.lineWidth=2
    pen.stroke()
    const stats=[]
    for(const mid of [0,Math.PI]){
      const color=mid?'#b7a2ff':'#ffd17e'
      pen.beginPath()
      pen.moveTo(x,y)
      for(let i=-50;i<=50;i++){
        const E=eccentric(mid+i*h/50,e)
        pen.lineTo(360+284*Math.cos(E),y-284*b/a*Math.sin(E))
      }
      pen.closePath()
      pen.fillStyle=color+'50'
      pen.fill()
      pen.strokeStyle=color
      pen.stroke()
      const E=eccentric(mid+h,e)
      const half=Math.atan2(b*Math.abs(Math.sin(E)),a*Math.abs(Math.cos(E)-e))
      const angle=(360*half/Math.PI).toFixed(1)+'°'
      stats.push((mid?'원일점 ':'근일점 ')+angle)
      pen.textAlign='center'
      pen.font='bold 25px sans-serif'
      pen.fillStyle=color
      pen.fillText(angle,mid?186:556,y+9)
      circle(pen,mid?76:644,y,8,color)
    }
    circle(pen,x,y,17,'#ffda99')
    $('inkStats').textContent=stats.join(' · ')+' · 각 '+(a*b*h).toFixed(5)+' AU²'
  }
  recordMercury()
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
      const E=eccentric(mean,e)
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
