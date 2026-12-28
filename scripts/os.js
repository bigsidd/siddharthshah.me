/* on wider screens the picked rule opens beside the list; on phones, and without JS, it opens in place */
(() => {
  const D = document,
    A = D.querySelector('.rl aside'),
    S = [...D.querySelectorAll('.rl summary')],
    W = matchMedia('(min-width:760px)');
  const show = (x) => {
    S.forEach((y) => (y === x ? y.setAttribute('aria-current', 'true') : y.removeAttribute('aria-current')));
    A.innerHTML =
      '<p class="label">Rule ' +
      (S.indexOf(x) + 1) +
      '</p><h2>' +
      x.querySelector('b').innerHTML +
      '</h2>' +
      x.nextElementSibling.innerHTML;
  };
  S.forEach((x) =>
    x.addEventListener('click', (e) => {
      if (W.matches) {
        e.preventDefault();
        show(x);
        A.style.scrollMargin = '28px';
        A.scrollIntoView({
          block: 'nearest',
          behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth',
        });
      }
    }),
  );
  const at = S.find((x) => '#' + x.parentElement.id === location.hash);
  if (at && !W.matches) at.parentElement.open = true;
  show(at || S[0]);
})();
