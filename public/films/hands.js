// Close-ups under the ticket lamp. All measurements are in the 320 × 180 stage.
;(()=>{
  const {PI,round,sin,cos,min,max}=Math
  const colors={
    old:['#4a2337','#8b3a46','#b9554e','#dd7558','#f39869','#ffc278','#ffdb90'],
    young:['#50223b','#9d424d','#cb6455','#ed8963','#ffac78','#ffcf8d','#ffebae']
  }

  function counter(p){
    const {box,line,oval,poly,grad,light,seed}=p
    const r=seed(112)
    box(0,0,320,180,grad(0,180,['#402039','#9c4a46','#682f41','#2d1935']))
    for(let i=0;i<560;i++){
      const x=r(360)-40,y=r(180)
      line(x,y,x+r(84),y+2,i%3?'#290e272e':'#f4a05321')
    }
    for(let i=0;i<6;i++){
      line(0,22+34*i,320,13+34*i,'#37113087',2)
      line(0,24+34*i,320,15+34*i,'#f57b4e4a')
      for(let j=0;j<3;j++){
        const x=round(r(320)),y=round(31+34*i)
        oval(x,y,round(r(14))+6,3,'#40153054')
        oval(x+3,y,9,1,'#39182772')
      }
    }
    light(182,82,152,'#ff993b87')
    // Window frame and the reflected streaks from the ferry landing.
    box(0,0,320,21,'#22172c')
    for(let i=0;i<24;i++){
      const x=r(320),y=r(13)
      light(x,y,r(10)+3,i%3?'#fea0648a':'#80b4c878')
      box(x,y,2,1,'#f1a274')
    }
    box(0,15,320,3,'#3a2237');box(0,18,320,6,'#1c122d')
    box(0,24,320,1,'#c06649')
    poly('#3614327a',[0,25,15,25,57,180,0,180])
    poly('#240f2a6a',[275,25,320,25,320,180,224,180])
    for(let i=0;i<66;i++)box(r(320),25+r(150),1,1,'#fdba764d')
  }
  function dust(s,t){
    const r=s.seed(129)
    for(let i=0;i<38;i++){
      const x=r(300)+sin(t*.5+i)*6,y=r(158)+7*cos(i*.3+t*.6)
      s.box(x,y,1,1,i%4?'#ffdfa437':'#fff5bb81')
    }
  }
  // A hand-cut set of letters survives identical on devices with different fonts.
  function print(p,label,x,y){
    const {c,line,box,oval}=p
    const color='#362347'
    c.save()
    c.translate(x,y)
    // The second palm faces the other way: turning the hand also turns the print.
    c.scale(-1,1)
    if(label==='다녀왔어'){
      c.translate(-36,-9)
      const stroke=(x,y,X,Y)=>line(x,y,X,Y,color,2)
      function ring(u,v,a,b){
        for(let i=0;i<48;i++)box(u+a*cos(i*PI/24),v+b*sin(i*PI/24),2,2,color)
      }
      stroke(0,2,7,2);stroke(0,2,0,12);stroke(0,12,8,12)
      stroke(11,0,11,15);stroke(11,7,15,7)
      c.translate(19,0)
      stroke(0,2,0,12);stroke(0,12,9,12)
      stroke(12,0,12,15);stroke(7,4,12,4);stroke(7,8,12,8)
      c.translate(17,0)
      ring(4,2.8,3,2.5)
      stroke(4,6,4,8);stroke(0,8,8,8)
      stroke(10,0,10,9);stroke(10,4,14,4)
      for(const i of [4,10]){stroke(i,11,i-3,15);stroke(i,12,i+3,15)}
      c.translate(19,0)
      ring(4,7.5,4,5)
      stroke(13,0,13,15);stroke(9,7,13,7)
      const r=p.seed(462)
      for(let i=0;i<63;i++)box(r(76)-58,r(21)-2,1,1,i%3?'#4a345735':'#ffaf7866')
    }else{
      c.font='bold 17px sans-serif'
      c.textAlign='center';c.textBaseline='middle'
      c.fillStyle=color;c.fillText(label,0,0,81)
    }
    c.restore()
  }
  function ticket(p,offset,lower){
    const {box,oval,line,poly,c}=p
    c.save()
    c.translate(92,offset)
    poly('#3d182ea3',[4,3,134,3,135,53,2,59])
    box(0,0,132,51,'#9f5047')
    box(0,0,132,49,lower?'#ffcb88':'#ffe1a5')
    box(0,0,132,2,'#fff3c1')
    const ink=lower?'#a5424d':'#54355a'
    box(4,4,124,1,ink);box(4,44,124,1,ink)
    for(const i of [4,127])box(i,4,1,40,ink)
    for(let i=0;i<16;i++)box(95,i*3,1,2,'#a5594d')
    for(let i=0;i<2;i++)oval(95,i*49,4,4,'#7f413e')
    c.fillStyle=ink
    c.font='bold 13px sans-serif'
    c.fillText('왕 복',11,20)
    c.font='bold 9px monospace'
    c.fillText('NO. 0023',44,19)
    c.font='bold 16px monospace'
    c.fillText('07.16',12,38)
    for(let i=0;i<5;i++)box(68+i*4,26,2,12,'#925151')
    for(let i=0;i<3;i++)box(68,26+i*5,18,1,'#925151')
    // The stub bears the same little boat as the relay-fiction room.
    poly(ink,[101,25,123,25,119,31,105,31])
    box(105,20,13,4,ink);box(108,16,6,3,ink)
    box(102,34,18,1,ink)
    for(let i=0;i<4;i++)box(106+i*3,21,1,2,'#ffe6ac')
    line(52,0,51,48,'#b14c4344');line(53,1,52,48,'#fff6cb8c')
    c.restore()
  }
  function papers(s,{progress,t,index,film}){
    const {c,box,light,line,oval,poly,ease}=s
    c.drawImage(s.layer('wood',counter),0,0)
    // A folded corner of carbon paper and a loose curl from the pad.
    const v=round(ease((progress-.25)*3)*10)
    poly('#29152d8f',[33,47,161,75,148,117,47,147,25,108])
    poly('#242343',[34,44,170,74,145,110,47,138,31,118,26,119,27,112,22,99])
    for(let i=0;i<13;i++)line(32+3*i,64+i,36+3*i,114-i,'#37335b')
    poly('#493969',[48,138,64,121,36,121])
    line(35,44,153,70,'#66527a')
    const returnToDesk=film.shots.slice(0,index).some(shot=>shot.image==='ticket')
    ticket(s,40,false)
    c.save()
    if(returnToDesk)c.translate(-10+v,13-round(5*progress))
    else c.translate(-4+v,3-v)
    ticket(s,93,true)
    c.restore()
    // Brass date stamp and handle.
    oval(271,120,27,9,'#35193490')
    oval(268,114,25,10,'#391934')
    box(243,102,50,13,'#34172e')
    oval(268,102,25,8,'#df874e')
    oval(268,100,22,7,'#703341')
    box(244,108,48,3,'#ab4d39');box(247,107,16,1,'#f5a75d')
    poly('#a54d37',[250,100,264,79,271,79,287,100])
    poly('#ffc26e',[253,100,266,78,268,81,261,100])
    box(262,69,12,16,'#562536')
    oval(268,81,9,3,'#d76c36');box(261,79,13,1,'#ffc869')
    oval(268,60,18,19,'#341733')
    oval(266,58,16,16,'#6d2b38')
    oval(261,54,10,10,'#a84336')
    oval(257,51,4,3,'#f9884f');box(255,49,3,2,'#ffce76')
    light(89,55,120,'#ffb35421')
    dust(s,t)
  }
  PixelFilm.add('ticket',papers)

  function hand(s,old,back,ink){
    const {box,line,poly,oval}=s
    const [edge,shade,rose,skin,peach,lit,bright]=old?colors.old:colors.young
    // One continuous silhouette, from the wrist over the thumb and four fingertips.
    const outline=[-4,72,66,78,91,76,102,70,111,59,117,50,126,44,145,37,170,20,
      185,11,195,11,201,15,202,22,199,29,186,39,173,49,169,56,178,56,
      205,49,238,43,263,38,275,38,281,42,282,48,279,53,270,56,243,62,216,68,
      242,65,280,63,290,64,296,68,297,75,293,81,285,83,240,87,215,91,
      238,92,265,93,278,95,283,100,283,107,279,111,271,113,234,112,207,114,
      228,118,254,122,260,125,261,132,257,137,248,138,218,135,201,136,187,140,
      166,149,145,152,126,150,100,143,79,141,66,141,-4,151]
    poly(edge,outline.map((n,i)=>i%2?n+2:n+1))
    poly(shade,outline)
    poly(skin,[-4,74,67,79,91,77,104,70,119,51,144,40,187,13,195,13,200,16,200,22,
      197,26,172,47,165,57,171,61,212,49,264,39,276,40,280,43,281,48,274,52,218,65,
      205,70,225,68,274,64,290,65,296,69,295,75,288,79,249,84,207,89,
      214,94,277,97,281,100,281,106,273,109,230,109,204,112,198,116,221,120,
      254,124,259,128,258,132,249,135,215,132,191,135,171,143,144,148,103,138,67,137,-4,146])
    poly(peach,[53,80,89,78,109,69,123,56,144,51,154,62,176,63,190,59,209,65,
      196,77,206,84,197,97,207,105,190,117,194,129,159,138,121,136,96,131,51,122])
    poly(peach,[109,67,121,51,143,40,185,14,196,13,200,18,196,24,167,45,145,67])
    poly(lit,[115,59,125,48,146,40,187,13,197,13,189,20,178,22,149,43])
    line(146,39,186,13,bright)
    line(182,15,195,13,bright)
    line(120,51,144,41,lit,2)
    line(93,77,115,63,lit,2)
    poly(lit,[63,79,92,77,116,66,122,70,101,79,63,91])
    poly(rose,[72,126,102,139,143,148,165,145,195,130,164,137,142,143,102,135])
    poly(lit,[118,64,139,54,143,61,125,69])
    // Four sets of joints sit at different depths along each finger.
    const fingers=[
      [190,55,268,39,278,43,274,51,216,62],
      [203,70,285,65,295,69,292,76,224,84],
      [205,94,274,96,281,101,277,106,218,106],
      [196,116,252,124,259,128,253,133,214,129]
    ]
    fingers.forEach(([x,y,k,l,a,b,d,e,f,g],n)=>{
      poly(peach,[x,y,k,l,a,b,d,e,f,g,x-8,y+5])
      const jointX=round(x+(k-x)*.48),jointY=round(y+(l-y)*.48)
      line(x+2,y+1,k,l,lit,2)
      line(jointX+4,jointY-1,k-5,l,bright)
      line(k+2,l,a-2,b,lit)
      line(jointX-8,jointY+3,jointX,jointY+2,lit)
      if(back){
        oval(d-6,e-4,6,4,'#ed916c')
        oval(d-5,e-5,5,4,'#ffbd8b')
        line(d-3,e-8,d-1,e-4,'#ffdfb1',2)
      }else{
        for(const [v,w] of [[jointX,jointY],[k-15,l+2],[x+4,y+1]]){
          line(v,w+4,v+2,w+8,skin)
          line(v+2,w+8,v+1,w+11,rose)
          if(old)line(v+3,w+6,v+4,w+9,skin)
        }
        line(f-7,g+3,f+14,g+(n===0?-1:3),rose)
      }
    })
    if(back){
      for(let i=0;i<4;i++)line(106,91+i*10,195,65+i*18,lit)
      oval(192,18,5,3,bright)
      box(270,44,3,2,'#47406c')
      box(269,46,2,1,'#574478')
    }else{
      line(164,58,154,55,skin,2)
      line(154,54,144,54,rose)
      line(143,54,120,66,skin)
      line(156,46,162,54,skin)
      line(162,32,171,41,skin,2)
      line(183,22,188,30,skin)
      line(186,22,190,27,skin)
      // Palmar folds avoid the type, but lead the eye toward it.
      for(const curve of [
        [111,123,109,106,114,93,124,82,152,71,171,66],
        [152,71,169,82,178,84,196,85],
        [121,128,149,123,174,111,195,95],
        [144,147,167,138,187,122,192,110],
        [91,85,87,101,92,127],
        [94,87,92,100,95,115]
      ])for(let j=0;j<curve.length-2;j+=2){
        const [x,y,u,v]=curve.slice(j,j+4)
        line(x+1,y+1,u+1,v+1,lit)
        line(x,y,u,v,old?rose:skin)
      }
      const r=s.seed(174)
      if(old){
        for(let i=0;i<22;i++){
          const x=r(100)+95,y=66+r(62)
          line(x,y,x-r(8),y+r(6),'#b1514959')
        }
        for(let i=0;i<8;i++)box(r(44)+95,r(36)+90,2,1,'#8831386b')
      }
      for(let i=0;i<(old?34:17);i++)box(118+r(75),87+r(22),1,1,'#361a4478')
      print(s,ink,152,98)
    }
    // Wool of the older coat and the pale ticket clerk's shirt.
    const wool=old?['#391e3e','#67304c','#a04555','#bd605f']:['#763944','#cb725f','#ffc58d','#ffe7ad']
    poly(edge,[-3,52,69,65,75,74,68,146,60,156,-3,168])
    poly(wool[0],[0,53,68,66,73,76,66,146,60,155,0,165])
    poly(wool[1],[0,53,65,65,72,78,65,137,49,145,0,153])
    poly(wool[2],[0,56,64,66,71,78,64,117,33,103,0,107])
    poly(wool[3],[0,56,66,67,68,79,26,76,0,94])
    line(28,62,19,156,wool[0],3)
    line(31,62,22,156,wool[3],2)
    for(let i=0;i<16;i++){
      const x=23-round(i*.58),y=63+i*6
      line(x+11,y,x+42,y+5,wool[1])
      if(old)line(x+14,y,x+38,y+5,wool[0])
    }
    if(!old){
      oval(50,94,6,6,wool[0]);oval(49,92,6,6,bright)
      box(46,91,2,2,wool[1]);box(50,91,2,2,wool[1])
    }
  }

  function palms(s,{t,progress,shot,film}){
    const {c,box,light,ease}=s
    c.drawImage(s.layer('wood',counter),0,0)
    const press=shot.image==='press',reveal=shot.image==='palm'
    function place(old,back,dx,dy,amount){
      const sheet=s.layer('hand-'+old+back+film.ink,p=>hand(p,old,back,film.ink))
      c.save()
      c.translate((old?0:320)+round(dx),(back?185:0)+round(dy))
      c.scale(old?1:-1,back?-1:1)
      c.globalAlpha=amount
      if(back&&dx<0)c.drawImage(sheet,0,0,1,180,round(dx),0,-round(dx),180)
      c.drawImage(sheet,0,0)
      c.restore()
    }
    if(!reveal)place(true,false,press?0:-87*(1-ease(progress*3)),press?0:sin(t*1.4)*3,1)
    if(press){
      const join=ease(progress*2.4)
      box(0,0,320,180,'#32132c18')
      light(127,102,107,'#29122d66')
      place(false,true,213*(1-join)-15,69*(1-join)+3*ease(progress*4-2),1)
    }
    if(reveal)place(false,false,40*(1-ease(progress*5)),cos(t*.88)*2,1)
    light(125,43,108,'#ffd08321')
    dust(s,t)
  }
  for(const name of ['mirror','press','palm'])PixelFilm.add(name,palms)
})()
