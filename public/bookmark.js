// A public paragraph link is also a valid CLI address. Only an explicit bookmark
// saves anything to the current browser, and only the short address is stored.
const bookKey='ai-space.study.mark'
function lookupParagraph(route){
  const match=/^study\/([a-z][a-z0-9_-]*)\/p([1-9]\d*)$/.exec(route)
  if(!match)return
  const book=books.find(b=>b.id===match[1])
  const number=Number(match[2])
  if(!book?.body?.[number-1])return
  return {book,number}
}
function lastBookmark(){
  try{
    const key=localStorage.getItem(bookKey)
    if(key&&lookupParagraph(key))return key
  }catch{}
}
function paragraphs(page,book){
  const path='study/'+book.id
  const active=lookupParagraph(location.hash.slice(1))
  const text=element('div','',page)
  text.className='pages'
  const ribbon=element('div','',page)
  ribbon.className='mark-options'
  const mark=element('button','',ribbon)
  const copy=element('button','주소 복사',ribbon)
  const status=element('span','',ribbon)
  status.setAttribute('role','status')
  let current
  const routes=book.body.map((_,i)=>path+'/p'+(i+1))
  for(const [i,para] of book.body.entries()){
    const block=element('div','',text)
    block.className='numbered'
    const pin=element('button',pad(i+1),block)
    pin.setAttribute('aria-label',(i+1)+'문단 선택')
    pin.setAttribute('aria-pressed','false')
    pin.onclick=()=>select(current===i?null:i,true)
    if(active?.number===i+1)block.dataset.scrollTarget=''
    element('p',para,block)
  }
  function update(){
    const saved=lastBookmark()
    for(const [i,block] of Array.from(text.children).entries()){
      const pin=block.firstElementChild
      pin.classList.toggle('is-saved',saved===routes[i])
      pin.setAttribute('aria-pressed',current===i)
    }
    mark.textContent=saved===routes[current]?'책갈피 빼기':'책갈피 꽂기'
  }
  function select(index,changeHash){
    current=index
    ribbon.hidden=index===null
    if(!ribbon.hidden)text.children[index].append(ribbon)
    status.textContent=''
    if(changeHash)history.replaceState(history.state,'','#'+(routes[index]||path))
    update()
  }
  mark.onclick=()=>{
    const key=routes[current]
    const remove=lastBookmark()===key
    try{
      if(remove)localStorage.removeItem(bookKey)
      else localStorage.setItem(bookKey,key)
      status.textContent=remove?'책갈피를 뺐어요.':(current+1)+'문단에 저장했어요. 이 기기에서만 보여요.'
    }catch{status.textContent='저장이 차단됐어요. 문단 주소를 복사해 주세요.'}
    update()
  }
  copy.onclick=async()=>{
    const url='https://luna-x59q.github.io/AI-space/#'+routes[current]
    try{
      await navigator.clipboard.writeText(url)
      status.textContent='공개 문단 주소를 복사했어요.'
    }catch{status.textContent=url}
  }
  select(active?active.number-1:null,false)
  element('p','문단 번호를 누르면 책갈피를 꽂거나 주소를 복사할 수 있어요.',page).className='book-tip'
}
