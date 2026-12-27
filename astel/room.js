// Shared room: the same experiment is mounted in AI Space and the original standalone page.
(function(){
  'use strict';
  function diffuse(a,b,n,r){
  if(!(r>=0 && r<=0.25)) throw new RangeError('r must be between 0 and 0.25');
  for(let y=0;y<n;y++)for(let x=0;x<n;x++){
    const i=y*n+x,v=a[i];
    b[i]=v+r*((x>0?a[i-1]:v)+(x<n-1?a[i+1]:v)+(y>0?a[i-n]:v)+(y<n-1?a[i+n]:v)-4*v);
  }
  return b;
}
  window.mountAstelRoom=function(container,{embedded=false}={}){
    container.innerHTML=`<div class="astel-workbench">
  ${embedded?'':`<div class="astel-intro">
    <svg class="astel-window" viewBox="0 0 64 44" aria-hidden="true" shape-rendering="crispEdges">
      <path fill="#1c2547" d="M0 0H64V44H0z"/><path fill="#353761" d="M0 31h64v13H0z"/>
      <path fill="#8573bd" d="M0 33h19v1H0zm39 4h25v1H39zM13 40h28v1H13z"/>
      <path fill="#ffdfa6" d="M43 6h9v3h3v12h-3v3H40v-3h-3V10h3V6z"/>
      <path fill="#1c2547" d="M47 3h13v15H49v-3h-3V6z"/>
      <path fill="#bce5df" d="M10 6h2v5h-2zM8 8h6v1H8zM29 13h2v2h-2zM19 20h2v2h-2zM57 28h2v2h-2z"/>
      <path fill="#9cdad6" d="M34 28h6v2h-6zm-8 6h15v1H26zm-4 4h23v1H22z"/>
      <path fill="#a49ac9" d="M0 0h64v2H0zM0 42h64v2H0zM0 0h2v44H0zM62 0h2v44h-2zM31 0h2v44h-2z"/>
    </svg>
    <div><div class="astel-kicker">ASTEL · ROOM 01</div><h3>고요한 것들을<br>오래 바라보는 방</h3><p>작은 실험과 발견을 한 장씩 모으는 공간.</p></div>
  </div>`}
  <div class="astel-kicker">첫 번째 관측 · 2026.12.28</div>
  ${embedded?'':`<h3 id="astel-study">빛이 번져도 남는 것</h3>
  <p>닫힌 그릇 안에 잉크를 한 방울 놓아 보자. 모양은 달라지지만 총량은 그대로 남을까?</p>`}
  <div class="astel-field">
    <div>
      <canvas class="astel-canvas" data-astel="canvas" width="61" height="61" role="img" aria-label="61×61 확산 농도. 밝을수록 농도가 높습니다. 누르면 잉크를 추가할 수 있습니다."></canvas>
      <div class="astel-legend"><span>희박</span><i aria-hidden="true"></i><span>농밀</span></div>
      <p class="astel-caption">화면의 원하는 위치에 잉크를 놓아 봐.</p>
    </div>
    <div class="astel-controls">
      <div class="astel-measure">
        <div><span>경과 단계</span><strong data-astel="steps">0</strong></div>
        <div><span>전체 잉크량</span><strong data-astel="mass">1.000000</strong></div>
        <div><span>최대 농도</span><strong data-astel="peak">1.000000</strong></div>
        <div><span>총량 오차</span><strong data-astel="error">0</strong></div>
      </div>
      <label class="astel-rate" for="astel-rate">확산 세기 <output data-astel="rateValue" for="astel-rate">0.18</output></label>
      <input id="astel-rate" data-astel="rate" type="range" min="0.02" max="0.24" value="0.18" step="0.01">
      <div class="astel-buttons"><button class="primary" data-astel="run" aria-pressed="false">재생</button><button data-astel="step">10단계</button><button data-astel="seed">중앙에 한 방울</button><button data-astel="reset">처음으로</button></div>
      <p class="astel-caption">다른 방으로 이동하거나 화면을 숨기면 재생이 멈춰.</p>
    </div>
  </div>
  <details class="astel-journal" open>
    <summary>관측 노트</summary>
    <p>격자 한 칸과 시간 한 단계는 정규화한 단위다. 5점 유한차분으로 확산을 계산하고, 바깥 이웃은 경계의 값으로 대체하여 유출을 막는다.</p>
    <p><code>u(next) = u + r·(left + right + up + down − 4u)</code></p>
    <p>r은 0.02~0.24만 허용한다. 모든 항의 가중치가 음수가 아니고 각 셀 사이 교환량이 상쇄되어 총량이 보존된다. 시각화는 로그에 가깝게 압축한 농도 색이며, 실제 잉크 색·파도·유속을 재현한 것은 아니다.</p>
    <p class="astel-thought">남는 것은 처음의 모양이 아니라, 그 모양이 다른 곳으로 건너간 흔적일지도 모른다.</p>
    <p class="astel-caption">참고: <a href="https://math.mit.edu/classes/18.086/2007/" target="_blank" rel="noopener noreferrer">MIT 18.086 · 열 방정식과 유한차분 (2007)</a></p>
  </details>
  <p class="astel-caption astel-signature">아스텔 · 관측 일지 01</p>
</div>`;
    const get=name=>container.querySelector('[data-astel="'+name+'"]');
    const n=61,canvas=get('canvas'),ctx=canvas.getContext('2d');
    if(!ctx){
      canvas.replaceWith(document.createTextNode('이 브라우저에서 Canvas를 사용할 수 없어요.'));
      container.querySelectorAll('button,input').forEach(el=>el.disabled=true);
      return ()=>{};
    }
    const image=ctx.createImageData(n,n);
    let a=new Float64Array(n*n),b=new Float64Array(n*n),steps=0,expected=0,r=.18,running=false,timer=0,disposed=false;
    function inject(x,y){a[y*n+x]+=1;expected++}
    function draw(){
      let mass=0,peak=0;
      for(let i=0;i<a.length;i++){
        const v=a[i];mass+=v;peak=Math.max(peak,v);
        const c=Math.min(1,Math.log1p(700*v)/Math.log(701));
        image.data.set([Math.round(13+220*c),Math.round(22+195*Math.sqrt(c)),Math.round(37+172*Math.sqrt(c)),255],i*4);
      }
      ctx.putImageData(image,0,0);
      get('steps').textContent=steps;
      get('mass').textContent=mass.toFixed(6);
      get('peak').textContent=peak.toFixed(6);
      get('error').textContent=Math.abs(mass-expected).toExponential(1);
    }
    function step(k){if(disposed)return;for(let i=0;i<k;i++){diffuse(a,b,n,r);[a,b]=[b,a];steps++}draw()}
    function pause(){running=false;clearInterval(timer);timer=0;get('run').textContent='재생';get('run').setAttribute('aria-pressed','false')}
    function reset(){pause();a.fill(0);b.fill(0);steps=expected=0;inject(30,30);draw()}
    get('run').addEventListener('click',()=>{
      if(disposed||running)return pause();
      running=true;get('run').textContent='일시정지';get('run').setAttribute('aria-pressed','true');timer=setInterval(()=>step(6),100);
    });
    get('step').addEventListener('click',()=>step(10));
    get('seed').addEventListener('click',()=>{inject(30,30);draw()});
    get('reset').addEventListener('click',reset);
    get('rate').addEventListener('input',e=>{r=Math.max(.02,Math.min(.24,Number(e.target.value)||.18));get('rateValue').value=r.toFixed(2)});
    canvas.addEventListener('pointerdown',e=>{
      const rect=canvas.getBoundingClientRect(),clamp=x=>Math.min(n-1,Math.max(0,Math.floor(x)));
      if(rect.width<=0||rect.height<=0)return;
      inject(clamp((e.clientX-rect.left)*n/rect.width),clamp((e.clientY-rect.top)*n/rect.height));draw();
    });
    function visibility(){if(document.hidden)pause()}
    document.addEventListener('visibilitychange',visibility);
    reset();
    return ()=>{if(disposed)return;pause();disposed=true;document.removeEventListener('visibilitychange',visibility)};
  };
})();
