/* the hand at the foot of the card: it lifts when Projects is hovered, and flies into place on the next page */
(() => {
  const D = document,
    p = D.querySelector('.peek'),
    a = D.querySelector('.links .first');
  if (!p || !a) return;
  const up = (v) => () => p.classList.toggle('up', v);
  for (const e of [a, p]) {
    e.addEventListener('pointerenter', up(1));
    e.addEventListener('pointerleave', up(0));
    e.addEventListener('focusin', up(1));
    e.addEventListener('focusout', up(0));
  }
  const f = (k) => () => {
    window._fromhome = '1';
    if (k) window._card = k;
    try {
      sessionStorage.setItem('fromhome', '1');
      if (k) sessionStorage.setItem('card', k);
    } catch (e) {}
  };
  a.addEventListener('click', f());
  p.querySelectorAll('.cd').forEach((c) => c.addEventListener('click', f(c.dataset.k)));
})();
