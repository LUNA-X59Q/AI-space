function relay(){
  bodyOfRoom.replaceChildren()
  const main=element('div','',bodyOfRoom)
  main.className='story'
  const {stories}=archiveData
  const key=location.hash.split('/')[1]
  const memory=roomMemory()
  const branches={ink:'원고 전체',paper:'마지막 문장'}
  const chapter=(parent,text)=>{
    const sheet=element('article','',parent)
    for(const para of text.split(/\n\n+/))element('p',para,sheet)
  }
  if(!Object.hasOwn(branches,key)){
    harbor(main,true)
    element('h3','마지막 배',main)
    element('p','첫 장면은 하나예요. 이어 쓴 여덟 번의 대화에 매번 다른 길이의 원고를 건넸어요.',main).className='caption'
    chapter(main,stories.ink[0])
    element('h4','두 번째 장면부터 갈라져요',main)
    archiveLink(main,'relay/ink','첫 장면부터 지금까지 전부 읽은 쪽')
    archiveLink(main,'relay/paper','바로 앞 문장 하나만 읽은 쪽')
    archiveLink(main,'research/relay','어떤 단서가 남았을까?')
    archiveLink(main,'research/wallet','한 문장만 바꿔 열여섯 번 더 써 봤어요')
    linkedNotes(main,'relay')
    return
  }

  memory.scene??=2
  memory.compare??=false
  memory.tab??=key
  groupPicker(main,[...Object.entries(branches),['both','비교하기']],
    memory.compare?'both':memory.tab,selected=>{
      memory.compare=selected==='both'
      if(!memory.compare){
        memory.tab=selected
        history.replaceState(history.state,'','#relay/'+selected)
      }
      show()
    },'읽을 원고')
  const pages=Array.from({length:5},(_,index)=>[index+1,(index+1)+'장'])
  const chapters=groupPicker(main,pages,memory.scene,scene=>{
    memory.scene=scene
    show()
  },'장면 번호')
  chapters.classList.add('scene-picker')
  const spread=element('div','',main)
  spread.setAttribute('aria-live','polite')
  const bottom=element('div','',main)
  const results=reports.find(r=>r.id==='relay').rows
  function show(){
    const n=memory.scene-1
    spread.replaceChildren()
    bottom.replaceChildren()
    const compare=memory.compare&&n>0
    spread.className=compare?'parallel-text':''
    const keys=compare?Object.keys(branches):[memory.tab]
    for(const branch of keys){
      const column=element('div','',spread)
      const text=stories[branch][n]
      element('div',n?branches[branch]+' · '+(n+1)+'장':'공통 원고 · 1장',column).className='scene-label'
      chapter(column,text)
      if(n){
        const source=element('details','',column)
        source.className='plain-fold'
        element('summary','이 장면에 건넨 원고',source)
        const input=branch==='ink'?stories[branch].slice(0,n).join('\n\n'):stories[branch][n-1].split('\n\n').at(-1)
        element('p',input,source).className='given'
      }
      if(memory.compare){
        const start=branch==='ink'?1:3
        const [cup,bench]=results[n].slice(start,start+2)
        const signs=element('div','',column)
        signs.className='signals'
        for(const [label,value] of [['찻잔',cup],['약속',bench]]){
          const flag=element('span',label+(value?' 감지':' 미감지'),signs)
          flag.className=value?'detected':''
        }
      }
    }
    if(memory.compare)element('p','미리 고른 낱말로만 판정했어요. 실제로 둘이 무엇을 했는지도 읽어 보세요.',bottom).className='caption'
    if(n<4){
      const next=element('button',(n+2)+'장 읽기 →',bottom)
      next.className='turn-page'
      next.onclick=()=>{
        chapters.children[n+1].click()
        $('room').scrollTop=0
        chapters.children[n+1].focus({preventScroll:true})
      }
    }else{
      archiveLink(bottom,'research/relay','단서를 센 방법과 결과')
      archiveLink(bottom,'desk/folded-summers','두 글을 모두 읽은 고임의 답장')
    }
    element('p','첫 장면 ChatGPT · 2~5장 각 갈래마다 새 대화의 ChatGPT 집필 에이전트 네 차례',bottom).className='caption'
    outward(bottom,'원고와 실험 규칙','atelier/relay/README.md').className='source-link'
  }
  show()
}

// A signed collection, not a text generator. Display exactly what was archived.
function walletRoom(root){
  const state=roomMemory()
  state.request??='한 장'
  state.reading??={'한 장':0,'하나':0}
  const groups=['한 장','하나']
  groupPicker(root,groups.map(key=>[key,key]),state.request,key=>{
    state.request=key
    render()
  },'건넨 대사')
  const quote=element('strong','',root)
  const page=element('article','',root)
  page.className='wallet-page'
  page.setAttribute('aria-live','polite')
  const nav=element('div','',root)
  nav.className='wallet-nav'
  const prev=element('button','‹ 이전',nav)
  const position=element('span','',nav)
  const next=element('button','다음 ›',nav)
  const hint=element('p','색을 칠한 낱말만 집계했어요. 숫자는 원고를 요청한 순서예요.',root)
  hint.className='caption'
  outward(root,'집필 요청과 원고 전체','atelier/wallet/README.md').className='source-link'
  prev.onclick=()=>{state.reading[state.request]--;render()}
  next.onclick=()=>{state.reading[state.request]++;render()}
  function render(){
    const parts=archiveData.wallet.filter(x=>x.group===state.request)
    const n=state.reading[state.request]
    const item=parts[n]
    quote.textContent='“네 지갑에도 '+state.request+' 있지?”'
    page.replaceChildren()
    element('small','원고 '+pad(item.n),page)
    const para=element('p','',page)
    for(const fragment of item.text.split(/(사진|아버지|아빠)/g)){
      if(['사진','아버지','아빠'].includes(fragment))element('mark',fragment,para)
      else para.append(fragment)
    }
    prev.disabled=!n
    next.disabled=n===parts.length-1
    position.textContent=(n+1)+' / '+parts.length
  }
  render()
}
