// The studio camera never moves. Each WebP contains a complete rendered pose.
// Keep the original print still visible until a rendered animation frame is ready.
function createGreeting({motion, schedule, resetView}) {
  const section = document.querySelector('.welcome');
  const get = selector => section.querySelector(selector);
  const stage = get('.hero');
  const canvas = get('.turn');
  const hello = get('.hello-copy');
  const intro = get('.intro');
  const controls = get('.controls');
  const meet = get('.meet');
  const scroll = get('.scroll');
  const replay = get('.replay');
  const max = 48;
  const compact = innerWidth<=600 || navigator.connection?.saveData;
  const dimension = compact ? 680 : 1200;
  canvas.width = canvas.height = dimension;
  const folder='images/greeting/'+(compact?'compact/':'');
  let enabled=false, last=-1, position=0;
  let tour, lead=0, travel=0, replayPosition=null, visible=true;
  const sequence=new FrameSequence({count:49,capacity:compact?16:22,
    url:i=>folder+'hello-'+String(i+1).padStart(2,'0')+'.webp',
    changed:()=>{if(visible && position>0 && !document.querySelector('.film[open]'))paint();schedule();}});
  const unit = n => Math.min(1,Math.max(0,n));
  function ramp(p,start,end) {
    const n=unit((p-start)/(end-start));
    return n*n*(3-2*n);
  }
  function draw(surface,n) {
    return sequence.draw(surface,max*unit(n));
  }
  function prepare() {
    sequence.prepare();
  }
  function release() {
    sequence.release();
  }
  function paint() {
    const pose=replayPosition ?? unit((position-.065)/.83);
    if (!draw(canvas,pose)) return;
    stage.classList.toggle('has-pose', position>.025);
  }
  function update() {
    const p = enabled && travel ? unit((lead-section.getBoundingClientRect().top)/travel) : 0;
    position=p;
    if (last===p) return;
    last=p;
    if (p>0 && visible) {
      prepare();
      paint();
    } else if (p===0) stage.classList.remove('has-pose');
    if (p>.04) resetView();
    const out=ramp(p,.07,.39);
    const enter=ramp(p,.37,.64);
    const showHello=p>=.43;
    intro.inert=controls.inert=scroll.inert=showHello;
    hello.inert=!showHello;
    const css=stage.style;
    css.setProperty('--intro-fade',1-out);
    css.setProperty('--intro-lift',-out*52+'px');
    css.setProperty('--greet-fade',enter);
    css.setProperty('--greet-lift',(1-enter)*48+'px');
    css.setProperty('--warmth',ramp(p,.06,.8));
    css.setProperty('--pulse',Math.sin(Math.PI*ramp(p,.64,.99)));
    css.setProperty('--spread',1+ramp(p,.64,.99)*3.2);
  }
  function layout() {
    enabled=!motion.matches && innerHeight>=540;
    section.classList.toggle('pinned',enabled);
    // For shorter phones the stage first scrolls just far enough to show the chin.
    lead=Math.min(0,innerHeight-stage.offsetHeight);
    travel=section.offsetHeight-stage.offsetHeight;
    stage.style.top=enabled ? lead+'px' : '';
    meet.hash=enabled?'hej':'hjem';
    scroll.hash=meet.hash;
    if (!enabled) stop();
    last=-1;
    update();
  }
  function stop(){
    cancelAnimationFrame(tour);
    if (replayPosition!==null) {
      replayPosition=null;
      paint();
    }
  }
  function play(event) {
    if (!enabled || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    stop();
    resetView();
    prepare();
    const repeat=event.currentTarget===replay;
    const start=scrollY;
    const end=scrollY+section.getBoundingClientRect().top-lead+travel*.98;
    const duration=repeat?2900:2350;
    let began;
    function animate(now) {
      began??=now;
      const t=unit((now-began)/duration);
      if (repeat) {
        // Rewind the actual turn, then let One nod again. No page jump.
        replayPosition=t<.29 ? 1-ramp(t,0,.29) : (t-.29)/.71;
        paint();
      } else {
        scrollTo({top:start+(end-start)*t,behavior:'instant'});
        update();
      }
      if (t<1) tour=requestAnimationFrame(animate);
      else {
        replayPosition=null;
        if(!repeat) hello.querySelector('a').focus({preventScroll:true});
      }
    }
    tour=requestAnimationFrame(animate);
  }
  for(const button of [meet,scroll,replay]) button.addEventListener('click',play);
  for(const type of ['wheel','touchstart','pointerdown','keydown']) {
    window.addEventListener(type,stop,{passive:true});
  }
  if ('ResizeObserver' in window) new ResizeObserver(()=>{layout();schedule();}).observe(stage);
  if ('IntersectionObserver' in window) {
    const watcher=new IntersectionObserver(entries=>{
      visible=entries[0].isIntersecting;
      if (visible && enabled && !navigator.connection?.saveData) prepare();
      if (!visible && !document.querySelector('.film[open]')) release();
    },{rootMargin:'70% 0px'});
    watcher.observe(section);
  }
  return {layout,update,prepare,draw,releaseIfAway:()=>{if(!visible)release();}};
}

