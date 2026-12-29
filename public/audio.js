// A small real-time electric piano. Schedule a short distance ahead on the audio clock.
const tracks=[
  ['Moonlit Lake',72,[48,45,41,43],[0,2,4,7,9,12,14,16]],
  ['Soft Landing',84,[41,43,45,48],[0,4,7,9,12,14,16,19]],
  ['Blue Hour',62,[45,41,48,43],[-3,0,2,4,7,9,12,14]],
  ['두 봉우리',75]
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
    if(songIndex===peaksTrack){
      const {bars}=archiveData.score
      const [,increase,pitch]=bars[Math.floor(step/8)%bars.length]
      if(step%8===0){
        tone(pitch,when,beat*7,.16)
        tone(pitch-12,when,beat*8,.05)
        if(increase>1100)tone(pitch+12,when+2*beat,beat*4,.06)
      }
      when+=beat;step++
      continue
    }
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
  if(songIndex===peaksTrack)player.dispatchEvent(new Event('piano-tick'))
}
setInterval(schedule,150)
const musicRoot = new URL('music/', document.currentScript.src)
const recordings = ['moonlit-lake', 'soft-landing', 'blue-hour', 'two-peaks']
const peaksTrack=recordings.indexOf('two-peaks')
// Keep one native media element for background playback and device controls.
const player = new Audio()
player.loop=true
player.volume=document.querySelector('#gain').value/100
const session=navigator.mediaSession
let synthMode=false, attempt=0
let pausedPianoTime=null

// "when" is the audio clock at the next eighth note, just ahead of playback.
function scoreTime(){
  if(!synthMode)return pausedPianoTime??player.currentTime
  const {barSeconds,duration}=archiveData.score
  return Math.max(0,step*barSeconds/8+audio.currentTime-when)%duration
}
function resetMusicBus(){
  music.disconnect()
  music=audio.createGain()
  music.connect(audio.destination)
  music.gain.value=player.volume
}
function seekScore(time){
  if(!synthMode){
    if(pausedPianoTime!==null)pausedPianoTime=time
    else player.currentTime=time
    return
  }
  // The fallback plays a chord on the first beat. Restart at the bar line.
  resetMusicBus()
  step=Math.floor(time/archiveData.score.barSeconds+1e-7)*8
  when=audio.currentTime
  schedule()
}

function syncPlayback(){
  playing=synthMode || !player.paused
  document.querySelector('.song small').textContent=synthMode?'AI Space · Synth':'AI Space'
  if(playing)icon($('play'),'pause','일시 정지')
  else icon($('play'),'play','재생')
  if(session&&!filmSession)session.playbackState=playing?'playing':'paused'
  if(!$('station').hidden)syncStation()
  player.dispatchEvent(new Event('lake-playback'))
}

function stopMusic(){
  attempt++
  player.pause()
  if(synthMode){
    if(songIndex===peaksTrack)pausedPianoTime=scoreTime()
    synthMode=false
    resetMusicBus()
  }
  syncPlayback()
}

function useSynth(){
  if(synthMode)return
  init()
  player.pause()
  synthMode=true
  when=audio.currentTime
  syncPlayback()
  schedule()
}

async function playMusic(startAt){
  if(playing)return
  if(!Number.isFinite(startAt)&&songIndex===peaksTrack)startAt=pausedPianoTime
  pausedPianoTime=null
  const id=++attempt
  const src=new URL(recordings[songIndex]+'.mp3',musicRoot).href
  if(player.src!==src || player.error)player.src=src
  if(Number.isFinite(startAt)){
    player.currentTime=startAt
    if(songIndex===peaksTrack)step=Math.floor(startAt/archiveData.score.barSeconds+1e-7)*8
  }
  try{
    const pending=player.play()
    syncPlayback()
    await pending
  }catch(error){
    if(id!==attempt || error.name==='AbortError')return
    if(error.name==='NotAllowedError')syncPlayback()
    else useSynth()
  }
}

player.onplay=player.onpause=syncPlayback
player.onerror=()=>{if(playing)useSynth()}

// Only an audible screening takes the device controls away from the radio.
let filmSession=null
function updateMetadata(){
  if(!session || !window.MediaMetadata)return
  session.metadata=new MediaMetadata({
    title:filmSession?.title??tracks[songIndex][0],
    artist:filmSession?.artist??'AI Space',album:filmSession?'AI Space · 물빛 극장':'AI Space Radio',
    artwork:[192,512].map(size=>({
      src:new URL('../icon-'+size+'.png',musicRoot).href,
      sizes:size+'x'+size,type:'image/png'
    }))
  })
}
const radioActions={
  play:playMusic, pause:stopMusic,
  previoustrack:()=>song(-1), nexttrack:()=>song(1),
  stop:()=>{stopMusic();pausedPianoTime=null;player.currentTime=0;step=0},
  seekto:null
}
function setMediaControls(film=null){
  if(!session)return
  filmSession=film
  updateMetadata()
  session.playbackState=(film?film.isPlaying():playing)?'playing':'paused'
  for(const [action,handler] of Object.entries(film?.actions??radioActions)){
    try{session.setActionHandler(action,handler)}catch{/* Unsupported device action */}
  }
}
setMediaControls()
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
