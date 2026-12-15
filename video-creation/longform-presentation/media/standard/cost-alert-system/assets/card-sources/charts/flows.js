/* flows.js: what the four "flows" charts of cost-alert-system share (whole-system, alert-flow, self-service,
   first-pass), on top of chart.js + group1.js (both copied unchanged from livestream-aws). Loaded after group1.js.

     ICOX(name, size, cls, sw)  group1's line icons plus the few these charts need (same 24-grid, round caps,
                                currentColor), so every icon on the four charts is drawn one way
     NODE(o)                    a plain node: { k, x, y, w, h, cls, inner }, absolute pixels like everything else
     addHiMarker()              the arrowhead of a neutral "all lit" wire (.wr.hi), beside chart.js's own markers */
(function () {
  "use strict";
  var X = {
    // a cloud account
    cloud: '<path d="M7 18.6h10.4a4.2 4.2 0 0 0 .5-8.37A6.2 6.2 0 0 0 6.06 9.1 4.75 4.75 0 0 0 7 18.6z"/>',
    // a budget: what may be spent, a needle short of the end
    gauge: '<path d="M3.6 17.4a8.9 8.9 0 1 1 16.8 0"/><path d="M12 13.6l4.2-4.4"/><circle cx="12" cy="13.6" r="1.3" fill="currentColor" stroke="none"/>',
    // a table (the bill as rows)
    table: '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 9.4h18M3 14.7h18M9.4 4v16"/>',
    // one per account: a stack
    stack: '<path d="M12 3.2l8.8 4.4L12 12 3.2 7.6z"/><path d="M3.2 12l8.8 4.4 8.8-4.4"/><path d="M3.2 16.4l8.8 4.4 8.8-4.4"/>',
    // a query: a magnifier over lines
    query: '<path d="M3.4 6h8.2M3.4 10.6h5.4M3.4 15.2h4.2"/><circle cx="15.4" cy="13.6" r="4.2"/><path d="M18.4 16.6l2.8 2.8"/>',
    // spend climbing
    trend: '<path d="M3 17.4l6.2-6.2 4 4L21 7.4"/><path d="M15.4 7.4H21v5.6"/>',
    // a dropdown's chevron
    chev: '<path d="M6.4 9.4l5.6 5.6 5.6-5.6"/>',
    // a question
    help: '<circle cx="12" cy="12" r="8.8"/><path d="M9.5 9.5a2.6 2.6 0 0 1 5 .9c0 1.8-2.5 2.3-2.5 3.8"/><circle cx="12" cy="17.1" r=".95" fill="currentColor" stroke="none"/>'
  };

  window.ICOX = function (name, size, cls, sw) {
    if (!X[name]) return ICO(name, size, cls, sw);
    return '<svg class="ico' + (cls ? " " + cls : "") + '" width="' + size + '" height="' + size + '" viewBox="0 0 24 24" fill="none" ' +
      'stroke="currentColor" stroke-width="' + (sw || 2) + '" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + X[name] + '</svg>';
  };

  window.NODE = function (o) {
    return '<div class="node ' + (o.cls || "") + '" data-k="' + o.k + '" style="left:' + o.x + 'px;top:' + o.y + 'px;width:' + o.w +
      'px;height:' + o.h + 'px' + (o.style ? ";" + o.style : "") + '">' + (o.inner || "") + '</div>';
  };

  // the neutral arrowhead (same shape as chart.js's markers)
  window.addHiMarker = function () {
    var s = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    s.setAttribute("width", "0");
    s.setAttribute("height", "0");
    s.setAttribute("aria-hidden", "true");
    s.style.position = "absolute";
    s.innerHTML = '<defs><marker id="ah-hi" viewBox="0 0 12 12" refX="10.5" refY="6" markerWidth="15" markerHeight="15" ' +
      'markerUnits="userSpaceOnUse" orient="auto"><path d="M1,1.2 L11.5,6 L1,10.8 Z" fill="#8892a4"/></marker></defs>';
    document.body.insertBefore(s, document.body.firstChild);
  };
})();
