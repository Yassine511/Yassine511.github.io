// Site behaviour: entrance, theme, mobile menu, nav hairline on scroll.
const root = document.documentElement;

// hero entrance: once, on load (the inline script in <head> also sets it after 700 ms, so the hero
// never stays hidden if this file is slow, fails, or the tab is in the background)
requestAnimationFrame(() => requestAnimationFrame(() => root.classList.add('is-ready')));

// theme toggle (the initial theme is set by the inline script in <head>)
document.querySelectorAll('.theme-toggle').forEach((btn) => {
  const sync = () => {
    const light = root.dataset.theme === 'light';
    btn.setAttribute('aria-pressed', String(light));
    btn.setAttribute('aria-label', light ? 'Switch to dark theme' : 'Switch to light theme');
  };
  sync();
  btn.addEventListener('click', () => {
    root.dataset.theme = root.dataset.theme === 'light' ? 'dark' : 'light';
    try { localStorage.setItem('theme', root.dataset.theme); } catch {}
    const meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.content = root.dataset.theme === 'light' ? '#ffffff' : '#0a0a0a';
    sync();
  });
});

// mobile drawer
const toggle = document.querySelector('.nav__toggle');
const drawer = document.getElementById('drawer');
if (toggle && drawer) {
  const set = (open) => {
    root.classList.toggle('nav-open', open);
    toggle.setAttribute('aria-expanded', String(open));
    toggle.setAttribute('aria-label', open ? 'Close the menu' : 'Open the menu');
    drawer.inert = !open;
  };
  drawer.inert = true;
  toggle.addEventListener('click', () => set(toggle.getAttribute('aria-expanded') !== 'true'));
  drawer.addEventListener('click', (e) => { if (e.target.closest('a')) set(false); });
  addEventListener('keydown', (e) => { if (e.key === 'Escape' && root.classList.contains('nav-open')) { set(false); toggle.focus(); } });
  matchMedia('(min-width: 1024px)').addEventListener('change', (m) => { if (m.matches) set(false); });
}

// hairline under the top bar once the page scrolls
let scrolled = null;
const onScroll = () => {
  const s = scrollY > 8;
  if (s !== scrolled) { scrolled = s; root.classList.toggle('is-scrolled', s); }
};
onScroll();
addEventListener('scroll', onScroll, { passive: true });