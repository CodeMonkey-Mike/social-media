/* Look A, "A city at night": the drawing kit the 3 pictures share.
   Everything comes out as plain SVG built from numbers (no canvas, no pictures), so it ports to the board's look kit as it is.
   Ground units: u runs up and to the right on screen, v up and to the left, z is height. One View = one camera distance. */
'use strict';
const CITY = (() => {
  const TH = 32 * Math.PI / 180, EL = 54 * Math.PI / 180;               // how far the street grid is turned, how high we look down from
  const CU = Math.cos(TH), SU = Math.sin(TH), SE = Math.sin(EL), CE = Math.cos(EL);
  const C = { wall: '#070b16', street: '#0b1222', gold: '#ffb52e', goldHot: '#fff3cf', agent: '#79c8ff', good: '#35e08a', bad: '#ff4b4b', paper: '#efe2c2', ink: '#1b2746', cream: '#fff1d0' };

  /* ---------- small tools ---------- */
  const rng = seed => { let a = seed >>> 0; return () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; };
  const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
  const mix = (a, b, t) => { const A = hex(a), B = hex(b); return '#' + A.map((x, i) => Math.round(x + (B[i] - x) * t).toString(16).padStart(2, '0')).join(''); };
  const f = n => (Math.round(n * 100) / 100).toString();
  const pts = a => a.map(p => f(p[0]) + ',' + f(p[1])).join(' ');
  const quad = a => 'M' + a.map(p => f(p[0]) + ' ' + f(p[1])).join('L') + 'Z';
  let N = 0, DEFS = [];
  const nid = () => 'a' + (++N);
  const def = s => { DEFS.push(s); };
  const poly = (a, fill, extra = '') => `<polygon points="${pts(a)}" fill="${fill}" ${extra}/>`;

  class View {
    constructor(s, ox, oy) { this.s = s; this.ox = ox; this.oy = oy; this.ux = CU * s; this.uy = -SU * SE * s; this.vx = -SU * s; this.vy = -CU * SE * s; this.zy = -CE * s; }
    p(u, v, z = 0) { return [this.ox + u * this.ux + v * this.vx, this.oy + u * this.uy + v * this.vy + z * this.zy]; }
    /* a circle on the ground */
    disc(u, v, r, attrs, z = 0) { const [x, y] = this.p(u, v, z); return `<ellipse cx="${f(x)}" cy="${f(y)}" rx="${f(r * this.s)}" ry="${f(r * this.s * SE)}" ${attrs}/>`; }
  }

  /* filters and soft lights every page needs */
  const baseDefs = () => {
    const big = 'filterUnits="userSpaceOnUse" x="-400" y="-400" width="2720" height="1880" color-interpolation-filters="sRGB"';
    return [1, 2, 3, 5, 8, 12, 18, 30, 46].map(b => `<filter id="a-b${b}" ${big}><feGaussianBlur stdDeviation="${b}"/></filter>`).join('') +
      `<filter id="a-bloom" ${big}><feColorMatrix in="SourceGraphic" values="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  .8 1.15 .3 0 -1.18" result="h"/>` +
      `<feGaussianBlur in="h" stdDeviation="4" result="h1"/><feGaussianBlur in="h" stdDeviation="17" result="h2"/>` +
      `<feBlend in="h1" in2="SourceGraphic" mode="screen" result="m"/><feBlend in="h2" in2="m" mode="screen"/></filter>` +
      [['gold', '#ffb648'], ['warm', '#ffca7c'], ['white', '#fff0cf'], ['good', '#3ff09a'], ['bad', '#ff4a48'], ['moon', '#7fa9ee'], ['agent', '#79c8ff'], ['black', '#01030a']].map(([n, c]) =>
        `<radialGradient id="a-${n}"><stop offset="0" stop-color="${c}" stop-opacity="1"/><stop offset=".22" stop-color="${c}" stop-opacity=".62"/><stop offset=".5" stop-color="${c}" stop-opacity=".24"/><stop offset=".76" stop-color="${c}" stop-opacity=".06"/><stop offset="1" stop-color="${c}" stop-opacity="0"/></radialGradient>`).join('');
  };
  const grain = (seed = 4, o = .5) => `<svg class="grain" width="1920" height="1080" style="opacity:${o}"><filter id="a-grain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".82" numOctaves="2" seed="${seed}" stitchTiles="stitch"/><feColorMatrix values="0 0 0 0 .5  0 0 0 0 .5  0 0 0 0 .5  1.5 0 0 0 -.45"/></filter><rect width="1920" height="1080" filter="url(#a-grain)"/></svg>`;

  /* ---------- buildings ---------- */
  const PAL = {
    quiet: { roof: '#1b2845', L: '#15203a', R: '#0c152a', edge: '#6c90cc', edgeA: .26, dark: '#090f1e', lit: ['#a98250', '#7c6346', '#4a4a58'], p: .035 },
    named: { roof: '#304670', L: '#263964', R: '#152140', edge: '#b4cffa', edgeA: .5, dark: '#0a1226', lit: ['#ffdc98', '#f0b25a', '#a8713a'], p: .36 },
    hot: { roof: '#544452', L: '#3d3553', R: '#27223f', edge: '#ffd489', edgeA: .8, dark: '#171329', lit: ['#fff4cd', '#ffd06a', '#f39a2c'], p: .7 },
  };
  /* the warm or cool light a wall gets, drawn so that it follows the slant of the wall */
  const wallGrad = (V, side, base, h, stops) => {
    const d = side === 'L' ? [V.vx, V.vy] : [V.ux, V.uy], m = Math.hypot(d[0], d[1]);
    let n = [-d[1] / m, d[0] / m]; if (n[1] > 0) n = [-n[0], -n[1]];
    const len = V.zy * h * n[1], id = nid();
    def(`<linearGradient id="${id}" gradientUnits="userSpaceOnUse" x1="${f(base[0])}" y1="${f(base[1])}" x2="${f(base[0] + n[0] * len)}" y2="${f(base[1] + n[1] * len)}">${stops.map(s => `<stop offset="${s[0]}" stop-color="${s[1]}"${s[2] === undefined ? '' : ` stop-opacity="${s[2]}"`}/>`).join('')}</linearGradient>`);
    return `url(#${id})`;
  };

  function wall(V, b, side, P, R) {
    const z0 = b.z0 || 0, h = b.h, len = side === 'L' ? b.v1 - b.v0 : b.u1 - b.u0;
    const at = (a, z) => side === 'L' ? V.p(b.u0, b.v1 - a, z0 + z) : V.p(b.u0 + a, b.v0, z0 + z);
    const q = (a0, a1, za, zb) => quad([at(a0, za), at(a1, za), at(a1, zb), at(a0, zb)]);
    const col = P[side], body = [at(0, 0), at(len, 0), at(len, h), at(0, h)];
    let s = poly(body, wallGrad(V, side, at(0, 0), h, [[0, mix(col, '#02040b', .5)], [.35, mix(col, '#02040b', .16)], [1, mix(col, '#9fc0ff', side === 'L' ? .1 : .03)]]));
    if (b.plain || h < 5) return s;
    const cw = b.cw || 4.2, fh = b.fh || 4, m = Math.min(1.5, len * .08), base = z0 > 0 ? 1.2 : 3.6, top = 1.7;
    const nc = Math.max(1, Math.floor((len - 2 * m) / cw)), nf = Math.max(0, Math.floor((h - base - top) / fh)), w = (len - 2 * m) / nc, fz = (h - base - top) / Math.max(1, nf);
    const paths = ['', '', '', ''];                                     // bright, mid, low, dark
    const p = b.p === undefined ? P.p : b.p, kind = b.win || 'grid';
    for (let r = 0; r < nf; r++) {
      const fl = R(), pf = fl < .18 ? p * .1 : fl > .86 ? Math.min(.95, p * 2) : p;      // whole floors go dark, a few stay on
      for (let c = 0; c < nc; c++) {
        if (b.skip && b.skip(c, nc, r, nf, side)) continue;
        const a = m + c * w, z = base + r * fz, k = R() < pf ? (R() < .42 ? 0 : R() < .6 ? 1 : 2) : 3;
        const [x0, x1, y0, y1] = kind === 'ribbon' ? [.02, .98, .28, .78] : kind === 'tall' ? [.24, .76, .06, .94] : kind === 'wide' ? [.1, .9, .2, .82] : [.2, .8, .2, .82];
        paths[k] += q(a + w * x0, a + w * x1, z + fz * y0, z + fz * y1);
      }
    }
    s += `<path d="${paths[3]}" fill="${P.dark}" opacity=".85"/><path d="${paths[2]}" fill="${P.lit[2]}"/><path d="${paths[1]}" fill="${P.lit[1]}"/><path d="${paths[0]}" fill="${P.lit[0]}"/>`;
    if (b.shop && z0 === 0) { let d = ''; const n = Math.max(1, Math.round(len / 7)); for (let i = 0; i < n; i++) if (R() < b.shop) d += q(m + i * (len - 2 * m) / n + .5, m + (i + 1) * (len - 2 * m) / n - .5, .5, 2.9); s += `<path d="${d}" fill="${P.lit[1]}" opacity=".95"/>`; }
    const sp = side === 'L' ? b.spillL : b.spillR;
    if (sp) s += poly([at(0, 0), at(len, 0), at(len, Math.min(h, 26)), at(0, Math.min(h, 26))], wallGrad(V, side, at(0, 0), Math.min(h, 26), [[0, '#ffb44a', .8 * sp], [.3, '#ffa83c', .36 * sp], [1, '#ff9d30', 0]]), 'style="mix-blend-mode:screen"');
    return s;
  }

  function building(V, b) {
    const P = b.P || PAL.quiet, R = rng(b.seed || 1), z = (b.z0 || 0) + b.h;
    const A = V.p(b.u0, b.v1, z), B = V.p(b.u0, b.v0, z), D = V.p(b.u1, b.v0, z), E = V.p(b.u1, b.v1, z), B0 = V.p(b.u0, b.v0, b.z0 || 0);
    let s = wall(V, b, 'L', P, R) + wall(V, b, 'R', P, R);
    s += poly([A, B, D, E], P.roof);
    if (!b.plain) {                                                      // a parapet: the roof lies a little lower than its rim
      const i = Math.min(1.1, (b.u1 - b.u0) * .08), inner = [V.p(b.u0 + i, b.v1 - i, z), V.p(b.u0 + i, b.v0 + i, z), V.p(b.u1 - i, b.v0 + i, z), V.p(b.u1 - i, b.v1 - i, z)];
      s += poly(inner, mix(P.roof, '#02040b', .42)) + poly([inner[0], inner[1], V.p(b.u0 + i + 1.4, b.v0 + i, z), V.p(b.u0 + i + 1.4, b.v1 - i, z)], '#01030a', 'opacity=".3"');
    }
    const e = V.s / 3.4;
    s += `<polyline points="${pts([A, B, D])}" fill="none" stroke="${P.edge}" stroke-opacity="${P.edgeA}" stroke-width="${f(1.1 * Math.sqrt(e))}" stroke-linejoin="round"/>`;
    s += `<line x1="${f(B[0])}" y1="${f(B[1])}" x2="${f(B0[0])}" y2="${f(B0[1])}" stroke="${P.edge}" stroke-opacity="${P.edgeA * .32}" stroke-width="${f(1 * Math.sqrt(e))}"/>`;
    for (const k of b.kids || []) s += typeof k === 'string' ? k : building(V, k);
    return s;
  }
  /* what stands on a roof: plant rooms, air units, a water tank, a mast */
  function clutter(V, b, R) {
    const P = b.P, z = (b.z0 || 0) + b.h, w = b.u1 - b.u0, d = b.v1 - b.v0, kids = [], box = (u, v, a, c, h) => ({ u0: u, u1: u + a, v0: v, v1: v + c, z0: z, h, P, plain: 1, seed: 1 });
    if (w < 10 || d < 10) return kids;
    if (R() < .7) kids.push(box(b.u0 + w * (.5 + R() * .2), b.v0 + d * (.5 + R() * .15), 5 + R() * 3, 4 + R() * 3, 3 + R() * 2));
    const n = Math.floor(R() * 4); for (let i = 0; i < n; i++) kids.push(box(b.u0 + 2.5 + i * 4, b.v0 + d * .16, 2.4, 2.8, 1.6));
    if (R() < .3 && w > 14) kids.push(tank(V, b.u0 + w * .28, b.v0 + d * .66, z, 2.5, 4.6, P));
    if (R() < .22) kids.push(mast(V, b.u0 + w * .72, b.v0 + d * .72, z + 3, 9 + R() * 9));
    return kids.sort((x, y) => typeof x === 'string' ? 1 : typeof y === 'string' ? -1 : (y.v0 + y.u0) - (x.v0 + x.u0));
  }
  function tank(V, u, v, z, r, h, P) {
    const [x, y] = V.p(u, v, z + 1.6), rx = r * V.s, ry = r * V.s * SE, H = h * V.s * CE, id = nid();
    def(`<linearGradient id="${id}"><stop offset="0" stop-color="${mix(P.L, '#9fc0ff', .22)}"/><stop offset=".55" stop-color="${P.L}"/><stop offset="1" stop-color="${mix(P.R, '#02040b', .3)}"/></linearGradient>`);
    return `<path d="M${f(x - rx)} ${f(y)}V${f(y - H)}A${f(rx)} ${f(ry)} 0 0 1 ${f(x + rx)} ${f(y - H)}V${f(y)}A${f(rx)} ${f(ry)} 0 0 1 ${f(x - rx)} ${f(y)}Z" fill="url(#${id})"/><path d="M${f(x - rx * 1.08)} ${f(y - H)}A${f(rx * 1.08)} ${f(ry)} 0 0 0 ${f(x + rx * 1.08)} ${f(y - H)}L${f(x)} ${f(y - H * 1.62)}Z" fill="${mix(P.roof, '#9fc0ff', .1)}"/>`;
  }
  const mast = (V, u, v, z, h) => { const a = V.p(u, v, z), b = V.p(u, v, z + h); return `<line x1="${f(a[0])}" y1="${f(a[1])}" x2="${f(b[0])}" y2="${f(b[1])}" stroke="#55709c" stroke-width="${f(.34 * V.s)}"/><circle cx="${f(b[0])}" cy="${f(b[1])}" r="${f(.5 * V.s)}" fill="#cfe2ff"/>`; };

  /* split a block into lots, the way a real block is cut up */
  function lots(u0, v0, u1, v1, R, min = 20, gap = 2.4) {
    const w = u1 - u0, d = v1 - v0;
    if (w > d * .9 && w > min * 2) { const c = u0 + w * (.38 + R() * .24); return [...lots(u0, v0, c - gap / 2, v1, R, min, gap), ...lots(c + gap / 2, v0, u1, v1, R, min, gap)]; }
    if (d > min * 1.7) { const c = v0 + d * (.42 + R() * .16); return [...lots(u0, v0, u1, c - gap / 2, R, min, gap), ...lots(u0, c + gap / 2, u1, v1, R, min, gap)]; }
    return [{ u0, v0, u1, v1 }];
  }
  /* fill a block with buildings; o: P palette, h [low, high], seed, p share of lit windows */
  function fill(V, blk, o) {
    const R = rng(o.seed), out = [], e = 3.2;
    for (const l of lots(blk.u0 + e, blk.v0 + e, blk.u1 - e, blk.v1 - e, R, o.min || 20)) {
      if (o.keep && !o.keep(l)) continue;
      const i = R() * 1.2, b = { u0: l.u0 + i, v0: l.v0 + i, u1: l.u1 - i, v1: l.v1 - i, h: o.h[0] + (o.h[1] - o.h[0]) * Math.pow(R(), 1.5), seed: (R() * 1e9) | 0 };
      b.P = o.P; b.p = o.p; b.win = ['grid', 'ribbon', 'tall', 'wide', 'grid'][Math.floor(R() * 5)]; b.cw = 3.6 + R() * 1.6; b.fh = 3.7 + R() * .7; b.shop = o.shop || 0;
      const t = (R() - .5) * .1; b.P = { ...o.P, L: mix(o.P.L, t > 0 ? '#5a4a52' : '#1d3f63', Math.abs(t) * 3), R: mix(o.P.R, t > 0 ? '#3a2c38' : '#10294a', Math.abs(t) * 3) };
      b.step = R(); b.roofSeed = (R() * 1e9) | 0;
      out.push(b);
    }
    return out;
  }
  /* after the heights are final: a setback on the tall ones, clutter on the roofs */
  function dress(V, b) {
    const R = rng(b.roofSeed || 7), w = b.u1 - b.u0, d = b.v1 - b.v0;
    if (b.noDress) return b;
    if (b.h > 34 && b.step > .35 && w > 15 && d > 15) {
      const t = b.h * (.2 + R() * .2), i = Math.min(w, d) * (.14 + R() * .06), low = b.h - t;
      const up = { ...b, kids: undefined, u0: b.u0 + i, v0: b.v0 + i, u1: b.u1 - i, v1: b.v1 - i, z0: low, h: t, seed: b.seed + 5, shop: 0, spillL: 0, spillR: 0 };
      up.kids = clutter(V, up, R); b.h = low; b.kids = [up];
    } else b.kids = [...(b.kids || []), ...clutter(V, b, R)];
    return b;
  }

  /* painter's order for boxes that stand on the ground: what is further along u or v goes first */
  function order(list, V) {
    const X = b => [b.u0 * V.ux + b.v1 * V.vx, b.u1 * V.ux + b.v0 * V.vx], n = list.length, x = list.map(X), after = list.map(() => []), state = new Uint8Array(n), out = [];
    for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) if (i !== j && x[i][0] < x[j][1] && x[j][0] < x[i][1]) { const a = list[i], b = list[j]; if (a.u0 >= b.u1 - .01 || a.v0 >= b.v1 - .01) after[j].push(i); }
    const visit = i => { if (state[i]) return; state[i] = 1; for (const k of after[i]) visit(k); out.push(list[i]); };
    for (let i = 0; i < n; i++) visit(i);
    return out;
  }
  /* no building may hide the route: lower it until every point of the route is in sight */
  function clear(V, list, onRoute, min = 5) {
    const pointsOnRoute = onRoute.map(p => V.p(p[0], p[1]));
    for (const b of list) for (let guard = 0; guard < 40 && b.h > min; guard++) {
      const hull = [V.p(b.u0, b.v1), V.p(b.u0, b.v0), V.p(b.u1, b.v0), V.p(b.u1, b.v0, b.h), V.p(b.u1, b.v1, b.h), V.p(b.u0, b.v1, b.h)];
      const inside = ([x, y]) => { let c = false; for (let i = 0, j = 5; i < 6; j = i++) { const [xi, yi] = hull[i], [xj, yj] = hull[j]; if (yi > y !== yj > y && x < (xj - xi) * (y - yi) / (yj - yi) + xi) c = !c; } return c; };
      if (!pointsOnRoute.some(inside)) break;
      b.h *= .88;
    }
  }
  const footShadow = (V, b, k = .5) => {                                // the moon is up and to the left: shadows fall right and towards us
    const a = b.h * k, du = a * .62, dv = -a * .5, P = (u, v) => V.p(u, v);
    return quad([P(b.u0, b.v1), P(b.u0, b.v0), P(b.u0 + du, b.v0 + dv), P(b.u1 + du, b.v0 + dv), P(b.u1 + du, b.v1 + dv), P(b.u1, b.v1)]);
  };

  /* ---------- street furniture ---------- */
  function tree(V, u, v, r, warm = 0) {
    const [x, y] = V.p(u, v, r * 1.15), q = r * V.s, id = nid(), base = warm ? '#4a4530' : '#1a2c45';
    def(`<radialGradient id="${id}" cx=".34" cy=".26" r=".85"><stop offset="0" stop-color="${mix(base, '#a9c9ff', .28)}"/><stop offset=".4" stop-color="${base}"/><stop offset="1" stop-color="#060b17"/></radialGradient>`);
    return V.disc(u + r * .5, v - r * .4, r * 1.05, 'fill="#01030a" opacity=".55"') +
      `<g fill="url(#${id})"><circle cx="${f(x)}" cy="${f(y)}" r="${f(q)}"/><circle cx="${f(x - q * .45)}" cy="${f(y - q * .3)}" r="${f(q * .62)}"/><circle cx="${f(x + q * .4)}" cy="${f(y - q * .42)}" r="${f(q * .58)}"/><circle cx="${f(x + q * .1)}" cy="${f(y - q * .72)}" r="${f(q * .5)}"/></g>`;
  }
  function lamp(V, u, v, warm = 1) {
    const a = V.p(u, v), b = V.p(u, v, 8.5), w = .3 * V.s, c = warm ? 'warm' : 'moon';
    return `<line x1="${f(a[0])}" y1="${f(a[1])}" x2="${f(b[0])}" y2="${f(b[1])}" stroke="#3e5276" stroke-width="${f(w)}"/><circle cx="${f(b[0])}" cy="${f(b[1])}" r="${f(2.4 * V.s)}" fill="url(#a-${c})" opacity=".7"/><circle cx="${f(b[0])}" cy="${f(b[1])}" r="${f(.52 * V.s)}" fill="${warm ? '#fff0c8' : '#c9dcff'}"/>`;
  }
  const pool = (V, u, v, r, c, o) => V.disc(u, v, r, `fill="url(#a-${c})" opacity="${o}"`);
  const car = (u, v, along, seed) => { const R = rng(seed), L = 4.6, W = 2.1, c = ['#2b3a57', '#1f2b44', '#3a4864', '#26324c'][Math.floor(R() * 4)], P = { roof: c, L: mix(c, '#02040b', .3), R: mix(c, '#02040b', .5), edge: '#9db8e6', edgeA: .35 }; const w = along === 'u' ? L : W, d = along === 'u' ? W : L; return { u0: u, v0: v, u1: u + w, v1: v + d, h: 1.1, P, plain: 1, seed: 1, kids: [{ u0: u + w * .24, v0: v + d * .16, u1: u + w * .78, v1: v + d * .84, z0: 1.1, h: .8, P: { ...P, roof: mix(c, '#9db8e6', .12) }, plain: 1, seed: 1 }] }; };

  /* ---------- the route ---------- */
  const roundPath = (V, line, r) => {                                   // a line on the ground that turns at its corners
    let d = ''; const P = (p) => { const q = V.p(p[0], p[1]); return f(q[0]) + ' ' + f(q[1]); };
    const n = line.length, closed = line.closed;
    const at = (a, b, t) => { const L = Math.hypot(b[0] - a[0], b[1] - a[1]), k = Math.min(.5, t / L); return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k]; };
    if (closed) { for (let i = 0; i < n; i++) { const a = line[(i + n - 1) % n], b = line[i], c = line[(i + 1) % n]; d += (i ? 'L' : 'M') + P(at(b, a, r)) + 'Q' + P(b) + ' ' + P(at(b, c, r)); } return d + 'Z'; }
    d = 'M' + P(line[0]); for (let i = 1; i < n - 1; i++) d += 'L' + P(at(line[i], line[i - 1], r)) + 'Q' + P(line[i]) + ' ' + P(at(line[i], line[i + 1], r)); return d + 'L' + P(line[n - 1]);
  };
  const samples = (line, step) => { const o = []; const n = line.closed ? line.length : line.length - 1; for (let i = 0; i < n; i++) { const a = line[i], b = line[(i + 1) % line.length], L = Math.hypot(b[0] - a[0], b[1] - a[1]), m = Math.ceil(L / step); for (let k = 0; k <= m; k++) o.push([a[0] + (b[0] - a[0]) * k / m, a[1] + (b[1] - a[1]) * k / m]); } return o; };
  /* a lit wire on the road: glow, dark edge, colour, white-hot middle */
  const wire = (d, c, k = 1, hot = '#fff3cf', glow = 1) => `<g fill="none" stroke-linecap="round" stroke-linejoin="round">
    <path d="${d}" stroke="${c}" stroke-width="${f(74 * k)}" opacity="${.2 * glow}" filter="url(#a-b18)"/><path d="${d}" stroke="${c}" stroke-width="${f(30 * k)}" opacity="${.5 * glow}" filter="url(#a-b8)"/>
    <path d="${d}" stroke="#02040b" stroke-width="${f(15 * k)}" opacity=".55"/><path d="${d}" stroke="${mix(c, '#3a1604', .45)}" stroke-width="${f(11.5 * k)}"/><path d="${d}" stroke="${c}" stroke-width="${f(8.6 * k)}"/><path d="${d}" stroke="${hot}" stroke-width="${f(3.4 * k)}"/></g>`;
  /* a stop: a ring let into the road */
  function stop(V, u, v, r, c = 'gold', hotness = 1) {
    const col = C[c] || C.gold, s = V.s;
    return pool(V, u, v, r * 3.1, c, .5 * hotness) + V.disc(u, v, r, `fill="#070b16" stroke="#02040b" stroke-width="${f(3.4 * s)}"`) + V.disc(u, v, r, `fill="${mix('#0a0f1c', col, .22)}" stroke="${mix(col, '#3a1604', .4)}" stroke-width="${f(2.3 * s)}"`) +
      V.disc(u, v, r, `fill="none" stroke="${col}" stroke-width="${f(1.6 * s)}"`) + V.disc(u, v, r, `fill="none" stroke="#fff6dc" stroke-width="${f(.5 * s)}" opacity=".9"`) + V.disc(u, v, r * .42, `fill="${col}"`) + V.disc(u, v, r * .24, 'fill="#fffaf0"');
  }

  /* ---------- the robot. Local box 400 x 560, the feet at 200,548, looking right ---------- */
  /* vol: one solid with soft light in it. Moon from the upper left, the warm light of the street from the right */
  function vol(pre, n, d, g, o = {}) {
    const k = `${pre}-${n}`, dk = o.dark || '#0b2347', warm = o.warm === undefined ? 1 : o.warm;
    return `<defs><clipPath id="${k}c"><path d="${d}"/></clipPath><linearGradient id="${k}g" x1="0" y1="0" x2=".12" y2="1"><stop offset="0" stop-color="${g[0]}"/><stop offset=".46" stop-color="${g[1]}"/><stop offset="1" stop-color="${g[2]}"/></linearGradient>
      <linearGradient id="${k}w" x1="0" y1=".3" x2="1" y2=".55"><stop offset=".56" stop-color="#ffcb78" stop-opacity="0"/><stop offset="1" stop-color="#ffdf9e" stop-opacity="1"/></linearGradient>
      <linearGradient id="${k}m" x1=".1" y1="0" x2=".62" y2=".5"><stop offset="0" stop-color="#ffffff" stop-opacity="1"/><stop offset="1" stop-color="#cfe6ff" stop-opacity="0"/></linearGradient></defs>
      <path d="${d}" fill="none" stroke="#04091a" stroke-opacity=".7" stroke-width="5"/><path d="${d}" fill="url(#${k}g)"/><g clip-path="url(#${k}c)">
      <path d="${d}" fill="none" stroke="${dk}" stroke-width="${o.sw || 40}" opacity="${o.so || .6}" transform="translate(${o.sx || 7} ${o.sy || -17})" filter="url(#a-b12)"/>
      <path d="${d}" fill="none" stroke="url(#${k}w)" stroke-width="${o.rw || 17}" opacity="${.85 * warm}" transform="translate(-3 -1)" filter="url(#a-b3)"/>
      <path d="${d}" fill="none" stroke="url(#${k}m)" stroke-width="9" opacity="${o.moon === undefined ? .8 : o.moon}" transform="translate(2.5 2.5)" filter="url(#a-b2)"/>${o.inner || ''}</g>`;
  }
  const tube = (d, w, c, hi = '#8fb3e6') => `<g fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="${d}" stroke="#04091a" stroke-opacity=".7" stroke-width="${w + 5}"/><path d="${d}" stroke="${c}" stroke-width="${w}"/><path d="${d}" stroke="#04091a" stroke-opacity=".45" stroke-width="${w * .5}" transform="translate(${w * .2} ${w * .14})" filter="url(#a-b3)"/><path d="${d}" stroke="${hi}" stroke-opacity=".55" stroke-width="${w * .14}" transform="translate(${-w * .26} ${-w * .06})"/></g>`;

  const E = { shell: ['#c4e5fb', '#74bdee', '#2a67a5'], deep: ['#8fc4ec', '#4689c4', '#1c4c82'], steel: ['#c9d6ea', '#5d7295', '#222f49'], white: ['#f7f9ff', '#dbe3f1', '#8fa0c2'], cloth: ['#35588f', '#203d6f', '#122446'] };
  const HEAD = 'M200 58C292 58 337 84 339 160C341 238 296 273 204 273C108 273 61 240 61 163C61 86 108 58 200 58Z';
  const BODY = 'M134 297C162 284 244 284 270 297C293 330 295 392 272 421C250 441 152 441 131 421C107 392 109 330 134 297Z';
  const boot = (x, y) => `M${x} ${y}C${x - 2} ${y - 34} ${x + 12} ${y - 52} ${x + 38} ${y - 52}C${x + 60} ${y - 52} ${x + 66} ${y - 40} ${x + 72} ${y - 34}C${x + 92} ${y - 30} ${x + 102} ${y - 18} ${x + 100} ${y}Z`;

  function robot(pre, o = {}) {
    const look = o.look || [0, 0], aim = o.aim === undefined ? -12 : o.aim, V = [];
    const add = s => V.push(s), glow = o.glow === undefined ? 1 : o.glow;
    // behind: the far ear, the far arm
    add(vol(pre, 'fe', 'M330 132C346 134 352 150 352 168C352 188 346 202 330 204Z', E.deep));
    if (o.hold !== 'map' && o.hold !== 'board') { add(tube('M268 326C300 344 310 368 304 394', 25, '#31466d')); add(vol(pre, 'fh', 'M304 384C320 384 328 396 326 410C324 424 312 430 300 428C288 426 282 414 285 402C288 390 294 384 304 384Z', E.shell)); }
    // legs and boots: standing, or in the middle of a step
    const w = o.walk;
    add(tube(w ? 'M230 420C246 444 256 462 262 492' : 'M232 420C236 446 238 468 238 500', 29, '#2b3f65'));
    add(vol(pre, 'b2', w ? boot(222, 540) : boot(198, 538), E.shell, { sy: -20 }));
    add(tube(w ? 'M172 420C160 446 146 460 134 480' : 'M168 420C164 446 162 470 162 502', 31, '#31466d'));
    add(w ? `<g transform="rotate(17 130 520)">${vol(pre, 'b1', boot(86, 540), E.shell, { sy: -20 })}</g>` : vol(pre, 'b1', boot(118, 550), E.shell, { sy: -20 }));
    // the body and its chest plate
    add(vol(pre, 'bd', BODY, E.shell, { inner: `<path d="M128 392C170 410 232 410 276 390" fill="none" stroke="#17406f" stroke-opacity=".55" stroke-width="3"/>` }));
    if (!o.apron) add(`<rect x="176" y="314" width="88" height="62" rx="15" fill="#16335d" opacity=".9"/><rect x="176" y="314" width="88" height="62" rx="15" fill="none" stroke="#bfe2ff" stroke-opacity=".5" stroke-width="2.5"/><circle cx="241" cy="345" r="27" fill="url(#a-agent)" opacity="${.8 * glow}"/><circle cx="241" cy="345" r="10.5" fill="#dff4ff"/><path d="M190 332h26M190 345h26M190 358h18" stroke="#8cc9f4" stroke-opacity=".75" stroke-width="5" stroke-linecap="round"/>`);
    else add(apron(pre));
    // neck and head
    add(`<path d="M164 268h78v26c-22 9-56 9-78 0z" fill="#1c2b48"/><path d="M164 279c22 9 56 9 78 0" fill="none" stroke="#5f7fae" stroke-opacity=".7" stroke-width="3"/>`);
    if (!o.hat) add(`<path d="M184 64L178 32" stroke="#04091a" stroke-opacity=".7" stroke-width="13" stroke-linecap="round"/><path d="M184 64L178 32" stroke="#7d95bb" stroke-width="8" stroke-linecap="round"/><circle cx="176" cy="20" r="46" fill="url(#a-agent)" opacity="${.85 * glow}"/><circle cx="176" cy="20" r="14" fill="#8fd4ff"/><circle cx="172" cy="15" r="6.5" fill="#f4fcff"/>`);
    add(vol(pre, 'hd', HEAD, E.shell, { sw: 54, sy: -24, rw: 22, inner: `<ellipse cx="146" cy="86" rx="56" ry="13" fill="#ffffff" opacity=".7" transform="rotate(-13 146 86)" filter="url(#a-b5)"/>` }));
    // the glass face
    const VIS = 'M218 101C290 101 322 121 323 169C324 219 291 240 221 240C147 240 111 220 111 170C111 121 147 101 218 101Z';
    add(`<path d="${VIS}" fill="#0a1a35" stroke="#1b4473" stroke-width="7"/>` + vol(pre, 'vs', VIS, ['#142c52', '#0a1730', '#060d1e'], { dark: '#000208', moon: .35, rw: 9, warm: .75, sw: 30, so: .7, inner:
      `<path d="M132 120C160 104 208 104 236 106L176 240C130 232 108 214 112 168Z" fill="#9cc9ff" opacity=".09"/><ellipse cx="220" cy="176" rx="96" ry="58" fill="url(#a-agent)" opacity="${.34 * glow}"/>` }));
    const [lx, ly] = look, ey = 168 + ly, sq = o.read ? .68 : 1;
    const eye = (x, rx, ry) => `<ellipse cx="${x + lx}" cy="${ey}" rx="${rx * 2.5}" ry="${ry * 1.9}" fill="url(#a-agent)" opacity="${.8 * glow}"/><rect x="${x + lx - rx}" y="${ey - ry * sq}" width="${2 * rx}" height="${2 * ry * sq}" rx="${Math.min(rx, ry * sq)}" fill="#9fdcff"/><rect x="${x + lx - rx * .68}" y="${ey - ry * sq * .8}" width="${1.36 * rx}" height="${1.6 * ry * sq}" rx="${Math.min(rx * .68, ry * sq * .8)}" fill="#f0fbff"/>`;
    add(eye(182, 17, 28) + eye(262, 15, 27));
    add(`<path d="M${206 + lx} ${212 + ly * .6}q17 ${o.frown ? -11 : 13} 33 0" fill="none" stroke="#a9e0ff" stroke-width="6.5" stroke-linecap="round"/>`);
    // the near ear
    add(vol(pre, 'ne', 'M72 124C92 124 102 144 102 168C102 192 92 212 72 212C52 212 42 192 42 168C42 144 52 124 72 124Z', E.deep) + `<ellipse cx="70" cy="168" rx="14" ry="23" fill="#16335d"/><ellipse cx="68" cy="164" rx="8" ry="14" fill="#a8d9ff" opacity=".75"/>`);
    if (o.hat) add(hat(pre));
    // what the far hand holds, in front of the body
    if (o.hold === 'map') add(tube('M270 326C296 336 306 350 304 366', 25, '#31466d') + `<g transform="translate(302 352) rotate(9)"><path d="M-34 -52L-11 -60L11 -52L34 -60V40L11 48L-11 40L-34 48Z" fill="#04091a" opacity=".6" transform="translate(4 5)"/><path d="M-34 -52L-11 -60V40L-34 48Z" fill="#f4e8ca"/><path d="M-11 -60L11 -52V48L-11 40Z" fill="#cdbd97"/><path d="M11 -52L34 -60V40L11 48Z" fill="#f9efd6"/><path d="M-26 22L-4 6V-18L22 -34" fill="none" stroke="#e39a17" stroke-width="6" stroke-linejoin="round" stroke-linecap="round"/></g>` + vol(pre, 'fh', 'M300 364C316 362 326 374 325 388C324 402 312 410 299 408C286 406 279 395 281 382C283 371 290 365 300 364Z', E.shell));
    if (o.hold === 'board') add(tube('M270 326C296 344 300 400 292 432', 25, '#31466d') + board(pre) + vol(pre, 'fh', 'M284 424C300 422 311 434 310 447C309 460 297 468 284 466C271 464 264 454 266 442C268 431 275 425 284 424Z', E.shell));
    // the near arm with the flashlight (or a pencil)
    add(tube('M134 330C104 352 104 392 148 404', 30, '#3a5280'));
    add(vol(pre, 'sh', 'M134 306C152 306 164 318 164 334C164 350 152 362 135 362C118 362 106 350 106 334C106 318 117 306 134 306Z', E.shell));
    if (o.torch !== false) add(`<g transform="translate(158 404) rotate(${aim})">${torch(pre)}</g>`);
    if (o.pencil) add(`<g transform="translate(160 402) rotate(-44) scale(1.25)"><path d="M-30 -7H62V7H-30Z" fill="#04091a" opacity=".6" transform="translate(2 4)"/><path d="M-30 -7H60V7H-30Z" fill="#f4e8ca"/><path d="M-30 1H60V7H-30Z" fill="#c9b88e"/><path d="M60 -7L82 0L60 7Z" fill="#e9d3a4"/><path d="M73 -2.8L82 0L73 2.8Z" fill="#1b2746"/><path d="M-38 -7H-26V7H-38Z" fill="#8aa3c9"/></g>`);
    add(vol(pre, 'nh', 'M158 380C176 380 186 392 185 407C184 422 172 431 157 430C142 429 133 418 134 404C135 390 145 380 158 380Z', E.shell));
    return `<g>${V.join('')}</g>`;
  }
  /* the lens of the flashlight in the robot's local box, so the beam can start exactly there */
  const lens = (aim = -12) => { const a = aim * Math.PI / 180, r = 128; return [158 + r * Math.cos(a), 404 + r * Math.sin(a)]; };
  const torch = pre => `<defs><linearGradient id="${pre}-t" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e5edf9"/><stop offset=".3" stop-color="#8296b8"/><stop offset=".62" stop-color="#3a4b6b"/><stop offset="1" stop-color="#141d30"/></linearGradient></defs>
    <path d="M-38 -14H70L96 -27H122V27H96L70 14H-38Q-44 14 -44 8V-8Q-44 -14 -38 -14Z" fill="#04091a" opacity=".75" stroke="#04091a" stroke-width="5"/>
    <path d="M-38 -14H72V14H-38Q-44 14 -44 8V-8Q-44 -14 -38 -14Z" fill="url(#${pre}-t)"/><path d="M36 -14v28M46 -14v28M56 -14v28" stroke="#0d1526" stroke-opacity=".6" stroke-width="3"/>
    <path d="M70 -14L96 -27H118V27H96L70 14Z" fill="url(#${pre}-t)"/><path d="M98 -27V27" stroke="#0d1526" stroke-opacity=".55" stroke-width="3"/><path d="M110 -27h10v54h-10z" fill="#ffb52e"/><path d="M110 -27h10v20h-10z" fill="#ffe2a0"/>
    <ellipse cx="121" cy="0" rx="11" ry="27" fill="#fffdf2"/><ellipse cx="126" cy="0" rx="62" ry="66" fill="url(#a-white)" opacity=".95"/>`;
  const hat = pre => vol(pre, 'ht', 'M112 74C96 44 66 46 58 16C50 -18 82 -46 116 -38C126 -78 186 -92 212 -62C238 -94 304 -80 308 -38C342 -42 366 -12 354 18C344 42 314 42 294 74C240 60 164 60 112 74Z', E.white, { dark: '#4a638f', so: .5, sw: 46, inner:
      `<path d="M150 62C146 30 138 8 130 -8M206 54C206 24 206 0 208 -18M258 62C264 32 272 10 282 -6" fill="none" stroke="#7e93b9" stroke-opacity=".55" stroke-width="5" stroke-linecap="round" filter="url(#a-b1)"/>` }) +
    vol(pre, 'hb', 'M108 66C164 48 242 48 298 66C302 80 302 94 297 108C242 92 164 92 109 108C104 94 104 80 108 66Z', E.white, { dark: '#4a638f', so: .45, sw: 20, sy: -9 });
  const apron = pre => {
    const stripes = [-3, -2, -1, 0, 1, 2, 3].map(i => `M${212 + i * 19} 296C${212 + i * 22} 340 ${208 + i * 25} 400 ${205 + i * 28} 474`).join('');
    return `<path d="M170 304C176 290 184 284 194 281M256 304C251 292 245 286 238 282" fill="none" stroke="#04091a" stroke-opacity=".6" stroke-width="13"/><path d="M170 304C176 290 184 284 194 281M256 304C251 292 245 286 238 282" fill="none" stroke="#e8dfca" stroke-width="8"/>` +
      vol(pre, 'ap', 'M162 302C194 311 232 311 262 302C264 326 272 344 286 356C296 392 298 426 294 460C246 474 164 474 112 458C110 426 113 392 124 358C146 346 159 326 162 302Z', E.cloth, { dark: '#050c1e', so: .7, sw: 34, moon: .55, inner:
        `<path d="${stripes}" fill="none" stroke="#e8dfca" stroke-opacity=".82" stroke-width="5"/><path d="M162 304C194 313 232 313 262 304" fill="none" stroke="#f3ead6" stroke-width="13"/><path d="M111 450C164 466 246 466 295 452" fill="none" stroke="#f3ead6" stroke-width="13"/>` }) +
      `<path d="M172 384H236V420Q236 432 224 432H184Q172 432 172 420Z" fill="#203d6f" stroke="#f3ead6" stroke-width="4.5"/><path d="M172 396H236" stroke="#f3ead6" stroke-width="4"/>`;
  };
  const board = pre => `<g transform="translate(334 372) rotate(9)"><rect x="-58" y="-74" width="122" height="158" rx="11" fill="#04091a" opacity=".65" transform="translate(5 7)"/><rect x="-60" y="-76" width="122" height="158" rx="11" fill="#7f5a33"/><rect x="-60" y="-76" width="122" height="158" rx="11" fill="none" stroke="#c99a63" stroke-opacity=".8" stroke-width="3"/>
    <path d="M-50 -60H52V72H-50Z" fill="#f6ecd2"/><path d="M-50 -60H52V72H-50Z" fill="url(#${pre}-pg)"/><path d="M-22 -86H24Q30 -86 30 -80V-62H-28V-80Q-28 -86 -22 -86Z" fill="#8ea3c6"/><path d="M-22 -86H24Q30 -86 30 -80V-76H-28V-80Q-28 -86 -22 -86Z" fill="#dfe8f6"/>
    <g fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="M-38 -34l7 8l13 -16" stroke="#12a55c" stroke-width="8"/><path d="M-4 -32H40" stroke="#1b2746" stroke-width="7"/><path d="M-38 2l7 8l13 -16" stroke="#12a55c" stroke-width="8"/><path d="M-4 4H32" stroke="#1b2746" stroke-width="7"/><path d="M-37 34l17 17M-20 34l-17 17" stroke="#e5343b" stroke-width="8"/><path d="M-4 42H40" stroke="#1b2746" stroke-width="7"/></g></g>`;
  /* stand a robot on the ground: px = its height in pixels, flip = it looks left */
  const stand = (x, y, px, body, flip = false) => `<g transform="translate(${f(x)} ${f(y)}) scale(${f(px / 560 * (flip ? -1 : 1) * 1000) / 1000} ${f(px / 560 * 1000) / 1000}) translate(-200 -548)">${body}</g>`;
  const robotShadow = (x, y, px, o = .8) => { const k = px / 560; return `<ellipse cx="${f(x + 34 * k)}" cy="${f(y + 1 * k)}" rx="${f(170 * k)}" ry="${f(46 * k)}" fill="url(#a-black)" opacity="${o}"/><ellipse cx="${f(x + 4 * k)}" cy="${f(y - 4 * k)}" rx="${f(104 * k)}" ry="${f(20 * k)}" fill="#01030a" opacity="${o * .85}" filter="url(#a-b3)"/>`; };

  /* ---------- plates and signs (HTML) ---------- */
  const plate = (x, y, text, o = {}) => `<div class="plate ${o.cls || ''}" style="left:${x}px;top:${y}px;font-size:${o.size || 40}px"><i class="lamp" ${o.lamp === false ? 'hidden style="display:none"' : ''}></i><b>${text}</b>${(o.posts || [50]).map(p => `<i class="post" style="left:${p}%;height:${o.post || 40}px"></i>`).join('')}</div>`;
  const GLYPH = {
    pass: '<svg width="66" height="66" viewBox="0 0 66 66"><circle cx="33" cy="33" r="30" fill="#04210f"/><path d="M18 34l11 12l20 -25" fill="none" stroke="#7dffbc" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    back: '<svg width="86" height="92" viewBox="0 0 86 92"><path d="M62 84V44C62 14 22 14 22 42V58" fill="none" stroke="#5f0a12" stroke-opacity=".6" stroke-width="17" stroke-linecap="round" transform="translate(0 4)"/><path d="M62 82V42C62 12 22 12 22 40V54" fill="none" stroke="#fff6f2" stroke-width="15" stroke-linecap="round"/><path d="M1 50H43L22 80Z" fill="#fff6f2"/></svg>',
  };
  const sign = (x, y, kind, html, glyph) => `<div class="sign sign--${kind}" style="left:${x}px;top:${y}px">${glyph || ''}<span>${html}</span></div>`;

  /* ---------- the file: a folded paper city map (HTML + SVG) ---------- */
  function sheet(o) {
    const { w, h, n = 4, a = 15, from = 'right' } = o, pw = w / n, r = a * Math.PI / 180, cw = pw * Math.cos(r), dz = pw * Math.sin(r); let s = '';
    for (let k = 0; k < n; k++) {
      const up = k % 2 === 0, lit = from === 'right' ? !up : up;          // up: this panel rises to the ridge on its right, so it faces left
      const ridge = up ? 'right' : 'left', dir = up ? 90 : 270;
      s += `<div class="panel" style="width:${pw + .6}px;height:${h}px;transform:translateX(${k * cw}px) translateZ(${up ? 0 : dz}px) rotateY(${up ? -a : a}deg)">
        <div class="slice" style="left:${-k * pw}px;width:${w}px;height:${h}px">${o.full || ''}</div>${o.each ? o.each(k, pw) : ''}
        <div class="shade" style="background:${lit ? `linear-gradient(${dir}deg, rgba(30,24,40,.26), rgba(30,24,40,0) 26%, rgba(255,252,236,.16) 100%)` : `linear-gradient(${dir}deg, rgba(26,22,44,.42), rgba(34,28,46,.2) 34%, rgba(34,28,46,.1) 100%)`}"></div>
        <div class="shade" style="background:linear-gradient(180deg, rgba(20,20,40,0) 0, rgba(20,20,40,0) ${h / 2 - h * .05}px, rgba(20,20,40,.2) ${h / 2 - 1.5}px, rgba(255,253,240,.62) ${h / 2}px, rgba(255,253,240,.16) ${h / 2 + 3}px, rgba(20,20,40,.0) ${h / 2 + h * .06}px)"></div>
        <div class="shade" style="left:auto;right:auto;${ridge}:0;width:${Math.max(2, w * .0022)}px;background:rgba(255,253,242,.85)"></div><div class="shade" style="left:auto;right:auto;${up ? 'left' : 'right'}:0;width:${Math.max(1.5, w * .0016)}px;background:rgba(40,30,30,.55)"></div>
        <div class="shade" style="${ridge}:${-h * .03}px;${up ? 'left' : 'right'}:auto;top:${h / 2 - h * .03}px;width:${h * .06}px;height:${h * .06}px;background:radial-gradient(ellipse 60% 34%, rgba(252,246,230,.8) 0, rgba(252,246,230,.34) 40%, rgba(252,246,230,0) 72%)"></div>
        ${[['lift', 'overlay'], ['fall', 'normal']].map(([m, blend]) => o[m] ? `<div class="slice shade" style="left:${-k * pw}px;right:auto;width:${w}px;height:${h}px;background:${o[m]};mix-blend-mode:${blend}"></div>` : '').join('')}</div>`;
    }
    return `<div class="sheet" style="width:${n * cw}px;height:${h}px;${o.style || ''}">${s}</div>`;
  }
  /* what is printed on it: a street plan in pale ink, and the same route as in the city, ending on a gold block */
  function streetPlan(w, h, o) {
    const R = rng(o.seed || 5), { cw = 104, ch = 76, st = 17, rot = -7, top = 0 } = o; let b = '', c = '';
    const X = i => i * cw, Y = j => j * ch;
    for (let i = -2; i < w / cw + 2; i++) for (let j = -2; j < h / ch + 5; j++) {
      if (R() < .07) continue; const two = R() < .16, W2 = (two ? 2 : 1) * cw - st; const hot = o.goal && i === o.goal[0] && j === o.goal[1];
      if (hot) continue; if (o.goal && two && i === o.goal[0] - 1 && j === o.goal[1]) continue;
      b += `<rect x="${f(X(i) + st / 2)}" y="${f(Y(j) + st / 2)}" width="${W2}" height="${ch - st}" rx="3"/>`; const m = 1 + Math.floor(R() * 3); for (let k = 1; k <= m; k++) c += `M${f(X(i) + st / 2 + W2 * k / (m + 1))} ${f(Y(j) + st / 2)}v${R() < .5 ? ch - st : (ch - st) / 2}`; c += `M${f(X(i) + st / 2)} ${f(Y(j) + ch / 2)}h${f(W2 * (.4 + R() * .6))}`;
    }
    const line = o.route ? 'M' + o.route.map(p => `${X(p[0])} ${Y(p[1])}`).join('L') : '', g = o.goal, lw = o.lw || 11;
    return `<g transform="translate(0 ${top}) rotate(${rot})"><g fill="#d3c296" stroke="#9c8a5c" stroke-width="1.5">${b}</g><path d="${c}" stroke="#9c8a5c" stroke-opacity=".55" stroke-width="1.2" fill="none"/>
      ${o.river ? `<path d="${o.river}" fill="none" stroke="#8ea8b6" stroke-width="${ch * .7}"/><path d="${o.river}" fill="none" stroke="#b4c8cf" stroke-width="${ch * .54}"/>` : ''}
      ${g ? `<rect x="${X(g[0]) + st / 2}" y="${Y(g[1]) + st / 2}" width="${(g[2] || 1) * cw - st}" height="${ch - st}" rx="4" fill="#ffab24" stroke="#1b2746" stroke-width="${lw * .36}"/>` : ''}
      ${line ? `<g fill="none" stroke-linejoin="round" stroke-linecap="round"><path d="${line}" stroke="#1b2746" stroke-width="${lw * 1.7}"/><path d="${line}" stroke="#f17c10" stroke-width="${lw}"/></g>${[o.route[0], ...(o.dots || []), o.route[o.route.length - 1]].map(p => `<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="${lw * 1.35}" fill="#fff6dd" stroke="#1b2746" stroke-width="${lw * .62}"/><circle cx="${X(p[0])}" cy="${Y(p[1])}" r="${lw * .5}" fill="#f17c10"/>`).join('')}` : ''}</g>`;
  }

  /* printed marks of the 4 questions: what is here, the way to it, a click on a button, a warning */
  const ICON = [   /* what is here, the way to it, a finger on a button, a warning */
  '<path d="M32 4C17 4 7 15 7 29C7 46 32 66 32 66S57 46 57 29C57 15 47 4 32 4Z" fill="#f17c10" stroke="#1b2746" stroke-width="5.5" stroke-linejoin="round"/><circle cx="32" cy="29" r="9.5" fill="#f1e5c6" stroke="#1b2746" stroke-width="5"/>',
  '<path d="M12 56H40V34H16V12H54" fill="none" stroke="#1b2746" stroke-width="15" stroke-linejoin="round" stroke-linecap="round"/><path d="M12 56H40V34H16V12H54" fill="none" stroke="#f17c10" stroke-width="6.5" stroke-linejoin="round" stroke-linecap="round"/><circle cx="12" cy="56" r="9" fill="#f1e5c6" stroke="#1b2746" stroke-width="5"/><circle cx="56" cy="12" r="9" fill="#f17c10" stroke="#1b2746" stroke-width="5"/>',
  '<rect x="3" y="6" width="62" height="34" rx="10" fill="#f17c10" stroke="#1b2746" stroke-width="5.5"/><path d="M34 26L62 46L49 49L57 63L48 68L40 54L31 63Z" fill="#f1e5c6" stroke="#1b2746" stroke-width="5" stroke-linejoin="round"/>',
  '<path d="M35 6L67 62H3Z" fill="#cf1f26" stroke="#1b2746" stroke-width="5.5" stroke-linejoin="round"/><path d="M35 25V43" stroke="#fff6e0" stroke-width="7.5" stroke-linecap="round"/><circle cx="35" cy="53.5" r="4.4" fill="#fff6e0"/>'];

  return { ICON, sheet, streetPlan, C, PAL, View, rng, mix, f, quad, pts, poly, nid, def, defs: () => DEFS.join(''), baseDefs, grain, building, fill, dress, clear, order, footShadow, tree, lamp, pool, car, tank, mast, roundPath, samples, wire, stop, robot, lens, stand, robotShadow, plate, sign, GLYPH, CU, SU, SE, CE };
})();
