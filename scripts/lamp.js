/* the homepage's lamp: with a mouse, a soft pool of light eases to the pointer and stops */
(() => {
  if (
    matchMedia('(prefers-reduced-motion: reduce)').matches ||
    !matchMedia('(hover: hover) and (pointer: fine)').matches
  )
    return;
  const L = document.getElementById('lamp');
  let tx = 0,
    ty = 0,
    x = 0,
    y = 0,
    f = 0,
    seen = 0;
  const step = () => {
    x += (tx - x) * 0.18;
    y += (ty - y) * 0.18;
    L.style.setProperty('--x', x.toFixed(1) + 'px');
    L.style.setProperty('--y', y.toFixed(1) + 'px');
    f = Math.abs(tx - x) + Math.abs(ty - y) > 0.5 ? requestAnimationFrame(step) : 0;
  };
  addEventListener(
    'pointermove',
    (e) => {
      if (e.pointerType !== 'mouse') return;
      tx = e.clientX;
      ty = e.clientY;
      if (!seen) {
        seen = 1;
        x = tx;
        y = ty;
      }
      L.classList.add('on');
      if (!f) f = requestAnimationFrame(step);
    },
    { passive: true },
  );
  document.addEventListener('mouseout', (e) => {
    if (!e.relatedTarget) {
      L.classList.remove('on');
      seen = 0;
    }
  });
})();
