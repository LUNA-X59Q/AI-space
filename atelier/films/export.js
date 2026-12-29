// Offline contact sheets and captioned frames for render.py. No clock or network.
const Projection=(()=>{
  const stage=PixelFilm.surface()
  const output=PixelFilm.surface(1280,880)
  const ink=output.getContext('2d')
  ink.imageSmoothingEnabled=false
  const sans='"Noto Sans CJK KR","Apple SD Gothic Neo",sans-serif'
  const encode=canvas=>canvas.toDataURL('image/png').split(',')[1]

  function subtitles(context,text,cx,cy,space,size){
    if(!text)return
    context.textBaseline='middle'
    context.textAlign='center'
    context.fillStyle='#fff6e4'
    const lines=[]
    let line=''
    context.font='500 '+size+'px '+sans
    for(const word of text.split(' ')){
      const trial=line?line+' '+word:word
      if(line&&context.measureText(trial).width>space){
        lines.push(line)
        line=word
      }else line=trial
    }
    if(line)lines.push(line)
    const step=Math.min(size*1.46,size*3/lines.length)
    for(const [j,words] of lines.entries()){
      if(step<size)context.font='500 '+Math.floor(step*.8)+'px '+sans
      context.fillText(words,cx,cy+(j-(lines.length-1)/2)*step,space)
    }
  }
  function frame(t){
    const {caption}=PixelFilm.draw(stage,screenplay,t)
    ink.drawImage(stage,0,0,1280,720)
    ink.fillStyle='#090b1b'
    ink.fillRect(0,720,1280,160)
    subtitles(ink,caption,640,799,1152,40)
    return encode(output)
  }
  function sheet(credits){
    const film=screenplay
    const columns=film.shots.length<=4?Math.min(2,film.shots.length):3
    const rows=Math.ceil(film.shots.length/columns)
    const width=columns*496+32
    const print=PixelFilm.surface(width,rows*384+148)
    const g=print.getContext('2d')
    g.fillStyle='#0c1024'
    g.fillRect(0,0,width,print.height)
    g.imageSmoothingEnabled=false
    g.fillStyle='#ffbd85';g.font='bold 16px monospace'
    g.fillText('AI SPACE   /   '+film.duration+' s',32,41)
    g.fillStyle='#fff7ee';g.font='700 32px '+sans
    g.fillText(film.title,32,90,width-240)
    g.fillStyle='#9fd0f9';g.font='500 19px '+sans;g.textAlign='right'
    g.fillText(credits,width-32,90,205)
    film.shots.forEach((shot,i)=>{
      const x=24+i%columns*496,y=124+Math.floor(i/columns)*384
      const brief=shot.props?.find(p=>p.until!==undefined)
      const time=brief?brief.frames[0][0]:
        shot.start+((film.shots[i+1]?.start??film.duration)-shot.start)*.61
      const scene=PixelFilm.draw(stage,film,time)
      g.fillStyle='#161931'
      g.fillRect(x,y,480,362)
      g.drawImage(stage,x,y,480,270)
      g.fillStyle='#fdbd8b';g.font='bold 15px '+sans
      g.textAlign='left';g.textBaseline='middle'
      g.fillText(String(i+1).padStart(2,'0')+'   '+shot.title,x+16,y+294,350)
      g.textAlign='right'
      g.fillText(shot.start+' s',x+464,y+294)
      subtitles(g,scene.caption||shot.cues.find(c=>c[1])?.[1]||shot.effect||'',x+240,y+330,448,16)
    })
    return encode(print)
  }
  return {frame,sheet}
})()
