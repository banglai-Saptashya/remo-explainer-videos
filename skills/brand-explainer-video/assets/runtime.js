/* Deterministic animation runtime: every frame is computed from t (seconds), so nothing here uses CSS transitions,
   timers or randomness. scenes.html calls these helpers; render.py calls window.render(t). */
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const E = {
  lin: x => x,
  out: x => 1 - Math.pow(1 - x, 3),
  inOut: x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2,
  back: x => 1 + 2.7 * Math.pow(x - 1, 3) + 1.7 * Math.pow(x - 1, 2),
};
const $ = s => typeof s === 'string' ? document.querySelector(s) : s;
const lerp = (a, b, p) => a + (b - a) * p;
/* progress 0..1 of a move that starts at s and lasts d */
const P = (t, s, d, e = E.out) => e(clamp((t - s) / d));
const sceneOf = id => { const s = TL.scenes.find(x => x.id === id); if (!s) throw Error('No scene ' + id); return s; };
/* start / end second of line i (from 0) in a scene */
const cueOf = (id, i) => { const c = TL.cues.find(x => x.scene === id && x.i === i); if (!c) throw Error(`No line ${i} in ${id}`); return c; };
const cs = (id, i = 0) => cueOf(id, i).start;
const ce = (id, i = 0) => cueOf(id, i).end;
const UP = [], SFX = [];
const sfx = (t, type, extra = {}) => SFX.push({ t: +t.toFixed(3), type, ...extra });
/* reveal an element at tin. dx/dy slide px, s start scale, tout exit time, snd sound name */
function A(sel, tin, { dx = 0, dy = 28, s = 1, d = .55, ease = E.out, tout = null, snd = null, ...extra } = {}) {
  const el = $(sel); if (!el) throw Error('No element ' + sel);
  if (snd) sfx(tin, snd, extra);
  UP.push(t => {
    const p = P(t, tin, d, ease), q = tout === null ? 0 : P(t, tout, .35, E.inOut);
    el.style.opacity = clamp((t - tin) / (d * .6)) * (1 - q);
    el.style.transform = `translate(${dx * (1 - p)}px,${dy * (1 - p) - 16 * q}px) scale(${lerp(s, 1, p)})`;
  });
}
const pop = (sel, tin, o = {}) => A(sel, tin, { dy: 0, s: .8, d: .5, ease: E.back, snd: 'pop', ...o });
/* count a number up (or down) inside an element */
function count(sel, tin, from, to, { d = 1.1, pre = '', post = '', dec = 0, ease = E.out, snd = 'count' } = {}) {
  const el = $(sel); if (snd) sfx(tin, snd, { d });
  UP.push(t => { el.textContent = pre + lerp(from, to, P(t, tin, d, ease)).toLocaleString('en-US', { minimumFractionDigits: dec, maximumFractionDigits: dec }) + post; });
}
/* grow a bar: axis 'X' or 'Y', from fraction a to b of its CSS size. Set transform-origin in CSS. */
function grow(sel, tin, { axis = 'X', a = 0, b = 1, d = .9, snd = 'rise' } = {}) {
  const el = $(sel); if (snd) sfx(tin, snd, { d });
  UP.push(t => { el.style.transform = `scale${axis}(${lerp(a, b, P(t, tin, d))})`; });
}
/* draw an SVG path */
function draw(sel, tin, d = .8) {
  const el = $(sel), L = el.getTotalLength(); el.style.strokeDasharray = L;
  UP.push(t => { el.style.strokeDashoffset = L * (1 - P(t, tin, d, E.inOut)); });
}
const pulse = (t, period = 1.6) => .5 + .5 * Math.sin(t / period * Math.PI * 2);

function setupFrame() {
  const X = .5;
  TL.scenes.forEach((s, k) => {
    const el = document.getElementById(s.id); if (!el) throw Error('scenes.html has no #' + s.id);
    const tin = k ? s.start - .3 : -1, next = TL.scenes[k + 1], tout = next ? next.start - .3 : null;
    if (k) sfx(tin - .05, 'whoosh');
    UP.push(t => {
      const p = P(t, tin, X), q = tout === null ? 0 : P(t, tout, X * .7, E.inOut);
      el.style.opacity = p * (1 - q); el.style.visibility = (p <= 0 || q >= 1) ? 'hidden' : 'visible';
      el.style.transform = `translateY(${26 * (1 - p) - 26 * q}px)`;
      const b = 4 * Math.max(1 - p, q); el.style.filter = b > .05 && b < 4 ? `blur(${b}px)` : 'none';
    });
  });
  const caps = $('#caps');
  TL.cues.filter(c => c.scene !== 'end').forEach((c, k, all) => {
    const el = document.createElement('div'); el.className = 'cap'; el.innerHTML = c.cap; caps.append(el);
    const next = all[k + 1], tout = next ? next.start - .24 : sceneOf('end').start - .3;
    UP.push(t => {
      const p = P(t, c.start - .1, .3), q = P(t, tout, .16, E.lin);
      el.style.opacity = p * (1 - q); el.style.visibility = (p <= 0 || q >= 1) ? 'hidden' : 'visible';
      el.style.transform = `translateY(${14 * (1 - p)}px)`;
    });
  });
  const e = sceneOf('end').start, tap = Math.min(e + 2.3, TL.total - 1.3);
  UP.push(t => { $('#topbar').style.opacity = $('#note').style.opacity = 1 - P(t, e - .3, .35); });
  A('#endbox .logo', e, { snd: 'chime' }); A('#endline', e + .15);
  UP.push(t => {
    $('#under').style.transform = `scaleX(${P(t, e + .6, .8)})`;
    const c = $('#cursor'), m = P(t, tap - .9, .8, E.inOut), press = Math.max(0, 1 - Math.abs(t - tap) / .14);
    c.style.opacity = clamp((t - tap + .9) / .25) * (1 - P(t, tap + .7, .3));
    c.style.transform = `translate(${190 * (1 - m)}px,${230 * (1 - m)}px) scale(${1 - .14 * press})`;
    const done = P(t, tap + .05, .22, E.lin);
    $('#f0').style.opacity = 1 - done; $('#f1').style.opacity = done;
    $('#fbtn').style.transform = `scale(${1 - .06 * press})`;
    const r = P(t, tap, .8); $('#ring').style.opacity = t > tap ? .6 * (1 - r) : 0; $('#ring').style.transform = `scale(${1 + .22 * r},${1 + .6 * r})`;
  });
  pop('#fwrap', e + .75); sfx(tap, 'click'); sfx(tap + .12, 'ding');
}
window.render = t => { for (const f of UP) f(t); };
