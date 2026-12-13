function createGesture({motion,schedule}) {
  const section=document.querySelector('#design');
  const art=section.querySelector('.body-image');
  const stage=section.querySelector('.gesture');
  const canvas=stage.querySelector('canvas');
  const button=section.querySelector('.gesture-select');
  const toggle=stage.querySelector('button');
  const slider=stage.querySelector('input');
  const compact=innerWidth<=600 || navigator.connection?.saveData;
  const frames=new FrameSequence({count:61,capacity:compact?16:24,
    url:i=>'images/gesture/'+(compact?'compact/':'')+'wave-'+String(i+1).padStart(2,'0')+'.webp',
    changed:()=>{if(!document.querySelector('.film[open]'))draw();schedule();}});
  let playing=false,selected=false,position=0,clock,origin,shown=false,autoplayed=false;
  function draw() {
    if(!selected)return;
    if(frames.draw(canvas,position))stage.classList.add('decoded');
    slider.value=String(Math.round(position));
    slider.style.setProperty('--played',(position/60*100)+'%');
  }
  function pause() {
    playing=false;
    cancelAnimationFrame(clock);
    toggle.textContent=position>=60?'↻':'▶';
    toggle.setAttribute('aria-pressed','false');
  }
  function play() {
    if(position>=60)position=0;
    playing=true;
    toggle.textContent='Ⅱ';
    toggle.setAttribute('aria-pressed','true');
    origin=performance.now()-position/60*4200;
    function tick(now) {
      position=Math.min(60,(now-origin)/4200*60);
      draw();
      if(position>=60)pause();
      else clock=requestAnimationFrame(tick);
    }
    clock=requestAnimationFrame(tick);
  }
  function select(animate=false) {
    selected=true;
    stage.hidden=false;
    art.classList.add('moving');
    art.querySelector(':scope > img').setAttribute('aria-hidden','true');
    section.querySelectorAll('.angles button').forEach(item=>item.setAttribute('aria-pressed',String(item===button)));
    frames.prepare(Math.round(position));
    draw();
    if(animate)play();
  }
  button.onclick=()=>select(true);
  toggle.onclick=()=>playing?pause():play();
  slider.oninput=()=>{pause();position=slider.valueAsNumber;draw();};
  section.querySelectorAll('[data-view]').forEach(item=>item.addEventListener('click',()=>{
    pause();selected=false;stage.hidden=true;art.classList.remove('moving');
    art.querySelector(':scope > img').removeAttribute('aria-hidden');
    button.setAttribute('aria-pressed','false');frames.release();
  }));
  const observer=new IntersectionObserver(entries=>{
    shown=entries[0].isIntersecting;
    if(shown && selected) {
      frames.prepare(Math.round(position));
      if(!autoplayed && !motion.matches) {autoplayed=true;play();}
    }
    if(!shown) {pause();frames.release();}
  },{threshold:.32});
  observer.observe(stage);
  document.addEventListener('visibilitychange',()=>{if(document.hidden)pause();});
  motion.addEventListener('change',()=>{if(motion.matches)pause();});
  // The static fallback is shown with reduced motion. The gesture is always
  // available via its button, with keyboard seeking and explicit playback.
  if(!motion.matches) select();
  return {pause,prepare:()=>frames.prepare(0),draw:(surface,p)=>frames.draw(surface,p*60),
    releaseIfAway:()=>{if(!shown)frames.release();}};
}
