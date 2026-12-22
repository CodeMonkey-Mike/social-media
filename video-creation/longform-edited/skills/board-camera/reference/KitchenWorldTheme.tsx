// KitchenWorldTheme.tsx: THE LOOK of the CH2 world. Theme B, "order tickets", exactly as Mike approved it on
// 2026-12-19: every rule below is the SYSTEM block of the approved designs (media/kitchen/assets/charts/C2.html,
// C4.html, C5.html), scoped under .kw so nothing leaks into another part of a composition. No motion in this file.
import React from 'react';

const TX_STEEL = `url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='960' height='92'><filter id='f' x='0' y='0' width='1' height='1'><feTurbulence type='fractalNoise' baseFrequency='0.004 1.1' numOctaves='2' seed='23'/><feColorMatrix values='1.25 0 0 0 -0.125  1.25 0 0 0 -0.125  1.25 0 0 0 -0.125  0 0 0 0 1'/></filter><rect width='960' height='92' filter='url(%23f)'/></svg>")`;
const TX_GRAIN = `url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='320' height='320'><filter id='f' x='0' y='0' width='1' height='1'><feTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='2' seed='4' stitchTiles='stitch'/><feColorMatrix values='0 0 0 0 0.2  0 0 0 0 0.15  0 0 0 0 0.08  0.8 0 0 0 -0.37'/></filter><rect width='320' height='320' filter='url(%23f)'/></svg>")`;

export const KW_CSS = `
.kw{--wall:#17191C;--panel:#22262B;--panel-hi:#292E34;--panel-lo:#1D2126;--steel:#9AA3AD;--steel-hi:#DCE1E6;--steel-lo:#5E666F;
  --pale:#C3CAD1;--paper:#F3EEE2;--ink:#1C1B19;--hl:#FFD84D;--pass:#2FA36B;--fail:#D7423B;
  --f-label:'Barlow Condensed','Arial Narrow',sans-serif;--f-mono:'IBM Plex Mono','Courier New',monospace;
  --tx-steel:${TX_STEEL};--tx-grain:${TX_GRAIN};
  position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:hidden;background:#17191C;font-family:var(--f-mono);color:var(--paper)}
.kw *{box-sizing:border-box;margin:0;padding:0}
.kw .abs{position:absolute}
/* ---- rail ---- */
.kw .rail{position:absolute;height:46px;z-index:20;
  background:
    linear-gradient(90deg,rgba(255,255,255,0) 0,rgba(255,255,255,.95) 7%,rgba(255,255,255,.3) 17%,rgba(255,255,255,0) 33%,rgba(255,255,255,0) 50%,rgba(255,255,255,.78) 64%,rgba(255,255,255,.2) 77%,rgba(255,255,255,0) 92%) 0 13%/100% 2px no-repeat,
    linear-gradient(90deg,rgba(255,255,255,0) 0,rgba(255,255,255,.26) 7%,rgba(255,255,255,0) 30%,rgba(255,255,255,0) 52%,rgba(255,255,255,.2) 64%,rgba(255,255,255,0) 90%) 0 5%/100% 26% no-repeat,
    linear-gradient(90deg,rgba(255,255,255,0) 0,rgba(255,255,255,.8) 9%,rgba(255,255,255,.1) 28%,rgba(255,255,255,0) 50%,rgba(255,255,255,.55) 66%,rgba(255,255,255,0) 90%) 0 70%/100% 2px no-repeat,
    linear-gradient(90deg,rgba(0,0,0,.24) 0,rgba(0,0,0,0) 10%,rgba(0,0,0,0) 30%,rgba(0,0,0,.17) 45%,rgba(0,0,0,0) 60%,rgba(0,0,0,.05) 82%,rgba(0,0,0,.26) 100%),
    linear-gradient(180deg,#F4F6F8 0,#CCD2D8 4.5%,#AEB6BF 4.5%,#99A1AA 26%,#7C848D 52%,#1B1E22 52%,#1B1E22 57%,#555C64 57%,#98A0A9 65%,#BFC6CD 70%,#8A929B 80%,#4F565D 91%,#1B1E22 100%);
  box-shadow:0 22px 28px rgba(0,0,0,.5),0 5px 6px rgba(0,0,0,.5)}
.kw .rail::after{content:'';position:absolute;inset:0;background:var(--tx-steel) 0 0/100% 100%;mix-blend-mode:overlay;opacity:.45;border-radius:inherit}
.kw .rail .cap{position:absolute;top:-3px;bottom:-3px;width:12px;border-radius:3px;z-index:2;
  background:linear-gradient(180deg,#41464D 0,#1A1C1F 28%,#0B0C0E 100%);box-shadow:inset 0 1px 0 rgba(255,255,255,.2),0 2px 3px rgba(0,0,0,.5)}
.kw .rail .cap.l{left:-5px} .kw .rail .cap.r{right:-5px}
.kw .rail.mini{height:14px;border-radius:3px;z-index:3;
  background:
    linear-gradient(90deg,rgba(255,255,255,0) 0,rgba(255,255,255,.85) 18%,rgba(255,255,255,0) 50%,rgba(255,255,255,.45) 80%,rgba(255,255,255,0) 100%) 0 3px/100% 1.5px no-repeat,
    linear-gradient(180deg,#F1F3F5 0,#BBC2CA 2px,#9CA4AD 7px,#2B3035 8px,#B3BAC2 10px,#5B626A 14px);
  box-shadow:0 8px 10px rgba(0,0,0,.45),0 2px 2px rgba(0,0,0,.4)}
.kw .rail.mini::after{display:none}
/* ---- paper ---- */
.kw .ticket{position:absolute;z-index:10;transform-origin:50% 0;
  filter:drop-shadow(0 18px 16px rgba(0,0,0,.42)) drop-shadow(0 3px 3px rgba(0,0,0,.35))}
.kw .paper{position:relative;isolation:isolate;color:var(--ink);font-family:var(--f-mono);--hole-y:30px;
  background:
    radial-gradient(circle,#0F1113 0 3.5px,rgba(15,17,19,0) 4.3px) 50% var(--hole-y)/22px 12px repeat-x,
    var(--tx-grain),
    linear-gradient(180deg,rgba(24,18,8,.26) 0,rgba(24,18,8,.07) 24px,rgba(24,18,8,0) 54px),
    linear-gradient(90deg,rgba(24,18,8,.08) 0,rgba(24,18,8,0) 6%,rgba(24,18,8,0) 93%,rgba(24,18,8,.10) 100%),
    var(--paper);
  -webkit-mask:conic-gradient(from -53deg at 50% 100%,#0000,#000 1deg 105deg,#0000 106deg) 50% 100%/16px 100%;
          mask:conic-gradient(from -53deg at 50% 100%,#0000,#000 1deg 105deg,#0000 106deg) 50% 100%/16px 100%}
.kw .paper.flat{background:var(--tx-grain),
    linear-gradient(90deg,rgba(24,18,8,.08) 0,rgba(24,18,8,0) 6%,rgba(24,18,8,0) 93%,rgba(24,18,8,.10) 100%),var(--paper)}
.kw .paper b{font-weight:700}
.kw .t-title{font:700 98px/.84 var(--f-label);letter-spacing:.03em}
.kw .t-sub{font:500 26px/1.2 var(--f-mono);margin-top:10px;min-height:32px;white-space:pre}
.kw .t-rule{height:0;border-top:2.5px dashed rgba(28,27,25,.62)}
/* the highlighter: yellow means "look here" */
.kw .hlbar{position:absolute;z-index:-1;left:-11px;top:4%;bottom:0;
  background:linear-gradient(180deg,rgba(255,216,77,.80),rgba(255,216,77,.97) 28%,rgba(255,216,77,.92) 72%,rgba(255,216,77,.78));
  border-radius:7px 15px 9px 17px/17px 9px 15px 8px;transform:rotate(-1.1deg) skewX(-8deg);mix-blend-mode:multiply}
.kw .hl{position:relative;display:inline-block;z-index:0}
.kw .hl::before{content:'';position:absolute;z-index:-1;left:-11px;right:-13px;top:4%;bottom:0;
  background:linear-gradient(180deg,rgba(255,216,77,.80),rgba(255,216,77,.97) 28%,rgba(255,216,77,.92) 72%,rgba(255,216,77,.78));
  border-radius:7px 15px 9px 17px/17px 9px 15px 8px;transform:rotate(-1.1deg) skewX(-8deg);mix-blend-mode:multiply}
/* rubber stamps: green PASS, red FAIL */
.kw .stamp{display:inline-block;padding:0 9px 3px;border:4px solid currentColor;border-radius:7px;
  font:800 30px/1 var(--f-label);letter-spacing:.09em;filter:url(#kw-stampInkS);mix-blend-mode:multiply;opacity:.95}
.kw .stamp.pass{color:var(--pass)} .kw .stamp.fail{color:var(--fail)}
/* ---- stations ---- */
.kw .panel{position:absolute;z-index:5;border-radius:10px;
  background:linear-gradient(180deg,var(--panel-hi) 0,var(--panel) 38%,var(--panel-lo) 100%);
  border:1.5px solid rgba(172,180,189,.58);
  box-shadow:0 22px 36px rgba(0,0,0,.42),0 2px 4px rgba(0,0,0,.4),inset 0 1px 0 rgba(255,255,255,.07)}
.kw .plate{display:inline-flex;align-items:center;justify-content:center;height:50px;padding:0 16px;border-radius:5px;
  font:700 36px/1 var(--f-label);letter-spacing:.05em;color:#15171A;white-space:nowrap;
  background:var(--tx-steel) 0 0/100% 100%,linear-gradient(180deg,#E9ECEF 0,#C9CFD6 14%,#B3BBC3 58%,#99A1AA 100%);
  background-blend-mode:overlay,normal;
  box-shadow:inset 0 1.5px 0 rgba(255,255,255,.9),inset 0 -1.5px 0 rgba(0,0,0,.32),0 4px 7px rgba(0,0,0,.45);
  text-shadow:0 1px 0 rgba(255,255,255,.55)}
.kw .tag{position:absolute;z-index:6;display:flex;height:50px}
.kw .tag .plate{border-radius:5px 0 0 5px}
.kw .tag .desc{display:flex;align-items:center;gap:10px;height:100%;padding:0 18px 0 15px;white-space:nowrap;overflow:hidden;
  font:500 24px/1 var(--f-mono);color:#CCD2D8;background:#121417;
  border:1.5px solid rgba(172,180,189,.58);border-left:0;border-radius:0 5px 5px 0;box-shadow:0 4px 7px rgba(0,0,0,.45)}
.kw .tag .desc svg{flex:none;width:24px;height:24px;color:var(--steel)}
.kw .disc{flex:none;width:56px;height:56px;border-radius:50%;display:grid;place-items:center;color:#15171A;
  background:radial-gradient(circle at 34% 26%,#F4F6F8 0,#CDD3D9 34%,#A5ADB6 72%,#858D96 100%);
  box-shadow:inset 0 1.5px 0 rgba(255,255,255,.9),inset 0 -2px 3px rgba(0,0,0,.28),0 4px 8px rgba(0,0,0,.45)}
.kw .disc svg{width:68%;height:68%;fill:currentColor}
.kw .sub{font:500 24px/1.15 var(--f-mono);color:#CCD2D8;white-space:pre}
.kw .chip{display:inline-flex;align-items:center;height:38px;padding:0 12px;border-radius:6px;white-space:pre;
  font:600 26px/1 var(--f-label);letter-spacing:.1em;color:#D5DAE0;background:rgba(0,0,0,.22);border:1.5px solid rgba(154,163,173,.7)}
.kw .flow{position:absolute;left:0;top:0;z-index:7;overflow:visible}
.kw .flow .path{fill:none;stroke:var(--pale);stroke-width:3.5;stroke-dasharray:12 11;stroke-linecap:round}
.kw .flow .port{fill:var(--pale)}
.kw .wl{position:absolute;z-index:7;font:500 22px/1 var(--f-mono);color:#CCD2D8;white-space:nowrap}
/* the yellow ring that hits a name plate when it is named again */
.kw .ring{position:absolute;z-index:40;border:5px solid var(--hl);border-radius:10px;box-shadow:0 0 22px rgba(255,216,77,.6),inset 0 0 12px rgba(255,216,77,.25)}
/* ---- the person card: a photo print held to a rail by a binder clip (C2) ---- */
.kw .person{position:absolute;width:314px;height:470px;transform-origin:0 0}
.kw .print{position:absolute;z-index:22;padding:13px 13px 18px;background:#F4F0E6;transform-origin:50% 0;
  filter:drop-shadow(0 16px 14px rgba(0,0,0,.45)) drop-shadow(0 3px 3px rgba(0,0,0,.35))}
.kw .print img{display:block;width:262px;height:228px;object-fit:cover;object-position:50% 22%;filter:saturate(.86) contrast(1.04)}
.kw .print::after{content:'';position:absolute;left:13px;top:13px;width:262px;height:228px;
  background:linear-gradient(118deg,rgba(255,255,255,.20) 0,rgba(255,255,255,0) 34%);box-shadow:inset 0 0 0 1px rgba(0,0,0,.18)}
.kw .clip{position:absolute;z-index:24;overflow:visible;filter:drop-shadow(0 4px 4px rgba(0,0,0,.5))}
.kw .label{z-index:21}
.kw .label .paper{padding:48px 0 45px;text-align:center;--hole-y:-40px}   /* her name only: the label keeps the approved card's height (C2) */
.kw .label .nm{font:700 32px/1 var(--f-mono);letter-spacing:.02em}
.kw .ptag{position:absolute;z-index:23;transform-origin:0 50%;filter:drop-shadow(0 8px 8px rgba(0,0,0,.42)) drop-shadow(0 2px 2px rgba(0,0,0,.35))}
.kw .ptag div{isolation:isolate;display:flex;align-items:center;height:54px;padding:0 26px 0 46px;white-space:nowrap;
  font:500 22px/1 var(--f-mono);color:var(--ink);
  background:radial-gradient(circle at 25px 50%,#0F1113 0 4.5px,rgba(15,17,19,0) 5.3px),var(--tx-grain),var(--paper);
  clip-path:polygon(19px 0,100% 0,100% 100%,19px 100%,0 50%)}
/* ---- the order, in pieces that tear apart ---- */
.kw .order .head{padding:62px 38px 0}
.kw .order .head .t-rule{margin:22px 0 0}
.kw .strip{position:absolute;left:0;width:100%}
.kw .strip .paper{height:96px;padding:0 38px 12px;display:flex;align-items:center;font:500 27px/1 var(--f-mono);white-space:pre;--hole-y:-60px}
.kw .strip .paper .ln{position:relative;display:block;width:100%;height:84px;line-height:84px;border-bottom:1.5px dotted rgba(28,27,25,.28)}
.kw .strip .paper .ln .hlbar{top:22%;bottom:20%}
.kw .foot .paper{height:auto;display:block;padding:6px 38px 78px;--hole-y:-60px}
.kw .foot .t-rule{margin:0 0 28px}
.kw .barcode{height:62px;opacity:.86;
  background:repeating-linear-gradient(90deg,var(--ink) 0 4px,transparent 4px 7px,var(--ink) 7px 9px,transparent 9px 14px,var(--ink) 14px 20px,transparent 20px 23px,var(--ink) 23px 25px,transparent 25px 28px,var(--ink) 28px 33px,transparent 33px 39px,var(--ink) 39px 41px,transparent 41px 44px,var(--ink) 44px 51px,transparent 51px 56px)}
/* ---- chef ---- */
.kw .chef{display:flex;flex-direction:column;align-items:center;padding:30px 0 0}
.kw .chef .disc{width:124px;height:124px}
.kw .chef .plate{height:96px;padding:0 30px;margin-top:22px;font-size:82px;letter-spacing:.06em}
.kw .chef .sub{margin-top:22px;font-size:27px;min-height:32px}
.kw .chef .chip{margin-top:18px;height:46px;font-size:28px;padding:0 14px}
/* ---- kitchens ---- */
.kw .hang{position:absolute;z-index:6}
.kw .hang .rail.mini{left:0;right:0;top:0}
.kw .slip{left:12px;top:8px;right:12px;z-index:2;filter:brightness(.93) drop-shadow(0 10px 9px rgba(0,0,0,.42)) drop-shadow(0 2px 2px rgba(0,0,0,.35))}
.kw .slip .paper,.kw .fly .paper{height:92px;padding:39px 0 0 28px;font:500 26px/1 var(--f-mono);white-space:pre;--hole-y:15px}
.kw .slip .paper .ln,.kw .fly .paper .ln{position:relative;display:inline-block}
.kw .slot{position:absolute;left:12px;right:12px;top:10px;height:90px;border:2px dashed rgba(195,202,209,.62);border-top:0;border-radius:0 0 5px 5px}
.kw .who{position:absolute;z-index:6;display:flex;flex-direction:column;align-items:flex-start}
.kw .who .row{display:flex;align-items:center;gap:12px}
.kw .who .plate{height:50px;font-size:38px;padding:0 14px}
.kw .who .sub{margin-top:12px;min-height:28px}
.kw .who .chip{margin-top:10px}
.kw .blank{width:56px;height:56px;border-radius:50%;border:2px dashed rgba(195,202,209,.62)}
.kw .holder{height:50px;width:132px;border-radius:5px;border:2px dashed rgba(195,202,209,.62)}
.kw .tlabel{position:absolute;z-index:9;transform-origin:50% 50%;filter:drop-shadow(0 8px 7px rgba(0,0,0,.45)) drop-shadow(0 2px 2px rgba(0,0,0,.35))}
.kw .tlabel .paper{padding:9px 16px 14px;font:700 36px/1 var(--f-label);letter-spacing:.05em;white-space:nowrap;--hole-y:-40px}
.kw .fly{position:absolute;z-index:30;width:414px;transform-origin:50% 50%}
.kw .echo{position:absolute;z-index:29;width:414px;height:92px;border-radius:2px;background:var(--paper)}
.kw .note{position:absolute;z-index:9;transform-origin:50% 0;filter:drop-shadow(0 10px 9px rgba(0,0,0,.42)) drop-shadow(0 2px 2px rgba(0,0,0,.35))}
.kw .note .paper{padding:26px 18px 16px;font:600 26px/1 var(--f-mono);white-space:nowrap;--hole-y:11px}
/* the ticket the question is printed on */
.kw .cticket .paper{padding:34px 22px 24px;--hole-y:13px}
.kw .cticket .ch{font:700 30px/1 var(--f-label);letter-spacing:.08em}
.kw .cticket .cl{font:500 27px/1.2 var(--f-mono);margin-top:12px;min-height:33px;white-space:pre}
.kw .cticket .cd{display:flex;gap:10px;margin-top:14px;height:14px}
.kw .cticket .cd i{display:block;width:12px;height:12px;border-radius:50%;background:var(--ink)}
/* the work that travels between the cook and the taster */
.kw .mini{position:absolute;z-index:8;width:132px;transform-origin:50% 50%;filter:drop-shadow(0 8px 7px rgba(0,0,0,.45)) drop-shadow(0 2px 2px rgba(0,0,0,.35))}
.kw .mini .paper{height:60px;padding:24px 0 0 14px;font:700 24px/1 var(--f-mono);--hole-y:9px;display:flex;gap:10px;align-items:flex-start}
.kw .mini .paper i{display:block;width:56px;height:8px;margin-top:8px;border-radius:2px;background:rgba(28,27,25,.78)}
.kw .mini .stamp{position:absolute;left:36px;top:14px}
/* ---- the GitHub lane and its stations (approved design C6) ---- */
.kw .lane{position:absolute;z-index:3;border:2.5px dashed rgba(154,163,173,.55);border-radius:18px;background:rgba(255,255,255,.016)}
.kw .lane .tag{left:30px;top:-33px;height:66px}
.kw .lane .tag .plate{height:66px;font-size:50px;padding:0 22px}
.kw .st{display:flex;flex-direction:column;align-items:center;padding:84px 0 0}
.kw .st .disc{width:168px;height:168px}
.kw .st .plate{height:88px;font-size:70px;margin-top:28px;padding:0 22px;letter-spacing:.06em;border-radius:6px}
.kw .st .holder{height:88px;width:252px;margin-top:28px;border-radius:6px}
.kw .st .sub{margin-top:24px;font-size:28px;min-height:33px}
.kw .st .sub+.sub{margin-top:10px}
.kw .fly .stamp{position:absolute;right:16px;top:30px;font-size:26px}
/* "= a Jira story": the dark-ink stamp on the order (approved design C3) */
.kw .stamp.jira{position:absolute;z-index:3;color:var(--ink);font:700 26px/1 var(--f-mono);letter-spacing:0;padding:7px 14px 8px;border-radius:9px;white-space:nowrap}
/* the chain: name plates and the header, sized for the far shot (approved design C7) */
.kw .tag.far{height:132px}
.kw .tag.far .plate{height:132px;font-size:100px;padding:0 36px;border-radius:12px 0 0 12px}
.kw .tag.far .desc{font-size:64px;padding:0 42px 0 34px;border-radius:0 12px 12px 0;border-width:3px}
.kw .chainhead{position:absolute;z-index:25;display:flex;justify-content:center}
.kw .chainhead .plate{height:250px;font-size:210px;padding:0 90px;letter-spacing:.08em;border-radius:16px;
  box-shadow:inset 0 4px 0 rgba(255,255,255,.9),inset 0 -4px 0 rgba(0,0,0,.32),0 30px 54px rgba(0,0,0,.55),0 9px 12px rgba(0,0,0,.4)}
.kw .stamp.far{position:absolute;z-index:35;font-size:44px;border-width:5px;padding:0 12px 4px}
.kw .vig{position:absolute;inset:0;z-index:50;pointer-events:none;
  background:radial-gradient(ellipse 80% 82% at 50% 50%,rgba(0,0,0,0) 36%,rgba(0,0,0,.30) 76%,rgba(0,0,0,.62) 100%)}
.kw .hud{position:absolute;left:28px;bottom:22px;z-index:60;font:600 22px/1 var(--f-mono);color:rgba(243,238,226,.62);letter-spacing:.04em}
`;

/** Icons, arrow heads and the stamp ink: the approved designs' shared defs (ids prefixed so they are this world's own). */
export const KwDefs: React.FC = () => (
  <svg width={0} height={0} style={{ position: 'absolute' }} aria-hidden="true">
    <defs>
      <filter id="kw-stampInkS" x="-8%" y="-12%" width="116%" height="124%">
        <feTurbulence type="fractalNoise" baseFrequency="0.07" numOctaves="2" seed="5" result="warp" />
        <feDisplacementMap in="SourceGraphic" in2="warp" scale="2.4" xChannelSelector="R" yChannelSelector="G" result="rough" />
        <feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="2" seed="9" result="speck" />
        <feColorMatrix in="speck" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -10 7.1" result="holes" />
        <feComposite in="rough" in2="holes" operator="in" />
      </filter>
      <symbol id="kw-chef" viewBox="0 0 48 48"><circle cx="15.5" cy="17" r="8" /><circle cx="24" cy="13.5" r="9" /><circle cx="32.5" cy="17" r="8" /><rect x="13.5" y="17" width="21" height="15" /><rect x="13.5" y="35" width="21" height="6" rx="1.5" /></symbol>
      <symbol id="kw-pan" viewBox="0 0 48 48"><path d="M2.500 23.500h28l-2.300 8.600a4.600 4.600 0 0 1-4.400 3.400H9.200a4.600 4.600 0 0 1-4.400-3.400Z" /><rect x="28.500" y="22.600" width="18.500" height="4.800" rx="2.400" transform="rotate(-17 30 25)" /><rect x="10.200" y="9" width="4" height="10" rx="2" /><rect x="18.800" y="6.500" width="4" height="12.500" rx="2" /></symbol>
      <symbol id="kw-spoon" viewBox="0 0 48 48"><g transform="rotate(38 24 24)"><ellipse cx="24" cy="12" rx="7.200" ry="10.500" /><path d="M22.300 20h3.400l1 24.200a2.700 2.700 0 0 1-5.400 0Z" /></g></symbol>
      <symbol id="kw-cloche" viewBox="0 0 48 48"><path d="M8.5 32.5a15.5 15.5 0 0 1 31 0z" /><circle cx="24" cy="13.2" r="3.4" /><rect x="5" y="35.6" width="38" height="5" rx="2.5" /></symbol>
      <symbol id="kw-branch" viewBox="0 0 24 24"><g fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round"><circle cx="6.5" cy="5" r="2.5" /><circle cx="6.5" cy="19" r="2.5" /><circle cx="17.5" cy="8" r="2.5" /><path d="M6.5 7.5v9" /><path d="M17.5 10.5c0 4.6-11 2.2-11 6" /></g></symbol>
      <symbol id="kw-gear" viewBox="0 0 48 48"><g>{[0, 45, 90, 135, 180, 225, 270, 315].map((r) => <rect key={r} x="19.5" y="3" width="9" height="10" rx="2" transform={`rotate(${r} 24 24)`} />)}<path fillRule="evenodd" d="M24 9.5a14.5 14.5 0 1 0 0 29a14.5 14.5 0 1 0 0-29ZM24 17.5a6.5 6.5 0 1 1 0 13a6.5 6.5 0 1 1 0-13Z" /></g></symbol>
      <symbol id="kw-eye" viewBox="0 0 48 48"><path fillRule="evenodd" d="M3 24C8.5 14 16 9.5 24 9.5S39.500 14 45 24C39.500 34 32 38.500 24 38.500S8.500 34 3 24ZM24 15a9 9 0 1 0 0 18a9 9 0 1 0 0-18ZM24 19.800a4.200 4.200 0 1 1 0 8.400a4.200 4.200 0 1 1 0-8.400Z" /></symbol>
      <symbol id="kw-merge" viewBox="0 0 48 48"><g fill="none" stroke="currentColor" strokeWidth="4.4" strokeLinecap="round" strokeLinejoin="round"><circle cx="13" cy="10" r="4.6" /><circle cx="13" cy="38" r="4.6" /><circle cx="36" cy="25" r="4.6" /><path d="M13 14.600v18.800" /><path d="M13 15c1 6.500 8 10 18.400 10" /></g></symbol>
      <marker id="kw-head" viewBox="0 0 12 12" markerWidth="15" markerHeight="15" refX="10" refY="6" orient="auto" markerUnits="userSpaceOnUse"><path d="M1 1.2 11 6 1 10.8Z" fill="#C3CAD1" /></marker>
      <marker id="kw-headHot" viewBox="0 0 12 12" markerWidth="18" markerHeight="18" refX="10" refY="6" orient="auto" markerUnits="userSpaceOnUse"><path d="M1 1.2 11 6 1 10.8Z" fill="#F3EEE2" /></marker>
    </defs>
  </svg>
);
