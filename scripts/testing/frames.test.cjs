const {test}=require('node:test');
const assert=require('node:assert/strict');
const vm=require('node:vm');
const fs=require('node:fs');
const source=fs.readFileSync(require('node:path').join(__dirname,'../../web/launch/frames.js'),'utf8');
function setup(deferred=false) {
  const pending=[];
  class Image {
    decode(){return deferred?new Promise((resolve,reject)=>pending.push({resolve,reject,src:this.src})):Promise.resolve();}
  }
  const Type=vm.runInNewContext(source+'\nFrameSequence',{Image});
  const sequence=new Type({count:61,url:i=>'image-'+i,capacity:12});
  return {sequence,pending};
}
const flush=()=>new Promise(resolve=>setImmediate(resolve));
test('decoded frames stay within the budget while seeking both ways',async()=>{
  const {sequence}=setup();
  for(const target of [0,30,60,8,55,1]) {
    sequence.prepare(target);await flush();
    assert(sequence.images.size<=12);
    assert(sequence.images.has(target));
  }
});
test('late frames from a released scene cannot refill its cache',async()=>{
  const {sequence,pending}=setup(true);
  sequence.prepare(30);
  assert.equal(pending.length,3);
  sequence.release();
  pending.forEach(item=>item.resolve());await flush();
  assert.equal(sequence.images.size,0);
  assert.equal(sequence.pending.size,0);
});
test('a scene can resume after releasing an unfinished decode',async()=>{
  const {sequence,pending}=setup(true);
  sequence.prepare(1);sequence.release();sequence.prepare(44);
  pending.forEach(item=>item.resolve());await flush();
  assert(sequence.images.has(44));
  assert(!sequence.images.has(1));
});
test('drawing clears alpha and lands on the requested frame',async()=>{
  const {sequence}=setup();sequence.prepare(24);await flush();
  const calls=[];
  const ctx={drawImage:image=>calls.push(image.src)};
  const canvas={dataset:{},width:680,height:680,getContext:()=>ctx};
  assert(sequence.draw(canvas,24));
  assert.equal(ctx.globalCompositeOperation,'copy');
  assert.equal(canvas.dataset.frame,'24');
  sequence.draw(canvas,24);
  assert.equal(calls.length,1);
});
test('failed images keep a neighbouring frame available',async()=>{
  const {sequence,pending}=setup(true);
  sequence.prepare(20);
  pending[0].reject(new Error('offline'));pending[1].resolve();pending[2].resolve();
  await flush();
  const canvas={dataset:{},width:10,height:10,getContext:()=>({drawImage(){}})};
  assert(sequence.draw(canvas,20,{request:false}));
  assert.notEqual(canvas.dataset.frame,'20');
});
