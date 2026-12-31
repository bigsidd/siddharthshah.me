(() => {
  const D = document,
    R = D.documentElement,
    RM = matchMedia('(prefers-reduced-motion: reduce)').matches,
    get = (k) => {
      try {
        const v = sessionStorage.getItem(k);
        if (v !== null) return v;
      } catch (e) {}
      return window['_' + k];
    },
    put = (k, v) => {
      window['_' + k] = v;
      try {
        sessionStorage.setItem(k, v);
      } catch (e) {}
    };
  /* one set of cards, two decks: a hand on wider screens, a pile to swipe on phones and tablets */
  const MQ = matchMedia('(max-width:900px)'),
    pile = MQ.matches,
    box = D.querySelector(pile ? '.pl' : '.handw'),
    F = box.querySelector('.hd,.stk');
  if (pile) F.append(...D.querySelector('.hd').children);
  MQ.addEventListener('change', () => location.reload());
  const B = [...F.children],
    n = B.length,
    C = [...D.querySelectorAll('.open')],
    $ = (q) => box.querySelector(q),
    shuf = $('[data-shuffle]'),
    back = $('[data-reset]'),
    P = $('[data-prev]'),
    N = $('[data-next]'),
    tell = $('[data-tell]');
  const K = B.map((b) => b.dataset.k),
    st = B.map(() => ({ x: 0, y: 0, a: 0, s: 1, vx: 0, vy: 0, va: 0, vs: 0, t: { x: 0, y: 0, a: 0, s: 1 } }));
  let O = (get('order') || '')
    .split(',')
    .map((k) => K.indexOf(k))
    .filter((i) => i >= 0);
  if (O.length !== n) O = K.map((_, i) => i);
  let sel = Math.max(0, K.indexOf(get('card') || '')),
    busy = 0,
    held = -1,
    raf = 0,
    last = 0;
  if (get('card') === undefined) sel = O[0];
  const Z = () => parseFloat(getComputedStyle(R).getPropertyValue('--z')) || 1,
    draw = () =>
      B.forEach((b, i) => {
        const q = st[i];
        b.style.setProperty('--X', q.x.toFixed(2) + 'px');
        b.style.setProperty('--Y', q.y.toFixed(2) + 'px');
        b.style.setProperty('--A', q.a.toFixed(2) + 'deg');
        b.style.setProperty('--S', q.s.toFixed(4));
      });
  const snap = () => {
    st.forEach((q) => {
      Object.assign(q, q.t, { vx: 0, vy: 0, va: 0, vs: 0 });
    });
    draw();
  };
  const step = (t) => {
    const dt = Math.min(0.032, (t - last) / 1000 || 0.016);
    last = t;
    let go = 0;
    st.forEach((q, i) => {
      for (const k of ['x', 'y', 'a', 's']) {
        const v = 'v' + k,
          h = i === held && k !== 'a' && k !== 's';
        const ks = h ? 900 : 210,
          c = h ? 52 : 23;
        q[v] += ((q.t[k] - q[k]) * ks - q[v] * c) * dt;
        q[k] += q[v] * dt;
        if (Math.abs(q[v]) > (k === 's' ? 0.002 : 0.4) || Math.abs(q.t[k] - q[k]) > (k === 's' ? 0.001 : 0.1)) go = 1;
      }
    });
    draw();
    raf = go || held >= 0 ? requestAnimationFrame(step) : 0;
    if (!raf) snap();
  };
  const run = () => {
    if (RM) return snap();
    if (!raf) {
      last = performance.now();
      raf = requestAnimationFrame(step);
    }
  };
  const ANG = [0, -5, 4, -2.5, 6, -7, 3],
    small = () => innerWidth <= 640;
  function lay() {
    const cw = B[0].offsetWidth;
    if (!cw) return;
    if (pile) {
      const o = O.indexOf(sel);
      for (let j = 0; j < n; j++) {
        const i = O[(o + j) % n],
          q = st[i].t,
          m = small() ? 0.7 : 1;
        B[i].style.zIndex = n - j;
        if (i === held) continue;
        q.x = j ? [0, -16, 18, -8, 22, -20, 10][j] * m : 0;
        q.y = j ? j * 4 * m : 0;
        q.a = ANG[j];
        q.s = 1 - j * 0.012;
      }
      return;
    }
    const W = Math.min(innerWidth / Z() - 56, 1180) - 26,
      p0 = O.indexOf(sel),
      g = p0 < n - 1 ? cw * 0.92 : 0,
      k = n - (g ? 2 : 1),
      p = Math.min((W - cw - g) / k, cw * 0.96);
    let x = -(cw + g + p * k) / 2 + cw / 2;
    O.forEach((i, j) => {
      const t = (j - (n - 1) / 2) / ((n - 1) / 2),
        q = st[i].t;
      B[i].style.zIndex = i === held ? 50 : j + 1;
      if (i !== held) {
        q.x = x;
        q.y = t * t * 20 - (i === sel ? 30 : i === hov ? 12 : 0);
        q.a = t * 9;
        q.s = 1;
      }
      x += i === sel && g ? g : p;
    });
  }
  let hov = -1;
  const slots = () => O.map((i) => st[i].t.x);
  function show(dir) {
    B.forEach((b, i) => {
      b.classList.toggle('sel', i === sel);
      b.setAttribute('aria-pressed', i === sel);
    });
    const j = O.indexOf(sel);
    if (tell) tell.textContent = j + 1 + ' of ' + n;
    if (pile) {
      const c = box,
        d = JSON.parse(B[sel].dataset.d);
      c.style.setProperty('--gr', d.g);
      c.style.setProperty('--on', d.o);
      const s = $('.say2 [data-t]');
      s.innerHTML = '<p class="label"></p><h2></h2><p class="lede"></p>';
      s.children[0].textContent = d.l;
      s.children[1].textContent = d.n;
      s.children[2].textContent = d.d;
      const a = $('.say2 a');
      a.href = d.u;
      a.target = d.x ? '_blank' : '';
      a.firstElementChild.textContent = d.x ? 'Visit site' : 'Read more';
      a.lastElementChild.textContent = d.x ? '↗' : '→';
      if (dir && !RM)
        [...s.children].forEach((e, i) =>
          e.animate(
            [
              { transform: `translateY(${22 * dir}px)`, opacity: 0 },
              { transform: 'none', opacity: 1 },
            ],
            { duration: 420, delay: i * 50, easing: 'cubic-bezier(.2,.8,.2,1)', fill: 'backwards' },
          ),
        );
      return;
    }
    const old = C.find((c) => c.classList.contains('on')),
      now = C[sel];
    C.forEach((c) => c.classList.remove('was', 'on'));
    now.classList.add('on');
    if (dir && old && old !== now && !RM) {
      old.classList.add('was');
      const a = now.animate(
        [{ clipPath: dir > 0 ? 'inset(0 0 0 100%)' : 'inset(0 100% 0 0)' }, { clipPath: 'inset(0 0 0 0)' }],
        { duration: 520, easing: 'cubic-bezier(.3,.8,.2,1)' },
      );
      a.onfinish = () => old.classList.remove('was');
      now
        .querySelector('.tx')
        .animate([{ transform: `translateX(${46 * dir}px)` }, { transform: 'none' }], {
          duration: 640,
          easing: 'cubic-bezier(.2,.8,.2,1)',
        });
      now
        .querySelector('.pic')
        .animate([{ transform: `translateX(${110 * dir}px)` }, { transform: 'none' }], {
          duration: 700,
          easing: 'cubic-bezier(.2,.8,.2,1)',
        });
    }
  }
  function pick(i, dir) {
    if (i === sel && dir) return;
    sel = i;
    put('card', K[i]);
    show(dir);
    lay();
    run();
  }
  const at = (d) => O[(O.indexOf(sel) + d + n) % n],
    save = () => {
      put('order', O.map((i) => K[i]).join(','));
      back.hidden = O.every((v, i) => v === i);
    };
  /* pile: throw the top card away and it slides back in underneath */
  function toss(d, vx, vy) {
    if (busy) return;
    const i = sel;
    if (RM) {
      pick(at(1), 1);
      return;
    }
    busy = 1;
    const q = st[i],
      w = B[0].offsetWidth;
    q.t.x = (d > 0 ? 1 : -1) * w * 1.12;
    q.t.y = -26 + (vy || 0) * 0.05;
    q.t.a = d * 13;
    q.t.s = 1;
    if (vx) q.vx = vx;
    held = -1;
    run();
    setTimeout(() => {
      pick(at(1), 1);
      busy = 0;
    }, 210);
  }
  function pull() {
    if (busy) return;
    const i = at(-1);
    if (RM) {
      pick(i, -1);
      return;
    }
    busy = 1;
    const q = st[i];
    q.t.x = -B[0].offsetWidth * 1.12;
    q.t.y = -20;
    q.t.a = -12;
    run();
    setTimeout(() => {
      pick(i, -1);
      busy = 0;
    }, 230);
  }
  if (P) P.onclick = () => (pile ? pull() : pick(at(-1), -1));
  if (N) N.onclick = () => (pile ? toss(1) : pick(at(1), 1));
  /* shuffle: square up, cut into two halves, riffle them together, deal back out */
  const wait = (t) => new Promise((r) => setTimeout(r, t));
  async function deal(next) {
    if (busy) return;
    if (RM) {
      O = next;
      save();
      sel = O[0];
      put('card', K[sel]);
      show(0);
      lay();
      snap();
      return;
    }
    busy = 1;
    hov = -1;
    const w = B[0].offsetWidth,
      m = small(),
      base = pile ? 0 : 10,
      old = O.slice();
    old.forEach((i, j) => {
      Object.assign(st[i].t, { x: 0, y: base - j * 1.4, a: (j % 2 ? 1 : -1) * 0.8, s: 1 });
      B[i].style.zIndex = j + 1;
    });
    run();
    await wait(pile ? 170 : 300);
    old.forEach((i, j) => {
      const l = j < 4;
      Object.assign(st[i].t, { x: (l ? -1 : 1) * w * (m ? 0.42 : 0.62), y: base - (j % 4) * 2, a: l ? -7 : 7 });
    });
    run();
    await wait(260);
    O = next;
    const lace = O.slice().reverse();
    for (let j = 0; j < n; j++) {
      const i = lace[j];
      B[i].style.zIndex = 20 + j;
      Object.assign(st[i].t, { x: 0, y: base - j * 1.6, a: (j % 2 ? 1 : -1) * 1.2 });
      run();
      await wait(58);
    }
    await wait(170);
    save();
    sel = O[0];
    put('card', K[sel]);
    show(1);
    if (pile) lay();
    else {
      lay();
      const T = st.map((q) => ({ ...q.t }));
      O.forEach((i, j) => {
        Object.assign(st[i].t, { x: 0, y: base, a: 0 });
      });
      for (let j = n - 1; j >= 0; j--) {
        st[O[j]].t = T[O[j]];
        run();
        await wait(34);
      }
    }
    run();
    busy = 0;
  }
  shuf.onclick = () => {
    let q;
    do {
      q = O.slice();
      for (let i = n - 1; i > 0; i--) {
        const j = (Math.random() * (i + 1)) | 0;
        [q[i], q[j]] = [q[j], q[i]];
      }
    } while (q[0] === O[0]);
    deal(q);
  };
  back.onclick = () => {
    deal(K.map((_, i) => i));
    shuf.focus();
  };
  /* picking a card that is already up opens it: the card itself grows into the page */
  const leave = (i) => {
    const b = B[i],
      d = b.dataset.u;
    if (/^http/.test(d)) {
      open(d, '_blank', 'noopener');
      return;
    }
    C.forEach((x) => x.classList.add('novt'));
    b.classList.add('vt');
    const a = D.createElement('a');
    a.href = d;
    a.hidden = true;
    D.body.append(a);
    a.click();
  };
  /* pointer: tilt and light on hover, drag to rearrange (hand) or throw (pile); on touch, slide a finger along the hand, or press and hold to move a card */
  let S = null;
  const tilt = (b, e) => {
      const r = b.getBoundingClientRect(),
        x = (e.clientX - r.left) / r.width,
        y = (e.clientY - r.top) / r.height;
      b.style.setProperty('--ry', ((x - 0.5) * (pile ? 10 : 14)).toFixed(1) + 'deg');
      b.style.setProperty('--rx', ((0.5 - y) * (pile ? 8 : 10)).toFixed(1) + 'deg');
      b.style.setProperty('--lx', (x * 100).toFixed(0) + '%');
      b.style.setProperty('--ly', (y * 100).toFixed(0) + '%');
    },
    flat = (b) => {
      b.classList.remove('lit');
      b.style.setProperty('--rx', '0deg');
      b.style.setProperty('--ry', '0deg');
    };
  B.forEach((b, i) => {
    b.addEventListener('pointerenter', (e) => {
      if (e.pointerType !== 'mouse' || S || RM) return;
      b.classList.add('lit');
      hov = i;
      if (!busy && !pile) {
        lay();
        run();
      }
    });
    b.addEventListener('pointermove', (e) => {
      if (e.pointerType === 'mouse' && !S && !RM) tilt(b, e);
    });
    b.addEventListener('pointerleave', () => {
      flat(b);
      if (hov === i) {
        hov = -1;
        if (!busy && !S && !pile) {
          lay();
          run();
        }
      }
    });
    b.addEventListener('dragstart', (e) => e.preventDefault());
    b.addEventListener('pointerdown', (e) => {
      if (e.button || busy) return;
      if (pile && i !== sel) return;
      S = {
        i,
        x: e.clientX,
        y: e.clientY,
        ox: st[i].x,
        oy: st[i].y,
        m: 0,
        t: e.pointerType,
        lx: e.clientX,
        lt: e.timeStamp,
        v: 0,
      };
      if (S.t !== 'mouse' && !pile)
        S.h = setTimeout(() => {
          if (S && !S.m) {
            S.m = 2;
            held = S.i;
            flat(b);
            st[S.i].t.s = 1.06;
            lay();
            run();
          }
        }, 320);
    });
  });
  addEventListener('pointermove', (e) => {
    if (!S) return;
    const dx = e.clientX - S.x,
      dy = e.clientY - S.y,
      z = Z();
    if (!S.m) {
      if (Math.abs(dx) < 7 && Math.abs(dy) < 7) return;
      clearTimeout(S.h);
      if (S.t !== 'mouse' && Math.abs(dy) > Math.abs(dx)) {
        S = null;
        return;
      }
      S.m = S.t === 'mouse' || pile ? 2 : 1;
      S.go = 1;
      if (S.m === 2) {
        held = S.i;
        B[S.i].setPointerCapture && B[S.i].setPointerCapture(e.pointerId);
        B[S.i].classList.add('held');
        flat(B[S.i]);
      }
    }
    S.v = 0.7 * S.v + ((0.3 * (e.clientX - S.lx)) / Math.max(1, e.timeStamp - S.lt)) * 1000;
    S.lx = e.clientX;
    S.lt = e.timeStamp;
    if (S.m === 1) {
      const r = F.getBoundingClientRect(),
        X = (e.clientX - r.left - r.width / 2) / z;
      let b = 0,
        bd = 1e9;
      O.forEach((i) => {
        const w = Math.abs(st[i].t.x - X);
        if (w < bd) {
          bd = w;
          b = i;
        }
      });
      const d = O.indexOf(b) - O.indexOf(sel);
      if (b !== sel) pick(b, d > 0 ? 1 : -1);
      return;
    }
    const q = st[S.i].t;
    q.x = S.ox + dx / z;
    q.y = S.oy + (dy / z) * (pile ? 0.6 : 0.7) - (pile ? 0 : 16);
    q.a = Math.max(-14, Math.min(14, S.v * 0.012 + (pile ? dx * 0.035 : 0)));
    q.s = 1.03;
    if (!pile) {
      const j = O.indexOf(S.i),
        o = O.filter((i) => i !== S.i);
      let k = 0;
      const xs = slots();
      const sl = O.map((i, a) => (a === j ? null : xs[a])).filter((v) => v !== null);
      while (k < sl.length && q.x > sl[k]) k++;
      if (k !== j) {
        o.splice(k, 0, S.i);
        O = o;
        save();
      }
      lay();
    }
    run();
  });
  const up = (e) => {
    if (!S) return;
    clearTimeout(S.h);
    const s = S;
    S = null;
    if (s.m === 2) {
      held = -1;
      B[s.i].classList.remove('held');
      B[s.i].dataset.ate = '1';
      setTimeout(() => delete B[s.i].dataset.ate, 60);
      st[s.i].t.s = 1;
      if (pile) {
        const dx = e.clientX - s.x;
        if (e.type === 'pointerup' && (Math.abs(dx) > 90 || Math.abs(s.v) > 550)) toss(dx < 0 ? -1 : 1, s.v, 0);
        else {
          lay();
          run();
        }
      } else {
        pick(s.i, O.indexOf(s.i) < O.indexOf(sel) ? -1 : 1);
        lay();
        run();
      }
    } else if (s.m === 1) {
      B[s.i].dataset.ate = '1';
      setTimeout(() => delete B[s.i].dataset.ate, 60);
    }
  };
  addEventListener('pointerup', up);
  addEventListener('pointercancel', up);
  B.forEach(
    (b, i) =>
      (b.onclick = () => {
        if (b.dataset.ate || busy) return;
        if (i === sel) leave(i);
        else pick(i, O.indexOf(i) > O.indexOf(sel) ? 1 : -1);
      }),
  );
  F.addEventListener('keydown', (e) => {
    const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
    if (!d || busy) return;
    e.preventDefault();
    /* a card reached with Tab becomes the picked one, so the keys always act on the card in focus */
    const f = B.indexOf(D.activeElement);
    if (!pile && f >= 0 && f !== sel) pick(f, O.indexOf(f) > O.indexOf(sel) ? 1 : -1);
    if (e.shiftKey && !pile) {
      const j = O.indexOf(sel),
        k = j + d;
      if (k >= 0 && k < n) {
        [O[j], O[k]] = [O[k], O[j]];
        save();
        lay();
        run();
      }
      return;
    }
    pile ? (d > 0 ? toss(1) : pull()) : pick(at(d), d);
    setTimeout(() => B[sel].focus({ preventScroll: true }), pile ? 240 : 0);
  });
  addEventListener('resize', () => {
    lay();
    snap();
  });
  save();
  if (!K[sel]) sel = O[0];
  show(0);
  lay();
  /* deal the hand out on the first visit, and each time the page slides in from the homepage */
  const slid = !!window.SLIDE,
    first = !get('dealt');
  window.SLIDE = null;
  put('dealt', '1');
  if ((slid || first) && !RM) {
    O.forEach((i, j) => Object.assign(st[i], { x: 0, y: pile ? -30 : 24, a: (j % 2 ? 1 : -1) * 1.5 }));
    const T = st.map((q) => ({ ...q.t }));
    st.forEach((q) => {
      q.t = { x: q.x, y: q.y, a: q.a, s: 1 };
    });
    draw();
    O.forEach((i, j) =>
      setTimeout(
        () => {
          st[i].t = T[i];
          if (!busy) lay();
          O.slice(j + 1).forEach((k) => (st[k].t = { x: 0, y: pile ? -30 : 24, a: 0, s: 1 }));
          run();
        },
        (slid ? 560 : 220) + j * 55,
      ),
    );
  } else snap();
})();
