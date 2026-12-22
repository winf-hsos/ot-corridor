// The building shell. All dimensions in metres; those of the corridor itself were
// solved from the video (see README), side rooms and foyer are partly estimated.
const HEIGHT = 2.71, LEFT = -1.35, RIGHT = 1.34, NICHE = -.70, STEP = 8.15, END = 13.08;

// ---------------------------------------------------------------- materials
const speckle = (c, w, h, n, tones) => { for (let i = 0; i < n; i++) { c.fillStyle = tones[i % tones.length]; c.fillRect(Math.random() * w, Math.random() * h, 1 + Math.random() * 2, 1 + Math.random() * 2); } };
const grain = (base, dark) => (c, w, h) => {
  c.fillStyle = base; c.fillRect(0, 0, w, h);
  for (let i = 0; i < 420; i++) {
    const y = Math.random() * h, a = Math.random() * 6, f = 1 + Math.random() * 2 | 0;
    c.strokeStyle = dark; c.globalAlpha = .03 + Math.random() * .13; c.lineWidth = .6 + Math.random() * 2;
    c.beginPath();
    for (let x = 0; x <= w; x += 16) c.lineTo(x, y + a * Math.sin(x / w * Math.PI * 2 * f));
    c.stroke();
  }
  c.globalAlpha = 1;
};

material("wall", "#efebe6");
material("ceiling", "#dedad6");
material("ceilingJoint", "#bcb7b2");
material("floor", "#bdbec4", { image: "floor", uv: [2.344, 2.44], sheen: .16 });
material("skirting", "#383637");
material("frame", "#85878a");
material("leaf", "#c3c6ca");
material("leafDark", "#7b7d80");
material("alu", "#575452");
material("rubber", "#1b1b1c");
material("steel", "#b9bbbd");
material("chrome", "#d4d6d8");
material("black", "#1d1d1f");
material("white", "#f4f3f1");
material("offwhite", "#dcdad6");
material("grey", "#8d8f92");
material("red", "#b3161f");
material("redLabel", "#a3262b");
material("yellow", "#f0bd1c");
material("blue", "#1d4e9e");
material("green", "#1f4a33");
material("lime", "#a9d21c");
material("lampGlow", "#fffaf0", { glow: true });
material("lampRim", "#dcdad8");
material("glass", "#cfe6e6", { glass: .10 });
material("darkGlass", "#101417", { glass: .82 });
material("glassStrip", "#3d4a52");
material("carpet", "#3b4350", { size: [256, 256], uv: [.8, .8], draw: (c, w, h) => { c.fillStyle = "#9a9a9a"; c.fillRect(0, 0, w, h); speckle(c, w, h, 9000, ["#777", "#bbb", "#8b8b8b"]); } });
material("sideboard", "#ffffff", { size: [1024, 512], uv: [1.4, .7], draw: grain("#a98362", "#63432a") });
material("beech", "#ffffff", { size: [1024, 512], uv: [1.2, .6], draw: grain("#d9b182", "#a5743f") });
material("oak", "#ffffff", { size: [1024, 512], uv: [1.1, .55], draw: grain("#c6873f", "#6e3c10") });
material("worktop", "#ffffff", { size: [512, 512], uv: [.7, .7], draw: (c, w, h) => { c.fillStyle = "#37383a"; c.fillRect(0, 0, w, h); speckle(c, w, h, 5000, ["#2c2d2f", "#444548", "#505154"]); } });
material("wicker", "#ffffff", { size: [256, 128], uv: [.25, .125], draw: (c, w, h) => { c.fillStyle = "#6b3d20"; c.fillRect(0, 0, w, h); for (let y = 0; y < 16; y++) for (let x = 0; x < 16; x++) { c.fillStyle = (x + y) % 2 ? "#93592f" : "#7c4825"; c.fillRect(x * 16, y * 8, 15, 6); } } });
material("facade", "#d3e2ea", { glow: true });
material("plinthOut", "#8fa0a8", { glow: true });
material("shutter", "#4d4340", { glow: true });
material("paneOut", "#6f8894", { glow: true });
material("sill", "#b4c4cc", { glow: true });
material("cobbles", "#ffffff", { glow: true, size: [512, 512], uv: [1.28, 1.28], draw: (c, w, h) => {
  c.fillStyle = "#46545b"; c.fillRect(0, 0, w, h);
  for (let j = -10; j < 20; j++) for (let i = -10; i < 20; i++) {   // herringbone
    const s = 32, x = (i * 4 + j) * s, y = j * s;
    c.fillStyle = `hsl(200 ${8 + Math.random() * 5}% ${43 + Math.random() * 9}%)`; c.fillRect(x + 2, y + 2, 2 * s - 4, s - 4);
    c.fillStyle = `hsl(200 ${8 + Math.random() * 5}% ${40 + Math.random() * 9}%)`; c.fillRect(x + 2 * s + 2, y + 2, s - 4, 2 * s - 4);
  }
} });

const picture = (name, readable = true) => material(name, "#ffffff", { image: name, readable });
for (const n of ["poster-dates", "poster-fruit", "poster-kombucha", "poster-rye", "poster-precision", "poster-science-week", "noticeboard",
  "flyers-0014", "map-frame", "newspaper", "note-meeting", "note-quote", "note-keys", "co2-text", "mag-1", "mag-2", "mag-3", "mag-4", "mag-5"]) picture(n);
for (const n of ["fire-sign", "co2-triangle", "call-point", "fire-door", "terminal-reader", "terminal-box", "first-aid"]) picture(n, false);
for (let n = 9; n <= 18; n++) picture("sign-00" + String(n).padStart(2, "0"));
material("exit-sign", "#ffffff", { image: "exit-sign", glow: true });
material("terminal-screen", "#ffffff", { image: "terminal-screen", glow: true });

// ---------------------------------------------------------------- shell
// Wall running along the corridor, with openings [from, to, height].
function wallAlong(x0, x1, d0, d1, openings = []) {
  let from = d0;
  for (const [a, b, h] of [...openings, [d1, d1, 0]]) {
    if (a > from) slab("wall", x0, x1, 0, HEIGHT, from, a, { solid: true });
    if (h) slab("wall", x0, x1, h, HEIGHT, a, b);
    from = b;
  }
}
const wallAcross = (x0, x1, d0, d1) => slab("wall", x0, x1, 0, HEIGHT, d0, d1, { solid: true });

// Tile skirting in front of a wall face; side +1 means the room lies towards +x.
function skirtAlong(x, side, d0, d1) { slab("skirting", Math.min(x, x + side * .011), Math.max(x, x + side * .011), 0, .06, d0, d1, { shade: false }); }
function skirtAcross(d, side, x0, x1) { slab("skirting", x0, x1, 0, .06, Math.min(d, d + side * .011), Math.max(d, d + side * .011), { shade: false }); }

// floors and ceilings
slab("floor", -1.6, 5.4, -.1, 0, -4.6, 0);
slab("floor", LEFT - .01, RIGHT + .01, -.1, 0, 0, END + .05);
slab("floor", -5.1, LEFT, -.1, 0, 5.5, 8.05);
slab("floor", RIGHT, 4.4, -.1, 0, -.3, 3.2);
slab("carpet", -5.4, NICHE - .24, -.1, .003, 8.3, 13);
slab("ceiling", -1.6, 5.4, HEIGHT, HEIGHT + .1, -4.6, 0);
slab("ceiling", LEFT - .1, RIGHT + .1, HEIGHT, HEIGHT + .1, 0, END + .1);
slab("ceiling", -5.1, LEFT - .1, HEIGHT, HEIGHT + .1, 5.5, 8.05);
slab("ceiling", RIGHT + .1, 4.4, HEIGHT, HEIGHT + .1, -.3, 3.2);
slab("ceiling", -5.4, NICHE - .1, HEIGHT, HEIGHT + .1, 8.2, 13.1);

// corridor walls
wallAlong(LEFT - .22, LEFT, -4.5, STEP, [[.34, 1.24, 2.18], [2.81, 3.65, 2.18], [4.50, 5.31, 2.18], [5.89, 7.12, 2.17]]);
wallAcross(LEFT - .22, NICHE, STEP, STEP + .2);
wallAlong(NICHE - .2, NICHE, STEP + .2, END, [[9.80, 10.69, 2.18]]);
wallAlong(RIGHT, RIGHT + .22, 0, END, [[.17, 1.07, 2.18], [3.69, 4.69, 2.18], [5.60, 6.59, 2.18], [8.16, 9.23, 2.18], [10.60, 11.60, 2.18]]);
// end wall around the exit door
wallAcross(NICHE - .2, -.24, END, END + .3);
wallAcross(.89, RIGHT + .2, END, END + .3);
slab("wall", -.24, .89, 2.65, HEIGHT, END, END + .3);
// foyer
wallAcross(RIGHT, 5.4, -.5, 0);
wallAcross(LEFT - .2, 2.9, -4.6, -4.4);
slab("lime", 2.9, 3.0, 0, HEIGHT, -4.6, -3.2, { solid: true });
slab("lime", 5.3, 5.4, 0, HEIGHT, -4.6, -.5, { solid: true });
for (let i = 0; i < 9; i++) slab("skirting", 3 + i * .27, 5.3, i * .17, (i + 1) * .17, -4.4, -3.2, { solid: true });
slab("wall", 3, 5.3, 0, HEIGHT, -4.6, -4.4);
// kitchen
wallAcross(-5.1, LEFT - .22, 5.4, 5.6);
wallAcross(-5.1, LEFT - .22, 7.95, 8.15);
wallAlong(-5.18, -4.98, 5.4, 8.15);
wallAcross(-1.86, LEFT - .22, 7.12, 7.95);
// conference room
wallAcross(-5.4, NICHE - .2, 8.35, 8.4);
wallAcross(-5.4, NICHE - .2, 12.8, 13);
wallAlong(-5.5, -5.3, 8.3, 13);
// post room
wallAlong(4.2, 4.4, -.3, 3.2);
wallAcross(RIGHT + .22, 4.4, 2.9, 3.1);
wallAcross(RIGHT + .22, 4.4, -.02, .02);

// skirtings
for (const [a, b] of [[-4.4, .34], [1.24, 2.81], [3.65, 4.5], [5.31, 5.89], [7.12, STEP]]) skirtAlong(LEFT, 1, a, b);
for (const [a, b] of [[STEP, 9.8], [10.69, END]]) skirtAlong(NICHE, 1, a, b);
for (const [a, b] of [[0, .17], [1.07, 3.69], [4.69, 5.6], [6.59, 8.16], [9.23, 10.6], [11.6, END]]) skirtAlong(RIGHT, -1, a, b);
skirtAcross(STEP, -1, LEFT, NICHE);
skirtAcross(END, -1, NICHE, -.24); skirtAcross(END, -1, .89, RIGHT);
skirtAcross(-4.4, 1, LEFT, -.92); skirtAcross(-4.4, 1, .22, .98); skirtAcross(-4.4, 1, 1.9, 2.9);
skirtAcross(-.5, -1, RIGHT, 5.3); skirtAlong(RIGHT, -1, -.5, -.06);
skirtAcross(5.6, 1, -4.98, LEFT - .22); skirtAlong(-4.98, 1, 5.6, 7.35);
skirtAlong(LEFT - .22, -1, 5.6, 5.89); skirtAcross(7.12, -1, -1.86, LEFT);

// ceiling joints of the plasterboard fields
const joint = (x0, x1, d0, d1) => slab("ceilingJoint", x0, x1, HEIGHT - .0015, HEIGHT, d0, d1, { shade: false });
for (const x of [-1.08, 1.05]) joint(x - .003, x + .003, .3, 7.9);
for (const d of [.3, 3.05, 5.45, 7.9]) joint(-1.08, 1.05, d - .003, d + .003);
for (const x of [-.4, 1.05]) joint(x - .003, x + .003, 8.35, 12.85);
for (const d of [8.35, 10.6, 12.85]) joint(-.4, 1.05, d - .003, d + .003);
for (const x of [-1.05, 1.1]) joint(x - .003, x + .003, -4.1, -.65);
for (const d of [-4.1, -.65]) joint(-1.05, 1.1, d - .003, d + .003);

// ---------------------------------------------------------------- room doors
// Deep steel lining with the leaf set back. side: which corridor wall; hinge: +1 far, -1 near end.
function roomDoor(side, a, b, o = {}) {
  const wall = side === "left" ? (o.x ?? LEFT) : RIGHT, w = b - a, depth = .24;
  at(wall, 0, (a + b) / 2, FACING[side], () => {
    const h = 2.18, f = .055, n = w / 2;
    for (const s of [-1, 1]) {
      box("frame", s < 0 ? -n : n - f, s < 0 ? -n + f : n, 0, h, -depth, .014);
    }
    box("frame", -n + f, n - f, h - f, h, -depth, .014);
    if (o.open !== true) box("floor", -n, n, -.1, 0, -depth, 0);
    if (o.open) return;
    const leaf = o.dark ? "leafDark" : "leaf", x0 = -n + f, x1 = n - f, z = -depth + .02;
    box(leaf, x0, x1, .008, h - f, z, z + .045, { solid: true });
    box("rubber", x0, x0 + .006, 0, h - f, z + .045, z + .05, { shade: false });
    box("rubber", x1 - .006, x1, 0, h - f, z + .045, z + .05, { shade: false });
    box("rubber", x0, x1, h - f - .006, h - f, z + .045, z + .05, { shade: false });
    const k = o.hinge || 1, hx = k > 0 ? x0 + .07 : x1 - .07, front = z + .045;   // handle opposite the hinge
    if (o.strip) {
      const s = hx + k * .13;
      box("alu", s - .055, s + .055, .32, 1.92, front, front + .008);
      box("glassStrip", s - .042, s + .042, .335, 1.905, front + .001, front + .011);
    }
    box("steel", hx - .02, hx + .02, .93, 1.16, front, front + .008);
    rod("black", [hx, 1.0, front + .012], [hx, 1.0, front + .018], .011);
    if (o.knob) { rod("black", [hx, 1.08, front], [hx, 1.08, front + .045], .012); ball("black", hx, 1.08, front + .062, .028); }
    else { rod("chrome", [hx, 1.08, front], [hx, 1.08, front + .05], .01); rod("chrome", [hx - k * .008, 1.08, front + .05], [hx + k * .125, 1.08, front + .05], .0095); }
    for (const y of [.25, 1.05, 1.9]) rod("steel", [k > 0 ? x1 : x0, y, front + .006], [k > 0 ? x1 : x0, y + .09, front + .006], .008);
    if (o.closer) { box("steel", hx > 0 ? x0 + .06 : x1 - .3, hx > 0 ? x0 + .3 : x1 - .06, h - f - .075, h - f - .02, front, front + .045); }
    if (o.extra) o.extra(front, x0, x1);
  });
}
roomDoor("left", .34, 1.24, { knob: true });
roomDoor("left", 2.81, 3.65, { knob: true, extra: (z, x0, x1) => at(0, 1.63, 0, 0, () => sheet("poster-science-week", .49, .347, z + .003, .02)) });
roomDoor("left", 4.50, 5.31, { closer: true, extra: (z, x0, x1) => {
  at(0, 1.98, 0, 0, () => sheet("fire-door", .21, .066, z + .003, .12));
  rod("blue", [x1 - .1, 1.72, z], [x1 - .1, 1.72, z + .002], .022, .022, 24);
} });
roomDoor("left", 9.80, 10.69, { x: NICHE, open: "threshold" });
roomDoor("right", .17, 1.07, { open: true });
roomDoor("right", 3.69, 4.69, { dark: true });
roomDoor("right", 5.60, 6.59, { dark: true, strip: true });
roomDoor("right", 8.16, 9.23, { dark: true, strip: true });
roomDoor("right", 10.60, 11.60, { dark: true, strip: true, extra: (z, x0) => {
  box("white", x0 + .27, x0 + .37, 1.55, 1.6, z, z + .002); box("yellow", x0 + .27, x0 + .33, 1.44, 1.5, z, z + .002);
  box("blue", x0 + .27, x0 + .36, 1.34, 1.39, z, z + .002);
} });
// The open leaves of the conference and post rooms stand inside the rooms.
slab("leafDark", -1.72, -.95, .01, 2.12, 10.70, 10.745, { solid: true });
slab("leafDark", 1.6, 2.42, .01, 2.12, .09, .135, { solid: true });

// ---------------------------------------------------------------- glass doors
function glazedLeaf(w, h, o = {}) {   // local x from 0 (hinge) to w
  const r = .085, z = .03;
  box("alu", 0, r, .008, h, -z, z); box("alu", w - r, w, .008, h, -z, z);
  box("alu", r, w - r, h - r, h, -z, z); box("alu", r, w - r, .008, .13, -z, z);
  for (const s of [-1, 1]) box("steel", r, w - r, .13, .142, s * .02 - .006, s * .02 + .006, { shade: false });
  box("glass", r, w - r, .142, h - r, -.004, .004, { shade: false });
  const a = o.edge ?? .012;
  box("rubber", r, r + a, .142, h - r, -.016, .016, { shade: false }); box("rubber", w - r - a, w - r, .142, h - r, -.016, .016, { shade: false });
  box("rubber", r, w - r, h - r - a, h - r, -.016, .016, { shade: false });
  for (const s of [-1, 1]) {
    box("black", w - .06, w - .025, .93, 1.17, s * z - .004, s * z + .004, { shade: false });
    rod("chrome", [w - .042, 1.07, s * z], [w - .042, 1.07, s * (z + .055)], .01);
    rod("chrome", [w - .034, 1.07, s * (z + .055)], [w - .175, 1.07, s * (z + .055)], .01);
  }
}
// entrance: fixed frame, transom light, left leaf shut, right leaf open towards the foyer
{
  const x0 = -1.05, x1 = 1.25, top = 2.64, head = 2.12, t = .045;
  slab("wall", LEFT, x0, 0, HEIGHT, -.06, .06, { solid: true }); slab("wall", x1, RIGHT, 0, HEIGHT, -.06, .06, { solid: true }); slab("wall", x0, x1, top, HEIGHT, -.06, .06);
  slab("alu", x0, x0 + .07, 0, top, -t, t, { solid: true }); slab("alu", x1 - .07, x1, 0, top, -t, t, { solid: true });
  slab("alu", x0 + .07, x1 - .07, top - .07, top, -t, t); slab("alu", x0 + .07, x1 - .07, head, head + .13, -t, t);
  slab("glass", x0 + .07, x1 - .07, head + .13, top - .07, -.004, .004, { shade: false });
  slab("rubber", x0 + .07, x1 - .07, head + .13, head + .142, -.02, .02, { shade: false }); slab("rubber", x0 + .07, x1 - .07, top - .082, top - .07, -.02, .02, { shade: false });
  const w = 1.075;
  at(x0 + .07, 0, 0, 0, () => glazedLeaf(w, head));
  colliders.push(new T.Box3(new T.Vector3(x0, 0, -.05), new T.Vector3(x0 + .07 + w, 2, .05)));
  // Standing open at the measured angle, hinge at the right-hand jamb.
  at(x1 - .07, 0, -.05, -Math.atan2(.95, .30), () => {
    glazedLeaf(w, head);
    at(w * .62, 1.95, 0, 0, () => sheet("fire-door", .21, .066, .008));
    at(w * .62, 1.95, 0, Math.PI, () => sheet("fire-door", .21, .066, .008));
  });
  colliders.push(new T.Box3(new T.Vector3(1.2, 0, .02), new T.Vector3(1.52, 2, 1.1)));
  for (const s of [-1, 1]) slab("steel", x0 + .13, x0 + .42, head - .075, head - .015, s < 0 ? -.095 : .032, s < 0 ? -.032 : .095, { shade: false });
  slab("steel", -.1, .9, head + .015, head + .045, .045, .07, { shade: false });
}
// exit: single glazed door with transom light
{
  const x0 = -.24, x1 = .89, top = 2.65, head = 2.08, d = END + .1, t = .045;
  slab("alu", x0, x0 + .07, 0, top, d - t, d + t); slab("alu", x1 - .07, x1, 0, top, d - t, d + t);
  slab("alu", x0 + .07, x1 - .07, top - .07, top, d - t, d + t); slab("alu", x0 + .07, x1 - .07, head, head + .13, d - t, d + t);
  slab("glass", x0 + .07, x1 - .07, head + .13, top - .07, d - .004, d + .004, { shade: false });
  at(x0 + .07, 0, d, 0, () => glazedLeaf(x1 - x0 - .14, head));
  slab("steel", x0 + .1, x0 + .38, head - .085, head - .02, d - .1, d - .03, { shade: false });
  slab("steel", x0 + .1, x1 - .2, head + .015, head + .04, d - .07, d - .045, { shade: false });
  colliders.push(new T.Box3(new T.Vector3(x0, 0, -d - .1), new T.Vector3(x1, 2, -d + .1)));
}

// ---------------------------------------------------------------- courtyard
{
  const wall = END + 5.2;
  slab("cobbles", -7, 8, -.16, -.06, END + .3, wall, { shade: false });
  slab("facade", -7, 8, -.1, 7, wall, wall + .2, { shade: false });
  slab("plinthOut", -7, 8, -.1, .32, wall - .03, wall, { shade: false });
  const windowOut = (x, y, w, h) => {
    slab("sill", x - .12, x + w + .12, y - .1, y, wall - .1, wall, { shade: false });
    slab("sill", x - .1, x + w + .1, y, y + h + .1, wall - .02, wall, { shade: false });
    slab("paneOut", x, x + w, y, y + h, wall - .03, wall, { shade: false });
    for (const k of [0, .48, .96]) slab("shutter", x + k * w, x + k * w + .04, y, y + h, wall - .05, wall, { shade: false });
    for (const k of [0, .33, .66, .965]) slab("shutter", x, x + w, y + k * h, y + k * h + .04, wall - .05, wall, { shade: false });
  };
  windowOut(-1.55, .95, .95, 1.55); windowOut(-1.5, 3.55, .9, 1.4); windowOut(1.05, 3.55, .9, 1.4); windowOut(3.4, .95, .95, 1.55); windowOut(-4.2, .95, .95, 1.55);
  slab("sill", .55, 1.75, -.06, 2.35, wall - .03, wall, { shade: false });
  slab("shutter", .65, 1.65, -.06, 2.25, wall - .05, wall, { shade: false });
  slab("paneOut", .8, 1.5, 1.2, 2.05, wall - .06, wall, { shade: false });
  slab("shutter", .16, .3, 1.75, 1.93, wall - .08, wall, { shade: false });
}

// ---------------------------------------------------------------- ceiling fittings
function downlight(x, d, power = 2.15) {
  at(x, HEIGHT, d, 0, () => {
    const a = .105, b = .13;
    box("lampRim", -b, b, -.006, .0, -b, -a, { shade: false }); box("lampRim", -b, b, -.006, 0, a, b, { shade: false });
    box("lampRim", -b, -a, -.006, 0, -a, a, { shade: false }); box("lampRim", a, b, -.006, 0, -a, a, { shade: false });
    box("lampGlow", -a, a, -.003, .001, -a, a, { shade: false });
  });
  lamps.push({ x, y: HEIGHT - .02, z: -d, power });
}
for (const d of [.42, 2.15, 4.2, 5.84, 7.61]) downlight(-.02, d);
for (const d of [9.4, 11.2, 12.75]) downlight(.34, d);
downlight(-.02, -1.65); downlight(-.02, -3.6); downlight(2.6, -2.2);
downlight(-2.6, 6.75, 2.5); downlight(-3.95, 6.75, 2.5);

function ceilingDisc(x, d, r, h, name = "white") {
  at(x, HEIGHT, d, 0, () => { rod(name, [0, -h, 0], [0, 0, 0], r * .93, r, 28); rod("offwhite", [0, -h - .002, 0], [0, -h, 0], r * .6, r * .6, 28); });
}
ceilingDisc(-.02, -1.02, .085, .012); ceilingDisc(-.02, 1.3, .085, .012); ceilingDisc(-.02, 7.02, .085, .012); ceilingDisc(.34, 12.0, .085, .012);
ceilingDisc(-.1, 6.5, .15, .09);                                             // round surface luminaire
ceilingDisc(-.05, 2.75, .05, .045); ceilingDisc(-.02, 4.75, .05, .045); ceilingDisc(.34, 10.7, .05, .045); ceilingDisc(-3.3, 6.75, .05, .045);
slab("redLabel", -.09, -.02, HEIGHT - .002, HEIGHT, 2.44, 2.47, { shade: false });
slab("redLabel", -.09, -.02, HEIGHT - .002, HEIGHT, 3.1, 3.13, { shade: false });
// Illuminated exit signs above both ends, readable from inside the corridor.
function exitSign(x, y, d, turn) {
  at(x, y, d, turn, () => { box("white", -.155, .155, -.085, .085, -.03, .022); sheet("exit-sign", .3, .15, .0235); });
}
exitSign(0, 2.6, .1, FACING.back);
exitSign(.32, 2.6, END - .05, FACING.end);
// picture rails above the posters
const rail = (x, side, d0, d1) => slab("steel", Math.min(x, x + side * .012), Math.max(x, x + side * .012), 2.6, 2.612, d0, d1, { shade: false });
rail(NICHE, 1, 8.35, 9.7); rail(NICHE, 1, 10.8, 12.9); rail(RIGHT, -1, 6.8, 7.95); rail(RIGHT, -1, 9.4, 10.5);
