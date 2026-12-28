// StrangeBitcoinVaultSystem.ts: GENERATED, never edited by hand. The approved stylesheet and drawn signs of the look
// "a vault at night" (board B1 of the strange-bitcoin video; Mike approved it on 2026-12-27), copied whole so nothing
// is retyped. Made by a small script of that project
// from look.css and glyphs.py. Texture paths are still the stylesheet's own (../wall.png): StrangeBitcoinVaultTheme.tsx
// turns them into public-folder paths. Every rule sits under .b1 and every SVG id starts with b1-.
export const VAULT_LOOK_CSS = `/* look.css: the look of BOARD B1, "the night vault": dark steel plates with letters cut in and filled with glass that can
   light up, Bitcoin's price as a glowing gold wire on the wall, thick gold, calendar paper. Every rule sits under one class
   (.b1) and every SVG id starts with b1-, so the look kit can take this file whole. All sizes are wall pixels. No motion
   here. The sheet that explains it: _previews/board/look-B1.md
   One rule for light: ONE thing is lit. \`lit\` = he's saying it now. No class = it's named and at rest. \`quiet\` = he moved on. */

.b1{
  --wall:#0c0c0e; --bone:#ece5d6; --ink:#1b1916; --steel:#9aa1a8;
  --f-name:'Saira Condensed','Arial Narrow',sans-serif; --f-small:'Saira','Segoe UI',sans-serif;
  background:var(--wall); color:var(--bone); font-family:var(--f-name); -webkit-font-smoothing:antialiased; text-rendering:geometricPrecision}
/* the colour roles. --c the glass, --hi its bright middle, --off the same glass with no light behind it, --rgb its light on other things */
.b1 .gold{--c:#ffb52e;--hi:#fff2cc;--off:#a97d33;--deep:#6b3f06;--rgb:255,178,46}       /* Bitcoin, and the one hot thing */
.b1 .bull{--c:#2bd982;--hi:#d8ffea;--off:#31905f;--deep:#0b5230;--rgb:43,217,130}
.b1 .bear{--c:#ff3b4a;--hi:#ffe1de;--off:#b03e47;--deep:#6e0f19;--rgb:255,59,74}
.b1 .cool{--c:#74baff;--hi:#edf6ff;--off:#5c8cb8;--deep:#1c4a74;--rgb:116,186,255}       /* the averages and average power law */
.b1 .bone{--c:#e8dfcc;--hi:#fffdf6;--off:#a49c8c;--deep:#4a463d;--rgb:232,223,204}       /* everything that takes no side */
.b1 *{box-sizing:border-box;margin:0;padding:0}
.b1 i,.b1 em{display:block;font-style:normal}
.b1 svg{display:block;overflow:visible}
.b1 .mid{transform:translateX(-50%)} .b1 .end{transform:translateX(-100%)}       /* hung by its middle, or by its right end */

/* ---- the wall and its one lamp ---- */
.b1 .wall{position:absolute;inset:0;background:url(../wall.png)}
.b1 .lamp{position:absolute;width:3400px;height:2300px;margin:-874px 0 0 -1700px;background:url(../light.png) 0 0/100% 100%}      /* left, top = where it's brightest */

/* ---- a plate: brushed dark steel, a groove round it, a screw in each corner ---- */
.b1 .plate{--h:168px;position:absolute;display:flex;align-items:center;justify-content:center;gap:calc(var(--h)*.15);height:var(--h);padding:0 calc(var(--h)*.36);border-radius:calc(var(--h)*.055);white-space:nowrap;
  background:
    linear-gradient(102deg,rgba(255,240,215,0) 8%,rgba(255,240,215,.13) 27%,rgba(255,240,215,.02) 44%,rgba(255,240,215,0) 62%,rgba(255,240,215,.07) 86%,rgba(255,240,215,0)),
    linear-gradient(180deg,rgba(255,240,215,.17) 0,rgba(255,240,215,.03) 34%,rgba(0,0,0,.12) 60%,rgba(0,0,0,.46) 100%),url(../steel-dark.jpg);
  box-shadow:inset 0 2.5px 0 rgba(255,238,210,.50),inset 0 -3px 0 rgba(0,0,0,.72),inset 2px 0 0 rgba(255,240,215,.16),inset -2px 0 0 rgba(0,0,0,.5),
    0 12px 0 #070707,0 13px 0 1px rgba(255,240,215,.05),0 20px 16px rgba(0,0,0,.6),0 46px 54px rgba(0,0,0,.62)}
.b1 .plate::before{content:'';position:absolute;inset:calc(var(--h)*.075);border:2px solid rgba(0,0,0,.62);border-radius:calc(var(--h)*.03);box-shadow:0 1.5px 0 rgba(255,240,215,.14),inset 0 1.5px 0 rgba(255,240,215,.10)}
.b1 .screw{position:absolute;width:calc(var(--h)*.105);height:calc(var(--h)*.105);border-radius:50%;background:radial-gradient(circle at 40% 26%,#d8dbdd 0,#8a9096 34%,#3e4247 72%,#1c1e21 100%);box-shadow:0 1.5px 1px rgba(255,240,215,.16),0 0 0 2px rgba(0,0,0,.62)}
.b1 .screw::after{content:'';position:absolute;left:12%;right:12%;top:44%;height:14%;background:rgba(0,0,0,.78);transform:rotate(var(--turn,24deg))}
.b1 .plate .screw.a{left:calc(var(--h)*.125);top:calc(var(--h)*.125)} .b1 .plate .screw.b{right:calc(var(--h)*.125);top:calc(var(--h)*.125);--turn:-38deg}
.b1 .plate .screw.c{left:calc(var(--h)*.125);bottom:calc(var(--h)*.125);--turn:71deg} .b1 .plate .screw.d{right:calc(var(--h)*.125);bottom:calc(var(--h)*.125);--turn:8deg}

/* two rows: a small word over a big one */
.b1 .plate.two{flex-direction:column;gap:calc(var(--h)*.055);padding:0 calc(var(--h)*.37)} .b1 .plate.two small{font-size:calc(var(--h)*.25)} .b1 .plate.two b{font-size:calc(var(--h)*.47)}
/* ABOVE = BULL over BELOW = BEAR, with the average itself running through the middle */
.b1 .plate.split{display:block;padding:0;width:900px;height:360px} .b1 .split .half{position:absolute;left:0;right:0;height:180px;display:flex;align-items:center;justify-content:center;gap:34px;--h:180px}
.b1 .split .half.bull{top:4px} .b1 .split .half.bear{bottom:4px} .b1 .split .half b{font-size:112px}
.b1 .split .half .g{width:104px;height:104px} .b1 .split .half.lit .g{fill:var(--c);filter:drop-shadow(0 0 3px rgba(var(--rgb),.95)) drop-shadow(0 0 18px rgba(var(--rgb),.6))}
.b1 .split .through{position:absolute;left:-120px;right:-120px;top:175px;height:10px;border-radius:5px;background:linear-gradient(180deg,var(--c),var(--hi) 50%,var(--c));box-shadow:0 0 0 2px rgba(0,0,0,.55),0 0 12px rgba(var(--rgb),.9),0 0 44px rgba(var(--rgb),.55)}

/* letters cut into the steel and filled with coloured glass: dull with no light behind them, bright when lit */
.b1 .plate b,.b1 .glass{position:relative;font:800 calc(var(--h)*.62)/1 var(--f-name);letter-spacing:.015em;-webkit-background-clip:text;background-clip:text;color:transparent;
  background-image:linear-gradient(180deg,rgba(0,0,0,.60) 16%,rgba(0,0,0,.10) 44%,rgba(0,0,0,0) 72%),linear-gradient(var(--off),var(--off));filter:drop-shadow(0 2px 0 rgba(255,240,215,.24))}
.b1 .plate small{position:relative;font:700 calc(var(--h)*.30)/1 var(--f-name);letter-spacing:.05em;color:var(--off);text-shadow:0 1.5px 0 rgba(255,240,215,.16)}
.b1 .plate .g{position:relative;width:calc(var(--h)*.54);height:calc(var(--h)*.54);fill:var(--off);filter:drop-shadow(0 2px 0 rgba(255,240,215,.22))}
.b1 .lit.plate b,.b1 .lit .glass,.b1 .glass.lit{background-image:linear-gradient(180deg,var(--c) 14%,var(--hi) 40%,var(--hi) 56%,var(--c) 88%);filter:drop-shadow(0 0 3px rgba(var(--rgb),.95)) drop-shadow(0 0 18px rgba(var(--rgb),.62))}
.b1 .lit.plate small{color:var(--hi);text-shadow:0 0 14px rgba(var(--rgb),.9)}
.b1 .lit.plate .g{fill:var(--c);filter:drop-shadow(0 0 3px rgba(var(--rgb),.95)) drop-shadow(0 0 18px rgba(var(--rgb),.6))}
.b1 .lit.plate{box-shadow:inset 0 2.5px 0 rgba(255,238,210,.50),inset 0 -3px 0 rgba(0,0,0,.72),inset 2px 0 0 rgba(255,240,215,.16),inset -2px 0 0 rgba(0,0,0,.5),inset 0 0 calc(var(--h)*.42) rgba(var(--rgb),.20),
    0 12px 0 #070707,0 13px 0 1px rgba(var(--rgb),.20),0 20px 16px rgba(0,0,0,.6),0 46px 54px rgba(0,0,0,.62),0 0 calc(var(--h)*.5) rgba(var(--rgb),.22)}
.b1 .quiet{filter:brightness(.62) saturate(.8)}

/* ---- the wire: Bitcoin's real price. A shadow on the wall, its light, the wire, its white-hot middle. --w = how thick (1 = 12 px) ---- */
.b1 .lines{position:absolute;left:0;top:0;width:1px;height:1px}
.b1 .wire path{fill:none;stroke-linejoin:round;stroke-linecap:round}
.b1 .wire .drop{stroke:#000;stroke-width:calc(14px*var(--w,1));opacity:.62;filter:blur(calc(9px*var(--w,1)))}
.b1 .wire .halo{stroke:rgb(var(--rgb));stroke-width:calc(44px*var(--w,1));opacity:.20;filter:blur(calc(26px*var(--w,1)))}
.b1 .wire .glow{stroke:rgb(var(--rgb));stroke-width:calc(20px*var(--w,1));opacity:.58;filter:blur(calc(8px*var(--w,1)))}
.b1 .wire .body{stroke:var(--deep);stroke-width:calc(12px*var(--w,1))}
.b1 .wire .light{stroke:var(--c);stroke-width:calc(8.5px*var(--w,1))}
.b1 .wire .core{stroke:var(--hi);stroke-width:calc(3.6px*var(--w,1))}
.b1 .wire.rest .halo{display:none} .b1 .wire.rest .glow{opacity:.20} .b1 .wire.rest .core{opacity:.35}      /* named, and still on the wall */
.b1 .wire.quiet{filter:none} .b1 .wire.quiet .halo,.b1 .wire.quiet .glow,.b1 .wire.quiet .core{display:none} .b1 .wire.quiet .light{stroke:var(--off);opacity:.8}
.b1 .wire.weekly .body,.b1 .wire.weekly .light,.b1 .wire.weekly .core,.b1 .wire.weekly .glow{stroke-dasharray:var(--dash);stroke-linecap:butt}      /* one piece a week */
.b1 .fall{opacity:.85;filter:blur(7px)}
.b1 .clamp .seat{fill:#050505;opacity:.75}                                   /* a steel collar where the wire changes colour */
.b1 .ring circle,.b1 .ring path{fill:none;stroke:var(--c);stroke-width:7;stroke-linecap:round}      /* a crossing: green up through the average, red down through it */
.b1 .ring .inner{stroke:var(--hi);stroke-width:2.6}
.b1 .ring{filter:drop-shadow(0 0 5px rgba(var(--rgb),.9)) drop-shadow(0 0 22px rgba(var(--rgb),.7))}

/* ---- the time scale: a dark steel rule screwed to the wall, its marks filled with bone white ---- */
.b1 .rule{position:absolute;height:128px;border-radius:7px;
  background:linear-gradient(180deg,rgba(255,240,215,.16) 0,rgba(255,240,215,.02) 40%,rgba(0,0,0,.42) 100%),url(../steel-dark.jpg);
  box-shadow:inset 0 3px 0 rgba(225,230,235,.62),inset 0 -3px 0 rgba(0,0,0,.7),0 9px 0 #070707,0 26px 30px rgba(0,0,0,.6)}
.b1 .rule .tick{position:absolute;top:3px;width:4px;margin-left:-2px;height:30px;background:#cfc7b6;box-shadow:1.5px 0 0 rgba(0,0,0,.6)}
.b1 .rule .tick.big{height:125px;opacity:.6}
.b1 .rule b{position:absolute;top:18px;padding-left:16px;font:700 54px/1 var(--f-name);letter-spacing:.02em;color:#ddd5c4;text-shadow:0 -1.5px 0 rgba(0,0,0,.75)}
.b1 .rule em{position:absolute;top:75px;padding-left:16px;font:600 39px/1 var(--f-small);letter-spacing:.02em;color:#aba392;text-shadow:0 -1.5px 0 rgba(0,0,0,.75)}
.b1 .rule.years{height:92px} .b1 .rule.years .tick{height:89px;opacity:.6} .b1 .rule.years .screw{top:36px} .b1 .rule.years b{top:20px}
.b1 .rule.tight b{font-size:33px;padding-left:9px;top:20px} .b1 .rule.tight em{font-size:31px;padding-left:9px;top:66px} .b1 .rule.tight{height:112px} .b1 .rule.tight .tick.big{height:109px}
.b1 .rule .screw{width:20px;height:20px;top:54px} .b1 .rule .screw.a{left:16px} .b1 .rule .screw.b{right:16px;--turn:-52deg}

/* ---- a rod from a date to its place on the line ---- */
.b1 .rod{position:absolute;width:9px;margin-left:-4.5px;border-radius:4px;background:linear-gradient(90deg,#3a3e43,#c9ced3 26%,#f2f4f6 42%,#7f868d 66%,#2a2d31);box-shadow:0 0 0 1px rgba(0,0,0,.5),9px 12px 10px rgba(0,0,0,.5)}
.b1 .rod.flat{width:auto;height:9px;margin:-4.5px 0 0;background:linear-gradient(180deg,#3a3e43,#c9ced3 26%,#f2f4f6 42%,#7f868d 66%,#2a2d31)}
.b1 .eye{position:absolute;width:54px;height:54px;margin:-27px 0 0 -27px;border-radius:50%;border:9px solid #dfe3e6;background:rgba(0,0,0,.2);box-shadow:inset 0 0 0 1.5px rgba(0,0,0,.6),0 0 0 1.5px rgba(0,0,0,.6),0 0 26px rgba(var(--rgb,236,229,214),.8),0 8px 10px rgba(0,0,0,.6)}

/* ---- a calendar page: thick paper in a steel clamp, the other pages under it. One size for a day and for a whole month ---- */
.b1 .page{position:absolute;width:300px;height:330px;transform-origin:0 0;filter:drop-shadow(0 5px 4px rgba(0,0,0,.5)) drop-shadow(0 26px 26px rgba(0,0,0,.6))}
.b1 .sheet{position:absolute;left:0;right:0;top:22px;bottom:12px;color:var(--ink);text-align:center;background:url(../paper-a.jpg) 0 0/100% 100%;
  box-shadow:0 4px 0 -1px #c4b99f,0 5px 0 -1px #6f6858,0 8px 0 -2px #b8ad94,0 9px 0 -2px #5f594b,0 12px 0 -3px #a99e86}
.b1 .page.month .sheet{background-image:url(../paper-b.jpg)}
.b1 .sheet .band{height:92px;padding-top:23px;font:800 70px/64px var(--f-name);letter-spacing:.08em;text-indent:.08em;color:#f3ead7;background:linear-gradient(180deg,#0e0d0c,#24211d)}
.b1 .sheet b{display:block;margin-top:3px;font:800 186px/146px var(--f-name);letter-spacing:-.02em}
.b1 .sheet em{font:600 39px/1 var(--f-small);letter-spacing:.05em;text-indent:.05em;color:rgba(27,25,22,.70);margin-top:7px}
.b1 .month .band{font-size:58px;letter-spacing:.02em;text-indent:.02em}
.b1 .month b{margin-top:7px;font-size:124px;line-height:98px;letter-spacing:0}
.b1 .days{display:grid;grid-template-columns:repeat(7,10px);gap:4.4px 13px;justify-content:center;margin-top:9px} .b1 .days i{height:10px;border-radius:1.5px;background:rgba(27,25,22,.55)} .b1 .days i.no{background:none}      /* every day of that month, in its own weekday column */
.b1 .grip{position:absolute;left:-10px;right:-10px;top:0;height:44px;border-radius:6px;background:linear-gradient(180deg,rgba(255,255,255,.55),rgba(255,255,255,.05) 30%,rgba(0,0,0,.25) 62%,rgba(0,0,0,.6)),url(../steel-bright.jpg);
  box-shadow:inset 0 2px 0 rgba(255,255,255,.7),inset 0 -2px 0 rgba(0,0,0,.6),0 5px 6px rgba(0,0,0,.42)}
.b1 .grip .screw{width:22px;height:22px;top:11px} .b1 .grip .screw.a{left:18px} .b1 .grip .screw.b{right:18px;--turn:-40deg}
.b1 .link{position:absolute;width:9px;margin-left:-4.5px;border-radius:4px;background:linear-gradient(90deg,#3a3e43,#dfe3e6 40%,#7f868d 66%,#2a2d31);box-shadow:0 0 0 1px rgba(0,0,0,.5)}

/* ---- the bracket: a steel beam with 2 legs and a lit red tube under it ---- */
.b1 .beam{position:absolute;height:46px;background:linear-gradient(180deg,rgba(255,255,255,.62) 0,rgba(255,255,255,.12) 14%,rgba(0,0,0,.10) 48%,rgba(0,0,0,.58) 100%),url(../steel-bright.jpg);box-shadow:inset 0 2px 0 rgba(255,255,255,.75),inset 0 -2px 0 rgba(0,0,0,.65)}
.b1 .leg{position:absolute;width:46px;background:linear-gradient(90deg,rgba(255,255,255,.42) 0,rgba(255,255,255,.05) 26%,rgba(0,0,0,.16) 60%,rgba(0,0,0,.55) 100%),url(../steel-bright.jpg);box-shadow:inset 2px 0 0 rgba(255,255,255,.5),inset -2px 0 0 rgba(0,0,0,.6),inset 0 -3px 0 rgba(0,0,0,.6)}
.b1 .brace{position:absolute;filter:drop-shadow(0 7px 5px rgba(0,0,0,.55)) drop-shadow(0 26px 24px rgba(0,0,0,.55))}
.b1 .tube{position:absolute;height:9px;border-radius:5px;background:linear-gradient(180deg,var(--c),var(--hi) 45%,var(--c));box-shadow:0 0 8px rgba(var(--rgb),.95),0 0 40px rgba(var(--rgb),.7)}
.b1 .tube.off{background:#4a1a1f;box-shadow:inset 0 2px 2px rgba(0,0,0,.6)}
.b1 .torn-right{clip-path:polygon(-20% -30%,calc(100% - 9px) -30%,calc(100% - 9px) 0,100% 12%,calc(100% - 15px) 30%,calc(100% - 2px) 49%,calc(100% - 19px) 68%,calc(100% - 5px) 86%,calc(100% - 13px) 107%,calc(100% - 13px) 170%,-20% 170%)}
.b1 .torn-left{clip-path:polygon(9px -30%,9px 0,18px 12%,3px 30%,16px 49%,0 68%,14px 86%,6px 107%,6px 170%,120% 170%,120% -30%)}

/* ---- the coin. The picture is coin.py's, the symbol lies over it once more as SVG, so its edge stays sharp ---- */
.b1 .coin{position:absolute;width:calc(var(--d)*1.1132);height:calc(var(--d)*1.1604);margin:calc(var(--d)*-.5472) 0 0 calc(var(--d)*-.5566);background:url(../coin-whole.png) 0 0/100% 100%;
  filter:drop-shadow(0 calc(var(--d)*.02) calc(var(--d)*.02) rgba(0,0,0,.6)) drop-shadow(0 calc(var(--d)*.07) calc(var(--d)*.07) rgba(0,0,0,.62))}      /* left, top = its middle, --d = across */
.b1 .coin svg{position:absolute;left:22.33%;top:20.12%;width:56.36%;height:54.07%;fill:url(#b1-btc-face)}
.b1 .coin.half{width:calc(var(--d)*1.1179);height:calc(var(--d)*1.1226);margin:calc(var(--d)*-.5377) 0 0 calc(var(--d)*-.5590);background-image:url(../coin-half-left.png)}
.b1 .coin.half.r{background-image:url(../coin-half-right.png)}
.b1 .coin.half svg{left:23.82%;top:19.96%;width:53.31%;height:55.88%;clip-path:inset(-10% 50.9% -10% -10%)} .b1 .coin.half.r svg{clip-path:inset(-10% -10% -10% 49.1%)}
.b1 .coin.rolls{background-image:url(../coin-blank.png)} .b1 .coin.rolls .mark{position:absolute;inset:0;filter:drop-shadow(0 calc(var(--d)*-.006) 0 #fff3c8) drop-shadow(0 calc(var(--d)*.014) calc(var(--d)*.008) rgba(38,17,0,.85))} .b1 .coin.rolls svg{fill:#f2c255}
.b1 .shine{position:absolute;border-radius:50%;background:radial-gradient(closest-side,rgba(var(--rgb),.34),rgba(var(--rgb),.12) 50%,rgba(var(--rgb),0))}      /* the light a lit thing throws on the wall */

/* ---- the coin rail: new Bitcoin comes out of a slot in the wall and rolls down ---- */
.b1 .slope{position:absolute;transform-origin:0 0}
.b1 .track{position:absolute;left:0;right:0;border-radius:6px}
.b1 .track.back{top:-10px;height:30px;background:linear-gradient(180deg,#4b5055,#1a1c1e)}
.b1 .track.front{top:-24px;height:62px;background:linear-gradient(180deg,rgba(255,255,255,.66) 0,rgba(255,255,255,.10) 12%,rgba(0,0,0,.10) 44%,rgba(0,0,0,.62) 100%),url(../steel-bright.jpg);
  box-shadow:inset 0 2px 0 rgba(255,255,255,.8),inset 0 -3px 0 rgba(0,0,0,.65),0 10px 9px rgba(0,0,0,.55),0 30px 32px rgba(0,0,0,.55)}
.b1 .slot{position:absolute;border-radius:16px;background:linear-gradient(180deg,rgba(255,240,215,.20) 0,rgba(255,240,215,.02) 36%,rgba(0,0,0,.44) 100%),url(../steel-dark.jpg);
  box-shadow:inset 0 3px 0 rgba(255,238,210,.5),inset 0 -3px 0 rgba(0,0,0,.72),0 14px 0 #070707,0 44px 50px rgba(0,0,0,.65)}
.b1 .slot .screw{width:20px;height:20px;top:12px} .b1 .slot .screw.a{left:12px} .b1 .slot .screw.b{right:12px;--turn:-38deg} .b1 .slot .screw.c{left:12px;top:auto;bottom:12px;--turn:71deg} .b1 .slot .screw.d{right:12px;top:auto;bottom:12px;--turn:8deg}
.b1 .slot .hole{position:absolute;left:44px;right:44px;top:44px;bottom:44px;border-radius:12px;overflow:hidden;background:radial-gradient(ellipse at 50% 40%,#2c1c07 0,#0c0804 58%,#030303 100%);
  box-shadow:inset 0 12px 20px #000,inset 0 -2px 0 rgba(255,240,215,.16),0 0 0 5px #2b2d30,0 0 0 7px rgba(255,240,215,.22)}

/* the end of the rail that's in the slot fades into the dark, so there's no end to see */
.b1 .from-dark .track{-webkit-mask:linear-gradient(90deg,transparent 30px,#000 230px);mask:linear-gradient(90deg,transparent 30px,#000 230px)}
/* the slot's dark lies on each coin and on the rail itself, in their own shape, so it has no edge of its own */
.b1 .shade{position:absolute;inset:0;border-radius:inherit;background:linear-gradient(90deg,#050403 0,rgba(5,4,3,.90) 34%,rgba(5,4,3,.52) 66%,rgba(5,4,3,.16) 87%,rgba(5,4,3,0) 100%) var(--from) 0/var(--reach) 100% no-repeat}
.b1 .coin .shade{border-radius:0;-webkit-mask:url(../coin-blank.png) 0 0/100% 100%;mask:url(../coin-blank.png) 0 0/100% 100%}

/* ---- gold you can pick up: a block in the rail, a bar on a chart, the arrow ---- */
.b1 .block{position:absolute;display:flex;align-items:center;justify-content:center;border-radius:5px;
  background:linear-gradient(180deg,rgba(255,250,226,.90) 0,rgba(255,244,205,.30) 9%,rgba(255,236,180,.10) 40%,rgba(90,48,4,.20) 70%,rgba(72,36,2,.62) 100%),url(../gold.jpg);
  box-shadow:inset 0 2px 0 rgba(255,253,240,.9),inset 0 -3px 0 rgba(60,28,0,.7),inset 3px 0 0 rgba(255,246,214,.45),inset -3px 0 0 rgba(80,40,0,.5)}
.b1 .block b{font:800 var(--type,60px)/1 var(--f-name);letter-spacing:.01em;white-space:nowrap;color:#2b1602;text-shadow:0 1.5px 0 rgba(255,246,214,.75)}
.b1 .block.steel b{color:#cda45a;text-shadow:0 -1.5px 0 rgba(0,0,0,.85),0 1px 0 rgba(255,240,215,.12)}
.b1 .block.lit{box-shadow:inset 0 2px 0 rgba(255,253,240,.9),inset 0 -3px 0 rgba(60,28,0,.7),inset 3px 0 0 rgba(255,246,214,.45),inset -3px 0 0 rgba(80,40,0,.5),0 0 14px rgba(255,190,70,.85),0 0 70px rgba(255,178,46,.55)}
.b1 .block.steel{background:linear-gradient(180deg,rgba(255,240,215,.34) 0,rgba(255,240,215,.05) 12%,rgba(0,0,0,.12) 60%,rgba(0,0,0,.5) 100%),url(../steel-dark.jpg);box-shadow:inset 0 2px 0 rgba(255,238,210,.5),inset 0 -3px 0 rgba(0,0,0,.7)}
.b1 .pump .side{fill:#3f2205;stroke:#3f2205;stroke-width:4;stroke-linejoin:round} .b1 .pump .face{fill:url(#b1-pump)} .b1 .pump .grain{fill:url(#b1-gold);opacity:.42;mix-blend-mode:overlay}
.b1 .pump .edge{fill:none;stroke:rgba(70,34,2,.55);stroke-width:4;stroke-linejoin:round} .b1 .pump .sheen{fill:none;stroke:rgba(255,251,232,.88);stroke-width:4.5;stroke-linejoin:round;stroke-linecap:round}
.b1 .pump{filter:drop-shadow(0 12px 9px rgba(0,0,0,.6)) drop-shadow(0 34px 36px rgba(0,0,0,.55))}

/* ---- cast letters: thick gold, fixed straight to the wall, lit from behind ---- */
.b1 .cast{position:absolute;white-space:nowrap;text-align:center}
.b1 .cast .row{position:relative;font:800 var(--h)/.86 var(--f-name);letter-spacing:.012em} .b1 .cast .row+.row{margin-top:30px}
.b1 .cast b{position:relative;display:block;font-weight:800;-webkit-background-clip:text;background-clip:text;color:transparent;
  background-image:linear-gradient(180deg,#fffbe8 12%,#ffe08c 26%,#f5b23a 46%,#c57d18 63%,#8d5009 74%,#d99526 88%);
  filter:drop-shadow(0 -2px 0 #fff4cc)}
.b1 .cast .side{position:absolute;inset:0;color:#6d3f08;text-shadow:0 1px 0 rgb(129,76,12),0 2px 0 rgb(124,72,11),0 3px 0 rgb(119,68,11),0 4px 0 rgb(114,64,10),0 5px 0 rgb(109,60,10),0 6px 0 rgb(104,56,9),0 7px 0 rgb(99,52,9),0 8px 0 rgb(94,48,8),0 9px 0 rgb(89,44,8),0 10px 0 rgb(84,40,7),0 11px 0 rgb(79,36,7),0 12px 0 rgb(74,32,6),0 13px 0 rgb(69,28,6),0 14px 0 rgb(64,24,5),0 15px 0 rgb(59,20,5),0 16px 0 rgb(54,16,4),0 34px 26px rgba(0,0,0,.8)}
.b1 .cast .behind{position:absolute;inset:0;color:#ffb12e;filter:blur(calc(var(--h)*.13));opacity:.62}

/* ---- the 3 loops, their numbers and the stroke that goes through them: bone white, the colour of marks ---- */
.b1 .loop path{fill:rgba(236,229,214,.045);stroke:var(--c);stroke-width:10}
.b1 .loop .inner{fill:none;stroke:var(--hi);stroke-width:3}
.b1 .loop{filter:drop-shadow(0 7px 5px rgba(0,0,0,.6)) drop-shadow(0 0 12px rgba(var(--rgb),.55))}
.b1 .loop.quiet{filter:brightness(.5)}
.b1 .disc{position:absolute;width:104px;height:104px;margin:-52px 0 0 -52px;border-radius:50%;text-align:center;background:linear-gradient(180deg,rgba(255,240,215,.26),rgba(255,240,215,.02) 40%,rgba(0,0,0,.5)),url(../steel-dark.jpg);
  box-shadow:inset 0 2.5px 0 rgba(255,238,210,.6),inset 0 -3px 0 rgba(0,0,0,.7),0 0 0 7px var(--c),0 0 22px rgba(var(--rgb),.55),0 12px 16px rgba(0,0,0,.6)}
.b1 .disc b{--h:112px;display:block;line-height:104px}
.b1 .strike path{fill:none;stroke:var(--c);stroke-width:26;stroke-linecap:round} .b1 .strike .inner{stroke:var(--hi);stroke-width:12}
.b1 .strike{filter:drop-shadow(0 9px 6px rgba(0,0,0,.7)) drop-shadow(0 0 16px rgba(var(--rgb),.6))}

/* ---- the rail of cycles: a steel rail with a groove, a year mark every year, gold blocks that fit between 2 tops ---- */
.b1 .rail{position:absolute;height:124px;border-radius:9px;background:linear-gradient(180deg,rgba(255,255,255,.60) 0,rgba(255,255,255,.10) 9%,rgba(0,0,0,.22) 40%,rgba(0,0,0,.66) 100%),url(../steel-bright.jpg);
  box-shadow:inset 0 2.5px 0 rgba(255,255,255,.8),inset 0 -3px 0 rgba(0,0,0,.7),0 12px 0 #070707,0 34px 38px rgba(0,0,0,.65)}
.b1 .rail .groove{position:absolute;left:14px;right:14px;top:29px;bottom:13px;border-radius:5px;background:linear-gradient(180deg,#020202,#141416);box-shadow:inset 0 7px 9px #000,0 1.5px 0 rgba(255,255,255,.34)}
.b1 .rail .tick{position:absolute;top:6px;width:4px;margin-left:-2px;height:17px;background:#111315;box-shadow:1.5px 0 0 rgba(255,255,255,.35)}
.b1 .stop{position:absolute;width:26px;margin-left:-13px;border-radius:13px;background:linear-gradient(90deg,#5e3407,#ffd977 30%,#fff3cb 42%,#d08e23 64%,#5a3206);box-shadow:0 0 0 1.5px rgba(0,0,0,.6),0 0 20px rgba(255,178,46,.55),0 8px 9px rgba(0,0,0,.6)}
.b1 .stop.steel{background:linear-gradient(90deg,#3a3e43,#c9ced3 30%,#f2f4f6 42%,#7f868d 66%,#2a2d31);box-shadow:0 0 0 1.5px rgba(0,0,0,.6),0 8px 9px rgba(0,0,0,.6)}
.b1 .stud.rest{box-shadow:0 0 0 3px rgba(0,0,0,.65);filter:brightness(.72)}
.b1 .stud{position:absolute;width:var(--d);height:var(--d);margin:calc(var(--d)*-.5) 0 0 calc(var(--d)*-.5);border-radius:50%;background:radial-gradient(circle at 42% 34%,#ffffff 6%,#fff0bd 30%,#ffc147 62%,#a8660f);box-shadow:0 0 0 3px rgba(0,0,0,.65),0 0 14px rgba(255,190,70,.95),0 0 46px rgba(255,178,46,.75)}      /* a top on the line */
.b1 .rise{position:absolute;width:7px;margin-left:-3.5px;background:linear-gradient(180deg,#ffc95c,rgba(116,186,255,.95));box-shadow:0 0 12px rgba(255,190,70,.6)}      /* how far a top stands above the average */

/* ---- the loupe: a steel ring with a thick glass, the same 2 lines much bigger inside ---- */
.b1 .loupe{position:absolute;width:var(--d);height:var(--d);margin:calc(var(--d)*-.5) 0 0 calc(var(--d)*-.5);border-radius:50%;
  background:conic-gradient(from 20deg,#6d747b,#f4f6f7 7%,#8a9198 15%,#33373b 26%,#7c838a 36%,#dfe3e6 45%,#6a7178 54%,#26292c 66%,#7c838a 76%,#eef0f2 85%,#6d747b);
  box-shadow:inset 0 0 0 3px rgba(255,255,255,.4),inset 0 0 0 5px rgba(0,0,0,.45),0 14px 0 -2px #060606,0 26px 22px rgba(0,0,0,.6),0 70px 80px rgba(0,0,0,.7)}
.b1 .loupe .glass-in{position:absolute;inset:44px;border-radius:50%;overflow:hidden;background:radial-gradient(circle at 50% 30%,#1c1a18 0,#100f10 52%,#070708 100%);box-shadow:0 0 0 4px #0b0c0d,0 0 0 6px rgba(255,255,255,.28)}
.b1 .loupe .rim{position:absolute;inset:44px;border-radius:50%;box-shadow:inset 0 16px 30px rgba(0,0,0,.85),inset 0 -4px 14px rgba(255,240,215,.10);background:linear-gradient(158deg,rgba(255,255,255,.10) 0,rgba(255,255,255,.03) 22%,rgba(255,255,255,0) 34%)}
.b1 .gap path{fill:none;stroke:#fffaf0;stroke-width:7;stroke-linecap:round} .b1 .gap{filter:drop-shadow(0 0 8px rgba(0,0,0,.9))}

/* ---- the porthole: a bolted steel ring with dark steel behind it. Who's in it leans out: the ring's upper half is behind him, its lower half in front ---- */
.b1 .porthole{position:absolute;width:var(--d);height:var(--d);margin:calc(var(--d)*-.5) 0 0 calc(var(--d)*-.5)} .b1 .porthole.quiet{filter:brightness(.62) saturate(.8)}
.b1 .hoop{position:absolute;inset:0;border-radius:50%;background:conic-gradient(from 0deg,rgba(255,255,255,.50),rgba(255,255,255,.12) 11%,rgba(0,0,0,.24) 25%,rgba(0,0,0,.40) 38%,rgba(0,0,0,.20) 50%,rgba(0,0,0,.40) 62%,rgba(0,0,0,.24) 75%,rgba(255,255,255,.12) 89%,rgba(255,255,255,.50)),url(../steel-bright.jpg) 50% 50%;
  box-shadow:inset 0 3px 0 rgba(255,255,255,.8),inset 0 -4px 0 rgba(0,0,0,.65),0 12px 0 -1px #060606,0 26px 22px rgba(0,0,0,.6),0 62px 70px rgba(0,0,0,.66)}
.b1 .porthole .back{position:absolute;inset:6.07%;border-radius:50%;background:radial-gradient(circle at 60% 40%,rgba(255,224,176,.46) 0,rgba(255,206,140,.16) 40%,rgba(0,0,0,0) 66%),linear-gradient(180deg,rgba(0,0,0,.25),rgba(0,0,0,.55)),url(../steel-dark.jpg);
  box-shadow:inset 0 16px 26px rgba(0,0,0,.9),inset 0 0 0 3px rgba(0,0,0,.6)}
.b1 .porthole .who{position:absolute;left:4.107%;top:-21.07%;width:91.786%;height:122.5%;background:url(../doc-brown.png) 0 0/100% 100%;filter:drop-shadow(0 6px 6px rgba(0,0,0,.55)) drop-shadow(0 22px 22px rgba(0,0,0,.55))}
.b1 .porthole .fore{position:absolute;inset:0;clip-path:inset(50% -20% -30% -20%)} .b1 .hoop.rim{box-shadow:inset 0 -4px 0 rgba(0,0,0,.65);-webkit-mask:radial-gradient(closest-side,transparent calc(87.86% - 1px),#000 87.86%);mask:radial-gradient(closest-side,transparent calc(87.86% - 1px),#000 87.86%)}
.b1 .porthole .lip{position:absolute;inset:6.07%;border-radius:50%;box-shadow:inset 0 -7px 12px rgba(0,0,0,.62),0 0 0 2.5px rgba(255,255,255,.34)}

/* ---- the 3 screen-share pages: bars, a price scale, faint levels. The same materials ---- */
.b1 .bar{position:absolute;border-radius:6px 6px 0 0;
  background:linear-gradient(90deg,rgba(255,250,226,.62) 0,rgba(255,244,205,.10) 6%,rgba(255,240,196,.26) 28%,rgba(255,236,180,0) 56%,rgba(72,36,2,.42) 100%),linear-gradient(180deg,rgba(255,250,226,.42) 0,rgba(255,250,226,0) 26%,rgba(72,36,2,.40) 100%),url(../gold.jpg);
  box-shadow:inset 0 3px 0 rgba(255,253,240,.95),inset 0 14px 18px rgba(255,250,226,.35),inset -3px 0 0 rgba(80,40,0,.5),0 0 16px rgba(255,190,70,.55),0 0 80px rgba(255,178,46,.32),0 18px 22px rgba(0,0,0,.6)}
.b1 .bar.steel{border-radius:0;background:linear-gradient(90deg,rgba(255,240,215,.34) 0,rgba(255,240,215,.05) 8%,rgba(0,0,0,.05) 50%,rgba(0,0,0,.5) 100%),url(../steel-dark.jpg);box-shadow:inset -3px 0 0 rgba(0,0,0,.5)}
.b1 .bar.blue{background:linear-gradient(90deg,rgba(255,255,255,.60) 0,rgba(255,255,255,.08) 6%,rgba(255,255,255,.22) 28%,rgba(255,255,255,0) 56%,rgba(4,24,48,.45) 100%),linear-gradient(180deg,#9fd0ff 0,#4d95dc 30%,#1c5a96 100%),url(../steel-bright.jpg);background-blend-mode:normal,overlay,normal;
  box-shadow:inset 0 3px 0 rgba(255,255,255,.95),inset 0 14px 18px rgba(255,255,255,.30),inset -3px 0 0 rgba(4,24,48,.5),0 0 16px rgba(116,186,255,.55),0 0 80px rgba(116,186,255,.32),0 18px 22px rgba(0,0,0,.6)}
.b1 .value{position:absolute;white-space:nowrap;line-height:1}
.b1 .cut{position:absolute;white-space:nowrap;font:800 var(--type,150px)/1 var(--f-name);letter-spacing:.01em;color:#2b1602;text-shadow:0 2.5px 0 rgba(255,246,214,.72)} .b1 .cut.cool{color:#05203c;text-shadow:0 2.5px 0 rgba(222,239,255,.72)}      /* a number cut into a bar */
.b1 .base{position:absolute;height:26px;border-radius:5px;background:linear-gradient(180deg,rgba(255,255,255,.62) 0,rgba(255,255,255,.12) 16%,rgba(0,0,0,.10) 48%,rgba(0,0,0,.58) 100%),url(../steel-bright.jpg);box-shadow:inset 0 2px 0 rgba(255,255,255,.75),0 9px 8px rgba(0,0,0,.55),0 26px 26px rgba(0,0,0,.5)}
.b1 .beamline{position:absolute;height:9px;border-radius:5px;background:linear-gradient(180deg,var(--c),var(--hi) 50%,var(--c));box-shadow:0 0 0 2px rgba(0,0,0,.6),0 0 12px rgba(var(--rgb),.95),0 0 44px rgba(var(--rgb),.6)}
.b1 .level{position:absolute;height:2px;background:rgba(236,229,214,.13);box-shadow:0 1.5px 0 rgba(0,0,0,.6)}
.b1 .mark{position:absolute;white-space:nowrap;font:600 34px/1 var(--f-small);letter-spacing:.01em;color:#cbc3b2;text-shadow:0 2px 3px rgba(0,0,0,.9)}
.b1 .missing{position:absolute;background:repeating-linear-gradient(135deg,rgba(var(--rgb),.62) 0 5px,rgba(var(--rgb),.16) 5px 15px)}
.b1 .plate.title{display:flex;flex-direction:column;align-items:flex-start;gap:calc(var(--h)*.03);height:auto;padding:calc(var(--h)*.18) calc(var(--h)*.30)} .b1 .plate.title .word{font-size:calc(var(--h)*.42)}

/* ---- small print, etched into the wall ---- */
.b1 .print{position:absolute;white-space:nowrap;font:600 40px/1 var(--f-small);letter-spacing:.12em;color:rgba(236,229,214,.62);text-shadow:0 -1.5px 0 rgba(0,0,0,.8)}

/* ---- the finish, fixed to the screen: after the camera, never inside it ---- */
.b1 .vig{position:absolute;inset:0;pointer-events:none;background:radial-gradient(ellipse 86% 88% at 50% 47%,rgba(5,5,6,0) 48%,rgba(5,5,6,.34) 82%,rgba(5,5,6,.62) 100%)}`;

export const VAULT_SPRITE = `<defs><linearGradient id="b1-btc-face" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff6d8" stop-opacity=".55"/><stop offset=".5" stop-color="#ffe08a" stop-opacity=".16"/><stop offset="1" stop-color="#ffcf66" stop-opacity="0"/></linearGradient><linearGradient id="b1-rod" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#3a3e43"/><stop offset=".22" stop-color="#c9ced3"/><stop offset=".42" stop-color="#f2f4f6"/><stop offset=".66" stop-color="#7f868d"/><stop offset="1" stop-color="#2a2d31"/></linearGradient><linearGradient id="b1-tube" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff3c9"/><stop offset=".2" stop-color="#ffd367"/><stop offset=".5" stop-color="#e29a22"/><stop offset=".8" stop-color="#8a5210"/><stop offset="1" stop-color="#4a2805"/></linearGradient><linearGradient id="b1-pump" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff6d4"/><stop offset=".16" stop-color="#ffd973"/><stop offset=".5" stop-color="#f0b03a"/><stop offset=".82" stop-color="#cd8d25"/><stop offset="1" stop-color="#a96c14"/></linearGradient><pattern id="b1-gold" width="1200" height="700" patternUnits="userSpaceOnUse"><image href="../gold.jpg" width="1200" height="700"/></pattern><linearGradient id="b1-fall-gold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffb52e" stop-opacity=".34"/><stop offset=".5" stop-color="#ffb52e" stop-opacity=".10"/><stop offset="1" stop-color="#ffb52e" stop-opacity="0"/></linearGradient><linearGradient id="b1-fall-bull" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2bd982" stop-opacity=".40"/><stop offset=".5" stop-color="#2bd982" stop-opacity=".13"/><stop offset="1" stop-color="#2bd982" stop-opacity="0"/></linearGradient><linearGradient id="b1-fall-bear" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff3b4a" stop-opacity=".42"/><stop offset=".5" stop-color="#ff3b4a" stop-opacity=".13"/><stop offset="1" stop-color="#ff3b4a" stop-opacity="0"/></linearGradient><radialGradient id="b1-steel-ball" cx=".38" cy=".28" r=".8"><stop offset="0" stop-color="#ffffff"/><stop offset=".22" stop-color="#d5dade"/><stop offset=".55" stop-color="#82898f"/><stop offset="1" stop-color="#202327"/></radialGradient><radialGradient id="b1-gold-ball" cx=".38" cy=".28" r=".8"><stop offset="0" stop-color="#fffbe6"/><stop offset=".2" stop-color="#ffe49a"/><stop offset=".55" stop-color="#e9a52c"/><stop offset="1" stop-color="#5e3407"/></radialGradient></defs><symbol id="b1-btc" viewBox="0 0 100 100" preserveAspectRatio="none"><g transform="rotate(12 50 50)"><path d="M19 18H58C70.500 18 77.500 24 77.500 33.500C77.500 41 73.500 46 66.500 48.300C75.500 50.300 81 56 81 65C81 76 72.500 82 59 82H19V71H29.500V29H19ZM44.500 29V43.800H56C60.800 43.800 63.300 41 63.300 36.400C63.300 31.800 60.800 29 56 29ZM44.500 54.500V71H58C63.600 71 66.300 67.900 66.300 62.700C66.300 57.600 63.600 54.500 58 54.500ZM38.500 5.500H48V25H38.500ZM55 5.500H64.500V25H55ZM38.500 75H48V94.500H38.500ZM55 75H64.500V94.500H55Z"/></g></symbol><symbol id="b1-bull" viewBox="0 0 100 100" preserveAspectRatio="none"><path d="M37 35C22 36 7 27 5 5C12 17 23 22 40 23H60C77 22 88 17 95 5C93 27 78 36 63 35C69 37 71 41 69.500 47L62.500 79C60.500 89 56 95 50 95C44 95 39.500 89 37.500 79L30.500 47C29 41 31 37 37 35ZM28 40C19 37 10 41 5 49C14 54 24 53 30.500 48ZM72 40C81 37 90 41 95 49C86 54 76 53 69.500 48Z"/><path fill="#0f0f10" d="M37.500 49L46 53.500L45 58C41.500 57.500 38.500 54.500 37.500 49ZM62.500 49L54 53.500L55 58C58.500 57.500 61.500 54.500 62.500 49ZM43.500 79C46 78.500 47.500 80.500 47.500 84.500C44.500 84.500 43 82.500 43.500 79ZM56.500 79C54 78.500 52.500 80.500 52.500 84.500C55.500 84.500 57 82.500 56.500 79Z"/></symbol><symbol id="b1-bear" viewBox="0 0 100 100" preserveAspectRatio="none"><path d="M22 8C30 8 36.500 13 38 20C42 18.800 46 18.200 50 18.200C54 18.200 58 18.800 62 20C63.500 13 70 8 78 8C87.500 8 95 15.500 95 25C95 31 92 36.300 87.300 39.400C90 44.500 91.500 50 91.500 55.500L97 64L88 66C86.500 71 83.500 75.500 79.500 79.500L80 87L71.500 85.500C65.500 90 58 92.800 50 92.800C42 92.800 34.500 90 28.500 85.500L20 87L20.500 79.500C16.500 75.500 13.500 71 12 66L3 64L8.500 55.500C8.500 50 10 44.500 12.700 39.400C8 36.300 5 31 5 25C5 15.500 12.500 8 22 8Z"/><path fill="#0f0f10" d="M26 39L42.500 47.500L41 53C33.500 53.500 27.500 48.500 26 39ZM74 39L57.500 47.500L59 53C66.500 53.500 72.500 48.500 74 39ZM50 58.500C57 58.500 62 60.600 62 64.200C62 68.600 56 72 52.300 73V77C57.500 77.600 62 80.400 65 85L61 87.300C58.400 83.400 54.600 81.400 50 81.400C45.400 81.400 41.600 83.400 39 87.300L35 85C38 80.400 42.500 77.600 47.700 77V73C44 72 38 68.600 38 64.200C38 60.600 43 58.500 50 58.500Z"/></symbol><symbol id="b1-up" viewBox="0 0 100 100" preserveAspectRatio="none"><path d="M50 8L90 52H66V92H34V52H10Z"/></symbol><symbol id="b1-down" viewBox="0 0 100 100" preserveAspectRatio="none"><path d="M50 92L10 48H34V8H66V48H90Z"/></symbol><symbol id="b1-next" viewBox="0 0 100 100" preserveAspectRatio="none"><path d="M92 50L52 90V66H8V34H52V10Z"/></symbol>`;
