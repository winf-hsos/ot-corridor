// Runs the coded corridor model without a browser and writes its parts as a list,
// so that Blender can rebuild them with rounded edges: node record.js
const fs = require("fs"), path = require("path");
const root = path.join(__dirname, "..");
const read = name => fs.readFileSync(path.join(root, "src", name + ".js"), "utf8");
const library = [path.join(root, "three.js"), path.join(root, "..", "three.js")].find(p => fs.existsSync(p));
const warn = console.warn;
console.warn = () => {};   // three.js announces the end of its script build
const THREE = require(library);
console.warn = warn;

// Later function declarations win, so these replace the modelling helpers.
const recorder = `
var ops;
function put(op, mat, ...a) { (ops = ops || []).push({ op, mat, m: matrix.elements.map(v => +v.toFixed(6)), a }); }
function box(name, x0, x1, y0, y1, z0, z1, o = {}) {
  if (o.solid) colliders.push(worldBounds(x0, x1, y0, y1, z0, z1));
  put("box", name, x0, x1, y0, y1, z0, z1);
}
function rod(name, a, b, r, r2 = r) { put("rod", name, a, b, r, r2); }
function tube(name, points, r) { put("tube", name, points, r); }
function ball(name, x, y, z, r, sy = 1) { put("ball", name, x, y, z, r, sy); }
function lathe(name, x, y, z, profile) { put("lathe", name, x, y, z, profile); }
function sheet(name, w, h, z = .002, x = 0, y = 0) { put("sheet", name, w, h, z, x, y); }
function emit(name, g) { put("mesh", name, [...g.attributes.position.array], [...g.attributes.uv.array], g.index ? [...g.index.array] : [...g.attributes.position.array].map((_, i) => i).slice(0, g.attributes.position.count)); }
function chair(x, d, turn) { at(x, 0, d, turn, () => put("chair", "")); }
function extinguisher(horn) { put("extinguisher", "", !!horn); }
function downlight(x, d) { lamps.push({ x, y: HEIGHT - .02, z: -d }); at(x, HEIGHT, d, 0, () => put("downlight", "")); }
function doorSign(no, wall, d, y = 1.66) { hang(wall, y, d, () => put("doorSign", "sign-" + no)); }
function callPoint() { put("callPoint", ""); }
function framedPoster(name, wall, d0, d1, y0, y1) {
  hang(wall, (y0 + y1) / 2, (d0 + d1) / 2, () => {
    put("framedPoster", name, (d1 - d0) / 2, (y1 - y0) / 2);
    for (const s of [-.6, .6]) rod("steel", [s * (d1 - d0) / 2, (y1 - y0) / 2, .006], [s * (d1 - d0) / 2, 2.606 - (y0 + y1) / 2, .006], .0012);
  });
}
return {
  ops, lamps,
  colliders: colliders.map(b => [b.min.x, b.max.x, b.min.y, b.max.y, b.min.z, b.max.z].map(v => +v.toFixed(3))),
  readable: Object.entries(materials).filter(([, m]) => m.readable).map(([name]) => name),
};`;
const result = new Function("THREE", [read("engine"), read("building"), read("furnishing"), recorder].join("\n"))(THREE);
fs.mkdirSync(path.join(__dirname, "out"), { recursive: true });
fs.writeFileSync(path.join(__dirname, "out", "parts.json"), JSON.stringify(result));
const count = {};
for (const o of result.ops) count[o.op] = (count[o.op] || 0) + 1;
console.log(count, result.colliders.length + " colliders", result.lamps.length + " lamps");
