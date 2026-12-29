// The distant shore is painted once. Wind, the light, the ferry and its reflection move.
;(()=>{
  const {PI,sin,cos,floor,abs,round,min,max}=Math
  const horizon=109
  const palette={
    lake:['#111643','#4b428a','#ab62ad','#ff9b90','#ffdfa9'],
    dawn:['#082447','#1c5c79','#328f9a','#82d9c1','#fff4c7'],
    night:['#070e2e','#1d245a','#3f407a','#805897','#df8e9f']
  }
  function pine(s,x,bottom,h,shade,rng){
    const {box}=s
    box(x,bottom-h,1,h,shade)
    for(let j=3;j<h-1;j++){
      const r=(.68+sin((j/h)**.75*28)*.22)*j*.21
      const edge=rng(.45)+.67
      box(x-r*edge,bottom-h+j,1+r*(edge+rng(.35)+.65),1,shade)
      if(j>12&&rng()<.6)box(x+r*edge,bottom-h+j,1,2,shade)
    }
  }
  function shore(s,mode){
    const {box,light,grad,oval,poly}=s
    const tones=palette[mode],dawn=mode==='dawn',dark=mode==='night'
    const r=s.seed(214)
    box(0,0,320,horizon,grad(0,horizon,tones))
    for(let i=0;i<185;i++){
      const x=r(320),y=r(60)
      box(x,y,1,1,i%9?'#fffee366':'#fff7dc')
    }
    const mx=233,my=35
    light(mx,my,51,dawn?'#a8fff987':'#ffbb8d68')
    for(const d of [26,22,18,15])oval(mx,my,d,d,'#ffeca70e')
    oval(mx,my,11,11,dawn?'#daffec':'#fff1c4')
    for(let i=0;i<21;i++){
      const a=r(2*PI),rad=Math.sqrt(r())*9
      box(mx+rad*cos(a),my+rad*sin(a),r(2)+1,1,'#ffcf9c88')
    }
    // Small banks of cloud, lit only along the lower edges.
    for(let i=0;i<27;i++){
      const x=r(364)-30,y=35+r(57),span=12+r(55)
      for(let j=0;j<8;j++){
        const u=r(span),v=sin(u/span*PI)
        const w=6+r(14),h=1+floor(v*r(7))
        if(abs(y-my-3)<13&&abs(x+u+w/2-mx)<w/2+12)continue
        box(x+u,y-h,w,h,dawn?'#1a55722e':'#513f8839')
        box(x+u+3,y,w*.75,1,dawn?'#cfffd83d':'#ffdbac4d')
      }
    }
    const mountains=dawn?['#62aaba','#3c8395','#245272','#142743']:dark?
      ['#614e86','#433e76','#272955','#131c40']:['#b16a99','#87568e','#4e4078','#272754']
    for(let j=0;j<4;j++){
      let d=0
      for(let x=0;x<320;x++){
        d=d*.81+r(2)-1
        const side=Math.pow(abs(x-145)/175,1.65)
        const y=round(83+7*j-side*(26-3*j)+6*sin(x*.046+j*2)+2.5*cos(x*.093-j)+d)
        box(x,y,1,horizon-y,mountains[j])
        if(j>=2&&r()>.64)pine(s,x,y+4,4+floor(r(8)),mountains[j],r)
        if(j===0&&x%3)box(x,y+1,1,1+r(3),'#ffb69b4a')
      }
    }
    for(let i=0;i<78;i++){
      const x=r(320),y=100+r(8)
      if(x>125&&x<180)continue
      box(x,y,1+r(2),1,i%3?'#ffa476':'#ffed9b')
      if(i%6===0)light(x,y,4,'#ffb07390')
    }
    if(mode!=='lake')return
    // Beacon on the point beyond the channel.
    poly('#131b43',[0,93,18,96,53,94,70,99,83,102,92,109,0,109])
    for(let i=0;i<28;i++){
      const x=floor(r(49))
      pine(s,x,96,12+floor(r(14))+floor((50-x)*.35),'#141c42',r)
    }
    poly('#79517c',[53,98,57,65,64,65,69,99])
    poly('#ffbc91',[59,98,60,66,64,66,68,98])
    box(55,80,11,5,'#be5668')
    box(60,80,6,5,'#ff8772')
    box(60,89,3,5,'#532f59')
    box(61,70,1,3,'#694365')
    box(53,65,15,2,'#3e3458')
    box(55,58,11,7,'#412449')
    box(57,59,7,5,'#ffbd64')
    box(61,59,1,5,'#985258')
    poly('#40294e',[53,58,60,52,68,58])
    box(60,49,1,5,'#4c365d')
    box(60,49,1,1,'#ffb478')
    box(0,horizon-1,320,1,'#1b1d42')
  }
  function landscape(s,t,mode){
    const {c,box,light,seed}=s
    c.drawImage(s.layer('coast-'+mode,p=>shore(p,mode)),0,0)
    const r=seed(3348)
    for(let i=0;i<25;i++){
      const x=r(320),y=r(55)
      const a=sin(i*8+t*1.5)
      if(a>.93){box(x-1,y,3,1,'#ffedd79f');box(x,y-1,1,3,'#fff4b3')}
      if(a>.05)box(x,y,1,1,'#ffeed9')
    }
    if(mode!=='lake')return
    const glow=(cos(t*.93+1)+1)/2
    light(60,61,12+glow*13,'#ff925e8a')
    light(60,61,7,'#fff4bce5')
    box(58,60,6,3,'#fffacc')
    if(glow>.65)box(40,61,41,1,'#ffe6b731')
  }
  function reflection(s,t,mode,cut=horizon){
    const {c,box,grad,seed}=s
    const r=seed(5654)
    const image=s.layer('mirror-source',()=>{})
    image.getContext('2d').drawImage(c.canvas,0,0)
    const water=mode==='night'?['#815886','#3f396e','#24264b','#101533']:
      mode==='dawn'?['#6dcec1','#308e9c','#264169','#0e183a']:['#e38f9e','#8b5d99','#3e3573','#171943']
    box(0,cut,320,180-cut,grad(cut,180-cut,water))
    for(let y=cut;y<180;y++){
      const v=y-cut
      const drift=round((1+v*.075)*(sin(1.8*v+t*3.4)+cos(.57*v-t*2.8)*.68))
      c.globalAlpha=.83-v*.006
      c.drawImage(image,0,cut-1-v,320,1,drift,y,320,1)
      c.globalAlpha=1
      for(let j=0;j<10;j++){
        const x=r(330)-7+drift
        const w=1+r(4+v*.16)
        box(x,y,w,1,j%4?'#221c514d':'#fca2b34d')
      }
      for(const x of [60,233]){
        const w=(2+v*.13)*(.46+r())
        if(r()<.72)box(x-w+r(w)+drift,y,w,1,r()<.4?'#fff5b291':'#ffa08086')
      }
    }
  }
  function fringe(s,t,mode){
    const {box,line,seed,light}=s
    const c=mode==='dawn'?'#0a1631':'#0d102d'
    let r=seed(68)
    for(let side=0;side<2;side++){
      const X=side?319:0,k=side?-1:1
      for(let i=0;i<16;i++){
        const x=r(41)
        pine(s,X+x*k,193,round((1-x/45)*120+r(40)),c,r)
      }
      for(let x=0;x<90;x++){
        const y=round(132+Math.sqrt(x)*5+r(5))
        box(X+x*k,y,1,max(0,180-y),c)
      }
      for(let i=0;i<44;i++){
        const x=X+r(84)*k,y=157+r(24)
        line(x,181,x+sin(i+t*.6)*5,y,c)
        if(i%6===0)box(x+sin(i+t*.6)*5,y,1,3,'#b56779')
      }
    }
    for(let i=0;i<18;i++){
      const x=(i%2?285:38)+r(69)-34+sin(i*3+t)*3,y=116+r(59)+sin(i*2+t*.6)*4
      if(cos(i+t)>.23){light(x,y,4,'#fead657a');box(x,y,1,1,'#ffeb98')}
    }
  }
  function passenger(s,x,time){
    const {box,oval,poly,line}=s
    const off=round(sin(time*8)*.9)
    const ink='#2a2241'
    // A grey bun, bent elbow and the red handbag in the window.
    oval(x-1,11+off,3,3,'#907185')
    oval(x-4,10+off,1,1,'#aea0a1')
    box(x,11+off,2,4,'#d17764')
    box(x+2,12+off,1,1,'#feb174')
    poly(ink,[x-5,22,x-4,16+off,x-1,14+off,x+2,15+off,x+4,22])
    line(x-3,15+off,x+2,16+off,'#ca554a')
    box(x+3,18+off,3,3,'#913f4c')
  }
  function boat(s,t,person){
    const {box,line,oval,poly,light}=s
    const ink='#161331',rim='#a95564'
    // Ship drawn on a 98 × 44 cell. The bow is on the right.
    box(10,25,78,6,'#e6b793')
    box(12,15,70,11,'#ffddaa')
    box(14,15,5,11,'#a76a75')
    box(10,13,74,3,'#503155')
    box(10,13,75,1,'#ec9e84')
    box(23,6,9,7,'#262142')
    box(24,8,7,2,'#c54d56')
    box(69,0,1,9,'#392844')
    box(68,0,3,1,'#fff3ba')
    box(58,8,20,5,'#f09b80')
    box(57,7,21,2,'#392643')
    for(let i=0;i<3;i++)box(60+i*6,9,4,3,'#fff0ac')
    box(29,12,30,1,'#b2656a')
    line(11,11,68,3,'#55385e')
    line(69,3,91,22,'#55385e')
    for(let i=0;i<9;i++){
      const x=14+i*6,y=round(11-i*.85)
      box(x,y,1,2,i%2?'#ffc681':'#f46a68')
      if(i%3===0)light(x,y,4,'#ffac458a')
    }
    for(let i=0;i<8;i++){
      const x=19+i*8
      box(x-1,16,7,8,'#784354')
      box(x,17,5,6,'#ffaf69')
      box(x,17,5,3,'#ffe59c')
      box(x+2,17,1,6,'#ffc27e')
      light(x+2,19,7,'#ffac5d7e')
    }
    if(person){
      box(48,15,28,8,'#ffb260')
      box(48,16,28,3,'#ffe593')
      s.c.save()
      s.c.beginPath()
      s.c.rect(48,15,28,8)
      s.c.clip()
      s.c.translate(13,10)
      s.c.scale(.8,.6)
      passenger(s,54+min(17,t*2.6),t)
      s.c.restore()
      for(let i=0;i<4;i++)box(47+i*10,16,1,8,'#493250')
      box(47,23,30,1,'#372a46')
    }
    box(6,26,84,1,'#795270')
    for(let i=0;i<12;i++)box(7+i*7,24,1,6,'#523851')
    box(5,24,88,1,'#ffd29b')
    poly(ink,[1,28,96,28,88,40,11,40])
    poly('#4e3a61',[4,29,94,29,90,35,10,35])
    box(4,28,90,1,'#f6b57b')
    box(9,35,82,2,rim)
    box(14,38,75,1,'#332644')
    for(let i=0;i<7;i++)box(29+i*6,31,2,1,'#ffcb7c')
    for(let i=0;i<3;i++){
      const x=15+i*31
      line(x-1,25,x,31,ink)
      oval(x,32,3,3,ink);oval(x,32,1,1,'#5d3b54');box(x-1,29,2,1,'#b46663')
    }
    light(90,24,8,'#ff9d50ab')
    box(89,23,2,2,'#fff9aa')
  }
  function ferry(s,x,y,k,t,person=false){
    const {c,box,seed}=s
    const r=seed(213)
    for(let i=0;i<13;i++){
      const a=(i/13+t*.27)%1
      s.oval(x+k*(27-a*30),y+k*(4-10*a+sin(a*8+t)),round(2+a*4),round(1+a*3),'#7755813d')
    }
    c.save();c.translate(round(x),round(y));c.scale(k,k)
    boat(s,t,person)
    c.restore()
    for(let i=0;i<32;i++){
      const v=(r()+t*.19)%1
      box(x+(9-42*v)*k,y+(40+v*3)*k+r(1.5),r(8)*k+1,1,'#ffe1bd78')
    }
  }
  function crossing(s,{shot,t,progress}){
    const mode=shot.image
    landscape(s,t,mode)
    const x=mode==='dawn'?194:34+progress*112
    const y=horizon-40+sin(t*1.7)
    if(mode==='lake')ferry(s,x,y,1,t)
    reflection(s,t,mode)
    if(mode==='lake'){
      const r=s.seed(71)
      for(let i=0;i<64;i++){
        const v=r(40),u=r(75)
        s.box(x+9+u+sin(v+t*4)*3,110+v,r(5)+1,1,i%4?'#f9946a6b':'#fff8ba86')
      }
    }
    fringe(s,t,mode)
  }
  PixelFilm.add('lake',crossing)

  function tower(s,mode){
    const {box,line,poly,seed}=s
    const dark=mode==='night',r=seed(1421)
    const stone=dark?'#574270':'#64839b'
    const white=dark?'#e7b198':'#ffe9bb'
    const roof=dark?'#913954':'#c55357'
    const pineColor=dark?'#1b1c42':'#12344e'
    for(let x=63;x<242;x++){
      const h=round(12*sin(PI*(x-63)/179)+r(2))
      box(x,90-h,1,h,pineColor)
      if(r()<.15&&abs(x-151)>30)pine(s,x,91-h,7+floor(r(19)),pineColor,r)
    }
    // Lens, dome, balcony and a narrow tower dotted with windows.
    poly(stone,[135,83,144,32,160,32,166,83])
    poly(white,[142,83,147,33,160,33,165,83])
    poly('#ffe4a7',[160,33,163,58,166,83,163,82])
    box(138,31,27,3,'#322e4e')
    box(141,28,21,4,'#c36260')
    box(143,16,18,13,'#372c4c')
    box(145,18,14,9,'#ffcc6b')
    for(const i of [148,155])box(i,18,1,9,'#ab6561')
    poly(roof,[140,17,151,9,164,17])
    box(141,16,22,1,'#e08360');line(151,3,151,10,'#352e4a')
    for(let i=0;i<7;i++)box(139+i*4,27,1,5,'#262647')
    box(138,27,27,1,'#262647')
    for(let i=0;i<9;i++)box(146+r(14),36+r(40),3,1,'#78485152')
    for(const y of [40,64]){box(152,y,3,5,'#322e50');box(153,y+1,2,3,'#f9b35a')}
    box(147,73,6,11,'#1b1e3f')
    box(169,68,20,15,'#874554')
    box(171,69,17,14,'#bd6258')
    poly('#151730',[165,69,175,60,186,60,193,69])
    for(const x of [172,178,184])box(x,72,3,5,'#ffcf86')
    box(93,82,121,8,'#181936')
    for(let i=0;i<13;i++)box(106+r(98),85+r(3),2,1,'#a87676')
  }
  function twin(s,{t,progress,shot}){
    const {c,box,light,seed,ease}=s
    const mode=shot.image,night=mode==='night'
    landscape(s,t,mode)
    c.drawImage(s.layer('twin-'+mode,p=>tower(p,mode)),0,0)
    box(141,51,22,8,'#943253')
    box(146,51,16,8,'#ef544b')
    box(160,51,2,8,'#ff8261')
    const v=cos(2*t)*.5+.5
    light(152,22,19+10*v,'#ff974dbd')
    box(149,20,6,5,'#fff7c4')
    if(v>.67)box(130,22,45,1,'#ffdb985f')
    // At the end of the night the reflected red band moves down one real pixel.
    const slip=night&&progress>.83
    const amplitude=night?1+(1-ease(progress*1.8))*10:1.4
    const face=s.layer('twin-reflection',()=>{})
    face.getContext('2d').drawImage(c.canvas,0,0)
    const r=seed(179)
    for(let i=0;i<90;i++){
      const y=i+90,offset=round(amplitude*(.56*sin(i*2.4+3*t)+.45*cos(t*2.7+i*.66)))
      const u=89-i
      const row=slip&&u>=49&&u<=59?u+1:u
      c.drawImage(face,0,row,320,1,offset,y,320,1)
      box(0,y,320,1,night?'#20185155':'#0859684b')
      for(let n=0;n<6;n++){
        const x=r(320)+offset
        box(x,y,r(10)+1,1,n%3?'#15174135':'#b5e0ff42')
      }
    }
    for(let i=0;i<18;i++)box(92+r(112)+sin(t+i)*3,90+r(6),r(7)+2,1,'#ffc7989e')
    if(night&&progress>.81&&progress<.91){
      const dx=(progress-.81)*164
      for(const side of [-1,1])box(152+side*(15+dx),128,5,1,'#ffd88a')
    }
    fringe(s,t,mode)
  }
  PixelFilm.add('dawn',twin)
  PixelFilm.add('night',twin)

  function lamp(s,x,y,t){
    const {box,line,light}=s
    line(x,y-29,x,y,'#1f1731')
    box(x-3,y-9,7,2,'#271d34')
    box(x-5,y-6,11,11,'#a84c52')
    box(x-4,y-6,9,10,'#ff984e')
    box(x-2,y-5,5,8,'#ffec9c')
    box(x-6,y-7,13,2,'#241b34')
    box(x-6,y+4,13,2,'#271934')
    for(const v of [-4,3])box(x+v,y-6,1,10,'#a5433e')
    light(x,y,21+sin(6*t),'#ffa14461')
    light(x,y,12+sin(5*t),'#ff99588e')
    box(x-2,y-3,4,5,'#fffdd3')
  }
  function pier(s,{t,progress}){
    const {box,poly,line,light,seed}=s
    landscape(s,t,'lake')
    box(0,104,320,26,'#403460')
    const dx=progress/.36
    const travel=dx<1?-48*(1-dx)**2:2*sin((dx-1)*8)*Math.exp(-(dx-1)*2)
    const lift=1.3*cos(t*1.6)+2*(dx<1?0:sin((dx-1)*11)*Math.exp(-(dx-1)*3))
    ferry(s,-6+travel,10+lift,3,t,true)
    reflection(s,t,'lake',130)
    // Gangway and mooring posts pass in front of the hull.
    const ink='#101129'
    poly(ink,[175,180,240,139,320,139,320,180])
    for(let j=0;j<6;j++){
      const offset=j*j
      box(244-offset*2,139+offset*1.3,116+offset*2,2+j,'#5c3951')
      line(244-offset*2,139+offset*1.3,320,139+offset*1.3,'#ca766a')
    }
    for(const [x,y] of [[240,122],[286,112],[22,134]]){
      box(x-6,y,14,60,ink)
      box(x+2,y+1,5,59,'#442942')
      box(x-6,y,14,2,'#905360')
      for(let j=0;j<3;j++)line(x-7,y+5+j*3,x+8,y+3+j*3,'#d17e60',2)
      line(x-7,y+2,x-7,y+48,'#2d1b3b')
    }
    for(let i=0;i<46;i++)box(240+i,130-i*.22+sin(i*PI/46)*5,2,3,'#4c2f45')
    // Wooden roof, lamp, and bollard on the right frame the boat.
    box(0,0,320,5,ink)
    for(let i=0;i<8;i++)box(i*41,0,23,8,ink)
    box(304,0,16,180,ink);box(305,8,3,137,'#653144')
    line(303,44,268,7,ink,7)
    lamp(s,282,36+sin(t*1.6),t)
    light(282,35,53,'#ff78442b')
    const r=seed(1045)
    for(let i=0;i<37;i++)box(283+sin(i+t*1.4)*r(36),r(80),1,1,'#ffe97e57')
  }
  PixelFilm.add('pier',pier)

  function evening(s,{t,progress}){
    landscape(s,t,'night')
    const {box,poly,line,light,ease}=s
    const a=1-ease((progress-.59)/.06)
    // A lit booth stands at the water's edge.
    poly('#131736',[0,83,52,77,100,102,170,108,0,110])
    const ink='#17152f'
    for(let i=0;i<4;i++)box(104+30*i,99,4,10,ink)
    box(96,98,116,4,ink);box(96,97,116,1,'#ea8d7c')
    box(94,57,79,41,'#342043')
    for(let i=0;i<12;i++)box(95,61+3*i,76,1,'#4e2e4e')
    poly(ink,[82,60,108,38,156,38,181,60])
    for(let i=0;i<6;i++){
      box(108-i*4,38+i*3,46+i*8,2,'#4b3a60')
      box(108-i*4,38+i*3,46+i*8,1,'#65527d')
    }
    box(151,28,7,13,ink)
    box(150,27,9,3,'#513760')
    for(let i=0;i<3;i++){
      const x=100+i*23
      box(x-2,64,22,23,'#1c152e')
      box(x,66,18,19,s.grad(66,19,['#121831','#423556']))
      box(x+3,67,1,8,'#55486a')
      s.c.globalAlpha=a
      box(x,66,18,19,s.grad(66,20,['#fff8bd','#ffb860','#d05a59']))
      light(x+9,75,27,'#ff944370')
      s.c.globalAlpha=1
      box(x+8,66,2,19,'#5a3043');box(x,73,18,1,'#71384a')
    }
    box(96,86,73,2,'#875061')
    box(202,78,2,20,ink)
    line(202,78,203,71,'#f5ba77')
    light(203,74,12,'#f69b658f')
    box(202,72,3,4,'#fff299')
    reflection(s,t,'night')
    fringe(s,t,'night')
  }
  PixelFilm.add('lights',evening)

  // The picture drifts with the vessel at 5 m/s. Use the actual grid from study 17
  // for bright and dark streaks. Perspective shots elsewhere use drawn reflections.
  function wake(s,{progress,t}){
    const {box,oval,poly,grad,light,line,seed}=s
    const grid=archiveData.wake
    const field=grid.cases.find(frame=>frame.speed===5)
    const scale=1.55
    const x=round(200+76*progress),y=92
    const drift=t*field.speed/grid.step*scale-x
    box(0,0,320,180,grad(0,180,['#17183e','#633e70','#9d5980','#353069','#0e1738']))
    const r=seed(1014)
    for(let i=0;i<1700;i++){
      const u=((r(460)-drift+460)%460)-32,v=r(180)
      box(u+sin(t*3+v)*1.7,v,1+r(13),i%8?1:2,
        ['#edae9059','#ec7a9348','#2521575e','#1516442d'][i%4])
    }
    const sheet=s.layer('wake'+field.speed,p=>{
      const bytes=atob(field.pixels)
      const data=p.c.createImageData(grid.width,grid.height)
      for(let j=0;j<bytes.length;j++){
        const z=bytes.charCodeAt(j)-128
        const color=z>0?[255,217,169]:[15,21,69]
        data.data.set([...color,round(209*Math.pow(abs(z)/127,.46))],j*4)
      }
      p.c.putImageData(data,0,0)
    },grid.width,grid.height)
    const w=round(grid.width*scale),h=round(grid.height*scale)
    s.c.drawImage(sheet,x-w+1,y-floor(h/2),w,h)
    for(let i=0;i<760;i++){
      const u=((r(460)-drift+460)%460)-35,v=r(180)
      box(u+sin(t*2+v),v,1+r(5),1,i%4?'#180e4533':'#ffd5a449')
    }
    // A few trails of foam break apart along the wake.
    for(let i=0;i<156;i++){
      const u=(r(174)+drift+348)%174
      const v=(i%2?1:-1)*(8+u*.234+r(6)+sin(i+t)*2)
      box(x-8-u,y+v,1+r(3),1,u<50?'#fff7d7b3':'#ffd8a242')
    }
    poly('#101232',[x-31,y-9,x+13,y-9,x+25,y,x+13,y+10,x-31,y+10])
    poly('#ede5cb',[x-29,y-8,x+11,y-8,x+24,y,x+11,y+8,x-29,y+8])
    box(x-27,y-6,37,12,'#b76563')
    box(x-23,y-5,26,11,'#8d3d53')
    box(x-22,y-6,25,9,'#ff9672')
    for(let j=0;j<3;j++)box(x-19+7*j,y-6,3,9,'#ffc57c')
    box(x+4,y-5,6,9,'#37274f')
    box(x+5,y-5,4,8,'#ffdc93')
    oval(x-19,y-1,3,3,'#552a49')
    oval(x-19,y-1,2,2,'#291c3c')
    light(x+18,y,24,'#ffb5527d')
    box(x+16,y-1,3,3,'#fffec9')
    for(let j=0;j<6;j++){
      const u=x-25+j*7
      for(const d of [-8,8]){light(u,y+d,6,'#ffae59af');box(u,y+d,2,1,'#fffcc8')}
    }
    for(let j=0;j<2;j++){
      const k=j===0?1:-1,b=j===0?0:180
      for(let i=0;i<34;i++){
        const u=((r(500)-drift+500)%500)-65
        const edge=b+k*(r(10)+5+cos(u*.06)*4)
        line(u,b,u+12,edge,'#171932',2)
        oval(u+16,edge,5,2,'#29264c')
        box(u+12,edge+k,7,1,'#635686')
      }
    }
  }
  PixelFilm.add('wake',wake)
})()
