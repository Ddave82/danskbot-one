const $ = selector => document.querySelector(selector);
const gallery = $('.gallery');
const photos = [...gallery.querySelectorAll('img')];
const motion = matchMedia('(prefers-reduced-motion: reduce)');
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
  if (!start) return;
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
  image.src = 'images/v67/' + item.dataset.photo + '.jpg';
  image.alt = imageDescription(item);
  if (!motion.matches) image.animate([{transform:'scale(1.05)'},{transform:'scale(1)'}], {duration:550,easing:'ease-out'});
});
const links = [...document.querySelectorAll('nav a')];
const header = $('header');
const bodyImage = $('.body-image');
const study = $('.study');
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
  document.querySelectorAll('.story > *, .copy > .label, .copy > h2, details, .study')
    .forEach(element => reveal.observe(element));
}

function update() {
  const range = document.documentElement.scrollHeight - innerHeight;
  const bodyTop = bodyImage.getBoundingClientRect().top;
  const detailTop = study.getBoundingClientRect().top;
  let current = links[0];
  for (const link of links) if ($(link.hash).getBoundingClientRect().top < innerHeight*.4) current = link;
  header.classList.toggle('scrolled', scrollY > 24);
  header.style.setProperty('--progress', clamp(scrollY / Math.max(1, range)));
  links.forEach(link => link.classList.toggle('active', link === current));
  const lift = innerWidth <= 800 ? Math.min(scrollY * .07, 32) : Math.min(scrollY * .14, 110);
  gallery.style.setProperty('--lift', motion.matches ? '0px' : Math.max(0, lift) + 'px');
  bodyImage.style.setProperty('--zoom', motion.matches ? 1 : 1 + .095 * clamp(bodyTop / innerHeight));
  study.style.setProperty('--magnify', motion.matches ? 1 : 1 + .08 * clamp(detailTop / innerHeight));
}
let frame;
function schedule() {
  cancelAnimationFrame(frame);
  frame = requestAnimationFrame(update);
}
addEventListener('scroll', schedule, {passive:true});
addEventListener('resize', schedule);
motion.addEventListener('change', schedule);
update();

const angles = [...document.querySelectorAll('.angles button')];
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
  fullBody.alt = imageDescription($('.angles [aria-pressed="true"]'));
  $('.study img').alt = imageDescription(currentFeature);
  schedule();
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
