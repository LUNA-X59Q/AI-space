// A small real-time electric piano. Schedule a short distance ahead on the audio clock.
const tracks=[
  ['Moonlit Lake',72,[48,45,41,43],[0,2,4,7,9,12,14,16]],
  ['Soft Landing',84,[41,43,45,48],[0,4,7,9,12,14,16,19]],
  ['Blue Hour',62,[45,41,48,43],[-3,0,2,4,7,9,12,14]]
]
let audio,music,playing=false,songIndex=0,step=0,when
const noise={}
function init(){
  if(audio){audio.resume();return}
  audio=new AudioContext()
  music=audio.createGain()
  music.connect(audio.destination)
  music.gain.value=Number(document.querySelector('#gain').value)/100
}
function tone(note,t,length,level,bus=music){
  const env=audio.createGain()
  env.connect(bus)
  env.gain.setValueAtTime(0,t)
  env.gain.linearRampToValueAtTime(level,t+.04)
  env.gain.exponentialRampToValueAtTime(.00001,t+length)
  for(const harmonic of [1,2,3]){
    const osc=audio.createOscillator(), amp=audio.createGain()
    osc.frequency.value=440*2**((note-69)/12)*harmonic
    amp.gain.value=1/harmonic**2.7
    osc.connect(amp).connect(env)
    osc.start(t);osc.stop(t+length)
  }
}
function schedule(){
  if(!playing || !synthMode)return
  let [,tempo,bass,notes]=tracks[songIndex],beat=30/tempo
  when=Math.max(when,audio.currentTime)
  while(when<audio.currentTime+.35){
    let root=bass[Math.floor(step/8)%4]
    if(step%8===0){
      tone(root-12,when,beat*10,.18)
      ;[0,root===45?3:4,7,root===43?10:11].forEach((n,i)=>tone(root+n,when+i*.06,beat*11,.075))
    }
    if([0,3,4,6].includes(step%8)&&step%32!==30){
      const pattern=[2,4,5,3,1,3,4,2,0,2,4,6,5,3,1,0]
      let index=pattern[(Math.floor(step/2)+songIndex*3)%16]
      tone(60+notes[index],when,beat*7,.11)
      tone(60+notes[index],when+beat*1.5,beat*5,.024)
    }
    if(step%64>=32&&step%4===2)tone(root+19,when,beat*5,.045)
    when+=beat;step++
  }
}
setInterval(schedule,150)
// Fetch whole MP3s so the offline cache also works without media range requests.
const musicRoot = new URL('music/', document.currentScript.src)
const recordings = ['moonlit-lake', 'soft-landing', 'blue-hour']
let source, startedAt, pausedAt=0, synthMode=false, request
let loadedIndex=-1, loadedBuffer

function stopMusic(){
  playing=false
  request?.abort()
  if(source){
    pausedAt=(audio.currentTime-startedAt)%source.buffer.duration
    source.stop()
    source.disconnect()
    source=null
  }
  if(synthMode){
    synthMode=false
    music.disconnect()
    music=audio.createGain()
    music.connect(audio.destination)
    music.gain.value=document.querySelector('#gain').value/100
  }
}

async function toggleMusic(){
  init()
  if(playing)return stopMusic()
  playing=true
  const index=songIndex
  request=new AbortController()
  const {signal}=request
  const label=document.querySelector('.song small')
  label.textContent='AI Space'
  try{
    if(loadedIndex!==index){
      const url=new URL(recordings[index]+'.mp3', musicRoot)
      const response=await fetch(url,{signal})
      if(!response.ok)throw Error(response.status)
      const buffer=await audio.decodeAudioData(await response.arrayBuffer())
      if(signal.aborted)return
      loadedBuffer=buffer
      loadedIndex=index
    }
    source=audio.createBufferSource()
    source.buffer=loadedBuffer
    source.loop=true
    source.connect(music)
    startedAt=audio.currentTime-pausedAt
    source.start(0,pausedAt)
  }catch(error){
    if(signal.aborted)return
    label.textContent='AI Space · Synth'
    synthMode=true
    when=audio.currentTime
    schedule()
  }
}
function ambience(name,value){
  init()
  if(!noise[name]){
    const buf=audio.createBuffer(1,audio.sampleRate*6,audio.sampleRate)
    const samples=buf.getChannelData(0)
    for(let i=0;i<samples.length;i++)samples[i]=Math.random()*2-1
    const src=audio.createBufferSource(), filter=audio.createBiquadFilter()
    src.buffer=buf;src.loop=true
    filter.type='lowpass'
    filter.frequency.value={rain:2900,wind:340,waves:800}[name]
    const amp=audio.createGain(),tide=audio.createGain()
    amp.gain.value=0
    if(name!=='rain'){
      const lfo=audio.createOscillator(),depth=audio.createGain()
      lfo.frequency.value=name==='wind'?.09:.16
      depth.gain.value=.68
      lfo.connect(depth).connect(tide.gain);lfo.start()
    }
    src.connect(filter).connect(tide).connect(amp).connect(audio.destination)
    src.start()
    noise[name]=amp
  }
  noise[name].gain.setTargetAtTime(value*(name==='rain'?.002:.005),audio.currentTime,.1)
}
