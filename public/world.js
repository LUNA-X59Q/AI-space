// All distances are in landscape pixels.
const canvas = document.querySelector('#world')
const ctx = canvas.getContext('2d')
const still = document.createElement('canvas')
const g = still.getContext('2d')
const reduced = matchMedia('(prefers-reduced-motion: reduce)')
let W,H,water,moon,seed,stars,flies,scene=0,light
function rand(){
  seed=(Math.imul(seed,1664525)+1013904223)>>>0
  return seed/4294967296
}
const {sin,cos,floor,abs,max,min}=Math
function box(x,y,w,h,c){
  g.fillStyle=c
  g.fillRect(floor(x),floor(y),Math.ceil(w),Math.ceil(h))
}
function disk(x,y,r,c){
  for(let i=-r;i<=r;i++){
    let d=floor(Math.sqrt(r*r-i*i)+.35)
    box(x-d,y+i,d*2+1,1,c)
  }
}
function gradient(y,b,colors){
  const fill=g.createLinearGradient(0,y,0,b)
  colors.forEach((color,i)=>fill.addColorStop(i/(colors.length-1),color))
  box(0,y,W,b-y,fill)
}
const palettes=[
 ['#0c1138','#242568','#514398','#ad6cc0','#ffa6a3','#ffdaac'],
 ['#32275c','#74488a','#ce6f90','#ff9575','#ffcb88','#ffe3af'],
 ['#041931','#0e3758','#16607b','#399698','#84d5ba','#ffe6ac']
]
function pine(x,y,h,c,edge){
  let w=h*(.17+rand()*.075)
  box(x-h/200,y-h,h/100,h,c)
  for(let k=0;k<9;k++){
    let u=k/9, b=y-h+h*u*.87, span=w*(.15+u)*(.78+rand()*.42)
    for(let i=-floor(span);i<=span;i++){
      let t=abs(i)/span
      let top=b+h*(.19*t+rand()*.025)
      box(x+i,top,1,1+h*((1-t)*.16+rand()*.034),c)
      if(edge&&i>0&&rand()<.42)box(x+i,top,1,1+rand()*2,edge)
    }
  }
}
function hills(layer,c,shade){
  let drift=0
  for(let x=0;x<W;x++){
    let u=x/W
    drift=drift*.92+rand()*2-1
    let height=12+abs(u-.56)*(72-layer*7)+sin(x*.043+layer*3)*5+sin(x*.091+layer)*2+drift+sin(12*u+layer)*8-layer*5
    let y=water-max(3,height)
    box(x,y,1,water-y,c)
    for(let i=0;i<6;i++){
      let d=rand()*height
      box(x-d*.68,y+d,1+rand()*3,1,shade)
    }
    if(layer>0&&rand()<.45)pine(x,y+4,4+rand()*layer*6,c)
  }
}
function glow(x,y,r,c){
  const grad=g.createRadialGradient(x,y,0,x,y,r)
  grad.addColorStop(0,c);grad.addColorStop(1,c.slice(0,7)+'00')
  g.fillStyle=grad;g.fillRect(x-r,y-r,r*2,r*2)
}
function cabin(x,y){
  g.save();g.translate(x,y)
  box(-24,-21,49,22,'#1a1630')
  for(let i=-20;i<0;i+=3)box(-23,i,47,2,'#673449')
  box(2,-21,22,21,'#3c2038')
  box(-17,-37,5,14,'#241733');box(-18,-37,7,2,'#100f28')
  for(let i=0;i<=19;i++){
    box(-15-i,-39+i,29+i*1.78,2,'#17152f')
    box(-13-i,-39+i,26+i*1.72,1,i%3?'#35305a':'#514278')
    box(13-i,-39+i,i*1.68+1,2,'#52293c')
    box(13-i,-39+i,2,1,'#24142c')
    box(13+i*.74,-39+i,2,2,'#e3825a')
  }
  box(-34,-20,34,2,'#130f28')
  for(let a of [-19,-8,10]){
    let b=a===10?-16:-14
    box(a-1,b-1,9,12,'#20122b')
    box(a,b,7,9,'#ff903a');box(a,b,7,6,'#ffdf79')
    box(a+3,b,1,10,'#773035');box(a,b+4,7,1,'#893935')
    glow(a+3,b+4,13,'#ff762966')
  }
  box(12,-27,3,4,'#ffbe55')
  box(-27,-2,55,3,'#13132b')
  g.restore()
}
function landscape(postcard=false){
  seed=518+scene*547
  H=postcard===true?270:max(270,Math.round(innerHeight/3.4))
  W=postcard===true?480:Math.round(H*innerWidth/innerHeight)
  canvas.width=still.width=W;canvas.height=still.height=H
  water=floor(H*.705);moon=floor(W*.777)
  let my=floor(H*(W<H?.185:.267)),r=floor(min(W*.061,H*.067))
  const p=palettes[scene]
  light=scene===2?'#a8ffdd':'#ffe9c0'
  gradient(0,water,p)
  stars=[];flies=[]
  for(let i=0;i<W*H/195;i++){
    let x=rand()*W,y=rand()**1.4*water*.83
    if(y>H*.49 || x>W*.31&&x<W*.69&&y>H*.21)continue
    if(rand()<.09)stars.push([floor(x),floor(y),rand()*6])
    else box(x,y,1,1,['#c9dfff55','#fff8ed99','#bbcaff35'][i%3])
  }
  glow(moon,my,r*3.7,light+'47')
  for(let i=3;i>0;i--)disk(moon,my,r+i*3,light+'0d')
  disk(moon,my,r,light)
  for(let i=0;i<20;i++){
    let a=rand()*6.28,d=rand()*r*.84
    disk(moon+cos(a)*d,my+sin(a)*d,floor(rand()*r*.18),'#ef987323')
  }
  // Long, terraced clouds, lit from below
  for(let i=0;i<33;i++){
    let x=rand()*W,y=water*(.46+.42*rand()),len=rand()*W*.21+12
    if(x<W*.72&&x+len>W*.28&&y<H*.51)continue
    for(let j=0;j<17;j++){
      let a=rand(),h=rand()*(1-abs(a-.5)*2)*8
      box(x+a*len,y-h,len*.23+rand()*8,h+1,p[2]+'65')
      box(x+a*len,y+rand()*4,len*.16,1,p[5]+'48')
    }
  }
  hills(0,['#80518f','#ba6374','#32788a'][scene],p[4]+'35')
  hills(1,['#533d7c','#804468','#22526b'][scene],'#382e6522')
  hills(2,['#302b5c','#502e54','#183455'][scene],'#17143644')
  for(let x=0;x<W;x++){
    let high=H*(.16*max(0,1-x/W*2.55)+.13*max(0,x/W*3.5-2.5))
    box(x,water-high-2,1,high+3,'#191d43')
    if(rand()<.55)pine(x,water-high,3+rand()*(4+high*.68),'#191d43')
  }
  let cx=floor(W*(W<H?.275:.222)), cy=water-6
  for(let i=0;i<33;i++){
    let x=rand()*cx
    pine(x,cy,12+rand()*H*.3*(1-x/cx*.85),'#101631','#312955')
  }
  cabin(cx,cy)
  for(let x=0;x<cx+32;x++)box(x,cy-2+rand()*3,1,9,'#10132e')
  box(cx+19,water-3,36,2,'#18132d')
  for(let x of [29,47,53])box(cx+x,water-5,2,6,'#18132d')
  box(cx+49,water-12,1,10,'#19152d')
  box(cx+48,water-11,3,4,'#ffcd67');glow(cx+49,water-9,9,'#ff943183')
  // Reflect the actual shoreline in uneven strips.
  gradient(water,H,[p[4],p[2],p[1],'#0b1031'])
  for(let i=0;i<H-water;i++){
    let y=water+i,t=i/(H-water)
    g.globalAlpha=.84-t*.46
    g.drawImage(still,0,water-1-floor(i*1.32),W,1,floor((rand()-.5)*(4+22*t)),y,W,1)
    g.globalAlpha=1
    for(let j=0;j<W/8;j++)box(rand()*W,y,rand()*10,1,j%2?'#0c11384d':p[3]+'39')
    box(moon+(rand()-.5)*(18+t*55)-6,y,3+rand()*16,1,light+'60')
    if(i<36)box(cx+rand()*30-19,y,rand()*9,1,'#ffa35477')
  }
  for(let side of [0,1]){
    for(let i=0;i<5;i++){
      let x=rand()**2*W*.065
      pine(side?W-x:x,water+H*.22,H*(.35+rand()*.42),'#090f27','#24224b')
    }
  }
  for(let side of [0,1]){
    for(let i=0;i<3;i++){
      const x=(i*.044+.006)*W
      const y=H*(.88+i*.017)
      const h=H*([.68,.49,.31][i]+side*.04)
      const trunk=side?W-x:x
      box(trunk,y-h,1,h,'#080e24')
      for(let k=0;k<11;k++){
        const width=(k+1)*min(W*.0044,h*.016)*(k%2?.66:1)
        const top=y-h+k*h*.072
        for(let j=-floor(width);j<=width;j++){
          let t=abs(j)/width
          let b=top+t*h*.092+rand()*2
          box(trunk+j,b,1,h*(.17*(1-t)+.025*rand())+1,'#080e24')
          if(rand()<.24)box(trunk+j,b,1,2,'#24204b')
        }
      }
    }
  }
  for(let x=0;x<W;x++){
    let y=H-H*(.025+.18*(abs(x/W-.5)*2)**3)-sin(x*.07)*3-rand()*4
    box(x,y,1,H-y+1,'#080e24')
    for(let i=0;i<6;i++){
      let h=rand()*12
      box(x+i*.5,y-h,1,h+1,'#090e25')
      if(rand()<.12)box(x+i*.5,y-h,2,2,['#574482','#303569','#9874b4'][i%3])
    }
    if(rand()<.068)flies.push([x,y-rand()*23,rand()*6])
  }
  paint(0)
}
function paint(time){
  ctx.drawImage(still,0,0)
  for(let [x,y,a] of stars){
    ctx.globalAlpha=.55+.45*sin(time*1.9+a)
    ctx.fillStyle='#fff9da'
    ctx.fillRect(x-1,y,3,1);ctx.fillRect(x,y-1,1,3)
  }
  for(let [x,y,a] of flies){
    ctx.globalAlpha=.55+.45*sin(time+a)
    ctx.fillStyle='#ffdf77'
    ctx.fillRect(floor(x+sin(time+a)*3),floor(y+cos(time+a)*3),2,2)
  }
  for(let i=0;i<50;i++){
    ctx.globalAlpha=.38+.35*sin(time*2+i)
    ctx.fillStyle=light
    ctx.fillRect(floor(moon+sin(i*37)*i*.52+sin(i+time)*4),water+i,2+i%8,1)
  }
  let t=time%13
  if(t<1.5)for(let i=0;i<35;i++){
    ctx.globalAlpha=(1-i/35)*sin(t*Math.PI/1.5)
    ctx.fillRect(floor(W*.37-t*73+i*2),floor(H*.04+t*36.5-i),2,1)
  }
  ctx.globalAlpha=1
}
let lastFrame=0
function animate(ms){
  if(!reduced.matches&&document.body.dataset.view!=='more'&&ms-lastFrame>65){paint(ms/1000);lastFrame=ms}
  requestAnimationFrame(animate)
}
window.addEventListener('resize',landscape)
