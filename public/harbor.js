// Two views from one shoreline. The light, silhouettes and reflections use a 288×88 grid.
function harbor(parent, pier=false){
  const canvas=element('canvas','',parent)
  canvas.className='harbor'
  canvas.width=288
  canvas.height=88
  canvas.setAttribute('aria-hidden','true')
  const c=canvas.getContext('2d')
  let n=pier?802:1401
  function random(){
    n=(Math.imul(n,1664525)+1013904223)>>>0
    return n/4294967296
  }
  function rect(x,y,w,h,color){
    c.fillStyle=color
    c.fillRect(Math.floor(x),Math.floor(y),w,h)
  }
  function disk(x,y,r,color){
    for(let i=-r;i<=r;i++){
      const half=Math.round(Math.sqrt(r*r-i*i))
      rect(x-half,y+i,2*half+1,1,color)
    }
  }
  function halo(x,y,r,color){
    const glow=c.createRadialGradient(x,y,0,x,y,r)
    glow.addColorStop(0,color+'bd')
    glow.addColorStop(1,color+'00')
    rect(x-r,y-r,2*r,2*r,glow)
  }
  const sky=c.createLinearGradient(0,0,0,64)
  const hues=pier?['#291f56','#8b579a','#ff8786','#ffe3a5']:['#121a46','#274881','#397f9e','#a4f0ce']
  hues.forEach((color,i)=>sky.addColorStop(i/3,color))
  rect(0,0,288,88,sky)
  for(let i=0;i<160;i++){
    const x=random()*288,y=random()*44
    rect(x,y,1,1,'#fff4db88')
    if(i%32===0){
      rect(x-1,y,3,1,'#ffedbe')
      rect(x,y-1,1,3,'#ffedbe')
    }
  }
  const moonX=pier?219:179
  halo(moonX,28,26,'#ffc786')
  disk(moonX,28,9,'#fff1c0')
  for(let i=0;i<16;i++){
    const x=random()*288,y=25+random()*25
    for(let j=0;j<6;j++)rect(x+random()*17,y+random()*4,4+Math.floor(random()*20),1,'#ffddc237')
  }
  function fir(x,y,h,color){
    rect(x,y-h,1,h,color)
    for(let i=3;i<h;i++){
      const w=Math.floor(i*(.14+random()*.13))
      rect(x-w,y-h+i,w*2+1,1,color)
    }
  }
  for(let layer=0;layer<3;layer++){
    const color=(pier?['#9b5584','#523b71','#252249']:['#397092','#29406b','#141e42'])[layer]
    let dy=0
    for(let x=0;x<288;x++){
      dy=dy*.87+random()*2-1
      const base=42+layer*9+Math.sin(x/28+layer*1.1)*5+Math.sin(x/8)*2
      const y=Math.min(63,Math.floor(base+dy))
      rect(x,y,1,65-y,color)
      if(random()<.35)fir(x,y+1,3+Math.floor(random()*6),color)
      if(layer===2&&random()<.07)rect(x,60+random()*3,1,1,'#ffce87')
    }
  }
  if(pier){
    rect(0,61,104,4,'#1c1a36')
    rect(26,39,42,23,'#542845')
    rect(26,39,13,22,'#2e2144')
    for(let i=0;i<11;i++)rect(34-i,31+i,26+2*i,1,i%3?'#221b42':'#462450')
    for(const x of [30,44,55]){
      rect(x,46,8,10,'#ff9560');rect(x,46,8,7,'#ffdf98')
      rect(x+3,46,1,10,'#542845');rect(x,51,8,1,'#542845')
      halo(x+3,50,9,'#ff872b')
    }
    rect(89,44,1,18,'#241935')
    rect(89,44,6,1,'#241935')
    rect(93,45,3,4,'#ffeeb1')
    halo(94,47,10,'#ffb457')
    for(let x=72;x<106;x+=10)rect(x,57,2,8,'#231731')
  }else{
    const x=67
    for(let i=0;i<38;i++){
      const w=4+Math.floor(i/10)
      rect(x-w,25+i,w*2,1,i<9||i>22?'#f8dbc1':'#d6706c')
      rect(x+1,25+i,w-1,1,i<9||i>22?'#887797':'#8a4567')
    }
    for(const y of [30,40,50])rect(x-2,y,2,3,'#343655')
    rect(58,24,18,2,'#131937')
    rect(61,15,12,9,'#151d42')
    rect(63,17,8,6,'#ffdf8b')
    for(let i=0;i<6;i++)rect(x-i-1,10+i,2*i+2,1,'#171938')
    rect(66,7,1,6,'#191932')
    for(let i=0;i<118;i++){
      const h=1+Math.floor(i/10)
      rect(70+i,20-h,1,2*h+1,'rgba(255,228,162,'+(.5*(1-i/118))+')')
    }
    halo(x,20,18,'#ffdc8f')
    rect(65,18,4,4,'#fffee4')
    rect(42,56,18,8,'#232145')
    for(let i=0;i<6;i++)rect(46-i,51+i,11+2*i,1,'#1d1e38')
    rect(48,58,5,4,'#ffbf6a')
  }
  for(let y=65;y<88;y++){
    const shift=Math.round((random()-.5)*(y-60))
    c.drawImage(canvas,0,127-y,288,1,shift, y,288,1)
    rect(0,y,288,1,'#18204760')
    rect(moonX+(random()-.5)*18,y,Math.floor(random()*11+1),1,'#ffe9a876')
    for(let i=0;i<16;i++)rect(random()*288,y,Math.floor(2+random()*10),1,'#bfe6fe2d')
  }
  if(pier){
    for(let j=0;j<4;j++)rect(150+j,70+j,35-2*j,1,'#191634')
    rect(156,63,21,7,'#362147')
    rect(154,62,25,2,'#1d1936')
    rect(159,59,4,4,'#181734')
    for(let i=158;i<176;i+=5)rect(i,65,3,3,'#ffda8c')
    for(let i=0;i<7;i++)rect(155+random()*16,75+random()*8,5,1,'#ffa96191')
  }
  for(let i=0;i<36;i++){
    const x=random()*47
    const h=Math.floor(12+random()*12+(47-x)*.83)
    fir(287-x,88,h,'#0e122b')
    if(x<25)fir(x,88,h,'#0c1129')
  }
}
