// Painted backgrounds for a foggy pier and its underside. The actors live in Markdown.
;(()=>{
  const {sin,cos,round,floor,abs,PI}=Math
  function village(s,clear){
    const {box,grad,line,oval,poly,light}=s
    const r=s.seed(216)
    box(0,0,320,180,grad(0,91,clear?['#111337','#37346e','#916392','#ff9e8b']:
      ['#162754','#475c87','#8f94ac','#f2ba98']))
    for(let i=0;i<111;i++){
      const x=round(r(320)),y=round(r(55))
      box(x,y,1,1,i%5?'#f5ebda70':'#fff8ce')
    }
    light(191,29,61,clear?'#ffc68e78':'#8cdbf35f')
    for(const size of [23,19,16])oval(191,29,size,size,'#e8ffff0c')
    oval(191,29,12,12,clear?'#fffcd2':'#e3f3ed')
    for(let i=0;i<24;i++){
      const a=r(PI*2),b=r(10)
      box(190+b*cos(a),28+b*sin(a),1+r(4),1+r(3),'#ded3c46e')
    }
    for(let n=0;n<3;n++){
      let q=0
      for(let x=0;x<320;x++){
        q=.92*q+r(3)-1.5
        const y=round(56+n*12+7*sin(.06*x+.7*n)+8*cos(x*.037+1.46*n)+q)
        const ink=clear?['#775383','#4c3a74','#312958'][n]:['#536186','#425782','#344875'][n]
        box(x,y,1,92-y,ink)
        if(n===2&&r()<.6){
          const h=3+round(r(6))
          for(let i=0;i<h;i++){
            const w=floor(i*.23)
            box(x-w,y-h+i,1+w*2,1,ink)
          }
        }
      }
      if(!clear)box(0,0,320,94,grad(0,90,['#b5e1fc00','#cce8f509','#d8f5ff79']))
    }
    // The lantern separates from the tower in the fog.
    poly('#414673',[205,92,234,79,280,74,320,61,320,93])
    poly('#77698a',[243,83,248,48,254,48,258,83])
    poly(clear?'#ffe4b4':'#efa58b',[247,82,250,49,254,49,258,83])
    box(246,63,10,4,clear?'#ff4548':'#b95371')
    box(244,48,14,2,'#414473')
    box(246,41,10,7,'#464775')
    box(247,42,8,5,'#ffd38c')
    poly('#654369',[244,41,251,35,259,41])
    box(251,32,1,5,'#773e65')
    for(let i=0;i<35;i++){
      const x=210+r(110)
      box(x,88,2+r(4),1,'#ffbe92')
    }
    if(!clear){
      for(let i=0;i<8;i++)line(0,91-i,319,91-i,'#c0d9eb15')
      box(0,0,320,94,grad(0,94,['#b9dbd900','#dcecf547','#bedafacc','#ecddd9b5']))
    }
  }

  function cabin(s){
    const {box,line,poly,light}=s,r=s.seed(87)
    box(0,0,60,93,'#2d2544')
    for(let y=2;y<92;y+=7){
      box(0,y,60,6,'#6b3f56')
      box(0,y,59,1,'#93545d')
      for(let i=0;i<10;i++)box(r(54),y+1+r(4),1+r(10),1,i%2?'#f1a17b32':'#3918393c')
    }
    box(54,2,8,90,'#33243e');box(54,4,2,85,'#ac6866')
    box(56,3,3,87,'#643852')
    box(0,13,48,50,'#291b38')
    box(0,16,45,42,'#b05748')
    box(0,17,42,40,s.grad(17,40,['#ff9c62','#ffe397','#e87953']))
    for(const x of [11,28]){box(x,14,3,44,'#773247');box(x+3,15,1,43,'#ec804c')}
    box(0,28,43,3,'#853247');box(0,31,43,1,'#dc5936')
    for(let i=0;i<9;i++)box(r(38),r(26)+25,r(4)+1,1,'#ffb353')
    box(0,57,49,5,'#321b36');box(0,57,49,1,'#ff9057')
    // A few volumes on the windowsill.
    for(let n=0;n<6;n++){
      const h=6+round(r(10))
      box(n*4,57-h,3,h,n%2?'#632f41':'#9c4340');box(n*4,60-h,2,1,'#ffb960')
    }
    poly('#1c1c3c',[0,0,67,0,73,6,73,8,0,8])
    box(0,5,73,1,'#98596a');box(61,10,7,2,'#3c213e')
    line(53,24,69,6,'#422842',3)
    light(23,42,51,'#ff872977')
    light(35,43,24,'#ffc95b33')
    // A cleat and timber boards on the pier.
    box(0,84,129,8,'#281c39')
    box(0,82,129,3,'#98606b')
    for(let i=1;i<128;i+=16)box(i,82,2,7,'#4c3046')
    box(0,82,127,1,'#d18b71')
    box(0,88,128,2,'#72405a')
    for(const x of [7,68,117]){
      box(x,80,7,16,'#291f44')
      box(x+1,82,2,12,'#673c58')
      box(x,80,7,1,'#d99378')
      box(x-1,85,9,1,'#a9686a')
    }
    box(0,91,62,3,'#372344')
  }

  function fog(s,{t,shot}){
    const {c,box,grad,light,layer,line}=s
    t+=shot.start
    const clear=shot.image==='clear'
    c.drawImage(layer('village-'+shot.image,p=>village(p,clear)),0,0)
    const r=s.seed(283)
    for(let i=0;i<(clear?0:110);i++){
      const x=(r(570)+t*(1+r(3)))%570-125
      const y=r(69)+20,l=20+r(104)
      box(x,y,l,1+r(3),y<40?'#d2e9fe13':'#dcecff27')
      box(x+r(20),y+2,l*.7,2,'#efe4ff0c')
    }
    if(clear){
      for(let n=0;n<24;n++){
        const x=84+r(229),y=1+r(49)
        if(cos(n*1.4+2*t)>.84){box(x-1,y,3,1,'#ffecbd');box(x,y-1,1,3,'#fff2cc')}
      }
      for(let n=0;n<9;n++)box(241+r(20),83+r(7),1+r(7),1,'#ffc38c')
    }
    const v=(1+sin(t*.83))*.5
    light(251,44,10+23*v,'#ff985eb0')
    box(248,43,6,2,'#fff0b7')
    box(251-23*v,44,48*v,1,'#ffc87b7e')
    c.drawImage(layer('cabin',cabin),0,0)
    const view=layer('gray-reflection',()=>{})
    view.getContext('2d').drawImage(c.canvas,0,0)
    box(0,94,320,86,grad(94,86,['#436788','#39326b','#111638']))
    for(let y=94;y<180;y++){
      const u=y-94,dx=round((sin(1.4*u+t*3)+cos(.7*u+t*2))*(1+u/12))
      c.globalAlpha=.84-.006*u
      c.drawImage(view,0,187-y,320,1,dx,y,320,1)
      c.globalAlpha=1
      for(let i=0;i<13;i++)box(r(332)-12+dx,y,1+r(18),1,i%4?'#1d20502e':'#ded9f038')
      for(const x of [33,191,251]){
        const l=1+r(4+u/9)
        if(r()<.64)box(x+dx+r(10)-l,y,l,1,x===191?'#def5f49d':'#ffc58098')
      }
    }
    for(let i=0;i<350;i++){
      const x=r(350)-18
      if(x>85&&x<253)continue
      const y=184-abs(x-162)*r(.35)
      line(x,181,x+sin(i+t*.4)*5,y,'#0c132f')
      if(i%7===0)box(x+sin(i+t*.4)*5,y,2,4,'#be8082')
    }
    for(let i=0;i<36;i++){
      const x=139+r(187)+cos(i+t)*3,y=100+r(82)+2*sin(t+i)
      if(sin(2*t+i)<.24)continue
      light(x,y,5,'#ffd69f7e')
      box(x,y,1,1,'#fff2aa')
    }
  }
  PixelFilm.add('fog',fog)
  PixelFilm.add('clear',fog)

  function deep(s,{t,shot}){
    const {box,grad,poly,line,light,oval}=s
    t+=shot.start
    const r=s.seed(321)
    box(0,0,320,180,grad(0,180,['#9cddd5','#32889f','#1e537c','#202f61','#0c1435']))
    for(let i=0;i<22;i++){
      const x=25+r(330)+5*sin(t*.55+i),w=r(23)+2
      poly(i%3?'#6be7e70f':'#a9f4de1c',[x,0,x+w,0,x+w*3-89,180,x-97,180])
    }
    for(let n=0;n<4;n++){
      const x=[0,41,276,310][n],w=[24,15,12,27][n]
      const ink=n===0||n===3?'#0b1737':'#102f52ab'
      box(x,0,w,180,ink)
      for(let i=0;i<30;i++)box(x+r(w),r(180),1,2+r(27),'#5fa8ae29')
      for(let i=0;i<13;i++){
        const y=28+r(124)
        box(x-2,y,w+4,1,ink)
        box(x-1,y+1,w+2,1,'#478fa455')
      }
    }
    for(let i=0;i<80;i++){
      const y=r(21),x=r(430)-64+sin(t*2+y)*8
      box(x,y,2+r(50),1+r(3),i%2?'#d5fff765':'#264d7435')
    }
    for(let i=0;i<11;i++){
      const x=(r(460)+t*5)%460-55,y=96+r(53)+3*sin(t+i),k=3+r(4)
      oval(x,y,round(k),2,'#123157bb')
      poly('#123157bb',[x-k+1,y,x-k-4,y-3,x-k-4,y+3])
      box(x+3,y,1,1,'#8ecacb91')
    }
    for(let i=0;i<145;i++){
      const x=r(330)+2*sin(i+1.4*t),y=179-((r(190)+t*(2+r(4)))%190)
      box(x,y,1,1,i%3?'#e8fede84':'#b6fbd37d')
      if(i%7===0){
        oval(x,y,2,2,'#defdf85c')
        oval(x,y,1,1,'#0d3a69a3');box(x,y-1,1,1,'#dbfefc')
      }
    }
    for(let i=0;i<115;i++){
      const x=r(360)-15
      const len=4+floor(r(42)*abs(x-160)/140)
      for(let j=0;j<len;j++)box(x+sin(t+j*.2+i)*3,179-j,1+floor((len-j)/8),1,i%4?'#09203c':'#0c2950')
    }
    for(const x of [24,305]){
      line(x+3,150,x+15,180,'#091635',4)
      line(x,138,x,180,'#091635',5)
    }
    light(160,90,82,'#bbe0c759')
  }
  PixelFilm.add('deep',deep)
})()
