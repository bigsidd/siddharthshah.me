(() => {
  const D = document,
    R = D.documentElement,
    RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
  /* colour mode: auto follows the visitor's local time; the button cycles auto, light, dark and is remembered */
  const b = D.getElementById('mode'),
    tc = D.getElementById('tc'),
    I = {
      auto: '<circle cx="8" cy="8" r="6"/><path d="M8 4.5V8l2.4 1.6"/>',
      light:
        '<circle cx="8" cy="8" r="3"/><path d="M8 1v1.6M8 13.4V15M1 8h1.6M13.4 8H15M3 3l1.1 1.1M11.9 11.9 13 13M3 13l1.1-1.1M11.9 4.1 13 3"/>',
      dark: '<path d="M13.5 9.6A5.6 5.6 0 0 1 6.4 2.5a5.6 5.6 0 1 0 7.1 7.1Z"/>',
    };
  const paint = () => {
    const m = R.dataset.mode || 'auto',
      h = new Date().getHours();
    R.dataset.theme = m === 'dark' || (m === 'auto' && (h < 7 || h >= 19)) ? 'dark' : 'light';
    b.innerHTML = '<svg viewBox="0 0 16 16" aria-hidden="true">' + I[m] + '</svg>';
    b.setAttribute('aria-label', 'Colour mode: ' + m);
    if (tc) tc.content = getComputedStyle(R).getPropertyValue('--bg').trim();
  };
  b.onclick = () => {
    const n = { auto: 'light', light: 'dark', dark: 'auto' }[R.dataset.mode || 'auto'];
    R.dataset.mode = n;
    try {
      n === 'auto' ? localStorage.removeItem('mode') : localStorage.setItem('mode', n);
    } catch (e) {}
    paint();
  };
  paint();
  /* a page kept by the browser may have missed a change made on another page */
  addEventListener('pageshow', (e) => {
    if (!e.persisted) return;
    try {
      R.dataset.mode = localStorage.getItem('mode') || 'auto';
    } catch (e) {}
    paint();
  });
  setInterval(() => {
    if ((R.dataset.mode || 'auto') === 'auto') paint();
  }, 60000);
  /* the next project's card rises as the page ends, then grows into its page when picked */
  const nx = D.querySelector('.nx');
  if (nx) {
    nx.addEventListener('click', (e) => {
      if (e.metaKey || e.ctrlKey || e.shiftKey) return;
      D.querySelectorAll('.ct').forEach((c) => c.classList.add('novt'));
      nx.classList.add('vt');
    });
    if (!RM) {
      const up = () => {
        const r = nx.getBoundingClientRect(),
          p = Math.max(0, Math.min(1, (innerHeight - r.top) / Math.max(1, r.height)));
        nx.style.setProperty('--up', (1 - p) * 130 + 'px');
      };
      addEventListener('scroll', up, { passive: true });
      addEventListener('resize', up);
      up();
    }
  }
  /* rows and pictures settle once as they first come into view */
  if (!RM && 'IntersectionObserver' in window) {
    const o = new IntersectionObserver(
      (q) =>
        q.forEach((e) => {
          if (e.isIntersecting) {
            e.target.classList.add('in2');
            o.unobserve(e.target);
          }
        }),
      { rootMargin: '0px 0px -6% 0px' },
    );
    D.querySelectorAll('main>.row,main>.did>div,main>figure').forEach((e) => {
      if (e.getBoundingClientRect().top > innerHeight * 0.94) {
        e.classList.add('see');
        o.observe(e);
      }
    });
  }
  /* coming Back to a page the browser kept: let the transition finish, then give the names back */
  addEventListener('pageshow', (e) => {
    if (e.persisted)
      setTimeout(() => D.querySelectorAll('.vt,.novt').forEach((x) => x.classList.remove('vt', 'novt')), 700);
  });
})();
