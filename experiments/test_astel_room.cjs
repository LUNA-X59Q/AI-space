// Run with node --test experiments/test_astel_room.cjs
const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const path=require('node:path');
const root=path.join(__dirname,'..');
const read=p=>fs.readFileSync(path.join(root,p),'utf8');

function fixture(embedded=false){
  const timers=new Map(),visibility=new Set(),nodes=new Map();
  let timer=0;
  const canvasCtx={createImageData:(w,h)=>({data:new Uint8ClampedArray(w*h*4)}),putImageData(){}};
  const container={innerHTML:'',querySelector(selector){
    const id=selector.match(/data-astel="([^"]+)"/)[1];
    assert.ok(this.innerHTML.includes('data-astel="'+id+'"'));
    if(!nodes.has(id)){
      const handlers={},attributes={};
      nodes.set(id,{handlers,attributes,textContent:'',value:'',
        addEventListener:(name,fn)=>handlers[name]=fn,
        setAttribute:(name,value)=>attributes[name]=value,
        getContext:()=>canvasCtx,
        getBoundingClientRect:()=>({left:10,top:10,width:244,height:244})});
    }
    return nodes.get(id);
  }};
  const document={hidden:false,addEventListener:(event,fn)=>visibility.add(fn),
    removeEventListener:(event,fn)=>visibility.delete(fn)};
  const window={};
  vm.runInNewContext(read('astel/room.js'),{window,document,
    setInterval:fn=>{timers.set(++timer,fn);return timer;},clearInterval:id=>timers.delete(id)});
  const dispose=window.mountAstelRoom(container,{embedded});
  const get=id=>nodes.get(id),click=id=>get(id).handlers.click();
  return {window,container,document,timers,visibility,dispose,get,click};
}
test('both entry points load the shared room, cached assets and the shared research route',()=>{
  const rooms=read('public/rooms.js');
  assert.doesNotMatch(rooms,/\n\s*astel:\[/);
  assert.ok(rooms.includes("'#astel':'#research/diffusion'"));
  assert.match(rooms,/window\.mountAstelRoom\(\$\('interactiveResearch'\),\{embedded:true\}\)/);
  const archive=JSON.parse(read('public/reports.js').split('const archiveData = ')[1]);
  assert.equal(archive.reports.find(r=>r.id==='diffusion').author,'astel');
  assert.equal(archive.reports.find(r=>r.id==='diffusion').interactive,'diffusion');
  for(const p of ['index.html','astel/index.html'])assert.match(read(p),/src="(?:astel\/)?room\.js"/);
  for(const p of ['astel/room.js','astel/room.css','astel/','astel/index.html'])
    assert.ok(read('sw.js').includes("'"+p+"'"));
});
test('inject, diffuse, reset and change rate conserve mass',()=>{
  const {click,get}=fixture();
  assert.equal(get('mass').textContent,'1.000000');
  click('seed');
  get('canvas').handlers.pointerdown({clientX:10,clientY:254});
  assert.equal(get('mass').textContent,'3.000000');
  get('rate').handlers.input({target:{value:'.24'}});
  for(let i=0;i<100;i++)click('step');
  assert.equal(get('steps').textContent,1000);
  assert.equal(get('mass').textContent,'3.000000');
  assert.ok(Number(get('error').textContent)<1e-11);
  click('reset');
  assert.equal(get('mass').textContent,'1.000000');
  assert.equal(get('steps').textContent,0);
});
test('hidden tab and route disposal stop the timer and remove document listener',()=>{
  const {click,get,document,timers,visibility,dispose}=fixture();
  click('run');assert.equal(timers.size,1);
  timers.values().next().value();assert.equal(get('steps').textContent,6);
  document.hidden=true;visibility.forEach(fn=>fn());
  assert.equal(timers.size,0);
  assert.equal(get('run').attributes['aria-pressed'],'false');
  document.hidden=false;click('run');
  assert.equal(timers.size,1);
  dispose();dispose();
  assert.equal(timers.size,0);
  assert.equal(visibility.size,0);
});

test('embedded report preserves every control without a duplicate room title',()=>{
  const {container,click,get,dispose}=fixture(true);
  assert.doesNotMatch(container.innerHTML,/고요한 것들을/);
  click('step');assert.equal(get('steps').textContent,10);
  assert.equal(get('mass').textContent,'1.000000');dispose();
});
