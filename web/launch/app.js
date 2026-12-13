const $ = selector => document.querySelector(selector);
const gallery = $('.gallery');
const photos = [...gallery.querySelectorAll('img')];
const motion = motionPreference();
let slide = 0;
function show(direction) {
  slide = (slide + direction + photos.length) % photos.length;
  photos.forEach((photo, i) => {
    photo.classList.toggle('on', i === slide);
    photo.setAttribute('aria-hidden', String(i !== slide));
  });
  $('output').firstChild.textContent = String(slide + 1).padStart(2, '0') + ' ';
}
$('.next').onclick = () => show(1);
$('.prev').onclick = () => show(-1);
$('.controls').onkeydown = event => {
  if (event.key === 'ArrowRight' || event.key === 'ArrowLeft') {
    event.preventDefault();
    show(event.key === 'ArrowRight' ? 1 : -1);
  }
};
let start;
$('.hero').addEventListener('touchstart', e => {start = e.touches[0];}, {passive:true});
$('.hero').addEventListener('touchend', e => {
  if (!start || $('.controls').inert) return;
  const dx = e.changedTouches[0].clientX - start.clientX;
  if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(e.changedTouches[0].clientY - start.clientY)) show(dx < 0 ? 1 : -1);
  start = null;
}, {passive:true});
$('.about').onclick = () => $('dialog').showModal();
$('dialog').onclick = event => {
  const dialog = event.currentTarget;
  const rect = dialog.getBoundingClientRect();
  if (event.target === dialog && (event.clientX < rect.left || event.clientX > rect.right ||
      event.clientY < rect.top || event.clientY > rect.bottom)) dialog.close();
};
const features = [...document.querySelectorAll('details')];
let currentFeature = features.find(item => item.open) || features[0];
function imageDescription(item) {
  return document.documentElement.lang === 'en' ? item.dataset.enAlt : item.dataset.alt;
}
for (const item of features) item.addEventListener('toggle', () => {
  if (!item.open) return;
  currentFeature = item;
  features.filter(other => other !== item).forEach(other => other.open = false);
  const image = $('.study img');
  image.src = item.dataset.photo==='board' ? plates[2].src : 'images/v67/' + item.dataset.photo + '.jpg';
  image.alt = imageDescription(item);
  placeDetail();
  // The preceding panel may have collapsed above the new heading.
  if (narrow.matches && item.contains(document.activeElement)) {
    requestAnimationFrame(() => {
      if (item.open && item.getBoundingClientRect().top < offset) {
        item.scrollIntoView({block:'start',behavior:'instant'});
      }
    });
  }
  if (!motion.matches) image.animate([{transform:'scale(1.05)'},{transform:'scale(1)'}], {duration:550,easing:'ease-out'});
});
const links = [...document.querySelectorAll('nav a')];
const header = $('header');
const bodyImage = $('.body-image');
const study = $('.study');
const narrow = matchMedia('(max-width:800px)');
function placeDetail() {
  const parent = narrow.matches ? currentFeature : $('#detaljer');
  if (study.parentElement!==parent) parent.append(study);
}
placeDetail();
narrow.addEventListener('change',placeDetail);
const clamp = value => Math.max(0, Math.min(1, value));

// Erst im Sichtbereich animieren. Ohne Observer bleiben alle Inhalte sichtbar.
if ('IntersectionObserver' in window && !motion.matches) {
  const reveal = new IntersectionObserver(entries => {
    let order = 0;
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      const element = entry.target;
      element.style.setProperty('--delay', Math.min(order++, 4) * 70 + 'ms');
      element.classList.add('enter');
      reveal.unobserve(element);
    }
  });
  document.querySelectorAll('.story > *, .closing > *, .home-copy > *, .copy > .label, .copy > h2, details, .study')
    .forEach(element => reveal.observe(element));
}

const all = selector => [...document.querySelectorAll(selector)];
const smooth = value => {
  const x = clamp(value);
  return x*x*(3-2*x);
};
const inside = $('#indeni');
const orbit = $('#profil');
const plates = all('.plates img');
const steps = all('.stages button');
const captions = all('.inside-caption p');
const layers = ['#indeni','#roentgen','#bundkort'];
let manual = Math.max(0, layers.indexOf(location.hash));
let currentLayer = -1;
let lastProgress = -1;
const slider = $('.dial input');
const offset = 68;
const orbitRange = Number(slider.max);
const scrubSections = [inside,orbit];
const stageOf = section => section.querySelector('[class$="-stage"]');
const distance = section => section.offsetHeight - stageOf(section).offsetHeight;
const greeting=createGreeting({motion,schedule,resetView:()=>{if(slide!==0)show(-slide);}});
function layout() {
  greeting.layout();
  for (const section of scrubSections) {
    const fits = stageOf(section).offsetHeight <= innerHeight - offset + 2;
    section.classList.toggle('scrub', fits && !motion.matches);
  }
  schedule();
}
function progress(section, fallback) {
  if (!section.classList.contains('scrub')) return fallback;
  return clamp((offset-section.getBoundingClientRect().top)/Math.max(1,distance(section)));
}
function seek(section, fraction, behavior) {
  if (section.classList.contains('scrub')) {
    const top = scrollY + section.getBoundingClientRect().top - offset + fraction*distance(section);
    scrollTo({top,behavior});
  }
  schedule();
}
const moduleLayer=$('.board-plate .module');
const coolingSequence=new FrameSequence({count:29,capacity:16,
  url:i=>'images/cooling/slide-'+String(i).padStart(2,'0')+'.webp',
  changed:()=>{lastProgress=-1;schedule();}});
const near=section=>{const r=section.getBoundingClientRect();return r.top<innerHeight*1.7 && r.bottom>-innerHeight*.7;};
function preloadCooling() { coolingSequence.prepare(); }
function moveCooling(surface,p) {
  if(p>=1) {surface.style.opacity='0';return;}
  const request=surface===moduleLayer ? near(inside) && !document.querySelector('.film[open]') : true;
  if(coolingSequence.draw(surface,p*28,{request}))surface.style.opacity=String(1-smooth((p-.945)/.055));
}
function paintInside() {
  const p = progress(inside,manual/2);
  if (lastProgress === p) return;
  lastProgress = p;
  const scan = smooth((p-.055)/.34);
  const open = smooth((p-.545)/.155);
  
  moveCooling(moduleLayer,clamp((p-.67)/.272));
  const vars = {
    glass: Math.min(1,scan*6), board:Math.min(1,open*1.6),
    approach:motion.matches ? 1 : 1+.115*smooth((p-.08)/.55)*(1-smooth((p-.69)/.26)),
    radius: open*106+'%', cut: 33+scan*55+'%',
    light: Math.sin(Math.PI*scan)*(1-smooth((scan-.42)/.17)),
    beam: 28+14*Math.sin(Math.PI*scan)+'%', fill:.02+.98*p
  };
  for (const [key,value] of Object.entries(vars)) inside.style.setProperty('--'+key,value);
  const active = p < .225 ? 0 : p < .635 ? 1 : 2;
  if (active===currentLayer) return;
  currentLayer = manual = active;
  steps.forEach((button,i) => {
    button.setAttribute('aria-pressed',String(i===active));
    plates[i].setAttribute('aria-hidden',String(i!==active));
    captions[i].setAttribute('aria-hidden',String(i!==active));
  });
}
steps.forEach((button,i) => button.onclick = () => {
  manual = i;
  seek(inside,[.02,.5,.96][i],'smooth');
});
addEventListener('hashchange', () => {
  const i = layers.indexOf(location.hash);
  if (i>=0) manual=i;
  schedule();
});
const inspection = $('.inspection');
const enlarged = $('.inspection img');
$('.inspect').hidden = false;
function inspect(photo) {
  inspection.classList.remove('zoomed');
  enlarged.src = photo.src;
  enlarged.alt = photo.alt;
  inspection.showModal();
  inspection.scrollTo(0,0);
}
$('.inspect').onclick = () => inspect(plates[currentLayer]);
for (const frame of [study,bodyImage]) {
  const expand = $('.inspect').cloneNode(true);
  frame.append(expand);
  expand.onclick = () => inspect(frame.querySelector('img'));
}
function zoom() {
  const zoomed = inspection.classList.toggle('zoomed');
  if (zoomed) {
    const chest = enlarged.src.includes('/inside/');
    inspection.scrollTo(enlarged.width*.5-inspection.clientWidth/2,
                        enlarged.height*(chest ? .58 : .50)-inspection.clientHeight/2);
  }
}
enlarged.onclick = zoom;
inspection.addEventListener('keydown', e => {
  if (e.key==='+' || e.key==='-' || e.key==='=') zoom();
});

// One shared set of camera frames for the scroll section and product film.
// Decoding starts near the chapter. Load the ends and the centre first.
const orbitCaptions = all('.orbit-caption p');
const canvas = $('.orbit-image canvas');
let targetFrame=0;
const compactOrbit=innerWidth<=600 || navigator.connection?.saveData;
if(compactOrbit)canvas.width=canvas.height=640;
const orbitSequence=new FrameSequence({count:45,capacity:compactOrbit?16:22,
  url:i=>'images/campaign/'+(compactOrbit?'compact/':'')+'orbit-'+String(i).padStart(2,'0')+'.webp',
  changed:schedule});
function loadOrbit() { orbitSequence.prepare(targetFrame); }
function drawFrame(surface,index) {
  return orbitSequence.draw(surface,index,{request:surface===canvas ? near(orbit) && !document.querySelector('.film[open]') : true});
}
if ('IntersectionObserver' in window) {
  for(const [section,sequence] of [[orbit,orbitSequence],[inside,coolingSequence]]) {
    new IntersectionObserver(entries=>{
      if(entries[0].isIntersecting && !motion.matches && !navigator.connection?.saveData) sequence.prepare();
      else if(!entries[0].isIntersecting && !document.querySelector('.film[open]'))sequence.release();
    },{rootMargin:'70% 0px'}).observe(section);
  }
}
function paintOrbit() {
  const p=progress(orbit,slider.valueAsNumber/orbitRange);
  targetFrame=Math.round(orbitRange*p);

  drawFrame(canvas,targetFrame);
  if (slider.dataset.shown===String(targetFrame)) return;
  slider.dataset.shown=slider.value=String(targetFrame);
  const index=p<.28 ? 0 : p<.72 ? 1 : 2;
  orbitCaptions.forEach((item,i)=>item.setAttribute('aria-hidden',String(i!==index)));
}
slider.oninput=()=>{
  loadOrbit();
  seek(orbit,slider.valueAsNumber/orbitRange,'instant');
};
const room=$('.room img');
const menuKey=$('.menu-key');
menuKey.hidden=false;
function menu(open) {
  menuKey.setAttribute('aria-expanded',String(open));
  header.classList.toggle('expanded',open);
}
menuKey.onclick=()=>menu(!header.classList.contains('expanded'));
document.addEventListener('click',e=>{if (!menuKey.contains(e.target)) menu(false);});
document.addEventListener('keydown',e=>{
  if (e.key==='Escape' && header.classList.contains('expanded')) {
    menu(false);
    menuKey.focus();
  }
});
header.addEventListener('focusout',e=>{if (!header.contains(e.relatedTarget)) menu(false);});

let renderPausedFilm=()=>{};
function update() {
  greeting.update();
  paintInside();
  paintOrbit();
  const homeTop = $('#hjem').getBoundingClientRect().top;
  room.style.setProperty('--move',motion.matches ? 0 : clamp(homeTop/innerHeight));

  const range = document.documentElement.scrollHeight - innerHeight;
  const bodyTop = bodyImage.getBoundingClientRect().top;
  const detailTop = study.getBoundingClientRect().top;
  let current = links[0];
  for (const link of links) if ($(link.hash).getBoundingClientRect().top < innerHeight*.4) current = link;
  header.classList.toggle('scrolled', scrollY > 24);
  header.style.setProperty('--progress', clamp(scrollY / Math.max(1, range)));
  links.forEach(link => {
    link.classList.toggle('active', link === current);
    if (link===current && !link.hasAttribute('aria-current')) link.setAttribute('aria-current','location');
    if (link!==current) link.removeAttribute('aria-current');
  });
  bodyImage.style.setProperty('--zoom', motion.matches ? 1 : 1 + .095 * clamp(bodyTop / innerHeight));
  study.style.setProperty('--magnify', motion.matches ? 1 : 1 + .08 * clamp(detailTop / innerHeight));
  renderPausedFilm();
}
let frame;
function schedule() {
  cancelAnimationFrame(frame);
  frame = requestAnimationFrame(update);
}
addEventListener('scroll', schedule, {passive:true});
addEventListener('resize', layout);
motion.addEventListener('change',layout);
if ('ResizeObserver' in window) {
  const observer=new ResizeObserver(layout);
  scrubSections.forEach(section=>observer.observe(stageOf(section)));
}
layout();
update();

const angles = [...document.querySelectorAll('.angles [data-view]')];
const fullBody = bodyImage.querySelector('img');
for (const button of angles) {
  button.onclick = () => {
    const view = button.dataset.view;
    angles.forEach(item => item.setAttribute('aria-pressed', String(item === button)));
    fullBody.src = 'images/v67/' + view + '.jpg';
    fullBody.alt = imageDescription(button);
    if (!motion.matches) fullBody.animate([{opacity:.55},{opacity:1}], {duration:350});
  };
}

const gesture=createGesture({motion,schedule});
$('.motion-setting').onclick=()=>motion.setEnabled(motion.matches);
motion.addEventListener('change',()=>{lastProgress=-1;schedule();});
for(const photo of all('.surface-photo')) photo.onclick=()=>inspect(photo.querySelector('img'));
const rail=$('.surface-rail');
function slideSurfaces(direction) {
  const amount=rail.querySelector('figure').getBoundingClientRect().width+24;
  rail.scrollBy({left:amount*direction,behavior:motion.matches?'instant':'smooth'});
}
$('.surface-prev').onclick=()=>slideSurfaces(-1);
$('.surface-next').onclick=()=>slideSurfaces(1);
rail.onkeydown=e=>{
  if(e.target!==rail)return;
  if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();slideSurfaces(e.key==='ArrowRight'?1:-1);}
};
const surfaceProgress=()=>{
  const left=rail.scrollLeft;
  const max=rail.scrollWidth-rail.clientWidth;
  $('.surface-prev').disabled=left<2;
  $('.surface-next').disabled=left>max-2;
};
rail.addEventListener('scroll',surfaceProgress,{passive:true});
addEventListener('resize',surfaceProgress);
surfaceProgress();

bodyImage.addEventListener('touchstart', event => {start=event.touches[0];}, {passive:true});
bodyImage.addEventListener('touchend', event => {
  if (!start) return;
  const dx=event.changedTouches[0].clientX-start.clientX;
  const dy=event.changedTouches[0].clientY-start.clientY;
  if (!bodyImage.classList.contains('moving') && Math.abs(dx)>50 && Math.abs(dx)>Math.abs(dy)) {
    const active=angles.findIndex(btn=>btn.getAttribute('aria-pressed')==='true');
    angles[(active+(dx<0 ? 1 : -1)+angles.length)%angles.length].click();
  }
  start=null;
},{passive:true});

// Keep the Danish originals before changing any text. Only leaf nodes are
// translated, so the active photo, expanded section and keyboard focus survive.
const translations = [];
for (const [source, attribute] of [
  ['data-en', null],
  ['data-en-label', 'aria-label'],
  ['data-en-content', 'content'],
  ['data-en-alt', 'alt']
]) {
  for (const element of document.querySelectorAll('[' + source + ']')) {
    if (attribute && !element.hasAttribute(attribute)) continue;
    const da = attribute ? element.getAttribute(attribute) : element.textContent;
    const en = element.getAttribute(source);
    translations.push(language => {
      const value = language === 'en' ? en : da;
      if (attribute) element.setAttribute(attribute, value);
      else element.textContent = value;
    });
  }
}
const languages = $('.languages');
const languageButtons = languages.querySelectorAll('button');
function setLanguage(language) {
  document.documentElement.lang = language;
  for (const translate of translations) translate(language);
  for (const button of languageButtons) {
    button.setAttribute('aria-pressed', String(button.lang === language));
  }
  fullBody.alt = imageDescription($('.angles [data-view][aria-pressed="true"]') || angles[0]);
  $('.study img').alt = imageDescription(currentFeature);
  for (const a of all('.sheet')) a.href='danskbot-'+language+'.pdf';
  $('.cover img').src='images/campaign/cover-'+language+'.jpg';
  layout();
}

function languageFromURL() {
  return new URL(location.href).searchParams.get('lang') === 'en' ? 'en' : 'da';
}
for (const button of languageButtons) {
  button.onclick = () => {
    if (button.lang === document.documentElement.lang) return;
    setLanguage(button.lang);
    const url = new URL(location.href);
    if (button.lang === 'en') url.searchParams.set('lang', 'en');
    else url.searchParams.delete('lang');
    // Some browsers restrict history updates when opening index.html directly.
    if (location.protocol !== 'file:') history.replaceState(history.state, '', url);
  };
}
addEventListener('popstate', () => setLanguage(languageFromURL()));
setLanguage(languageFromURL());
languages.hidden = false;


// A silent 19-second cut assembled from the same renders. Playback, seeking
// and close are independent of scroll position, including on mobile Safari.
const film=$('.film');
const reel=$('.screen > canvas');
const filmGreeting=$('.greeting-film');
const filmTurn=filmGreeting.querySelector('canvas');
const filmWave=$('.gesture-film');
const filmWaveCanvas=filmWave.querySelector('canvas');
const filmChapters=all('.film-chapters button');
const filmRoom=$('.room-film');
const filmBay=$('.bay-film');
const endTitle=$('.end-film');
const toggle=$('.transport button');
const timeline=$('.transport input');
const duration=Number(timeline.max);
const readout=$('.transport time');
const filmPlates=plates.map(plate=>{
  const img=new Image();
  img.alt='';
  filmBay.append(img);
  return img;
});
const filmBoard=document.createElement('div');
filmBoard.className='board-plate';
const filmLayer=moduleLayer.cloneNode(false);
delete filmLayer.dataset.frame;
filmBoard.append(filmPlates[2],filmLayer);
filmBay.append(filmBoard);
let playback, playing=false, time=0, baseline;
function cue(seconds) {
  time=Math.min(duration,Math.max(0,seconds));
  const pct=(a,b)=>clamp((time-a)/(b-a));
  const fade=(a,b)=>smooth(pct(a,b));
  const still=motion.matches;
  filmRoom.style.opacity=1-fade(3.2,4.35);
  filmRoom.style.transform='scale('+(still ? 1 : 1+.115*pct(0,4.5))+')';
  reel.style.opacity=fade(3.35,4.35)*(1-fade(7.05,8.05));
  if (time>=3 && time<=8.1) drawFrame(reel,Math.round(orbitRange*pct(4.4,6.85)));
  filmBay.style.opacity=fade(7.35,8.35)*(1-fade(12.55,13.55));
  filmBay.style.transform='scale('+(still ? 1 : 1+.12*pct(8,13))+')';
  filmPlates[1].style.clipPath='inset(0 0 '+(100-100*fade(8.7,10.3))+'% 0)';
  filmBoard.style.opacity=fade(10.25,10.95);
  moveCooling(filmLayer,pct(10.95,12.55));
  if(time>12.5 && time<16.75) greeting.draw(filmTurn,pct(13.55,15.85));
  filmGreeting.style.opacity=fade(12.85,13.65)*(1-fade(15.95,16.75));
  filmWave.style.opacity=fade(16.15,16.9)*(1-fade(21.3,22.0));
  if(time>15.9 && time<22.1)gesture.draw(filmWaveCanvas,pct(16.9,21.1));
  endTitle.style.opacity=fade(22,22.8);
  timeline.value=String(time);
  readout.textContent='0:'+String(Math.floor(time)).padStart(2,'0')+' / 0:24';
  const chapter=time<3.8?0:time<7.7?1:time<13.2?2:time<16.7?3:4;
  filmChapters.forEach((button,i)=>button.setAttribute('aria-pressed',String(i===chapter)));
}
function tick(now) {
  if (!playing) return;
  cue((now-baseline)/1000);
  if (time>=duration) setPlayback(false);
  else playback=requestAnimationFrame(tick);
}
function setPlayback(play) {
  cancelAnimationFrame(playback);
  playing=play;
  toggle.textContent=playing ? 'Ⅱ' : '▶';
  toggle.setAttribute('aria-pressed',String(playing));
  if (!playing) return;
  if (time>=duration) cue(0);
  baseline=performance.now()-time*1000;
  playback=requestAnimationFrame(tick);
}
toggle.onclick=()=>setPlayback(!playing);
timeline.oninput=()=>{
  cue(timeline.valueAsNumber);
  baseline=performance.now()-time*1000;
};
for (const button of all('.play[aria-haspopup]')) button.onclick=()=>{
  gesture.pause();
  gesture.prepare();
  greeting.prepare();
  preloadCooling();
  filmRoom.src=room.currentSrc || room.src;
  filmPlates.forEach((img,i)=>img.src=plates[i].src);
  loadOrbit();
  film.showModal();
  cue(0);
  setPlayback(true);
};
film.onclose=()=>{
  setPlayback(false);
  greeting.releaseIfAway();
  gesture.releaseIfAway();
  if(!near(orbit))orbitSequence.release();
  if(!near(inside))coolingSequence.release();
};
document.addEventListener('visibilitychange',()=>{
  if (document.hidden && film.open) setPlayback(false);
});
film.onkeydown=event=>{
  if (event.code==='Space' && !event.target.closest('button')) {
    event.preventDefault();
    setPlayback(!playing);
  }
};
renderPausedFilm=()=>{if(film.open && !playing)cue(time);};
for(const button of filmChapters)button.onclick=()=>{
  cue(Number(button.dataset.time));
  baseline=performance.now()-time*1000;
};





