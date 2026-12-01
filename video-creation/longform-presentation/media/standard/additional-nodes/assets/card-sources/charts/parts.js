/* parts.js: the line icons and markup helpers the 3 additional-nodes chart stills share. Loaded after chart.js (the
   series kit, unchanged); every chart page builds its <template id="chart"> from these, then calls buildChart. The
   icon drawings and the WIRE helper are the series' (livestream-aws group1.js), plus a code mark for PLAIN CODE. */
(function () {
  "use strict";
  var P = {
    db: '<ellipse cx="12" cy="5.4" rx="7.6" ry="2.9"/><path d="M4.4 5.4v13.2c0 1.6 3.4 2.9 7.6 2.9s7.6-1.3 7.6-2.9V5.4"/>' +
      '<path d="M4.4 12c0 1.6 3.4 2.9 7.6 2.9s7.6-1.3 7.6-2.9"/>',
    lock: '<rect x="4.6" y="10.4" width="14.8" height="10.4" rx="2"/><path d="M8 10.4V7.6a4 4 0 0 1 8 0v2.8"/>',
    folder: '<path d="M2.8 6.6c0-.9.7-1.6 1.6-1.6h4.7l2.1 2.6h8.4c.9 0 1.6.7 1.6 1.6v9.6c0 .9-.7 1.6-1.6 1.6H4.4c-.9 0-1.6-.7-1.6-1.6z"/>',
    play: '<path d="M7 4.8l12 7.2-12 7.2z" fill="currentColor"/>',
    code: '<path d="M8.4 7.2L3.6 12l4.8 4.8M15.6 7.2l4.8 4.8-4.8 4.8M13.6 4.6l-3.2 14.8"/>',
    gear: '<circle cx="12" cy="12" r="3.2"/><path d="M12 2.8v2.6M12 18.6v2.6M2.8 12h2.6M18.6 12h2.6M5.5 5.5l1.8 1.8M16.7 16.7l1.8 1.8M5.5 18.5l1.8-1.8M16.7 7.3l1.8-1.8"/>'
  };
  // the agent mark of the chart family (clip-evals legend): a filled 4-point star
  var STAR = '<path d="M12 2.2c.9 5.2 4.6 8.9 9.8 9.8-5.2.9-8.9 4.6-9.8 9.8-.9-5.2-4.6-8.9-9.8-9.8 5.2-.9 8.9-4.6 9.8-9.8z" fill="currentColor" stroke="none"/>';

  window.ICO = function (name, size, cls, sw) {
    var body = name === "star" ? STAR : P[name];
    if (!body) throw new Error("parts.js: no icon " + name);
    return '<svg class="ico' + (cls ? " " + cls : "") + '" width="' + size + '" height="' + size + '" viewBox="0 0 24 24" fill="none" ' +
      'stroke="currentColor" stroke-width="' + (sw || 2) + '" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + body + '</svg>';
  };

  // a wire: keys, path, extra classes
  window.WIRE = function (k, d, cls) {
    return '<path class="wr' + (cls ? " " + cls : "") + '" data-k="' + k + '" d="' + d + '"/>';
  };

  // a short: the series' phone tile (a speaker slot and a play mark), { k, x, y, w, h, play }
  window.TILE = function (o) {
    return '<div class="node tile" data-k="' + (o.k || "") + '" style="left:' + o.x + 'px;top:' + o.y + 'px;width:' + o.w +
      'px;height:' + o.h + 'px"><span class="spk"></span>' + ICO("play", o.play || 26, "", 2) + '</div>';
  };

  // an absolutely placed element: class, keys, box {x, y, w, h}, inner html, extra style. Every one is its own owner
  // (data-own) for chart.js's overlap check, so two labels are always checked against each other.
  window.BOX = function (cls, k, b, inner, style) {
    return '<div data-own class="' + cls + '"' + (k ? ' data-k="' + k + '"' : "") + ' style="left:' + b.x + 'px;top:' + b.y + 'px' +
      (b.w != null ? ';width:' + b.w + 'px' : "") + (b.h != null ? ';height:' + b.h + 'px' : "") + (style ? ";" + style : "") + '">' +
      (inner || "") + '</div>';
  };

  // a horizontal / vertical arrow between two boxes, leaving 3px and arriving 5px off the border (the series' spacing)
  window.HW = function (k, x0, x1, y, cls) { return WIRE(k, "M" + (x0 + 3) + "," + y + " L" + (x1 - 5) + "," + y, cls); };
  window.VW = function (k, x, y0, y1, cls) {
    return y1 > y0 ? WIRE(k, "M" + x + "," + (y0 + 3) + " L" + x + "," + (y1 - 5), cls)
                   : WIRE(k, "M" + x + "," + (y0 - 3) + " L" + x + "," + (y1 + 5), cls);
  };
})();
