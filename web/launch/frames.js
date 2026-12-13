/* Decode a neighbourhood around the playhead. The browser's HTTP cache keeps
   downloaded files, while only a bounded set of decoded images stays in memory. */
class FrameSequence {
  constructor({count,url,changed,capacity=22}) {
    this.count=count;
    this.url=url;
    this.changed=changed;
    this.capacity=capacity;
    this.images=new Map();
    this.pending=new Set();
    this.failed=new Set();
    this.target=0;
    this.queue=[];
    this.epoch=0;
    this.serial=0;
    this.active=true;
  }
  prepare(index=this.target) {
    index=Math.max(0,Math.min(this.count-1,Math.round(index)));
    const direction=index<this.target?-1:1;
    this.target=index;
    this.active=true;
    const wanted=[index];
    for(let d=1;d<=Math.floor(this.capacity/2);d++) {
      wanted.push(index+d*direction,index-d*direction);
    }
    this.queue=wanted.filter(i=>i>=0 && i<this.count && !this.images.has(i) && !this.pending.has(i) && !this.failed.has(i));
    this.pump();
  }
  pump() {
    while(this.active && this.pending.size<3 && this.queue.length) {
      const index=this.queue.shift();
      const epoch=this.epoch;
      this.pending.add(index);
      const image=new Image();
      image.decoding='async';
      image.fetchPriority='low';
      image.src=this.url(index);
      image.decode().then(()=>{
        if(epoch!==this.epoch) return;
        this.images.set(index,{image,used:++this.serial});
        while(this.images.size>this.capacity) {
          const victim=[...this.images].sort((a,b)=>Math.abs(b[0]-this.target)-Math.abs(a[0]-this.target) || a[1].used-b[1].used)[0][0];
          this.images.delete(victim);
        }
        this.changed?.();
      }).catch(()=>{if(epoch===this.epoch)this.failed.add(index);}).finally(()=>{
        if(epoch!==this.epoch) return;
        this.pending.delete(index);
        this.pump();
      });
    }
  }
  draw(canvas,index,{request=true}={}) {
    index=Math.max(0,Math.min(this.count-1,Math.round(index)));
    if(request && (index!==this.target || !this.images.size)) this.prepare(index);
    let best;
    for(const [key,value] of this.images) {
      if(best===undefined || Math.abs(key-index)<Math.abs(best-index)) best=key;
    }
    if(best===undefined) return false;
    const item=this.images.get(best);
    item.used=++this.serial;
    if(canvas.dataset.source!==item.image.src) {
      const ctx=canvas.getContext('2d');
      ctx.globalCompositeOperation='copy';
      ctx.drawImage(item.image,0,0,canvas.width,canvas.height);
      canvas.dataset.source=item.image.src;
      canvas.dataset.frame=String(best);
    }
    return true;
  }
  release() {
    this.active=false;
    this.epoch++;
    this.queue=[];
    this.images.clear();
    this.pending.clear();
    this.failed.clear();
  }
}

function motionPreference() {
  const system=matchMedia('(prefers-reduced-motion: reduce)');
  const events=new EventTarget();
  let choice=null;
  try { choice=localStorage.getItem('danskbot-motion'); } catch {}
  Object.defineProperty(events,'matches',{get:()=>system.matches || choice==='off'});
  events.setEnabled=enabled=>{
    choice=enabled ? null : 'off';
    try { if(choice)localStorage.setItem('danskbot-motion',choice);else localStorage.removeItem('danskbot-motion'); } catch {}
    events.dispatchEvent(new Event('change'));
  };
  const reflect=()=>{
    document.documentElement.classList.toggle('still',events.matches);
    const button=document.querySelector('.motion-setting');
    if(button)button.setAttribute('aria-pressed',String(!events.matches));
  };
  events.addEventListener('change',reflect);
  system.addEventListener('change',()=>events.dispatchEvent(new Event('change')));
  reflect();
  return events;
}
