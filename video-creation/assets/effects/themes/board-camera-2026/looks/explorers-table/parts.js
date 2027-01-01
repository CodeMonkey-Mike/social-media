/* Look B, "The explorer's table": every part as a function that returns SVG markup.
   Light comes from the upper right, so every shadow falls to the lower left. All ids start with "b-".
   Units are screen pixels; `plane()` turns a screen position into a position on a sheet that lies on the table. */
window.LB = (() => {
  const INK = '#2A1809';
  const n1 = v => Math.round(v * 10) / 10;
  const rng = a => () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const line = (p, close) => 'M' + p.map(q => n1(q[0]) + ' ' + n1(q[1])).join('L') + (close ? 'Z' : '');
  const lerp = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
  const ctx = document.createElement('canvas').getContext('2d');
  const textW = (t, size, ls = .045) => { ctx.font = `900 ${size}px Cinzel`; return ctx.measureText(t).width + t.length * size * ls; };

  /* ------------------------------------------------------------------ materials */
  const BRASS = [[0, '#7A5320'], [.05, '#2C1803'], [.16, '#5E3B0E'], [.34, '#B57F2D'], [.5, '#E2B152'], [.62, '#FFE7A4'], [.69, '#FFFBE6'], [.76, '#F9D687'], [.87, '#BF8832'], [.95, '#5F3C11'], [1, '#B08540']];
  const BRONZE = [[0, '#54361A'], [.06, '#1C0E03'], [.3, '#6A4218'], [.55, '#A26D2C'], [.68, '#E8BC76'], [.8, '#8A5A22'], [.95, '#351F09'], [1, '#6E4C20']];
  const BALL = [[0, '#FFFBE8'], [.12, '#FFE9AC'], [.35, '#DDA945'], [.62, '#996521'], [.84, '#4A2C0A'], [.95, '#2A1604'], [1, '#7A5820']];
  const LINEN = [[0, '#8E7A5C'], [.2, '#BFAA86'], [.5, '#E9DCBF'], [.72, '#FFF9EA'], [1, '#D9C8A6']];
  const stops = s => s.map(([o, c, a]) => `<stop offset="${o}" stop-color="${c}"${a === undefined ? '' : ` stop-opacity="${a}"`}/>`).join('');
  const across = (id, s) => `<linearGradient id="b-${id}" x1="0" y1="0" x2="1" y2="0">${stops(s)}</linearGradient><linearGradient id="b-${id}m" x1="1" y1="0" x2="0" y2="0">${stops(s)}</linearGradient>`;
  const ball = (id, s) => ['', 'm'].map(m => `<radialGradient id="b-${id}${m}" cx="${m ? .44 : .56}" cy=".42" r=".62" fx="${m ? .33 : .67}" fy=".27">${stops(s)}</radialGradient>`).join('');
  const down = (id, s) => ['', 'm'].map(m => `<linearGradient id="b-${id}${m}" x1="0" y1="0" x2="0" y2="1">${stops(s)}</linearGradient>`).join('');

  const defs = () => `<svg width="0" height="0" style="position:absolute"><defs>
    ${across('brass', BRASS)}${across('bronze', BRONZE)}${across('linen', LINEN)}${ball('ball', BALL)}
    ${down('shade', [[0, '#FFE9B0', .34], [.3, '#FFE9B0', 0], [.55, '#1A0A00', 0], [1, '#1A0A00', .5]])}
    ${down('pit', [[0, '#0C0603'], [.6, '#2A1809'], [1, '#4A2E12']])}
    ${down('letter', [[0, '#FFF6D2'], [.45, '#F3CF7C'], [1, '#C38C33']])}
    ${down('enamel', [[0, '#2C1C0F'], [.5, '#1C110A'], [1, '#130B06']])}
    ${['', 'm'].map(m => `<linearGradient id="b-disc${m}" x1="${m ? 1 : 0}" y1="1" x2="${m ? 0 : 1}" y2="0">${stops([[0, '#3F270C'], [.32, '#8A5D1F'], [.58, '#CF9C43'], [.78, '#FFE6A2'], [1, '#B9853A']])}</linearGradient>`).join('')}
    <linearGradient id="b-rim" x1="0" y1="1" x2="1" y2="0">${stops([[0, '#4D300F'], [.3, '#94662A'], [.55, '#D6A64C'], [.72, '#FFF2C4'], [.84, '#DFAF55'], [1, '#8A5D22']])}</linearGradient>
    <linearGradient id="b-hot" x1="0" y1="1" x2="1" y2="0">${stops([[0, '#B97A1E'], [.28, '#E9AE3C'], [.52, '#FFD873'], [.7, '#FFF4C6'], [.82, '#FFDB7C'], [1, '#E2A437']])}</linearGradient>
    <radialGradient id="b-glass" cx=".5" cy=".5" r=".5">${stops([[0, '#F2FAFF'], [.2, '#CFEAFF'], [.42, '#7FC1F5'], [.66, '#2F7FC4'], [.86, '#123F68'], [1, '#071A2C']])}</radialGradient>
    <radialGradient id="b-halo" cx=".5" cy=".5" r=".5">${stops([[0, '#9FD4FF', .6], [.4, '#6DB4EE', .2], [1, '#6DB4EE', 0]])}</radialGradient>
    <radialGradient id="b-lens" cx=".62" cy=".32" r=".75">${stops([[0, '#F2FAFF', .46], [.45, '#CFE6F2', .16], [1, '#6F93A8', .34]])}</radialGradient>
    <radialGradient id="b-warm" cx=".5" cy=".5" r=".5">${stops([[0, '#FFC65A', .9], [.4, '#FFAE3A', .36], [1, '#FF9A20', 0]])}</radialGradient>

    <filter id="b-s3" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="3"/></filter>
    <filter id="b-s6" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="6"/></filter>
    <filter id="b-s14" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="14"/></filter>
    <filter id="b-s30" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="30"/></filter>

    <!-- aged metal: brown dirt in patches, a fine grain on top -->
    <filter id="b-patina" x="-4%" y="-4%" width="108%" height="108%" color-interpolation-filters="sRGB">
      <feTurbulence type="fractalNoise" baseFrequency=".03 .045" numOctaves="4" seed="9" result="n"/>
      <feColorMatrix in="n" type="matrix" values="0 0 0 0 .13  0 0 0 0 .07  0 0 0 0 .01  0 1.15 0 0 -.56" result="dirt"/>
      <feTurbulence type="fractalNoise" baseFrequency=".8" numOctaves="2" seed="3" result="g"/>
      <feColorMatrix in="g" type="matrix" values="0 0 0 0 .2  0 0 0 0 .1  0 0 0 0 0  0 0 .8 0 -.40" result="grain"/>
      <feMerge result="t"><feMergeNode in="dirt"/><feMergeNode in="grain"/></feMerge>
      <feComposite in="t" in2="SourceAlpha" operator="in" result="tt"/>
      <feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="tt"/></feMerge></filter>

    <!-- the agent is polished: the same metal, less dirt, more light -->
    <filter id="b-polish" x="-4%" y="-4%" width="108%" height="108%" color-interpolation-filters="sRGB">
      <feTurbulence type="fractalNoise" baseFrequency=".03 .045" numOctaves="4" seed="9" result="n"/>
      <feColorMatrix in="n" type="matrix" values="0 0 0 0 .2  0 0 0 0 .1  0 0 0 0 .01  0 .8 0 0 -.42" result="dirt"/>
      <feComposite in="dirt" in2="SourceAlpha" operator="in" result="tt"/>
      <feMerge result="o"><feMergeNode in="SourceGraphic"/><feMergeNode in="tt"/></feMerge>
      <feColorMatrix in="o" type="saturate" values=".74" result="q"/><feComponentTransfer in="q"><feFuncR type="linear" slope="1.2" intercept="-.02"/><feFuncG type="linear" slope="1.21" intercept="-.02"/><feFuncB type="linear" slope="1.16" intercept="-.012"/></feComponentTransfer></filter>

    <!-- a pen line: a slow wobble, then a ragged edge -->
    <filter id="b-pen" x="-2%" y="-2%" width="104%" height="104%" color-interpolation-filters="sRGB">
      <feTurbulence type="fractalNoise" baseFrequency=".022" numOctaves="2" seed="21" result="w"/>
      <feDisplacementMap in="SourceGraphic" in2="w" scale="5" xChannelSelector="R" yChannelSelector="G" result="a"/>
      <feTurbulence type="fractalNoise" baseFrequency=".45" numOctaves="2" seed="4" result="r"/>
      <feDisplacementMap in="a" in2="r" scale="2.2" xChannelSelector="G" yChannelSelector="R"/></filter>

    <filter id="b-quill" x="-2%" y="-4%" width="104%" height="108%" color-interpolation-filters="sRGB">
      <feTurbulence type="fractalNoise" baseFrequency=".22" numOctaves="2" seed="4" result="r"/>
      <feDisplacementMap in="SourceGraphic" in2="r" scale="2.4" xChannelSelector="G" yChannelSelector="R"/></filter>

    <!-- stamp ink: ragged edges, and dry spots where the paper shows -->
    <filter id="b-stamp" x="-6%" y="-10%" width="112%" height="120%" color-interpolation-filters="sRGB">
      <feTurbulence type="fractalNoise" baseFrequency=".3" numOctaves="2" seed="12" result="r"/>
      <feDisplacementMap in="SourceGraphic" in2="r" scale="3.4" xChannelSelector="R" yChannelSelector="G" result="a"/>
      <feTurbulence type="fractalNoise" baseFrequency=".09 .11" numOctaves="4" seed="31" result="n"/>
      <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 -4.6 0 0 3.75" result="dry"/>
      <feComposite in="a" in2="dry" operator="in"/></filter>

    <!-- wax: the greys of the drawing are heights -->
    ${[['good', '#45A652', '#E9FFE6', 1.05], ['amber', '#C77A1C', '#FFF3CF', 1.1]].map(([id, c, h, k]) => `
    <filter id="b-wax-${id}" x="-12%" y="-12%" width="124%" height="124%" color-interpolation-filters="sRGB">
      <feColorMatrix in="SourceGraphic" type="luminanceToAlpha" result="l"/>
      <feTurbulence type="fractalNoise" baseFrequency=".028" numOctaves="3" seed="6" result="n"/>
      <feComposite in="l" in2="n" operator="arithmetic" k1=".34" k2=".78" k3="0" k4="0" result="lump"/>
      <feGaussianBlur in="lump" stdDeviation="1.7" result="hh"/>
      <feDiffuseLighting in="hh" surfaceScale="15" diffuseConstant="${k}" lighting-color="${c}" result="d"><feDistantLight azimuth="-48" elevation="50"/></feDiffuseLighting>
      <feSpecularLighting in="hh" surfaceScale="15" specularConstant=".95" specularExponent="24" lighting-color="${h}" result="s"><feDistantLight azimuth="-48" elevation="46"/></feSpecularLighting>
      <feComponentTransfer in="SourceAlpha" result="m"><feFuncA type="linear" slope="4" intercept="-1.4"/></feComponentTransfer>
      <feComposite in="d" in2="m" operator="in" result="dm"/><feComposite in="s" in2="m" operator="in" result="sm"/>
      <feMerge><feMergeNode in="dm"/><feMergeNode in="sm"/></feMerge></filter>`).join('')}

    <!-- gold leaf: crumpled foil under the lamp -->
    <filter id="b-leaf" x="-3%" y="-3%" width="106%" height="106%" color-interpolation-filters="sRGB">
      <feTurbulence type="fractalNoise" baseFrequency=".016 .021" numOctaves="4" seed="17" result="n"/>
      <feDiffuseLighting in="n" surfaceScale="11" diffuseConstant="1.24" lighting-color="#F7B93C" result="d"><feDistantLight azimuth="-48" elevation="58"/></feDiffuseLighting>
      <feSpecularLighting in="n" surfaceScale="12" specularConstant=".62" specularExponent="17" lighting-color="#FFF0B4" result="s"><feDistantLight azimuth="-48" elevation="56"/></feSpecularLighting>
      <feMerge result="g"><feMergeNode in="d"/><feMergeNode in="s"/></feMerge>
      <feComposite in="g" in2="SourceAlpha" operator="in"/></filter>

    <!-- parchment: stains, long fibres, and the tooth of the sheet -->
    <filter id="b-paper" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
      <feTurbulence type="fractalNoise" baseFrequency=".0032 .0044" numOctaves="5" seed="11" result="n1"/>
      <feColorMatrix in="n1" type="matrix" values="0 0 0 0 .34  0 0 0 0 .20  0 0 0 0 .07  2.1 0 0 0 -.98" result="stain"/>
      <feTurbulence type="fractalNoise" baseFrequency=".06 .085" numOctaves="5" seed="5" result="n2"/>
      <feColorMatrix in="n2" type="matrix" values="0 0 0 0 .30  0 0 0 0 .17  0 0 0 0 .05  0 .62 0 0 -.27" result="fibre"/>
      <feTurbulence type="fractalNoise" baseFrequency=".62 .7" numOctaves="3" seed="8" result="n3"/>
      <feDiffuseLighting in="n3" surfaceScale=".75" diffuseConstant="1.2" lighting-color="#FFFFFF" result="tooth"><feDistantLight azimuth="-48" elevation="58"/></feDiffuseLighting>
      <feMerge result="c"><feMergeNode in="SourceGraphic"/><feMergeNode in="stain"/><feMergeNode in="fibre"/></feMerge>
      <feBlend in="tooth" in2="c" mode="multiply" result="p"/>
      <feComposite in="p" in2="SourceAlpha" operator="in"/></filter>

    <filter id="b-card" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
      <feTurbulence type="fractalNoise" baseFrequency=".005 .006" numOctaves="5" seed="41" result="n1"/>
      <feColorMatrix in="n1" type="matrix" values="0 0 0 0 .42  0 0 0 0 .26  0 0 0 0 .09  1.25 0 0 0 -.68" result="stain"/>
      <feTurbulence type="fractalNoise" baseFrequency=".07 .09" numOctaves="4" seed="5" result="n2"/>
      <feColorMatrix in="n2" type="matrix" values="0 0 0 0 .36  0 0 0 0 .22  0 0 0 0 .08  0 .42 0 0 -.19" result="fibre"/>
      <feTurbulence type="fractalNoise" baseFrequency=".62 .7" numOctaves="3" seed="8" result="n3"/>
      <feDiffuseLighting in="n3" surfaceScale=".7" diffuseConstant="1.19" lighting-color="#FFFFFF" result="tooth"><feDistantLight azimuth="-48" elevation="58"/></feDiffuseLighting>
      <feMerge result="c"><feMergeNode in="SourceGraphic"/><feMergeNode in="stain"/><feMergeNode in="fibre"/></feMerge>
      <feBlend in="tooth" in2="c" mode="multiply" result="p"/>
      <feComposite in="p" in2="SourceAlpha" operator="in"/></filter>

    <!-- walnut: long grain, a little lighter and a little darker, no more -->
    <filter id="b-wood" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
      <feTurbulence type="fractalNoise" baseFrequency=".0013 .032" numOctaves="5" seed="4" result="a"/>
      <feColorMatrix in="a" type="matrix" values="0 0 0 0 .40  0 0 0 0 .23  0 0 0 0 .12  .7 0 0 0 -.30" result="light"/>
      <feTurbulence type="fractalNoise" baseFrequency=".004 .30" numOctaves="3" seed="15" result="b"/>
      <feColorMatrix in="b" type="matrix" values="0 0 0 0 .02  0 0 0 0 .01  0 0 0 0 0  0 1.5 0 0 -.72" result="pore"/>
      <feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="light"/><feMergeNode in="pore"/></feMerge></filter>
  </defs></svg>`;

  /* ------------------------------------------------------------------ the table, and sheets that lie on it */
  const wall = () => `<svg class="full" viewBox="0 0 1920 1080"><rect width="1920" height="1080" fill="#1B110A" filter="url(#b-wood)"/></svg>`;

  /* a w x h sheet whose corners [TL, TR, BR, BL] land on these screen points: its css matrix, and the way back */
  const plane = (w, h, [p0, p1, p2, p3]) => {
    const dx1 = p1[0] - p2[0], dx2 = p3[0] - p2[0], sx = p0[0] - p1[0] + p2[0] - p3[0];
    const dy1 = p1[1] - p2[1], dy2 = p3[1] - p2[1], sy = p0[1] - p1[1] + p2[1] - p3[1];
    const den = dx1 * dy2 - dx2 * dy1, g = (sx * dy2 - dx2 * sy) / den, k = (dx1 * sy - sx * dy1) / den;
    const H = [(p1[0] - p0[0] + g * p1[0]) / w, (p3[0] - p0[0] + k * p3[0]) / h, p0[0], (p1[1] - p0[1] + g * p1[1]) / w, (p3[1] - p0[1] + k * p3[1]) / h, p0[1], g / w, k / h, 1];
    const [a, b, c, d, e, f, m, n, o] = H;
    const I = [e * o - f * n, c * n - b * o, b * f - c * e, f * m - d * o, a * o - c * m, c * d - a * f, d * n - e * m, b * m - a * n, a * e - b * d];
    const un = (x, y) => { const q = I[6] * x + I[7] * y + I[8]; return [(I[0] * x + I[1] * y + I[2]) / q, (I[3] * x + I[4] * y + I[5]) / q]; };
    const dist = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1]);
    return {
      w, h, un,
      css: `width:${w}px;height:${h}px;transform:matrix3d(${[a, d, 0, m, b, e, 0, n, 0, 0, 1, 0, c, f, 0, o].map(v => v.toFixed(9)).join(',')})`,
      pts: p => p.map(q => un(q[0], q[1])),
      /* draw `inner` in screen pixels around a screen point; the sheet's perspective then shrinks it back to that size */
      at: (x, y, inner) => { const q = un(x, y); return `<g transform="translate(${n1(q[0])} ${n1(q[1])}) scale(${(dist(un(x - 1, y), un(x + 1, y)) / 2).toFixed(4)} ${(dist(un(x, y - 1), un(x, y + 1)) / 2).toFixed(4)})">${inner}</g>`; },
    };
  };

  /* the outline of an old sheet: soft waves, small nicks, and the tears the page asks for: [side 0 top 1 right 2 bottom 3 left, where 0..1, depth, width] */
  const torn = (w, h, seed, tears = [], m = 12) => {
    const r = rng(seed), c = [[m, m], [w - m, m], [w - m, h - m], [m, h - m]], out = [];
    for (let s = 0; s < 4; s++) {
      const a = c[s], b = c[(s + 1) % 4], L = Math.hypot(b[0] - a[0], b[1] - a[1]), N = Math.round(L / 9), nx = -(b[1] - a[1]) / L, ny = (b[0] - a[0]) / L;
      const ph = [r() * 6.3, r() * 6.3, r() * 6.3];
      for (let i = 0; i < N; i++) {
        const t = i / N, q = lerp(a, b, t), edge = Math.min(1, Math.min(t, 1 - t) * 14);
        let o = (Math.sin(t * 9 + ph[0]) * 3.4 + Math.sin(t * 23 + ph[1]) * 2.4 + Math.sin(t * 61 + ph[2]) * 1.5) * edge + (r() - .5) * 4 + (r() > .965 ? r() * 9 : 0) + (1 - edge) * 9;
        tears.forEach(z => { const k = Math.abs(t - z[1]) / (z[3] / L); if (z[0] === s && k < 1) o += z[2] * Math.pow(1 - k, 1.3); });
        out.push([q[0] + nx * o, q[1] + ny * o]);
      }
    }
    return line(out, true);
  };

  /* paper, bottom to top: its shadow, the sheet, worn brown edges, a pale torn rim, loose fibres, folds */
  const paper = (w, h, d, { seed = 1, folds = [[], []], tint = ['#E6CF9F', '#D6BB86', '#C6A56C'], lift = 1, edge = 1, skin = 'paper', hair = 1 } = {}) => {
    const r = rng(seed * 77 + 5), id = `b-sheet${seed}`; let a = '', b = '';
    for (let i = 0; i < w * h / 5200; i++) {
      const x = r() * w, y = r() * h, t = r() * 6.3, l = 8 + r() * 26, s = `M${n1(x)} ${n1(y)}q${n1(Math.cos(t) * l * .5 + (r() - .5) * 9)} ${n1(Math.sin(t) * l * .5 + (r() - .5) * 9)} ${n1(Math.cos(t) * l)} ${n1(Math.sin(t) * l)}`;
      if (r() > .5) a += s; else b += s;
    }
    const fold = (x, v, up) => {
      const p = [], L = v ? h : w; for (let i = 0; i <= 40; i++) { const o = x + (r() - .5) * 2.6; p.push(v ? [o, L * i / 40] : [L * i / 40, o]); }
      const g = (k, s0, s1) => `<linearGradient id="${id}-${k}${n1(x)}${v}" x1="0" y1="0" x2="${v ? 1 : 0}" y2="${v ? 0 : 1}">${stops([s0, s1])}</linearGradient>`;
      const D = '#2B1504', Lt = '#FFF1CC', A = up ? [[0, D, 0], [1, D, .24]] : [[0, Lt, 0], [1, Lt, .22]], B = up ? [[0, Lt, .26], [1, Lt, 0]] : [[0, D, .26], [1, D, 0]];
      const box = k => v ? `x="${k ? x : x - 60}" y="0" width="60" height="${h}"` : `x="0" y="${k ? x : x - 60}" width="${w}" height="60"`;
      return `<defs>${g('a', ...A)}${g('b', ...B)}</defs><rect ${box(0)} fill="url(#${id}-a${n1(x)}${v})"/><rect ${box(1)} fill="url(#${id}-b${n1(x)}${v})"/>
        <path d="${line(p)}" fill="none" stroke="#2B1504" stroke-width="1.8" stroke-opacity=".5"/><path d="${line(p)}" transform="translate(${v ? 2.2 : 0} ${v ? 0 : 2.2})" fill="none" stroke="#FFF3D2" stroke-width="2.4" stroke-opacity=".5" stroke-dasharray="60 7 22 12 90 5"/>`;
    };
    return {
      id,
      shadow: `<path d="${d}" transform="translate(${-26 * lift} ${30 * lift})" fill="#000" opacity=".62" filter="url(#b-s30)"/><path d="${d}" transform="translate(${-7 * lift} ${9 * lift})" fill="#000" opacity=".7" filter="url(#b-s6)"/>`,
      sheet: `<defs><clipPath id="${id}"><path d="${d}"/></clipPath><linearGradient id="${id}-g" x1="0" y1="1" x2="1" y2="0">${stops([[0, tint[2]], [.5, tint[1]], [1, tint[0]]])}</linearGradient></defs>
        <path d="${d}" transform="translate(-2.5 3.5)" fill="#6B4A22"/>
        <path d="${d}" fill="url(#${id}-g)" filter="url(#b-${skin})"/>
        <g clip-path="url(#${id})"><path d="${a}" fill="none" stroke="#FFF4D6" stroke-opacity="${.46 * hair}" stroke-width="1.2"/><path d="${b}" fill="none" stroke="#54300D" stroke-opacity=".34" stroke-width="1.1"/></g>`,
      wear: `<g clip-path="url(#${id})"><path d="${d}" fill="none" stroke="#3D2008" stroke-width="${120 * edge}" stroke-opacity=".46" filter="url(#b-s30)"/><path d="${d}" fill="none" stroke="#2E1704" stroke-width="${22 * edge}" stroke-opacity=".55" filter="url(#b-s6)"/>
        ${folds[0].map((x, i) => fold(x, true, i % 2 === 0)).join('')}${folds[1].map((y, i) => fold(y, false, i % 2 === 1)).join('')}
        <path d="${d}" fill="none" stroke="#F3DDB0" stroke-width="4.5" stroke-opacity=".62"/></g>`,
    };
  };

  /* ------------------------------------------------------------------ ink on the map. Glyphs are drawn around 0,0 = the middle of their foot */
  const chaikin = p => p.flatMap((a, i) => { const b = p[(i + 1) % p.length]; return [lerp(a, b, .25), lerp(a, b, .75)]; });
  const coast = (ctrl, seed, rough = .36, depth = 5) => {
    const r = rng(seed); let p = chaikin(ctrl), k = rough;
    for (let n = 0; n < depth; n++) {
      p = p.flatMap((a, i) => { const b = p[(i + 1) % p.length], dx = b[0] - a[0], dy = b[1] - a[1], m = (r() - .5) * 2 * k; return [a, [(a[0] + b[0]) / 2 - dy * m, (a[1] + b[1]) / 2 + dx * m]]; });
      k *= .84;
    }
    return line(p, true);
  };
  /* sea lines follow every coast at once: wide strokes first, each hollowed out with white (the layer is multiplied onto the paper) */
  const shores = (lands, wash) => {
    const ring = [[74, '#DDD3C4', 2], [55, '#CBBDA8', 2.2], [38, '#B19F86', 2.4], [23, '#8E775B', 2.6], [11, '#654B30', 2.8]]; let s = lands.map(l => `<path d="${l.d}" fill="none" stroke="#B9CDBF" stroke-width="176" stroke-linejoin="round" filter="url(#b-s30)"/>`).join('');
    ring.forEach(([d, c, t], i) => {
      lands.forEach(l => { s += `<path d="${l.d}" fill="none" stroke="${c}" stroke-linejoin="round" stroke-width="${2 * d + t}"/>`; });
      lands.forEach(l => { s += `<path d="${l.d}" fill="none" stroke="${['#EDF1EA', '#E6EDE4', '#DEE8DD', '#D5E2D6', '#CDDCCF'][i]}" stroke-linejoin="round" stroke-width="${2 * d - t}"/>`; });
    });
    lands.forEach((l, i) => {
      s += `<clipPath id="b-land${wash}${i}"><path d="${l.d}"/></clipPath><path d="${l.d}" fill="#fff"/><g clip-path="url(#b-land${wash}${i})"><path d="${l.d}" fill="none" stroke="${l.wash || '#C9B98E'}" stroke-width="58" stroke-opacity=".75" filter="url(#b-s14)"/></g>
        <path d="${l.d}" fill="none" stroke="${INK}" stroke-width="${l.w || 4.4}" stroke-linejoin="round"/><path d="${l.d}" transform="translate(-2 2.4)" fill="none" stroke="${INK}" stroke-width="2.6" stroke-linejoin="round"/>`;
    });
    return s;
  };
  const st = (w = 2.6, f = 'none') => `fill="${f}" stroke="${INK}" stroke-width="${w}" stroke-linejoin="round" stroke-linecap="round"`;
  const mountain = (w, h, seed) => {
    const r = rng(seed), j = v => (r() - .5) * v, px = j(w * .14), L = [[-w / 2, 0]], R = [[px, -h]], G = [[px, -h]];
    for (let i = 1; i < 5; i++) { const t = i / 5; L.push([-w / 2 + (px + w / 2) * t + j(w * .05), -h * Math.pow(t, 1.15) + j(h * .06)]); R.push([px + (w / 2 - px) * t + j(w * .06), -h + h * Math.pow(t, .9) + j(h * .06)]); G.push([px + w * .07 * (i % 2 ? 1 : -.7) + j(w * .05), -h + h * .9 * t]); }
    L.push([px, -h]); R.push([w / 2, 0]);
    let hatch = ''; const N = Math.max(7, Math.round(h / 7));
    for (let i = 1; i < N; i++) { const t = i / N, q = lerp(G[Math.min(3, Math.floor(t * 4))], G[Math.min(4, Math.floor(t * 4) + 1)], t * 4 % 1), l = t * w * .33 * (.7 + r() * .45); hatch += `M${n1(q[0])} ${n1(q[1])}l${n1(-l)} ${n1(Math.min(l * h / (w * .52), -q[1] - 1))}`; }
    return `<path d="${line([...L, ...R.slice(1)], true)}" fill="#fff"/><path d="${hatch}" ${st(1.9)}/><path d="${line(L)}" ${st(3.6)}/><path d="${line(R)}" ${st(2.5)}/><path d="${line(G)}" ${st(2)}/><path d="M${n1(px + w * .14)} ${n1(-h * .58)}l${n1(w * .09)} ${n1(h * .22)}M${n1(px + w * .2)} ${n1(-h * .36)}l${n1(w * .07)} ${n1(h * .17)}" ${st(1.7)}/>`;
  };
  const range = (list, seed) => list.slice().sort((a, b) => a[1] - b[1]).map(([x, y, w, h], i) => `<g transform="translate(${x} ${y})">${mountain(w, h, seed + i * 13)}</g>`).join('');
  const tree = (s, seed) => {
    const r = rng(seed), n = 8, R = s * .5, cy = -s * .86; let d = '';
    for (let i = 0; i <= n; i++) { const a = i / n * 6.283 + .3, q = [Math.cos(a) * R, cy + Math.sin(a) * R * .92]; d += i ? `A${n1(R * .46)} ${n1(R * .44)} 0 0 1 ${n1(q[0])} ${n1(q[1])}` : `M${n1(q[0])} ${n1(q[1])}`; }
    let h = ''; for (let i = 0; i < 5; i++) h += `M${n1(-R * (.95 - i * .13))} ${n1(cy - R * .25 + i * R * .26)}l${n1(R * (.34 + r() * .25))} ${n1(R * .2)}`;
    return `<path d="M${n1(-s * .07)} ${n1(-s * .4)}L${n1(-s * .09)} 0M${n1(s * .07)} ${n1(-s * .4)}L${n1(s * .07)} 0" ${st(2)}/><path d="${d}" ${st(2.3, '#fff')}/><path d="${h}" ${st(1.7)}/><path d="M${n1(-s * .1)} 1h${n1(-s * .5)}M${n1(-s * .16)} 5h${n1(-s * .28)}" ${st(1.5)}/>`;
  };
  const wood = (list, seed) => list.slice().sort((a, b) => a[1] - b[1]).map(([x, y, s], i) => `<g transform="translate(${x} ${y})">${tree(s, seed + i * 7)}</g>`).join('');
  const hill = (w, h) => `<path d="M${-w / 2} 0C${n1(-w * .3)} ${n1(-h * 1.2)} ${n1(w * .2)} ${n1(-h * 1.3)} ${w / 2} 0" ${st(2.4, '#fff')}/><path d="M${n1(-w * .36)} ${n1(-h * .3)}l${n1(w * .05)} ${n1(h * .22)}M${n1(-w * .27)} ${n1(-h * .56)}l${n1(w * .07)} ${n1(h * .36)}M${n1(-w * .17)} ${n1(-h * .76)}l${n1(w * .08)} ${n1(h * .42)}" ${st(1.7)}/>`;
  const hatchV = (x, y, w, h, n) => { let d = ''; for (let i = 0; i < n; i++) d += `M${n1(x + w * i / n)} ${n1(y)}v${n1(h * (1 - .1 * (i % 2)))}`; return `<path d="${d}" ${st(1.5)}/>`; };
  /* a tower: cone or battlement on top, slits, its left third in shade */
  const tower = (x, w, h, top = 'cone', flag) => {
    const roof = top === 'cone' ? `<path d="M${n1(x - w * .68)} ${-h}L${x} ${n1(-h - w * 1.25)}L${n1(x + w * .68)} ${-h}Z" ${st(2.5, '#fff')}/><path d="M${n1(x - w * .1)} ${n1(-h - w * .9)}L${n1(x - w * .46)} ${n1(-h - 2)}M${n1(x - w * .06)} ${n1(-h - w * .7)}L${n1(x - w * .24)} ${n1(-h - 2)}" ${st(1.7)}/>`
      : `<path d="M${n1(x - w * .62)} ${-h}v${n1(-w * .5)}h${n1(w * .25)}v${n1(w * .2)}h${n1(w * .24)}v${n1(-w * .2)}h${n1(w * .26)}v${n1(w * .2)}h${n1(w * .24)}v${n1(-w * .2)}h${n1(w * .25)}v${n1(w * .5)}Z" ${st(2.4, '#fff')}/>`;
    const fy = -h - w * (top === 'cone' ? 1.25 : .5);
    return `<rect x="${n1(x - w / 2)}" y="${-h}" width="${w}" height="${h}" ${st(2.5, '#fff')}/>${hatchV(x - w / 2 + 3, -h + 3, w * .36, h - 5, 4)}${roof}<path d="M${n1(x + w * .12)} ${n1(-h * .72)}v${n1(h * .16)}" ${st(3.4)}/>
      ${flag ? `<path d="M${x} ${n1(fy)}v${n1(-w * .9)}" ${st(2)}/><path d="M${x} ${n1(fy - w * .9)}l${n1(w * .85)} ${n1(w * .2)}l${n1(-w * .85)} ${n1(w * .24)}Z" ${st(1.8, INK)}/>` : ''}`;
  };
  const house = (x, w, h) => `<path d="M${n1(x - w / 2)} 0V${-h}L${n1(x - w * .2)} ${n1(-h * 1.62)}L${n1(x + w * .1)} ${-h}V0Z" ${st(2.3, '#fff')}/><path d="M${n1(x - w * .2)} ${n1(-h * 1.62)}H${n1(x + w * .36)}L${n1(x + w / 2)} ${-h}V0H${n1(x + w * .1)}V${-h}Z" ${st(2.3, '#fff')}/><path d="M${n1(x + w * .1)} ${-h}H${n1(x + w / 2)}" ${st(2)}/>${hatchV(x - w / 2 + 3, -h + 2, w * .3, h - 3, 3)}<path d="M${n1(x + w * .3)} ${n1(-h * .62)}v${n1(h * .28)}" ${st(3)}/>`;
  const wallInk = (x0, x1, h) => { let d = `M${x0} 0V${-h}`; const n = Math.max(3, Math.round((x1 - x0) / 11)), s = (x1 - x0) / n; for (let i = 0; i < n; i++) d += i % 2 ? `h${n1(s)}` : `v-6h${n1(s)}v6`; return `<path d="${d}V0Z" ${st(2.4, '#fff')}/><path d="M${x0 + 6} ${n1(-h * .5)}h9m10 6h10m12-8h9" ${st(1.5)}/>`; };
  const arch = (x, w, h) => { let g = ''; for (let i = 1; i < 4; i++) g += `M${n1(x - w / 2 + w * i / 4)} 0V${n1(-h * .9)}`; return `<path d="M${n1(x - w / 2)} 0V${n1(-h * .6)}A${n1(w / 2)} ${n1(h * .4)} 0 0 1 ${n1(x + w / 2)} ${n1(-h * .6)}V0Z" ${st(2.4, INK)}/><path d="${g}M${n1(x - w / 2)} ${n1(-h * .3)}h${w}M${n1(x - w / 2)} ${n1(-h * .62)}h${w}" fill="none" stroke="#fff" stroke-width="1.7"/>`; };
  const temple = (w, h) => { let c = ''; const n = 5; for (let i = 0; i < n; i++) { const x = -w * .4 + w * .8 * i / (n - 1); c += `<rect x="${n1(x - w * .045)}" y="${n1(-h * .62)}" width="${n1(w * .09)}" height="${n1(h * .5)}" ${st(2, '#fff')}/><path d="M${n1(x - w * .02)} ${n1(-h * .6)}v${n1(h * .46)}" ${st(1.3)}/>`; } return `<path d="M${n1(-w * .56)} 0h${n1(w * 1.12)}v${n1(-h * .06)}h${n1(-w * 1.12)}ZM${n1(-w * .5)} ${n1(-h * .06)}h${w}v${n1(-h * .06)}h${-w}Z" ${st(2.2, '#fff')}/>${c}<path d="M${n1(-w * .5)} ${n1(-h * .62)}h${w}v${n1(-h * .1)}h${-w}Z" ${st(2.3, '#fff')}/><path d="M${n1(-w * .54)} ${n1(-h * .72)}L0 ${-h}L${n1(w * .54)} ${n1(-h * .72)}Z" ${st(2.7, '#fff')}/><path d="M${n1(-w * .3)} ${n1(-h * .76)}l${n1(w * .2)} ${n1(-h * .1)}M${n1(-w * .2)} ${n1(-h * .76)}l${n1(w * .14)} ${n1(-h * .08)}M${n1(-w * .1)} ${n1(-h * .76)}l${n1(w * .07)} ${n1(-h * .05)}" ${st(1.6)}/>`; };
  const ship = (s, dir = 1, seed = 1) => `<g transform="scale(${s * dir} ${s})"><path d="M-40 -8C-36 6 -26 12 -8 12H20C32 12 40 2 46 -14L30 -8H-22L-26 -16H-42Z" ${st(2.6, '#fff')}/><path d="M-32 0H34M-26 6H28" ${st(1.6)}/><path d="M-16 -8V-58M8 -8V-70M28 -8V-50" ${st(2.3)}/><path d="M-28 -50C-18 -44 -10 -44 -2 -50C2 -38 0 -26 -4 -18C-12 -24 -20 -24 -28 -18C-32 -28 -32 -40 -28 -50Z" ${st(2.3, '#fff')}/><path d="M-4 -64C4 -58 14 -58 22 -64C26 -50 24 -34 20 -24C10 -30 4 -30 -4 -24C-8 -36 -8 -52 -4 -64Z" ${st(2.3, '#fff')}/><path d="M20 -46C26 -42 32 -42 38 -46C40 -38 40 -28 36 -20C30 -24 26 -24 20 -20Z" ${st(2.2, '#fff')}/><path d="M-24 -44C-28 -36 -28 -28 -25 -22M-20 -44C-23 -36 -23 -30 -21 -24M0 -58C-4 -46 -4 -36 -1 -28M4 -58C1 -46 1 -38 3 -30" ${st(1.5)}/><path d="M8 -70l16 4l-16 5M-16 -58l13 3l-13 4" ${st(1.8, INK)}/><path d="M-56 16c6 -5 12 -5 18 0s12 5 18 0s12 -5 18 0s12 5 18 0s12 -5 18 0s12 5 18 0" ${st(1.9)}/></g>`;
  const waves = (list) => list.map(([x, y, s = 1]) => `<path d="M${x} ${y}c${4 * s} ${-5 * s} ${9 * s} ${-5 * s} ${13 * s} 0s${9 * s} ${5 * s} ${13 * s} 0s${9 * s} ${-5 * s} ${13 * s} 0" ${st(1.9)} stroke-opacity=".7"/>`).join('');
  /* a hill with a fire on it and smoke signals going up */
  const beacon = (s = 1, seed = 2) => `<g transform="scale(${s})"><path d="M-46 0C-34 -34 -14 -46 2 -46C20 -46 36 -28 48 0" ${st(2.6, '#fff')}/><path d="M-34 -12l8 10M-28 -22l12 18M-18 -32l14 24M-8 -38l10 20" ${st(1.7)}/><path d="M-12 -46L14 -52M-12 -52L14 -46" ${st(3)}/><path d="M1 -51C-12 -60 -4 -68 -2 -76C8 -70 14 -60 1 -51Z" ${st(2.3, '#fff')}/>
    ${[[7, -94, 11], [-6, -120, 16], [12, -154, 22]].map(([x, y, q]) => `<path d="M${x - q} ${y + q * .4}A${n1(q * .6)} ${n1(q * .55)} 0 0 1 ${n1(x - q * .5)} ${n1(y - q * .5)}A${n1(q * .7)} ${n1(q * .62)} 0 0 1 ${n1(x + q * .7)} ${n1(y - q * .4)}A${n1(q * .6)} ${n1(q * .5)} 0 0 1 ${x + q} ${n1(y + q * .45)}A${n1(q * 1.3)} ${n1(q * .5)} 0 0 1 ${x - q} ${n1(y + q * .4)}Z" ${st(2.3, '#fff')}/><path d="M${n1(x - q * .6)} ${n1(y + q * .2)}h${n1(q * .6)}" ${st(1.5)}/>`).join('')}</g>`;
  /* a lookout on a rock: a gallery at the top and a spyglass */
  const lookout = (s = 1) => `<g transform="scale(${s})"><path d="M-50 0C-42 -18 -30 -24 -16 -26H18C32 -22 42 -14 50 0" ${st(2.6, '#fff')}/><path d="M-38 -8l6 7M-30 -16l10 14M-20 -20l10 16" ${st(1.7)}/><path d="M-15 -26L-10 -92H12L17 -26Z" ${st(2.6, '#fff')}/><path d="M-10 -32L-7 -88M-5 -32L-3 -88" ${st(1.5)}/><path d="M4 -52v-10M2 -74v-8" ${st(3.4)}/><path d="M-20 -92H22V-99H-20Z" ${st(2.4, '#fff')}/><path d="M-13 -99V-116M1 -99V-116M15 -99V-116" ${st(2.3)}/><path d="M-20 -116L1 -138L22 -116Z" ${st(2.6, '#fff')}/><path d="M-4 -131L-13 -118M0 -130L-5 -118" ${st(1.6)}/><path d="M6 -107L34 -120L37 -113L8 -102Z" ${st(2.3, '#fff')}/><path d="M34 -120L44 -128M37 -113L50 -116M38 -117L54 -123" ${st(1.7)}/></g>`;
  const rose = (R) => { let s = `<circle r="${R * .62}" ${st(2.2)}/><circle r="${R * .55}" ${st(1.5)}/><circle r="${R * .3}" ${st(1.6)}/>`; const pt = (a, r) => [Math.sin(a) * r, -Math.cos(a) * r]; [[16, .5, .1], [8, .7, .15], [4, 1, .19]].forEach(([n, o, i]) => { for (let k = 0; k < n; k++) { if (n > 4 && k % 2 === 0) continue; const a = k / n * 6.2832, t = pt(a, R * o), l = pt(a - .7, R * i), r = pt(a + .7, R * i); s += `<path d="${line([[0, 0], l, t], true)}" ${st(2, INK)}/><path d="${line([[0, 0], r, t], true)}" ${st(2, '#fff')}/>`; } }); return s + `<path d="M0 ${-R * 1.06}c-9 -10 -9 -20 0 -32c9 12 9 22 0 32M-4 ${-R * 1.1}c-14 2 -20 -6 -16 -14M4 ${-R * 1.1}c14 2 20 -6 16 -14" ${st(2.4, '#fff')}/>`; };
  const rhumbs = (x, y, n, len) => { let d = ''; for (let i = 0; i < n; i++) { const a = i / n * 6.2832 + .05; d += `M${x} ${y}l${n1(Math.cos(a) * len)} ${n1(Math.sin(a) * len)}`; } return `<path d="${d}" fill="none" stroke="#CDBFAB" stroke-width="1.7"/>`; };
  const neatline = (w, h, m = 46) => `<rect x="${m}" y="${m}" width="${w - 2 * m}" height="${h - 2 * m}" ${st(3)}/><rect x="${m + 9}" y="${m + 9}" width="${w - 2 * m - 18}" height="${h - 2 * m - 18}" fill="none" stroke="${INK}" stroke-width="10" stroke-dasharray="52 52"/><rect x="${m + 18}" y="${m + 18}" width="${w - 2 * m - 36}" height="${h - 2 * m - 36}" ${st(2)}/>`;

  /* ------------------------------------------------------------------ brass things */
  /* a name plate. Quiet ones are dark enamel with raised brass letters; the hot one is polished all over with the letters cut in */
  const plate = ({ x, y, text, size = 36, hot = false, rot = 0, lines = null, minW = 0 }) => {
    const rows = lines || [text], tw = Math.max(minW, ...rows.map(t => textW(t, size))), w = tw + size * 2.1, lh = size * 1.06, h = rows.length * lh + size * .78, c = size * .32;
    const scoop = (i) => { const W = w / 2 - i, H = h / 2 - i, k = c; return `M${n1(-W + k)} ${n1(-H)}H${n1(W - k)}A${n1(k)} ${n1(k)} 0 0 0 ${n1(W)} ${n1(-H + k)}V${n1(H - k)}A${n1(k)} ${n1(k)} 0 0 0 ${n1(W - k)} ${n1(H)}H${n1(-W + k)}A${n1(k)} ${n1(k)} 0 0 0 ${n1(-W)} ${n1(H - k)}V${n1(-H + k)}A${n1(k)} ${n1(k)} 0 0 0 ${n1(-W + k)} ${n1(-H)}Z`; };
    const t = (fill, dx, dy, o = 1) => rows.map((s, i) => `<text class="name" x="${n1(dx + size * .02)}" y="${n1(dy + size * .36 + (i - (rows.length - 1) / 2) * lh)}" font-size="${size}" letter-spacing="${n1(size * .045)}" text-anchor="middle" fill="${fill}" fill-opacity="${o}">${s}</text>`).join('');
    const nail = sx => `<g transform="translate(${n1(sx * (w / 2 - size * .52))} 0)"><circle cx="-2" cy="3" r="${n1(size * .2)}" fill="#000" opacity=".5"/><circle r="${n1(size * .18)}" fill="url(#b-ball)" stroke="#2A1604" stroke-width="1.2"/></g>`;
    return `<g transform="translate(${x} ${y}) rotate(${rot})" data-w="${n1(w)}" data-h="${n1(h)}">
      <path d="${scoop(0)}" transform="translate(-12 15)" fill="#000" opacity=".55" filter="url(#b-s6)"/><path d="${scoop(0)}" transform="translate(-4 7)" fill="#000" opacity=".6" filter="url(#b-s3)"/>
      <g ${hot ? '' : 'filter="url(#b-patina)"'}><path d="${scoop(0)}" transform="translate(-1.5 5)" fill="#3B220A"/><path d="${scoop(0)}" transform="translate(-.8 2.6)" fill="#7D5420"/>
      <path d="${scoop(0)}" fill="url(#b-${hot ? 'hot' : 'rim'})"/></g>
      ${hot ? `<path d="${scoop(5)}" fill="none" stroke="#FFF7D6" stroke-width="1.6" stroke-opacity=".8"/><path d="${scoop(8)}" fill="none" stroke="#5E3A0C" stroke-width="2"/>
        ${t('#FFF6CF', -1.1, 1.9)}${t('#2C1503', 0, 0)}`
      : `<path d="${scoop(5.5)}" fill="url(#b-enamel)" stroke="#2A1604" stroke-width="1.6"/><path d="${scoop(6.5)}" transform="translate(0 1)" fill="none" stroke="#FFE7AE" stroke-width=".9" stroke-opacity=".3"/>
        ${t('#000', -2, 2.6, .8)}${t('url(#b-letter)', 0, 0)}`}
      ${nail(-1)}${nail(1)}</g>`;
  };

  /* a pin stuck in the sheet at x,y. `tie` = how far up the shaft the thread is wound */
  const TIE = 20;
  const pin = ({ x, y, h = 58, r = 15, lean = 8, tied = false }) => {
    const hx = x + lean, hy = y - h, q = TIE / h, tx = x + lean * q, ty = y - TIE;
    return `<path d="M${x} ${y}L${n1(x - h * .78)} ${n1(y + h * .34)}" stroke="#140800" stroke-width="5" stroke-opacity=".5" stroke-linecap="round" filter="url(#b-s3)"/><ellipse cx="${n1(x - h * .84)}" cy="${n1(y + h * .36)}" rx="${r}" ry="${n1(r * .72)}" fill="#140800" opacity=".55" filter="url(#b-s3)"/>
      <ellipse cx="${x - 1}" cy="${y + 1}" rx="6" ry="3.4" fill="#1A0A00" opacity=".8"/>
      <path d="M${x} ${y}L${hx} ${hy}" stroke="#2A1604" stroke-width="6.4" stroke-linecap="round"/><path d="M${x} ${y - 1}L${hx} ${hy}" stroke="#B98534" stroke-width="4"/><path d="M${x + 1.1} ${y - 2}L${hx + 1.1} ${hy}" stroke="#FFF0BE" stroke-width="1.4"/>
      ${tied ? [0, 4.4, 8.8].map(o => `<path d="M${n1(tx - 6 + o * .1)} ${n1(ty + 4 - o)}q6 4.6 12.4 -1.4" fill="none" stroke="#5E1004" stroke-width="6"/><path d="M${n1(tx - 6 + o * .1)} ${n1(ty + 3.6 - o)}q6 4.6 12.4 -1.4" fill="none" stroke="#F0512B" stroke-width="3.8"/><path d="M${n1(tx + 1)} ${n1(ty + 5 - o)}q3 .4 5 -2.4" fill="none" stroke="#FFB08E" stroke-width="1.5"/>`).join('') : ''}
      <ellipse cx="${hx - .6}" cy="${hy + r * .82}" rx="${n1(r * .62)}" ry="${n1(r * .34)}" fill="url(#b-bronze)" stroke="#2A1604" stroke-width="1.3"/>
      <circle cx="${hx}" cy="${hy}" r="${r}" fill="url(#b-ball)" stroke="#2A1604" stroke-width="1.6"/><ellipse cx="${n1(hx + r * .3)}" cy="${n1(hy - r * .42)}" rx="${n1(r * .24)}" ry="${n1(r * .16)}" fill="#fff" opacity=".95"/><path d="M${n1(hx - r * .74)} ${n1(hy + r * .3)}A${n1(r * .82)} ${n1(r * .82)} 0 0 0 ${n1(hx - r * .1)} ${n1(hy + r * .8)}" fill="none" stroke="#D9A24A" stroke-width="1.8" stroke-opacity=".7"/>`;
  };
  /* where a thread leaves a pin */
  const tie = ({ x, y, h = 58, lean = 8 }) => [x + lean * TIE / h, y - TIE + 2];
  /* the route: a twisted thread, tight between its points. It hangs a little over the paper, so its shadow is beside it */
  const thread = (p, w = 7) => { const d = line(p); return `<path d="${d}" transform="translate(-11 15)" fill="none" stroke="#180700" stroke-width="${w}" stroke-opacity=".55" filter="url(#b-s3)"/><path d="${d}" fill="none" stroke="#FF6A38" stroke-width="${w * 3.4}" stroke-opacity=".34" filter="url(#b-s6)"/>
    <path d="${d}" fill="none" stroke="#4E0D02" stroke-width="${w + 2.6}" stroke-linecap="round"/><path d="${d}" fill="none" stroke="#F0512B" stroke-width="${w}" stroke-linecap="round"/><path d="${d}" fill="none" stroke="#8E1F0A" stroke-width="${w}" stroke-dasharray="2 7.5" stroke-opacity=".75"/><path d="${d}" transform="translate(.8 -1.5)" fill="none" stroke="#FF9A74" stroke-width="${n1(w * .32)}" stroke-dasharray="6 3.5" stroke-dashoffset="2"/>`; };

  /* ------------------------------------------------------------------ the agent: a wind-up brass robot on a game-piece base. 0,0 = the middle of its foot on the table.
     face 1 looks right, -1 looks left (the light stays on the right) · pose walk | read | pass | lens · hat = the cook · name goes on the base */
  const gear = (x, y, r, n, a = 0) => { let p = []; for (let i = 0; i < n; i++) for (const [o, q] of [[-.3, .8], [-.2, 1], [.2, 1], [.3, .8]]) { const t = (i + o) / n * 6.2832 + a; p.push([x + Math.cos(t) * r * q, y + Math.sin(t) * r * q]); } return `<path d="${line(p, true)}" fill="url(#b-disc)" stroke="#1C0E03" stroke-width="1.6"/><circle cx="${x}" cy="${y}" r="${n1(r * .5)}" fill="none" stroke="#3A230A" stroke-width="1.6"/><circle cx="${x}" cy="${y}" r="${n1(r * .2)}" fill="#1C0E03"/>`; };
  const robot = ({ face = 1, pose = 'walk', hat = false, name = '', head = 0 } = {}) => {
    const m = face < 0 ? 'm' : '', g = id => `url(#b-${id}${m})`, wallH = name ? 60 : 32, lx = face;   /* lx: which way the light is, in the robot's own space */
    const o = 'stroke="#1E0F03" stroke-width="2.6" stroke-linejoin="round"';
    const tube = (d, w) => `<path d="${d}" fill="none" stroke="#1E0F03" stroke-width="${w + 5}" stroke-linecap="round"/><path d="${d}" fill="none" stroke="#7C5119" stroke-width="${w}" stroke-linecap="round"/><path d="${d}" transform="translate(${1.8 * lx} -1.8)" fill="none" stroke="#C69239" stroke-width="${n1(w * .6)}" stroke-linecap="round"/><path d="${d}" transform="translate(${4 * lx} -4)" fill="none" stroke="#FFEDB6" stroke-width="${n1(w * .2)}" stroke-linecap="round"/><path d="${d}" fill="none" stroke="#1E0F03" stroke-width="${w}" stroke-dasharray="2.4 8.4" stroke-opacity=".6"/>`;
    const joint = (x, y, r) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${g('ball')}" ${o}/><circle cx="${n1(x + 5 * lx)}" cy="${n1(y - r * .4)}" r="${n1(r * .16)}" fill="#fff" opacity=".9"/>`;
    const claw = (x, y, a) => `<g transform="translate(${x} ${y}) rotate(${a})">${['M4 -5C12 -22 30 -20 33 -5', 'M4 5C12 22 30 20 33 5'].map(d => `<path d="${d}" fill="none" stroke="#1E0F03" stroke-width="13" stroke-linecap="round"/><path d="${d}" fill="none" stroke="#B9822F" stroke-width="8" stroke-linecap="round"/><path d="${d}" transform="translate(1 -1.6)" fill="none" stroke="#FFE6A4" stroke-width="2.4" stroke-linecap="round"/>`).join('')}<rect x="-13" y="-13" width="20" height="26" rx="5" fill="${g('shade')}" stroke="none"/><rect x="-13" y="-13" width="20" height="26" rx="5" fill="#A87428" ${o}/><path d="M-9 -8h12" stroke="#FFEDB6" stroke-width="3" stroke-linecap="round"/></g>`;
    const P = {
      walk: { near: [[-70, -210], [-112, -172], [-88, -122], 62], far: [[72, -210], [122, -182], [140, -146], 20] },
      read: { near: [[-70, -210], [-112, -172], [-88, -122], 62], far: [[72, -210], [128, -196], [166, -232], -32] },
      pass: { near: [[-70, -210], [-112, -172], [-88, -122], 62], far: [[72, -210], [126, -180], [152, -214], -38] },
      lens: { near: [[-70, -210], [-112, -172], [-88, -122], 62], far: [[72, -210], [134, -172], [140, -214], -96] },
    }[pose];
    const arm = a => tube(`M${a[0]}Q${a[1]} ${a[2]}`, 21) + claw(a[2][0], a[2][1], a[3]);
    const boot = (x, y) => `<path d="M${x - 24} ${y + 8}C${x - 28} ${y - 20} ${x - 14} ${y - 26} ${x} ${y - 26}C${x + 18} ${y - 26} ${x + 42} ${y - 16} ${x + 44} ${y + 8}C${x + 30} ${y + 17} ${x - 12} ${y + 17} ${x - 24} ${y + 8}Z" fill="${g('brass')}" ${o}/><path d="M${x - 24} ${y + 4}C${x - 8} ${y + 13} ${x + 28} ${y + 13} ${x + 44} ${y + 4}" fill="none" stroke="#1E0F03" stroke-width="2" stroke-opacity=".7"/>`;
    const leg = (x, y) => `<rect x="${x - 17}" y="${y - 62}" width="34" height="56" fill="${g('bronze')}" ${o}/>${[-50, -36, -22].map(k => `<path d="M${x - 17} ${y + k}q17 7 34 0" fill="none" stroke="#1E0F03" stroke-width="2" stroke-opacity=".75"/>`).join('')}`;
    const key = `<g><rect x="-122" y="-168" width="50" height="17" rx="3" fill="${g('shade')}"/><rect x="-122" y="-168" width="50" height="17" rx="3" fill="#8A5C20" ${o}/><path d="M-118 -163h42" stroke="#FFE6A4" stroke-width="3"/>
      ${[['#3E250B', -4, 4], [g('disc'), 0, 0]].map(([c, dx, dy]) => `<path transform="translate(${dx} ${dy})" fill-rule="evenodd" d="M-130 -160C-118 -168 -98 -184 -100 -208C-102 -232 -124 -240 -142 -232C-164 -222 -164 -196 -150 -180C-145 -173 -142 -166 -142 -160C-142 -154 -145 -147 -150 -140C-164 -124 -164 -98 -142 -88C-124 -80 -102 -88 -100 -112C-98 -136 -118 -152 -130 -160ZM-130 -216a15 15 0 1 1 -.1 0ZM-130 -134a15 15 0 1 1 -.1 0Z" fill="${c}" ${o}/>`).join('')}
      <path d="M-106 -222C-116 -234 -132 -234 -144 -226M-106 -100C-108 -94 -114 -89 -122 -87" fill="none" stroke="#FFF4CC" stroke-width="3.4" stroke-linecap="round" stroke-opacity=".85"/></g>`;
    const torso = `<path d="M-64 -78C-82 -112 -88 -184 -72 -224Q-67 -236 -54 -236H54Q67 -236 72 -224C88 -184 82 -112 64 -78Q60 -70 50 -70H-50Q-60 -70 -64 -78Z" fill="${g('brass')}" ${o}/><path d="M-64 -78C-82 -112 -88 -184 -72 -224Q-67 -236 -54 -236H54Q67 -236 72 -224C88 -184 82 -112 64 -78Q60 -70 50 -70H-50Q-60 -70 -64 -78Z" fill="${g('shade')}"/>
      ${[[-212, 78], [-96, 71]].map(([y, w]) => `<path d="M${-w} ${y - 8}Q0 ${y + 12} ${w} ${y - 8}V${y + 8}Q0 ${y + 28} ${-w} ${y + 8}Z" fill="${g('bronze')}" ${o}/>${[-.78, -.5, -.18, .18, .5, .78].map(t => `<circle cx="${n1(t * w)}" cy="${n1(y + 10 * (1 - t * t))}" r="4" fill="${g('ball')}" stroke="#1E0F03" stroke-width="1.2"/>`).join('')}`).join('')}
      <circle cx="14" cy="-148" r="39" fill="${g('disc')}" ${o}/><circle cx="14" cy="-148" r="30" fill="#120903" stroke="#1E0F03" stroke-width="2"/><clipPath id="b-port${m}"><circle cx="14" cy="-148" r="29"/></clipPath><g clip-path="url(#b-port${m})">${gear(4, -139, 20, 10)}${gear(31, -163, 14, 8, .3)}<path d="M-16 -148A30 30 0 0 1 14 -178H44L-10 -124Z" fill="#DCEFFF" opacity=".13"/></g>${[0, 1, 2, 3, 4, 5, 6, 7].map(i => `<circle cx="${n1(14 + Math.cos(i * .785 + .39) * 34.5)}" cy="${n1(-148 + Math.sin(i * .785 + .39) * 34.5)}" r="2.3" fill="#3A230A"/>`).join('')}<path d="M${14 + 22 * lx} -166A29 29 0 0 ${lx > 0 ? 1 : 0} ${14 + 28 * lx} -150" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" opacity=".8"/>`;
    const toque = `<g transform="translate(-4 -366) rotate(-5)"><path d="M-66 8C-70 -20 -70 -34 -66 -48Q0 -30 66 -48C70 -34 70 -20 66 8Q0 30 -66 8Z" fill="${g('linen')}" stroke="#4A3820" stroke-width="2.6"/><path d="M-66 -44C-104 -52 -112 -98 -78 -112C-78 -148 -30 -160 -10 -140C14 -164 66 -152 70 -118C108 -110 104 -54 66 -44Q0 -24 -66 -44Z" fill="${g('linen')}" stroke="#4A3820" stroke-width="2.6"/><path d="M-42 -40C-48 -66 -50 -84 -60 -98M-14 -35C-16 -66 -14 -90 -18 -112M16 -35C18 -66 22 -88 28 -108M44 -40C48 -62 56 -78 62 -90" fill="none" stroke="#6E5836" stroke-width="2.6" stroke-opacity=".62" stroke-linecap="round"/><path d="M-66 -40Q0 -20 66 -40" fill="none" stroke="#6E5836" stroke-width="3" stroke-opacity=".5"/></g>`;
    const headG = `<g transform="rotate(${head} 0 -244)"><rect x="-30" y="-260" width="60" height="30" fill="${g('bronze')}" ${o}/><path d="M-30 -250q30 12 60 0" fill="none" stroke="#1E0F03" stroke-width="2" stroke-opacity=".7"/>
      ${hat ? '' : `<path d="M-8 -370V-396" stroke="#1E0F03" stroke-width="9"/><path d="M-8 -370V-396" stroke="#C69239" stroke-width="4.5"/>${joint(-8, -406, 11)}`}
      <ellipse cx="-88" cy="-312" rx="13" ry="25" fill="${g('bronze')}" ${o}/><ellipse cx="-92" cy="-312" rx="7" ry="15" fill="${g('disc')}" stroke="#1E0F03" stroke-width="1.8"/>
      <path d="M-86 -318C-86 -356 -58 -376 0 -376C58 -376 86 -356 86 -318V-280C86 -262 74 -254 56 -254H-56C-74 -254 -86 -262 -86 -280Z" fill="${g('brass')}" ${o}/><path d="M-86 -318C-86 -356 -58 -376 0 -376C58 -376 86 -356 86 -318V-280C86 -262 74 -254 56 -254H-56C-74 -254 -86 -262 -86 -280Z" fill="${g('shade')}"/>
      <path d="M-84 -334Q0 -318 84 -334" fill="none" stroke="#1E0F03" stroke-width="2.2" stroke-opacity=".55"/><path d="M-84 -331.5Q0 -315.500 84 -331.5" fill="none" stroke="#FFEDB6" stroke-width="1.4" stroke-opacity=".5"/>
      <rect x="-42" y="-346" width="122" height="76" rx="35" fill="${g('disc')}" ${o}/><rect x="-34" y="-338" width="106" height="60" rx="28" fill="${g('pit')}" stroke="#1E0F03" stroke-width="2"/>
      <circle cx="-3" cy="-308" r="40" fill="url(#b-halo)"/><circle cx="44" cy="-308" r="38" fill="url(#b-halo)"/>
      <circle cx="-3" cy="-308" r="18.500" fill="url(#b-glass)" stroke="#0A1A28" stroke-width="2"/><circle cx="44" cy="-308" r="17" fill="url(#b-glass)" stroke="#0A1A28" stroke-width="2"/><circle cx="${n1(-3 + 6 * lx)}" cy="-315" r="4" fill="#fff"/><circle cx="${n1(44 + 6 * lx)}" cy="-315" r="3.700" fill="#fff"/>
      <path d="M${62 * lx} -364C${74 * lx} -358 ${80 * lx} -346 ${81 * lx} -330" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" opacity=".7"/></g>`;
    const glass = pose === 'lens' ? `<g><path d="M140 -222L122 -262" stroke="#1E0F03" stroke-width="19" stroke-linecap="round"/><path d="M140 -222L122 -262" stroke="#5A3115" stroke-width="13" stroke-linecap="round"/><path d="M143 -226L126 -263" stroke="#B87845" stroke-width="3" stroke-linecap="round"/>
      <circle cx="98" cy="-310" r="55" fill="url(#b-lens)"/><circle cx="92" cy="-309" r="52" fill="url(#b-halo)" opacity=".7"/><circle cx="92" cy="-309" r="30" fill="url(#b-glass)" stroke="#0A1A28" stroke-width="2.5"/><circle cx="${n1(92 + 10 * lx)}" cy="-320" r="7" fill="#fff"/>
      <circle cx="98" cy="-310" r="55" fill="none" stroke="#1E0F03" stroke-width="15"/><circle cx="98" cy="-310" r="55" fill="none" stroke="${g('disc')}" stroke-width="10.500"/><path d="M${98 + 20 * lx} -361A55 55 0 0 ${lx > 0 ? 1 : 0} ${98 + 51 * lx} -331" fill="none" stroke="#FFFBE6" stroke-width="4" stroke-linecap="round"/><path d="M68 -336A40 40 0 0 1 92 -350" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".55"/></g>` : '';
    const ao = `<ellipse cx="0" cy="-238" rx="62" ry="10" fill="#120700" opacity=".55" filter="url(#b-s3)"/>`;
    const body = `${key}${pose === 'lens' ? '' : arm(P.far)}${leg(32, -8)}${boot(32, -8)}${leg(-26, 2)}${boot(-26, 2)}<ellipse cx="2" cy="-68" rx="56" ry="12" fill="#1A0C02"/>${torso}${ao}${joint(74, -210, 19)}${headG}${pose === 'lens' ? arm(P.far) + joint(74, -210, 19) + glass : ''}${arm(P.near)}${joint(-72, -210, 24)}`;
    const R = 122, r = 46, arc = (y, k = 0) => `M${-R + k} ${y}A${R - k} ${r} 0 0 0 ${R - k} ${y}`;
    const base = `<path d="M${-R} ${-wallH}V0A${R} ${r} 0 0 0 ${R} 0V${-wallH}Z" fill="url(#b-brass)" stroke="#1E0F03" stroke-width="2.8"/><path d="M${-R} ${-wallH}V0A${R} ${r} 0 0 0 ${R} 0V${-wallH}Z" fill="url(#b-shade)"/>
      <ellipse cx="0" cy="${-wallH}" rx="${R}" ry="${r}" fill="url(#b-disc)" stroke="#1E0F03" stroke-width="2.4"/><ellipse cx="0" cy="${-wallH}" rx="${R - 3}" ry="${r - 2}" fill="none" stroke="#FFF2C8" stroke-width="1.8" stroke-opacity=".7"/><ellipse cx="0" cy="${-wallH + 1}" rx="${R - 15}" ry="${r - 7}" fill="#4A2E0E" fill-opacity=".62" stroke="#1E0F03" stroke-width="2.2"/><ellipse cx="-16" cy="${-wallH + 4}" rx="86" ry="29" fill="#140800" opacity=".55" filter="url(#b-s6)"/>
      ${name ? `<path d="M${-R + 1} ${-wallH + 9}A${R - 1} ${r} 0 0 0 ${R - 1} ${-wallH + 9}V-7A${R - 1} ${r} 0 0 1 ${-R + 1} -7Z" fill="url(#b-enamel)" stroke="#1E0F03" stroke-width="2"/><path d="${arc(-wallH + 11, 2)}" fill="none" stroke="#FFE7AE" stroke-width="1.2" stroke-opacity=".4"/>
        <path id="b-nm-${name}" d="M${-R + 2} ${n1(-wallH * .26)}A${R - 2} ${r} 0 0 0 ${R - 2} ${n1(-wallH * .26)}" fill="none"/>${[['#000', -2, 2.6], ['url(#b-letter)', 0, 0]].map(([c, dx, dy]) => `<text class="name" font-size="40" letter-spacing="2.5" fill="${c}" transform="translate(${dx} ${dy})" text-anchor="middle"><textPath href="#b-nm-${name}" startOffset="50%">${name}</textPath></text>`).join('')}` : `<path d="${arc(-wallH * .5)}" fill="none" stroke="#1E0F03" stroke-width="2" stroke-opacity=".6"/><path d="${arc(-wallH * .5 + 2)}" fill="none" stroke="#FFEDB6" stroke-width="1.3" stroke-opacity=".5"/>`}`;
    return `<g filter="url(#b-polish)">${base}<g transform="translate(0 ${-wallH}) scale(${face} 1)">${body}</g></g>${hat ? `<g transform="translate(0 ${-wallH}) scale(${face} 1) rotate(${head} 0 -244)">${toque}</g>` : ''}`;
  };
  /* the robot where it stands: cast shadow on the table, then itself */
  let bot = 0;
  const stand = (x, y, s, opt = {}, { sx = -.74, sy = .27, dark = .88 } = {}) => {
    const id = `b-bot${++bot}`, mk = robot(opt), plain = mk.replace(/filter="url\(#b-polish\)"/, '').replace(/id="b-(port|nm)[^"]*"/g, '').replace(/fill="url\(#b-halo\)"/g, 'fill="none"');
    return `<defs><filter id="${id}-c" x="-40%" y="-40%" width="180%" height="180%" color-interpolation-filters="sRGB"><feColorMatrix type="matrix" values="0 0 0 0 .07  0 0 0 0 .03  0 0 0 0 .01  0 0 0 1 0"/><feGaussianBlur stdDeviation="${n1(5.5 * s)}"/></filter><linearGradient id="${id}-f" gradientUnits="userSpaceOnUse" x1="${x}" y1="0" x2="${n1(x + 470 * s * sx)}" y2="0">${stops([[0, '#fff'], [.5, '#d0d0d0'], [1, '#7a7a7a']])}</linearGradient><mask id="${id}-m" maskUnits="userSpaceOnUse" x="0" y="0" width="1920" height="1080"><rect width="1920" height="1080" fill="url(#${id}-f)"/></mask></defs>
      <g mask="url(#${id}-m)" opacity="${dark}"><g filter="url(#${id}-c)"><g transform="matrix(${s} 0 ${n1(-sx * s * 1000) / 1000} ${n1(-sy * s * 1000) / 1000} ${x} ${y})">${plain}</g></g></g>
      <ellipse cx="${n1(x - 14 * s)}" cy="${n1(y + 9 * s)}" rx="${n1(132 * s)}" ry="${n1(50 * s)}" fill="#0C0400" opacity=".72" filter="url(#b-s6)"/>
      <g transform="translate(${x} ${y}) scale(${s})">${mk}</g>`;
  };

  /* ------------------------------------------------------------------ marks */
  /* a wax seal; the drawing's greys are heights. PASS in green; the file's own seal is amber with a compass star */
  const seal = ({ x, y, r = 92, text = '', wax = 'good', rot = -8, seed = 3 }) => {
    const q = rng(seed), blob = []; const ph = [q() * 6, q() * 6, q() * 6];
    for (let i = 0; i < 120; i++) { const a = i / 120 * 6.2832, k = 1 + .045 * Math.sin(3 * a + ph[0]) + .04 * Math.sin(5 * a + ph[1]) + .02 * Math.sin(9 * a + ph[2]); blob.push([Math.cos(a) * r * k, Math.sin(a) * r * k]); }
    const d = line(blob, true), star = [...Array(16)].map((_, i) => { const a = i / 16 * 6.2832 - 1.5708, k = i % 2 ? .13 : i % 4 ? .3 : .52; return [Math.cos(a) * r * k, Math.sin(a) * r * k]; });
    return `<g transform="translate(${x} ${y}) rotate(${rot})"><path d="${d}" transform="translate(${n1(-r * .12)} ${n1(r * .15)})" fill="#0E0500" opacity=".62" filter="url(#b-s6)"/><path d="${d}" transform="translate(${n1(-r * .04)} ${n1(r * .05)})" fill="#0E0500" opacity=".7" filter="url(#b-s3)"/>
      <g filter="url(#b-wax-${wax})"><path d="${d}" fill="#8c8c8c"/><path d="${d}" transform="scale(.93)" fill="#c4c4c4"/><circle r="${n1(r * .77)}" fill="#e4e4e4"/><circle r="${n1(r * .71)}" fill="#8a8a8a"/><circle r="${n1(r * .645)}" fill="none" stroke="#b4b4b4" stroke-width="${n1(r * .03)}"/>
      ${text ? `<text class="name" y="${n1(r * .17)}" font-size="${n1(r * .5)}" text-anchor="middle" letter-spacing="${n1(r * .012)}" fill="#ececec">${text}</text>` : `<path d="${line(star, true)}" fill="#dcdcdc"/><circle r="${n1(r * .1)}" fill="#8a8a8a"/>`}</g>${text ? `<text class="name" y="${n1(r * .17)}" font-size="${n1(r * .5)}" text-anchor="middle" letter-spacing="${n1(r * .012)}" fill="#F7FFEC" fill-opacity=".94">${text}</text>` : ''}</g>`;
  };
  /* a rubber stamp in crimson ink: goes in a layer that is multiplied onto the paper */
  const stamp = ({ x, y, rows = ['SENT BACK'], size = 56, rot = -9 }) => { const w = Math.max(...rows.map(t => textW(t, size))) + size * 1.1, h = size * (.68 + 1.04 * rows.length); return `<g transform="translate(${x} ${y}) rotate(${rot})"><g filter="url(#b-stamp)" fill="none" stroke="#B3121F"><rect x="${n1(-w / 2)}" y="${n1(-h / 2)}" width="${n1(w)}" height="${n1(h)}" rx="${n1(size * .2)}" stroke-width="${n1(size * .13)}"/><rect x="${n1(-w / 2 + size * .19)}" y="${n1(-h / 2 + size * .19)}" width="${n1(w - size * .38)}" height="${n1(h - size * .38)}" rx="${n1(size * .1)}" stroke-width="${n1(size * .045)}"/>${rows.map((t, i) => `<text class="name" x="${n1(size * .02)}" y="${n1(size * (.355 + (i - (rows.length - 1) / 2) * 1.04))}" font-size="${size}" letter-spacing="${n1(size * .045)}" text-anchor="middle" fill="#B3121F" stroke-width="2.4">${t}</text>`).join('')}</g></g>`; };

  /* ------------------------------------------------------------------ the file. Drawn in the card's own units; the page lays it down with plane() */
  const ASK = ['WHAT\u2019S IN THIS AREA?', 'HOW DO YOU GET TO IT?', 'HOW DO YOU USE IT?', 'WHAT CAN GO WRONG?'];
  const signpost = () => `<path d="M-5 52V-54H5V52Z" ${st(2.8, '#fff')}/><path d="M-2 48V-50" ${st(1.6)}/><path d="M-34 -46H30L48 -33L30 -20H-34Z" ${st(3, '#fff')}/><path d="M34 -10H-28L-46 3L-28 16H34Z" ${st(3, '#fff')}/><path d="M-24 -33H22M-18 3H24" ${st(2.2)}/><path d="M-40 54C-24 46 -14 50 0 50S28 46 42 54M-30 60h18M8 60h22" ${st(2.4)}/>`;
  const hand = () => `<path d="M-56 -20H-32V32H-56Z" ${st(3, '#fff')}/><path d="M-50 -14v40M-44 -14v40M-38 -14v40" ${st(1.7)}/><path d="M-32 -14C-22 -22 -14 -30 -6 -42C0 -50 12 -46 9 -36L2 -18H48C60 -18 60 0 48 0H18C30 2 30 15 18 15C27 18 25 29 14 28C18 34 12 39 4 38H-14C-22 38 -26 32 -32 30Z" ${st(3.2, '#fff')}/><path d="M18 0H-2M18 15H0M14 28H0" ${st(2.4)}/><path d="M-26 -8L-14 -22M-24 2L-8 -16M-24 12L-12 0M-22 22L-12 12" ${st(1.7)}/>`;
  const wreck = () => `<g transform="translate(2 -2) rotate(27)">${ship(.98)}</g><path d="M-58 24C-46 12 -38 12 -28 22S-8 34 2 22S24 12 34 22S52 32 60 22V58H-58Z" fill="#fff"/><path d="M-60 24C-48 12 -38 12 -28 22S-8 34 2 22S24 12 34 22S52 32 62 22M-48 40C-38 32 -30 32 -22 40S-4 48 6 40S24 32 34 40S46 46 52 42M-26 55c8 -6 14 -6 20 0s12 6 20 0" ${st(2.8)}/>`;
  const isle = () => `<g transform="translate(-66 -60) scale(.57)">${(() => { const d = coast([[14, 120], [40, 70], [96, 52], [150, 58], [204, 92], [222, 140], [180, 172], [110, 184], [48, 168]], 5, .3, 4); return [[44, '#CDBFAB'], [28, '#9F8C71'], [13, '#6B5137']].map(([q, c]) => `<path d="${d}" fill="none" stroke="${c}" stroke-width="${q + 5}"/><path d="${d}" fill="none" stroke="#fff" stroke-width="${q - 4}"/>`).join('') + `<path d="${d}" fill="#fff" stroke="${INK}" stroke-width="6.5"/>`; })()}</g>${range([[-20, 8, 52, 52], [12, 16, 44, 38]], 8)}${wood([[38, 22, 30]], 5)}`;
  const jot = (x, y, w, r, k = 5) => { const p = []; for (let i = 0; i <= 14; i++) p.push([x + w * i / 14, y + (r() - .5) * 2.6]); return `<path d="${line(p)}" fill="none" stroke="${INK}" stroke-opacity=".62" stroke-width="${k}" stroke-linecap="round" stroke-linejoin="round"/>`; };
  /* ink: the card's drawing (goes in a multiplied layer). big = with the four questions written out */
  const fileInk = (w, { top = 212, step = 192, size = 47, big = true, lit = -1 } = {}) => {
    const r = rng(77), art = [isle, signpost, hand, wreck], k = big ? 1 : .62; let s = '';
    ASK.forEach((q, i) => {
      const y = top + i * step, x = big ? 192 : 102;
      s += `<g transform="translate(${big ? 110 : 54} ${n1(y + step * .43)}) scale(${big ? 1.16 : .66})">${art[i]()}</g>`;
      s += big ? `<text class="inked" x="${x}" y="${y + 56}" font-size="${size}">${q}</text>` : jot(x, y + 24, [150, 158, 134, 146][i], r, 10);
      (big ? [[92, .86], [122, .68], [152, .4]] : [[46, 1], [64, .7]]).forEach(([o, f]) => { s += jot(x + 2, y + o, (w - x - (big ? 86 : 34)) * f * (.84 + r() * .16), r, big ? 5.4 : 4.2); });
      if (i < 3) s += `<path d="M${big ? 52 : 26} ${n1(y + step - (big ? 12 : 8))}H${w - (big ? 52 : 26)}" stroke="${INK}" stroke-width="${big ? 1.8 : 1.5}" stroke-opacity=".38" stroke-dasharray="1 7" stroke-linecap="round"/>`;
    });
    return s;
  };
  /* an order ticket: pale new paper, a torn stub end, a hole, a few lines. The bright thing while it goes round */
  const ticket = ({ x, y, w = 168, h = 104, rot = -7 }) => { const z = []; for (let i = 0; i <= 12; i++) z.push([-w / 2 + w * i / 12, h / 2 + (i % 2 ? 5 : 0)]); const d = `M${-w / 2} ${-h / 2}H${w / 2}L${z.reverse().map(q => n1(q[0]) + ' ' + n1(q[1])).join('L')}Z`; return `<g transform="translate(${x} ${y}) rotate(${rot})"><path d="${d}" transform="translate(-16 20)" fill="#120600" opacity=".55" filter="url(#b-s6)"/><path d="${d}" transform="translate(-4 6)" fill="#120600" opacity=".6" filter="url(#b-s3)"/><ellipse class="screen" rx="${w * .86}" ry="${h * .98}" fill="url(#b-warm)" opacity=".5"/>
    <path d="${d}" fill="#FFF6DF"/><path d="${d}" fill="url(#b-shade)" opacity=".22"/><path d="${d}" fill="none" stroke="#8C6A3A" stroke-width="1.6"/><circle cx="${-w / 2 + 20}" cy="${-h / 2 + 20}" r="7.5" fill="#6A4722" stroke="#4A2E12" stroke-width="1.5"/>
    <path d="M${-w / 2 + 42} ${-h / 2 + 21}H${w / 2 - 22}" stroke="${INK}" stroke-width="9" stroke-linecap="round"/><path d="M${-w / 2 + 20} ${-h / 2 + 47}H${w / 2 - 20}M${-w / 2 + 20} ${-h / 2 + 64}H${w / 2 - 44}M${-w / 2 + 20} ${-h / 2 + 81}H${w / 2 - 66}" stroke="${INK}" stroke-opacity=".6" stroke-width="5" stroke-linecap="round"/></g>`; };
  /* a pair of brass dividers, lying on the table */
  const dividers = ({ x, y, rot = 0, s = 1, open = 13 }) => {
    const leg = (a, c) => `<g transform="rotate(${a})"><path d="M-10 0L-7.5 196H7.5L10 0Z" fill="${c || 'url(#b-brass)'}" ${c ? '' : 'stroke="#1E0F03" stroke-width="2"'}/><path d="M-5.500 194L0 352L5.500 194Z" fill="${c || '#A9A294'}" ${c ? '' : 'stroke="#1E0F03" stroke-width="1.6"'}/>${c ? '' : '<path d="M1.500 200L.8 330" stroke="#FFF8E2" stroke-width="1.6"/><rect x="-10" y="184" width="20" height="15" rx="2" fill="url(#b-bronze)" stroke="#1E0F03" stroke-width="2"/><path d="M-9 60h18M-9 66h18M-8.500 150h17" stroke="#1E0F03" stroke-width="1.8" stroke-opacity=".7"/>'}</g>`;
    const top = c => `<rect x="-7" y="-66" width="14" height="50" rx="3" fill="${c || 'url(#b-brass)'}" ${c ? '' : 'stroke="#1E0F03" stroke-width="2"'}/><circle cx="0" cy="-74" r="13" fill="${c || 'url(#b-ball)'}" ${c ? '' : 'stroke="#1E0F03" stroke-width="2"'}/><circle r="25" fill="${c || 'url(#b-disc)'}" ${c ? '' : 'stroke="#1E0F03" stroke-width="2.4"'}/>`;
    return `<g transform="translate(${x - 15 * s} ${y + 19 * s}) rotate(${rot}) scale(${s})" opacity=".8" filter="url(#b-s6)">${leg(-open, '#050200')}${leg(open, '#050200')}${top('#050200')}</g><g transform="translate(${x} ${y}) rotate(${rot}) scale(${s})" filter="url(#b-patina)">${leg(open)}${leg(-open)}${top()}<circle r="17" fill="none" stroke="#1E0F03" stroke-width="1.8" stroke-opacity=".7"/><circle r="8" fill="url(#b-ball)" stroke="#1E0F03" stroke-width="1.8"/></g>`;
  };
  /* something in the unmapped water */
  const serpent = (s = 1) => `<g transform="scale(${s})"><path d="M-112 4C-104 0 -106 -10 -112 -18C-98 -16 -88 -6 -84 8" ${st(2.6, '#fff')}/><path d="M-76 8C-74 -32 -34 -32 -32 8H-46C-48 -12 -60 -12 -62 8Z" ${st(2.6, '#fff')}/><path d="M-24 8C-22 -44 24 -44 26 8H10C8 -18 -6 -18 -8 8Z" ${st(2.6, '#fff')}/><path d="M36 8C34 -30 38 -62 62 -70C78 -74 96 -64 98 -52L78 -50L92 -42C80 -36 66 -40 62 -30C58 -20 58 -6 58 8Z" ${st(2.6, '#fff')}/><path d="M68 -60v2M50 -66l-10 -10M44 -56l-13 -5M40 -42l-11 -2" ${st(3)}/><path d="M-70 -4l7 3M-62 -18l5 7M-18 -8l9 3M-12 -24l7 8M2 -31l1 10M40 -10h10M41 -22h10" ${st(1.7)}/><path d="M-122 14c8 -6 14 -6 22 0s14 6 22 0s14 -6 22 0s14 6 22 0s14 -6 22 0s14 6 22 0s14 -6 22 0s14 6 22 0" ${st(2)}/></g>`;
  /* a brushed loop in crimson ink, with arrowheads. Goes in the multiplied layer: pts are already in the sheet's units */
  const loop = (pts, heads, w = 17) => `<g filter="url(#b-stamp)"><path d="${line(pts, true)}" fill="none" stroke="#C5121F" stroke-width="${w}" stroke-linejoin="round"/><path d="${line(pts, true)}" transform="translate(-2 3)" fill="none" stroke="#C5121F" stroke-opacity=".45" stroke-width="${w * .6}"/>${heads.map(h => `<path d="${line(h, true)}" fill="#C5121F" stroke="#C5121F" stroke-width="6" stroke-linejoin="round"/>`).join('')}</g>`;

  return { ASK, fileInk, ticket, loop, dividers, serpent, INK, rng, line, lerp, n1, st, defs, wall, plane, torn, paper, coast, shores, mountain, range, tree, wood, hill, tower, house, wallInk, arch, temple, ship, waves, beacon, lookout, rose, rhumbs, neatline, plate, pin, tie, thread, robot, stand, seal, stamp, textW };
})();
