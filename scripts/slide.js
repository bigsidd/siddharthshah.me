/* picking Projects or Resume on the homepage slides the page left, right, up or down, at random; going back slides it the other way */
(() => {
  const root = document.documentElement,
    still = matchMedia('(prefers-reduced-motion: reduce)').matches,
    home = location.pathname === '/',
    inside = ['/projects/', '/resume/'],
    back = { left: 'right', right: 'left', up: 'down', down: 'up' },
    get = (k) => {
      try {
        return sessionStorage.getItem(k);
      } catch (e) {
        return null;
      }
    },
    put = (k, v) => {
      try {
        v ? sessionStorage.setItem(k, v) : sessionStorage.removeItem(k);
      } catch (e) {}
    },
    path = (entry) => (entry && entry.url ? new URL(entry.url).pathname : '');
  if (still) return;
  if (home)
    document.addEventListener('click', (e) => {
      if (e.metaKey || e.ctrlKey || e.shiftKey || !inside.includes(e.target.closest('a')?.getAttribute('href'))) return;
      const ways = Object.keys(back).filter((d) => d !== get('slid'));
      const way = ways[Math.floor(Math.random() * ways.length)];
      put('slide', way);
      put('slid', way);
    });
  let way = null;
  if (inside.includes(location.pathname)) {
    way = window.SLIDE = get('slide');
    put('slide');
  }
  addEventListener('pageswap', (e) => {
    if (e.viewTransition && inside.includes(location.pathname) && e.activation && path(e.activation.entry) === '/') root.dataset.slide = '';
  });
  addEventListener('pageshow', (e) => {
    if (e.persisted && root.dataset.slide === '') delete root.dataset.slide;
  });
  addEventListener('pagereveal', (e) => {
    let to = way;
    way = null;
    if (home && window.navigation && navigation.activation && inside.includes(path(navigation.activation.from))) to = back[get('slid')];
    if (!e.viewTransition || !to) return;
    root.dataset.slide = to;
    e.viewTransition.finished.finally(() => delete root.dataset.slide);
  });
  /* browsers that can't slide between pages: the new page eases in from the same side */
  if (way && !('onpagereveal' in window))
    addEventListener('DOMContentLoaded', () => {
      const x = { left: 48, right: -48 }[way] || 0,
        y = { up: 48, down: -48 }[way] || 0;
      document
        .querySelector('main')
        .animate([{ transform: `translate(${x}px,${y}px)`, opacity: 0 }, { transform: 'none', opacity: 1 }], {
          duration: 450,
          easing: 'cubic-bezier(.2,.8,.2,1)',
        });
    });
})();
