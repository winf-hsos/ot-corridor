// Everything that hangs on the walls or stands in the rooms.
const PI = Math.PI;

// ---------------------------------------------------------------- wall items
const onWall = { left: LEFT, right: RIGHT, niche: NICHE };
const hang = (wall, y, d, fn) => at(onWall[wall], y, d, FACING[wall === "right" ? "right" : "left"], fn);

function doorSign(no, wall, d, y = 1.66) {
  hang(wall, y, d, () => { box("grey", -.075, .075, -.075, .075, 0, .008, { shade: false }); sheet("sign-" + no, .15, .15, .0095); });
}
doorSign("0009", "left", .22); doorSign("0010", "left", 2.68); doorSign("0011", "left", 4.36); doorSign("0012", "left", 7.24);
doorSign("0013", "niche", 10.80); doorSign("0014", "right", 11.74); doorSign("0015", "right", 9.35); doorSign("0016", "right", 6.70);
doorSign("0017", "right", 3.52); doorSign("0018", "right", 1.18, 1.69);

function framedPoster(name, wall, d0, d1, y0, y1) {
  hang(wall, (y0 + y1) / 2, (d0 + d1) / 2, () => {
    const w = (d1 - d0) / 2, h = (y1 - y0) / 2, f = .014;
    box("steel", -w, w, h - f, h, 0, .016); box("steel", -w, w, -h, -h + f, 0, .016);
    box("steel", -w, -w + f, -h, h, 0, .016); box("steel", w - f, w, -h, h, 0, .016);
    sheet(name, 2 * w - f, 2 * h - f, .010);
    for (const s of [-.6, .6]) rod("steel", [s * w, h, .006], [s * w, 2.606 - (y0 + y1) / 2, .006], .0012, .0012, 5);
  });
}
framedPoster("poster-dates", "niche", 8.53, 9.41, .94, 2.19);
framedPoster("poster-fruit", "niche", 10.95, 11.83, 1.0, 2.25);
framedPoster("poster-kombucha", "niche", 11.90, 12.78, 1.0, 2.25);
framedPoster("poster-precision", "right", 7.0, 7.88, 1.0, 2.25);
framedPoster("poster-rye", "right", 9.56, 10.44, 1.0, 2.25);

hang("right", 1.57, 2.40, () => {
  box("steel", -.9, .9, -.6, .6, 0, .014);
  sheet("noticeboard", 1.8, 1.2, .0155);
});
const flat = (name, wall, d, y, w, h, t = .003) => hang(wall, y, d, () => { box("white", -w / 2, w / 2, -h / 2, h / 2, 0, t, { shade: false }); sheet(name, w, h, t + .001); });
flat("fire-sign", "left", 2.05, 2.07, .15, .15);
hang("left", 1.86, 2.03, () => {
  const g = new T.BufferGeometry(), a = .1, h = .173;   // triangular warning sign
  g.setAttribute("position", new T.Float32BufferAttribute([-a, -h / 2, .003, a, -h / 2, .003, 0, h / 2, .003], 3));
  g.setAttribute("normal", new T.Float32BufferAttribute([0, 0, 1, 0, 0, 1, 0, 0, 1], 3));
  g.setAttribute("uv", new T.Float32BufferAttribute([.0, .04, 1, .04, .5, .99], 2));
  emit("co2-triangle", g);
});
flat("co2-text", "left", 2.03, 1.68, .15, .15, .001);
flat("flyers-0014", "right", 12.02, 1.78, .29, .22, .002);
at(-1.17, 1.95, STEP, FACING.end, () => { box("white", -.075, .075, -.075, .075, 0, .003, { shade: false }); sheet("fire-sign", .15, .15, .004); });
hang("left", 2.26, 6.52, () => box("redLabel", -.075, .075, -.011, .011, 0, .002, { shade: false }));

function callPoint() { box("red", -.055, .055, -.055, .055, 0, .035); sheet("call-point", .11, .11, .0365); }
hang("right", 1.42, 1.22, callPoint);
at(-.47, 1.38, END, FACING.end, callPoint);
at(1.13, 2.05, END, FACING.end, () => { box("white", -.075, .075, -.075, .075, 0, .003, { shade: false }); sheet("fire-sign", .15, .15, .004); });

// time recording terminal with the grey box below it
hang("left", 1.27, .06, () => {
  box("black", -.075, .075, -.055, .075, 0, .045); sheet("terminal-screen", .145, .115, .0465, 0, .013);
  box("black", -.075, .075, -.115, -.06, 0, .05); sheet("terminal-reader", .145, .052, .0515, 0, -.088);
});
hang("left", .98, .06, () => { box("offwhite", -.08, .08, -.06, .06, 0, .05); sheet("terminal-box", .158, .118, .0515); });

// switches and sockets
function plate(x, y, d, turn, kind) {
  at(x, y, d, turn, () => {
    box("white", -.04, .04, -.04, .04, 0, .01, { shade: false });
    if (kind === "socket") { rod("offwhite", [0, 0, .009], [0, 0, .0115], .021, .021, 20); rod("grey", [-.009, 0, .011], [-.009, 0, .0125], .003, .003, 8); rod("grey", [.009, 0, .011], [.009, 0, .0125], .003, .003, 8); }
    else box("white", -.028, .028, -.028, .028, .01, .015, { shade: false });
  });
}
plate(LEFT, .3, 3.9, FACING.left, "socket"); plate(RIGHT, .3, 6.95, FACING.right, "socket"); plate(NICHE, .3, 11.4, FACING.left, "socket");
plate(LEFT, 1.1, 5.55, FACING.left); plate(RIGHT, 1.1, 5.2, FACING.right); plate(NICHE, 1.1, 9.62, FACING.left);
plate(LEFT, 1.12, -1.5, FACING.left); plate(LEFT, .3, -1.5, FACING.left, "socket"); plate(1.95, 1.1, -.5, FACING.end); plate(1.95, 1.4, -.5, FACING.end); plate(1.95, .3, -.5, FACING.end, "socket");
plate(-2.0, .95, 5.6, FACING.back, "socket");

// ---------------------------------------------------------------- fire extinguishers
function extinguisher(horn) {   // back towards -z, base at y = 0
  lathe("red", 0, 0, 0, [[0, 0], [.066, 0], [.07, .012], [.07, .44], [.062, .485], [.035, .515], [.02, .525], [.02, .54]]);
  sheetCurve("white", .0708, .10, .19); sheetCurve("white", .0708, .24, .36); sheetCurve("yellow", .0712, .205, .225);
  rod("black", [0, 0, 0], [0, .022, 0], .072, .072, 24);
  rod("steel", [0, .535, 0], [0, .575, 0], .017);
  box("black", -.012, .012, .575, .588, -.03, .1, { shade: false }); box("black", -.012, .012, .60, .614, -.03, .09, { shade: false });
  box("steel", -.05, .05, .40, .42, -.085, -.068, { shade: false });
  if (horn) {
    tube("black", [[0, .56, .02], [-.06, .7, .03], [-.17, .78, .03], [-.21, .7, .03], [-.17, .6, .04], [-.12, .5, .05]], .011);
    rod("black", [-.12, .52, .05], [-.10, .27, .06], .018, .052, 20);
  } else {
    tube("black", [[0, .56, .02], [.07, .55, .04], [.1, .4, .05], [.09, .2, .055], [.085, .1, .055]], .009);
    rod("black", [.085, .12, .055], [.085, .03, .055], .011, .015);
  }
}
function sheetCurve(name, r, y0, y1) {
  const g = new T.CylinderGeometry(r, r, y1 - y0, 14, 1, true, -.95, 1.9);
  g.translate(0, (y0 + y1) / 2, 0);
  emit(name, g);
}
at(LEFT + .09, .30, 1.94, FACING.left, () => extinguisher(true));
at(-1.17, .28, STEP - .09, FACING.end, () => extinguisher(false));
at(1.2, .25, END - .1, FACING.end, () => extinguisher(false));

// ---------------------------------------------------------------- magazine racks
function magazineRack(d, order, lean = 0) {
  hang("left", 0, d, () => {
    box("steel", -.19, .19, .88, 1.75, 0, .004, { shade: false });
    for (const x of [-.17, .17]) for (const y of [.9, 1.73]) rod("grey", [x, y, .004], [x, y, .007], .006, .006, 10);
    order.forEach((name, i) => {
      const y = 1.62 - i * .168, m = materials[name], ratio = { "mag-1": .86, "mag-2": .78, "mag-3": .55, "mag-4": .72, "mag-5": .59 }[name], w = .235, h = w * ratio;
      tilted(-.02 + lean * (i % 2 ? .02 : -.02), y, .055, -.32, 0, lean * (i % 2 ? .12 : -.08), () => {
        box("offwhite", -w / 2, w / 2, -h / 2 - .02, h / 2, -.012, .004); sheet(name, w, h, .0055);
        box("glass", -w / 2 - .01, w / 2 + .01, -h / 2 - .03, -h / 2 - .025, -.02, .03, { shade: false });
        box("glass", -w / 2 - .01, w / 2 + .01, -h / 2 - .03, -h / 2 + .06, .03, .032, { shade: false });
      });
    });
  });
}
magazineRack(5.60, ["mag-1", "mag-2", "mag-3", "mag-4", "mag-5"]);
magazineRack(7.58, ["mag-3", "mag-4", "mag-2", "mag-5", "mag-1"], 1);

// ---------------------------------------------------------------- foyer
at(-.93, 0, -.46, 0, () => {   // coat stand with umbrella
  lathe("black", 0, 0, 0, [[0, 0], [.19, 0], [.195, .012], [.17, .03], [.03, .045], [0, .045]]);
  rod("steel", [0, .04, 0], [0, 1.72, 0], .019, .019, 18);
  rod("black", [0, 1.60, 0], [0, 1.66, 0], .03, .03, 18);
  for (let i = 0; i < 8; i++) {
    const a = i * PI / 4, c = Math.cos(a), s = Math.sin(a), up = i % 2;
    tube("chrome", up ? [[0, 1.62, 0], [.1 * c, 1.6, .1 * s], [.16 * c, 1.68, .16 * s], [.14 * c, 1.78, .14 * s]] : [[0, 1.6, 0], [.09 * c, 1.52, .09 * s], [.14 * c, 1.53, .14 * s], [.16 * c, 1.6, .16 * s]], .007, 14);
    ball("black", (up ? .14 : .16) * c, up ? 1.785 : 1.605, (up ? .14 : .16) * s, .011);
  }
  const ring = [];
  for (let i = 0; i <= 12; i++) ring.push([.13 * Math.cos(i * PI / 6), .52, .13 * Math.sin(i * PI / 6)]);
  tube("chrome", ring, .005, 40);
  rod("chrome", [0, .52, 0], [.13, .52, 0], .005);
  rod("grey", [.115, .06, .03], [.1, .66, .025], .012, .038, 12);   // folded umbrella
  rod("black", [.1, .66, .025], [.097, .84, .023], .006);
  tube("black", [[.097, .84, .023], [.095, .92, .023], [.12, .95, .023], [.145, .92, .023], [.143, .88, .023]], .009, 16);
});
colliders.push(new T.Box3(new T.Vector3(-1.1, 0, .3), new T.Vector3(-.76, 1.8, .62)));
at(-.35, 0, -4.4, FACING.back, () => {   // lift
  box("frame", -.55, -.47, 0, 2.16, 0, .02); box("frame", .47, .55, 0, 2.16, 0, .02); box("frame", -.55, .55, 2.1, 2.16, 0, .02);
  box("grey", -.47, -.002, 0, 2.1, 0, .006); box("grey", .002, .47, 0, 2.1, 0, .006); box("rubber", -.002, .002, 0, 2.1, 0, .007, { shade: false });
});
at(LEFT, 1.1, -3.95, FACING.left, () => { box("steel", -.05, .05, -.12, .12, 0, .008); for (const y of [.04, -.04]) rod("lampGlow", [0, y, .008], [0, y, .013], .016); });
at(1.44, 0, -4.4, FACING.back, () => {   // white door beside the lift
  box("frame", -.46, -.41, 0, 2.14, 0, .02); box("frame", .41, .46, 0, 2.14, 0, .02); box("frame", -.46, .46, 2.09, 2.14, 0, .02);
  box("leaf", -.41, .41, 0, 2.09, 0, .008); box("steel", -.35, -.31, .93, 1.16, .008, .016);
  rod("chrome", [-.33, 1.08, .01], [-.33, 1.08, .06], .01); rod("chrome", [-.33, 1.08, .06], [-.2, 1.08, .06], .0095);
  box("steel", .1, .36, 2.0, 2.06, .008, .05); at(0, 1.68, 0, 0, () => sheet("fire-door", .21, .066, .0095));
});

// ---------------------------------------------------------------- sideboard with brochures
at(1.115, 0, 0, FACING.right, () => {   // local x runs against d, front towards the corridor
  const front = .225, back = -.215;
  for (const [a, b] of [[-2.43, -1.24], [-3.62, -2.44]]) {
    box("grey", a + .02, b - .02, 0, .07, back, front - .03);
    box("sideboard", a, b, .07, .80, back, front - .02, { solid: true });
    box("sideboard", a, b, .80, .822, back, front);
    const m = (a + b) / 2;
    box("sideboard", a + .004, m + .02, .075, .795, front - .02, front - .002);
    box("sideboard", m - .02, b - .004, .075, .795, front - .012, front + .006);
    box("rubber", m - .022, m - .02, .075, .795, front - .012, front + .007, { shade: false });
    for (const x of [a + .07, b - .07]) { box("black", x - .008, x + .008, .47, .60, front + .004, front + .03, { shade: false }); }
    rod("chrome", [m + .05, .72, front], [m + .05, .72, front + .014], .01);
  }
  const y = .823;
  const pile = (name, x, z, w, h, turn, n = 1, side = "white") => tilted(x, y, z, 0, turn, 0, () => {
    box(side, -w / 2, w / 2, 0, .004 * n, -h / 2, h / 2);
    const g = new T.PlaneGeometry(w, h); g.rotateX(-PI / 2); g.translate(0, .004 * n + .001, 0); emit(name, g);
  });
  material("brochure-sea", "#ffffff", { size: [300, 210], draw: (c, w, h) => { const g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, "#dfe9ef"); g.addColorStop(.45, "#6d95b4"); g.addColorStop(1, "#1f4766"); c.fillStyle = g; c.fillRect(0, 0, w, h); c.fillStyle = "#fff"; c.fillRect(14, 14, 90, 7); c.fillRect(14, 26, 60, 4); c.fillStyle = "#2a5e3a"; c.fillRect(0, h * .8, w, h * .2); } });
  material("brochure-field", "#ffffff", { size: [210, 297], draw: (c, w, h) => { c.fillStyle = "#4f6b34"; c.fillRect(0, 0, w, h); speckle(c, w, h, 2600, ["#7f9a4c", "#35491f", "#c3b56a"]); c.fillStyle = "#e8efe9"; c.fillRect(0, 0, w, 62); c.fillStyle = "#33463a"; c.fillRect(14, 18, 120, 9); c.fillRect(14, 34, 80, 5); } });
  material("brochure-skills", "#ffffff", { size: [210, 297], draw: (c, w, h) => { c.fillStyle = "#f3dc1e"; c.fillRect(0, 0, w, h); c.fillStyle = "#c22a22"; c.fillRect(0, 0, w, 26); c.fillStyle = "#17305e"; c.beginPath(); c.arc(112, 150, 62, 0, 7); c.fill(); c.fillRect(82, 190, 46, 52); c.fillStyle = "#fff"; c.font = "bold 27px Arial"; c.fillText("SKILLS", 62, 160); } });
  material("brochure-guide", "#ffffff", { size: [210, 297], draw: (c, w, h) => { const g = c.createRadialGradient(105, 150, 5, 105, 150, 170); g.addColorStop(0, "#c7ecff"); g.addColorStop(.3, "#2f86c5"); g.addColorStop(1, "#0c2140"); c.fillStyle = g; c.fillRect(0, 0, w, h); c.fillStyle = "#a01c28"; c.fillRect(0, 0, w, 40); c.fillStyle = "#fff"; c.font = "bold 20px Arial"; c.fillText("Karriere-Guide", 34, 27); } });
  pile("brochure-guide", -1.38, .03, .21, .297, .12, 9);
  pile("poster-science-week", -1.80, .05, .42, .297, -.12, 3); pile("poster-science-week", -1.66, -.02, .42, .297, .1, 1);
  pile("brochure-skills", -2.16, .06, .21, .297, -.15, 6, "yellow"); pile("brochure-field", -2.42, -.03, .21, .297, .1, 4);
  pile("brochure-field", -2.62, .08, .15, .21, -.2, 3); pile("brochure-sea", -2.80, -.05, .21, .148, .06, 7); pile("brochure-sea", -3.03, -.05, .21, .148, -.05, 5);
  pile("mag-4", -3.30, .02, .21, .16, .2, 3); pile("brochure-guide", -3.49, -.02, .15, .21, -.1, 2);
});

// ---------------------------------------------------------------- high table in the recess
at(-.92, 0, 7.9, .35, () => {
  for (let i = 0; i < 5; i++) {
    const a = i * 2 * PI / 5, c = Math.cos(a), s = Math.sin(a);
    rod("steel", [0, .10, 0], [.26 * c, .075, .26 * s], .024, .016);
    rod("black", [.26 * c - .012 * s, .027, .26 * s + .012 * c], [.26 * c + .012 * s, .027, .26 * s - .012 * c], .026, .026, 16);
    rod("black", [.26 * c, .03, .26 * s], [.26 * c, .08, .26 * s], .009);
  }
  rod("steel", [0, .08, 0], [0, .62, 0], .03); rod("chrome", [0, .62, 0], [0, 1.03, 0], .02);
  rod("black", [0, 1.02, 0], [0, 1.042, 0], .1, .1, 20);
  rod("beech", [0, 1.042, 0], [0, 1.067, 0], .35, .35, 48);
  tilted(.02, 1.068, .04, 0, .5, 0, () => { box("white", -.14, .14, 0, .012, -.105, .105); const g = new T.PlaneGeometry(.28, .21); g.rotateX(-PI / 2); g.translate(0, .013, 0); emit("newspaper", g); });
});
colliders.push(new T.Box3(new T.Vector3(-1.2, 0, -8.15), new T.Vector3(-.66, 1.1, -7.62)));

// ---------------------------------------------------------------- end of the corridor
slab("black", -.22, .80, 0, .012, 11.72, 12.95, { shade: false });
slab("rubber", -.24, .82, 0, .008, 11.70, 12.97, { shade: false });
at(1.12, 0, 12.48, FACING.right, () => {   // hand sanitiser stand
  box("steel", -.16, .16, 0, .008, -.16, .16); box("steel", -.05, .05, .008, 1.38, -.05, -.035, { solid: true });
  box("white", -.055, .055, 1.0, 1.25, -.035, .055); box("offwhite", -.045, .045, 1.02, 1.16, .055, .06, { shade: false });
  tube("chrome", [[-.04, 1.24, .05], [-.045, 1.26, .12], [0, 1.26, .17], [.045, 1.26, .12], [.04, 1.24, .05]], .005, 20);
  box("steel", -.06, .06, .84, .846, -.035, .09, { shade: false });
});

// ---------------------------------------------------------------- tea kitchen
function chair(x, d, turn) {
  at(x, 0, d, turn, () => {
    for (const s of [-1, 1]) {
      tube("grey", [[s * .24, 0, .24], [s * .235, .22, .225], [s * .23, .43, .21], [s * .225, .445, 0], [s * .22, .445, -.17]], .011, 24);
      tube("grey", [[s * .235, 0, -.26], [s * .225, .3, -.2], [s * .215, .6, -.2], [s * .2, .82, -.25]], .011, 20);
    }
    rod("grey", [-.225, .438, .2], [.225, .438, .2], .009); rod("grey", [-.22, .438, -.18], [.22, .438, -.18], .009);
    cushion("black", -.225, .225, .445, .49, -.2, .235, .07);
    tilted(0, .69, -.215, PI / 2 - .13, 0, 0, () => cushion("black", -.215, .215, -.018, .018, -.15, .15, .08));
  });
}
const seat = (x, d, turn) => { chair(x, d, turn); colliders.push(new T.Box3(new T.Vector3(x - .2, 0, -d - .2), new T.Vector3(x + .2, .8, -d + .2))); };
seat(-2.05, 6.02, PI); seat(-2.68, 6.0, PI); seat(-4.25, 6.05, PI / 2);
at(-3.45, 0, 6.08, 0, () => {   // small table
  box("beech", -.4, .4, .72, .745, -.4, .4, { solid: true }); box("grey", -.36, .36, .67, .72, -.36, .36);
  for (const x of [-.36, .36]) for (const z of [-.36, .36]) box("grey", x - .02, x + .02, 0, .7, z - .02, z + .02);
  box("red", .1, .2, .746, .9, .05, .11); rod("yellow", [-.05, .746, .1], [-.05, .84, .1], .035); box("white", -.2, -.06, .746, .76, -.2, -.05);
});
at(-4.98, 0, 6.27, FACING.left, () => {   // oak cabinet with dark glass, plates and napkins
  const f = .40, y = 1.33;
  box("oak", -.35, .35, .05, y - .03, .01, f, { solid: true }); box("oak", -.37, .37, y - .03, y, 0, f + .02);
  box("oak", -.33, .33, 0, .05, .03, f - .02);
  box("oak", -.32, .32, .08, .58, f, f + .014); box("oak", -.25, .25, .15, .51, f + .014, f + .02);
  box("oak", -.32, .32, .60, .72, f, f + .014); box("oak", -.32, .32, .74, 1.29, f, f + .014); box("black", -.23, .23, .82, 1.2, f + .013, f + .017, { shade: false });
  ball("oak", .28, .66, f + .025, .014); ball("oak", .28, 1.0, f + .025, .014);
  box("offwhite", -.1, .3, y, y + .012, .06, .34);
  for (let i = 0; i < 8; i++) lathe("white", -.02, y + .012 + i * .008, .2, [[.0, 0], [.06, 0], [.115, .014], [.112, .017], [0, .004]]);
  for (let i = 0; i < 4; i++) lathe("white", -.24 + (i % 2) * .09, y + (i > 1 ? .07 : 0), .14 + (i % 2) * .05, [[0, 0], [.025, 0], [.04, .035], [.042, .065], [.038, .063], [.034, .02], [0, .01]]);
  tilted(.18, y + .035, .2, .05, .3, 0, () => box("yellow", -.085, .085, 0, .03, -.085, .085));
});
at(-4.98, 1.79, 6.35, FACING.left, () => sheet("note-meeting", .297, .21, .002));
at(-2.95, 1.62, 5.6, FACING.back, () => { box("black", -.43, .43, -.31, .31, 0, .025); sheet("map-frame", .85, .612, .0265); });
at(-4.72, 0, 6.92, .15, () => {   // crate of bottles
  box("green", -.15, .15, 0, .27, -.13, -.12); box("green", -.15, .15, 0, .27, .12, .13); box("green", -.15, -.14, 0, .27, -.13, .13); box("green", .14, .15, 0, .27, -.13, .13); box("green", -.15, .15, 0, .02, -.13, .13);
  for (let i = 0; i < 4; i++) for (let j = 0; j < 3; j++) { rod("green", [-.105 + i * .07, .02, -.08 + j * .08], [-.105 + i * .07, .22, -.08 + j * .08], .029); rod("green", [-.105 + i * .07, .22, -.08 + j * .08], [-.105 + i * .07, .29, -.08 + j * .08], .02, .012); rod("offwhite", [-.105 + i * .07, .29, -.08 + j * .08], [-.105 + i * .07, .3, -.08 + j * .08], .014); }
});
for (const z of [.03, .09]) rod("offwhite", [-4.94 + z, 0, -5.64], [-4.94 + z, HEIGHT, -5.64], .014);   // heating pipes

// fitted units: local x from the back wall (0) towards the passage, front at z = 0
at(-4.98, 0, 7.35, 0, () => {
  const len = 3.12, deep = -.59, top = .92, units = [.51, 1.11, 1.71, 2.31, 2.71, len];
  const bar = (x0, x1, y) => { rod("chrome", [x0, y, .032], [x1, y, .032], .005); rod("chrome", [x0 + .01, y, 0], [x0 + .01, y, .032], .004); rod("chrome", [x1 - .01, y, 0], [x1 - .01, y, .032], .004); };
  box("white", 0, .505, .1, 2.02, deep, -.02, { solid: true }); box("white", .004, .5, .104, .9, -.02, 0); box("white", .004, .5, .906, 2.016, -.02, 0); bar(.3, .46, .82); bar(.3, .46, 1.0);
  box("black", 0, len, 0, .1, deep, -.06); box("white", .51, len, .1, top - .04, deep, -.02, { solid: true });
  box("worktop", .507, len, top - .04, top, deep, .02);
  box("offwhite", .507, len, top, 1.43, deep - .005, deep + .003);
  units.slice(0, -1).forEach((a, i) => {
    const b = units[i + 1];
    if (i === 1) {   // dishwasher
      box("black", a + .003, b - .003, .76, .876, -.02, .003); box("grey", a + .2, b - .2, .80, .84, .003, .012, { shade: false });
      for (let k = 0; k < 4; k++) rod("chrome", [b - .06 - k * .03, .82, .003], [b - .06 - k * .03, .82, .008], .006);
      box("white", a + .003, b - .003, .104, .755, -.02, 0);
    } else if (i === 0 || i === 4) { let y = .104; for (const h of [.31, .31, .145]) { box("white", a + .003, b - .003, y, y + h - .005, -.02, 0); bar((a + b) / 2 - .08, (a + b) / 2 + .08, y + h - .05); y += h; } }
    else { box("white", a + .003, b - .003, .104, .725, -.02, 0); box("white", a + .003, b - .003, .73, .873, -.02, 0); bar((a + b) / 2 - .08, (a + b) / 2 + .08, .66); bar((a + b) / 2 - .08, (a + b) / 2 + .08, .81); }
  });
  // wall cupboards and hood
  box("white", .51, len, 1.43, 2.02, deep, -.29);
  for (const [a, b] of [[.51, 1.11], [1.11, 1.71], [1.71, 2.31], [2.31, 2.71], [2.71, len]]) { box("white", a + .003, b - .003, 1.434, 2.016, -.29, -.27); if (a !== 2.31) at(0, 0, .272, 0, () => bar(b - .2, b - .06, 1.47)); }
  box("steel", 2.31, 2.71, 1.385, 1.43, deep, -.2); box("black", 2.35, 2.67, 1.38, 1.385, deep + .05, -.25, { shade: false });
  at(2.90, 1.80, .268, 0, () => sheet("first-aid", .10, .15, 0)); at(2.99, 1.60, .268, 0, () => sheet("note-quote", .10, .07, 0)); at(.75, 1.70, .268, 0, () => sheet("note-keys", .21, .14, 0));
  // sink
  box("steel", 1.62, 2.28, top, top + .006, -.52, -.06); box("grey", 1.92, 2.24, top + .004, top + .0075, -.47, -.12, { shade: false });
  for (let k = 0; k < 6; k++) box("chrome", 1.65, 1.87, top + .006, top + .009, -.46 + k * .06, -.45 + k * .06, { shade: false });
  tube("chrome", [[2.08, top, -.5], [2.08, top + .2, -.5], [2.08, top + .27, -.43], [2.08, top + .23, -.33]], .011, 24); rod("chrome", [2.1, top + .05, -.5], [2.17, top + .1, -.48], .006);
  rod("black", [1.72, top + .005, -.5], [1.72, top + .17, -.5], .028); rod("green", [1.8, top + .005, -.51], [1.8, top + .2, -.51], .027); rod("red", [1.8, top + .2, -.51], [1.8, top + .235, -.51], .012);
  lathe("white", 1.75, top + .008, -.3, [[0, 0], [.03, 0], [.04, .09], [.036, .09], [.028, .01], [0, .01]]);
  for (const [x, z, r] of [[1.52, -.2, .05], [1.44, -.16, .055], [1.48, -.25, .045]]) ball("offwhite", x, top + .025, z, r, .55);   // dish cloth
  // hob
  box("black", 2.36, 2.66, top, top + .008, -.55, -.05); for (const z of [-.42, -.19]) rod("grey", [2.51, top + .008, z], [2.51, top + .0095, z], .085, .085, 28);
  // microwaves with thermos flasks
  const micro = (x, w, body) => { box(body, x, x + w, top + .01, top + .29, -.5, -.12); box("black", x + .012, x + w * .73, top + .035, top + .27, -.12, -.112, { shade: false }); box("black", x + w * .77, x + w - .01, top + .03, top + .275, -.12, -.114, { shade: false }); rod("chrome", [x + w * .75, top + .05, -.09], [x + w * .75, top + .25, -.09], .007); box("blue", x + w * .81, x + w * .93, top + .235, top + .255, -.114, -.112, { shade: false }); };
  micro(.60, .40, "grey"); micro(1.02, .44, "steel");
  lathe("grey", 1.26, top + .29, -.32, [[0, 0], [.06, 0], [.063, .02], [.062, .17], [.045, .21], [.04, .225], [0, .225]]); rod("black", [1.26, top + .51, -.32], [1.26, top + .55, -.32], .042, .03); tube("black", [[1.30, top + .5, -.32], [1.37, top + .48, -.32], [1.37, top + .36, -.32], [1.32, top + .32, -.32]], .01, 16);
  lathe("black", .82, top + .29, -.33, [[0, 0], [.04, 0], [.085, .06], [.082, .062], [.036, .01], [0, .01]]);
  rod("white", [.56, top, -.14], [.56, top + .13, -.14], .03);
  // filter coffee machine and espresso machine
  box("black", 2.74, 2.94, top, top + .03, -.46, -.16); box("black", 2.74, 2.94, top + .03, top + .33, -.46, -.36); box("steel", 2.74, 2.94, top + .24, top + .35, -.46, -.17);
  lathe("darkGlass", 2.84, top + .035, -.25, [[0, 0], [.055, 0], [.065, .06], [.05, .12], [.045, .14]]); rod("steel", [2.84, top + .175, -.25], [2.84, top + .19, -.25], .046); tube("black", [[2.84, top + .16, -.2], [2.84, top + .15, -.14], [2.84, top + .06, -.15]], .008, 12);
  box("steel", 2.96, 3.11, top, top + .05, -.5, -.1); box("steel", 2.96, 3.11, top + .05, top + .32, -.5, -.3); box("steel", 2.96, 3.11, top + .24, top + .34, -.3, -.12); rod("black", [3.03, top + .2, -.2], [3.03, top + .2, -.06], .013); rod("chrome", [3.03, top + .19, -.2], [3.03, top + .24, -.2], .032);
  // towel, basket and box on top
  box("black", 1.755, 1.90, .33, .80, .034, .042); box("wicker", .06, .44, 2.021, 2.38, -.5, -.1); box("black", 2.5, 2.85, 2.021, 2.16, -.5, -.3);
});

// ---------------------------------------------------------------- glimpses into the unlit rooms
at(-3.1, 0, 10.6, 0, () => {   // conference room
  box("grey", -1.3, 1.3, .715, .745, -.55, .55, { solid: true });
  for (const x of [-1.1, 1.1]) for (const z of [-.42, .42]) rod("grey", [x, 0, z], [x, .72, z], .025);
});
for (const x of [-4.05, -3.4, -2.75, -2.1]) { chair(x, 9.72, PI); chair(x, 11.45, 0); }
chair(-1.45, 10.55, PI / 2 + PI);
slab("paneOut", -5.3, -5.28, .95, 2.35, 9.2, 10.5, { shade: false }); slab("paneOut", -5.3, -5.28, .95, 2.35, 10.9, 12.2, { shade: false });
for (const d of [9.2, 9.83, 10.48, 10.9, 11.53, 12.18]) slab("frame", -5.29, -5.25, .93, 2.37, d - .02, d + .04);
at(4.18, 0, .74, FACING.right, () => {   // pigeonholes on the far wall of the post room
  for (let r = 0; r < 9; r++) for (let c = 0; c < 4; c++) {
    const x = -.66 + c * .33, y = .35 + r * .19;
    box("offwhite", x, x + .325, y, y + .155, 0, .36, { shade: false }); box("black", x + .01, x + .315, y + .157, y + .188, 0, .345, { shade: false });
    box("white", x + .11, x + .21, y + .1, y + .125, .36, .362, { shade: false });
  }
  box("offwhite", -.67, .67, .3, .35, 0, .37); occluders.push(worldBounds(-.67, .67, .3, 2.06, 0, .36)); colliders.push(worldBounds(-.67, .67, 0, 2.06, 0, .4));
});
slab("black", 3.05, 3.65, 0, 1.12, 1.42, 2.05, { solid: true }); slab("black", 3.08, 3.6, 1.12, 1.26, 1.46, 2.0); slab("blue", 3.03, 3.05, .95, .97, 1.5, 1.53);
slab("beech", 2.35, 2.98, .7, .73, 1.4, 2.0, { solid: true }); slab("yellow", 2.45, 2.85, .73, .9, 1.42, 1.75); slab("red", 2.5, 2.82, .74, 1.0, 1.78, 1.9); slab("sideboard", 2.38, 2.95, .3, .33, 1.42, 1.98);
at(2.1, 0, 1.38, 0, () => lathe("blue", 0, 0, 0, [[0, 0], [.11, 0], [.15, .32], [.145, .32], [.105, .01], [0, .01]]));
slab("beech", 3.4, 3.78, 0, .3, .45, .9); slab("beech", 3.45, 3.75, .3, .5, .5, .85); slab("beech", 3.3, 3.7, 0, .42, .02, .4);
rod("black", [1.6, 2.45, -.5], [4.2, 2.45, -.5], .05); rod("black", [2.3, 2.45, -.5], [2.3, 2.7, -.5], .05); rod("grey", [1.6, 2.55, -.75], [4.2, 2.55, -.75], .03);
