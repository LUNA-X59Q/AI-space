// Integer scan lines keep the stage on the same pixel grid in the player and the exporter.
const PixelFilm=(()=>{
  const width=320,height=180,scenes=new Map(),layers=new Map()
  const {abs,min,max,round,sqrt}=Math
  const ease=x=>{x=min(1,max(0,x));return x*x*(3-2*x)}
  function seed(n){
    return (size=1)=>{
      n=(Math.imul(n,1664525)+1013904223)>>>0
      return n*size/4294967296
    }
  }
  function surface(w=width,h=height){
    const canvas=document.createElement('canvas')
    canvas.width=w;canvas.height=h
    return canvas
  }
  function pen(canvas){
    const c=canvas.getContext('2d')
    c.imageSmoothingEnabled=false
    function box(x,y,w,h,a){
      c.fillStyle=a
      c.fillRect(round(x),round(y),round(w),round(h))
    }
    function line(x,y,X,Y,a,w=1){
      const n=max(1,round(max(abs(x-X),abs(y-Y))))
      c.fillStyle=a
      for(let i=0;i<=n;i++)c.fillRect(round(x+(X-x)*i/n),round(y+(Y-y)*i/n),w,w)
    }
    function oval(x,y,rx,ry,a){
      for(let i=-ry;i<=ry;i++){
        const d=round(rx*sqrt(1-i*i/(ry*ry)))
        box(x-d,y+i,2*d+1,1,a)
      }
    }
    function poly(a,points){
      const ys=points.filter((_,i)=>i%2)
      c.fillStyle=a
      for(let y=Math.ceil(min(...ys));y<max(...ys);y++){
        const hits=[]
        for(let i=0,j=points.length-2;i<points.length;j=i,i+=2){
          const y1=points[i+1],y2=points[j+1]
          if((y<y1)!==(y<y2))hits.push(points[i]+(y-y1)*(points[j]-points[i])/(y2-y1))
        }
        hits.sort((a,b)=>a-b)
        for(let i=0;i+1<hits.length;i+=2){
          const x=round(hits[i])
          c.fillRect(x,y,max(1,round(hits[i+1])-x),1)
        }
      }
    }
    function grad(y,dy,colors){
      const shade=c.createLinearGradient(0,y,0,y+dy)
      colors.forEach((a,i)=>shade.addColorStop(i/(colors.length-1),a))
      return shade
    }
    function light(x,y,r,ink){
      const halo=c.createRadialGradient(x,y,0,x,y,r)
      halo.addColorStop(0,ink)
      halo.addColorStop(1,ink.slice(0,7)+'00')
      box(x-r,y-r,r*2,r*2,halo)
    }
    function layer(key,draw,w,h){
      if(!layers.has(key)){
        const sheet=surface(w,h)
        draw(pen(sheet))
        if(layers.size>=24)layers.delete(layers.keys().next().value)
        layers.set(key,sheet)
      }
      return layers.get(key)
    }
    return {c,box,line,oval,poly,grad,light,layer,seed,ease}
  }
  function add(name,draw){
    scenes.set(name,draw)
  }
  function position(film,time){
    const {shots}=film
    let index=0
    while(index+1<shots.length&&time>=shots[index+1].start)index++
    const shot=shots[index],end=shots[index+1]?.start??film.duration
    let caption=''
    for(const [at,text] of shot.cues)if(at<=time)caption=text
    const t=max(0,min(end,time)-shot.start)
    return {shot,t,index,end,progress:t/(end-shot.start),caption,film}
  }
  // Original sprites are text in a screenplay. Rasterize once, then move on whole pixels.
  const stamps=new WeakMap()
  function stamp(film,name){
    const rows=film.drawings[name]
    if(!stamps.has(rows)){
      const sprite=surface(rows[0].length,rows.length)
      const {box}=pen(sprite)
      rows.forEach((row,y)=>{
        for(let x=0;x<row.length;x++)if(row[x]!=='.')box(x,y,1,1,film.palette[row[x]])
      })
      stamps.set(rows,sprite)
    }
    return stamps.get(rows)
  }
  function overlay(c,film,prop,time){
    const {frames,until,name,scale}=prop
    if(time<frames[0][0]||time>=until)return
    let i=0
    while(i+1<frames.length&&time>=frames[i+1][0])i++
    const [start,x,y]=frames[i]
    const [end,u,v]=frames[i+1]??frames[i]
    const f=end===start?0:(time-start)/(end-start)
    const sprite=stamp(film,name)
    c.save()
    c.translate(round(x+(u-x)*f),round(y+(v-y)*f))
    if(scale<0)c.translate(0,-scale*sprite.height)
    c.scale(abs(scale),scale)
    c.drawImage(sprite,0,0)
    c.restore()
  }
  function draw(canvas,film,time){
    const frame=position(film,time)
    const s=pen(canvas)
    s.c.save()
    s.c.setTransform(1,0,0,1,0,0)
    s.c.clearRect(0,0,width,height)
    scenes.get(frame.shot.image)(s,frame)
    s.c.restore()
    if(frame.shot.props){
      for(const prop of frame.shot.props)overlay(s.c,film,prop,time)
    }
    return frame
  }
  return {width,height,add,surface,draw,position}
})()
