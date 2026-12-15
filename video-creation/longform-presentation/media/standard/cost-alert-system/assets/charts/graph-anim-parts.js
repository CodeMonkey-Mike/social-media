/* graph-anim kit copy (cost-alert-system/assets/charts): the stills' own file from ../card-sources/charts/, copied
   UNCHANGED below this note so the animated pages graph-parallel and conditional-edge draw the `graph` still's look
   pixel for pixel. Keep the two in step: an edit to the stills' file is copied here. */
/* graph-parts.js: the line icons and markup helpers the charts `graph` and `three-agents` share (cost-alert-system).
   Loaded after graph-chart.js (the series kit, unchanged); each chart page builds its <template id="chart"> from these,
   then calls buildChart. The icon drawings, ICO, WIRE, BOX, HW and VW are the series' (livestream-aws group1.js,
   additional-nodes parts.js), plus a few new line icons (search, branch, log, team) in the same 24px grid and stroke.
   PLAIN CODE is marked with the family's terminal icon, the mark this video's other charts use for plain code. */
(function () {
  "use strict";
  var P = {
    code: '<path d="M8.4 7.2L3.6 12l4.8 4.8M15.6 7.2l4.8 4.8-4.8 4.8M13.6 4.6l-3.2 14.8"/>',
    terminal: '<rect x="2.6" y="4" width="18.8" height="16" rx="2.2"/><path d="M6.6 9.4l3.4 2.8-3.4 2.8M12.4 15h5"/>',
    person: '<circle cx="12" cy="8" r="3.6"/><path d="M4.8 20.6c.6-4 3.5-6.4 7.2-6.4s6.6 2.4 7.2 6.4"/>',
    db: '<ellipse cx="12" cy="5.4" rx="7.6" ry="2.9"/><path d="M4.4 5.4v13.2c0 1.6 3.4 2.9 7.6 2.9s7.6-1.3 7.6-2.9V5.4"/>' +
      '<path d="M4.4 12c0 1.6 3.4 2.9 7.6 2.9s7.6-1.3 7.6-2.9"/>',
    browser: '<rect x="2.4" y="3.6" width="19.2" height="16.8" rx="2.6"/><path d="M2.4 8.8h19.2"/>' +
      '<circle cx="5.9" cy="6.2" r=".9" fill="currentColor" stroke="none"/><circle cx="9.1" cy="6.2" r=".9" fill="currentColor" stroke="none"/>',
    lock: '<rect x="4.6" y="10.4" width="14.8" height="10.4" rx="2"/><path d="M8 10.4V7.6a4 4 0 0 1 8 0v2.8"/>',
    search: '<circle cx="10.4" cy="10.4" r="6.4"/><path d="M15.2 15.2l5.6 5.6"/>',
    branch: '<circle cx="6.6" cy="5.4" r="2.3"/><circle cx="6.6" cy="18.6" r="2.3"/><circle cx="17.4" cy="8.2" r="2.3"/>' +
      '<path d="M6.6 7.7v8.6M17.4 10.5c0 4.2-5.6 3.6-10.2 6"/>',
    log: '<rect x="4.2" y="2.8" width="15.6" height="18.4" rx="2.2"/><path d="M8 8h8M8 12h8M8 16h5"/>',
    team: '<circle cx="9" cy="8.4" r="3.2"/><path d="M2.8 20c.5-3.6 3-5.8 6.2-5.8s5.7 2.2 6.2 5.8"/>' +
      '<circle cx="16.8" cy="7.8" r="2.6"/><path d="M15.6 13.8c.4-.1.8-.1 1.2-.1 2.7 0 4.6 1.9 5 4.9"/>'
  };
  // the agent mark of the chart family (clip-evals legend): a filled 4-point star
  var STAR = '<path d="M12 2.2c.9 5.2 4.6 8.9 9.8 9.8-5.2.9-8.9 4.6-9.8 9.8-.9-5.2-4.6-8.9-9.8-9.8 5.2-.9 8.9-4.6 9.8-9.8z" fill="currentColor" stroke="none"/>';

  window.ICO = function (name, size, cls, sw) {
    var body = name === "star" ? STAR : P[name];
    if (!body) throw new Error("graph-parts.js: no icon " + name);
    return '<svg class="ico' + (cls ? " " + cls : "") + '" width="' + size + '" height="' + size + '" viewBox="0 0 24 24" fill="none" ' +
      'stroke="currentColor" stroke-width="' + (sw || 2) + '" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + body + '</svg>';
  };

  // a wire: keys, path, extra classes
  window.WIRE = function (k, d, cls) {
    return '<path class="wr' + (cls ? " " + cls : "") + '" data-k="' + k + '" d="' + d + '"/>';
  };
  // a junction dot on a wire: keys, centre, extra classes
  window.DOT = function (k, x, y, cls) {
    return '<circle class="jd' + (cls ? " " + cls : "") + '" data-k="' + k + '" cx="' + x + '" cy="' + y + '" r="6.5"/>';
  };

  // an absolutely placed element: class, keys, box {x, y, w, h}, inner html, extra style. Every one is its own owner
  // (data-own) for the kit's overlap check, so two labels are always checked against each other.
  window.BOX = function (cls, k, b, inner, style) {
    return '<div data-own class="' + cls + '"' + (k ? ' data-k="' + k + '"' : "") + ' style="left:' + b.x + 'px;top:' + b.y + 'px' +
      (b.w != null ? ';width:' + b.w + 'px' : "") + (b.h != null ? ';height:' + b.h + 'px' : "") + (style ? ";" + style : "") + '">' +
      (inner || "") + '</div>';
  };

  // a horizontal / vertical arrow between two boxes, leaving 3px and arriving 5px off the border (the series' spacing)
  window.HW = function (k, x0, x1, y, cls) {
    return x1 > x0 ? WIRE(k, "M" + (x0 + 3) + "," + y + " L" + (x1 - 5) + "," + y, cls)
                   : WIRE(k, "M" + (x0 - 3) + "," + y + " L" + (x1 + 5) + "," + y, cls);
  };
  window.VW = function (k, x, y0, y1, cls) {
    return y1 > y0 ? WIRE(k, "M" + x + "," + (y0 + 3) + " L" + x + "," + (y1 - 5), cls)
                   : WIRE(k, "M" + x + "," + (y0 - 3) + " L" + x + "," + (y1 + 5), cls);
  };
})();
