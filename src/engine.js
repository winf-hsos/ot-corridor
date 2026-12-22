// Modelling helpers and light baking.
// Model space: x to the right, y up, d = distance along the corridor in metres
// (0 at the glass door, 13.08 at the exit). Three.js looks along -z, so z = -d.
const T = THREE;
const scene = new T.Scene();
const buckets = new Map();   // material name -> merged geometry data
const materials = {};
const occluders = [];        // axis-aligned boxes that block light
const colliders = [];        // axis-aligned boxes that block walking
const lamps = [];            // {x, y, z, power}
let matrix = new T.Matrix4();

function material(name, color, options = {}) {
  materials[name] = { color, ...options };
}

// Runs fn in a local frame placed at (x, y, d), turned by `turn` around the vertical axis.
function at(x, y, d, turn, fn) {
  const saved = matrix;
  matrix = saved.clone()
    .multiply(new T.Matrix4().makeTranslation(x, y, -d))
    .multiply(new T.Matrix4().makeRotationY(turn));
  fn();
  matrix = saved;
}

function tilted(x, y, z, rx, ry, rz, fn) {
  const saved = matrix;
  matrix = saved.clone().multiply(new T.Matrix4().compose(
    new T.Vector3(x, y, z), new T.Quaternion().setFromEuler(new T.Euler(rx, ry, rz, "YXZ")), new T.Vector3(1, 1, 1)));
  fn();
  matrix = saved;
}

function worldBounds(x0, x1, y0, y1, z0, z1) {
  const box = new T.Box3();
  for (const x of [x0, x1]) for (const y of [y0, y1]) for (const z of [z0, z1])
    box.expandByPoint(new T.Vector3(x, y, z).applyMatrix4(matrix));
  return box;
}

function emit(name, geometry, uvScale) {
  if (!materials[name]) throw new Error("Unknown material " + name);
  let b = buckets.get(name);
  if (!b) buckets.set(name, b = { position: [], normal: [], uv: [], index: [] });
  const g = geometry.applyMatrix4(matrix), base = b.position.length / 3;
  const p = g.attributes.position.array, n = g.attributes.normal.array, uv = g.attributes.uv.array;
  for (let i = 0; i < p.length; i += 3) {
    b.position.push(p[i], p[i + 1], p[i + 2]);
    b.normal.push(n[i], n[i + 1], n[i + 2]);
    if (uvScale) {
      // World-aligned texture coordinates, projected along the dominant normal axis.
      const ax = Math.abs(n[i]), ay = Math.abs(n[i + 1]), az = Math.abs(n[i + 2]);
      const [u, v] = ay > ax && ay > az ? [-p[i + 2], p[i]] : ax > az ? [-p[i + 2], p[i + 1]] : [p[i], p[i + 1]];
      b.uv.push(u / uvScale[0], v / uvScale[1]);
    } else b.uv.push(uv[i / 3 * 2], uv[i / 3 * 2 + 1]);
  }
  if (g.index) for (const i of g.index.array) b.index.push(base + i);
  else for (let i = 0; i < p.length / 3; i++) b.index.push(base + i);
  geometry.dispose();
}

const CELL = .13;
const cells = length => Math.min(160, Math.max(1, Math.ceil(length / CELL)));

// Box in the local frame. Options: solid (blocks walking), shade (blocks light, default on), uv.
function box(name, x0, x1, y0, y1, z0, z1, o = {}) {
  const w = x1 - x0, h = y1 - y0, l = z1 - z0;
  const g = new T.BoxGeometry(w, h, l, cells(w), cells(h), cells(l));
  g.translate((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2);
  const bounds = worldBounds(x0, x1, y0, y1, z0, z1);
  if (o.shade !== false && w * h + h * l + w * l > .02) occluders.push(bounds);
  if (o.solid) colliders.push(bounds);
  emit(name, g, o.uv || materials[name].uv);
}

// Same box, but with the corridor distance d instead of z.
const slab = (name, x0, x1, y0, y1, d0, d1, o) => box(name, x0, x1, y0, y1, -d1, -d0, o);

function rod(name, a, b, r, r2 = r, sides = 14) {
  const from = new T.Vector3(...a), to = new T.Vector3(...b), axis = to.clone().sub(from), len = axis.length();
  const g = new T.CylinderGeometry(r2, r, len, sides, Math.max(1, Math.ceil(len / .2)));
  g.translate(0, len / 2, 0);
  g.applyQuaternion(new T.Quaternion().setFromUnitVectors(new T.Vector3(0, 1, 0), axis.normalize()));
  g.translate(...a);
  emit(name, g);
  if (r > .05 && len > .1) occluders.push(worldBounds(
    Math.min(a[0], b[0]) - r * .7, Math.max(a[0], b[0]) + r * .7, Math.min(a[1], b[1]), Math.max(a[1], b[1]),
    Math.min(a[2], b[2]) - r * .7, Math.max(a[2], b[2]) + r * .7));
}

function tube(name, points, r, segments = 24) {
  const curve = new T.CatmullRomCurve3(points.map(p => new T.Vector3(...p)));
  emit(name, new T.TubeGeometry(curve, segments, r, 8));
}

function ball(name, x, y, z, r, sy = 1) {
  const g = new T.SphereGeometry(r, 18, 12);
  g.scale(1, sy, 1);
  g.translate(x, y, z);
  emit(name, g);
}

function lathe(name, x, y, z, profile) {
  const g = new T.LatheGeometry(profile.map(p => new T.Vector2(p[0], p[1])), 26);
  g.translate(x, y, z);
  emit(name, g);
}

// Rounded cushion, used for chairs.
function cushion(name, x0, x1, y0, y1, z0, z1, r = .05) {
  const w = x1 - x0, l = z1 - z0, s = new T.Shape(), a = w / 2, c = l / 2;
  s.moveTo(-a + r, -c); s.lineTo(a - r, -c); s.quadraticCurveTo(a, -c, a, -c + r);
  s.lineTo(a, c - r); s.quadraticCurveTo(a, c, a - r, c); s.lineTo(-a + r, c);
  s.quadraticCurveTo(-a, c, -a, c - r); s.lineTo(-a, -c + r); s.quadraticCurveTo(-a, -c, -a + r, -c);
  const bevel = Math.min(.012, (y1 - y0) / 3);
  const g = new T.ExtrudeGeometry(s, { depth: y1 - y0 - 2 * bevel, bevelEnabled: true, bevelSize: bevel, bevelThickness: bevel, bevelSegments: 3, curveSegments: 6 });
  g.rotateX(Math.PI / 2);
  g.translate((x0 + x1) / 2, y1 - bevel, (z0 + z1) / 2);
  occluders.push(worldBounds(x0, x1, y0, y1, z0, z1));
  emit(name, g);
}

// Turn angles for things on walls: the front (+z of the local frame) points into the room.
const FACING = { left: Math.PI / 2, right: -Math.PI / 2, end: 0, back: Math.PI };

// Flat picture, centred in the local frame, facing +z.
function sheet(name, w, h, z = .002, x = 0, y = 0) {
  const g = new T.PlaneGeometry(w, h, cells(w), cells(h));
  g.translate(x, y, z);
  emit(name, g);
}

// ---------------------------------------------------------------- light

// Ambient level by room: the conference and post rooms were unlit in the video.
function ambient(x, z) {
  const d = -z;
  if (x < -.8 && d > 8.25 && d < 13) return .13;
  if (x > 1.42 && d > -.25) return .17;
  return .60;
}

const RAYS = (() => {   // cosine-weighted hemisphere around +z
  const rays = [], n = 40;
  for (let i = 0; i < n; i++) {
    const r = Math.sqrt((i + .5) / n), a = i * 2.399963;
    rays.push([r * Math.cos(a), r * Math.sin(a), Math.sqrt(1 - r * r)]);
  }
  return rays;
})();

function blocked(list, ox, oy, oz, dx, dy, dz, limit) {
  const ix = 1 / (dx || 1e-9), iy = 1 / (dy || 1e-9), iz = 1 / (dz || 1e-9);
  let nearest = limit;
  for (let k = 0; k < list.length; k += 6) {
    let a = (list[k] - ox) * ix, b = (list[k + 1] - ox) * ix, near = a < b ? a : b, far = a < b ? b : a;
    a = (list[k + 2] - oy) * iy; b = (list[k + 3] - oy) * iy;
    if (a < b) { if (a > near) near = a; if (b < far) far = b; } else { if (b > near) near = b; if (a < far) far = a; }
    if (near > far) continue;
    a = (list[k + 4] - oz) * iz; b = (list[k + 5] - oz) * iz;
    if (a < b) { if (a > near) near = a; if (b < far) far = b; } else { if (b > near) near = b; if (a < far) far = a; }
    // near < 0 means the start point lies inside this box: walls overlap floors, so ignore it.
    if (near > far || near < 0 || near >= nearest) continue;
    nearest = near;
  }
  return nearest;
}

const gridCache = new Map();
function nearby(x, y, z, reach) {
  const s = .7, i = Math.floor(x / s), j = Math.floor(y / s), k = Math.floor(z / s), key = reach + ":" + i + ":" + j + ":" + k;
  let list = gridCache.get(key);
  if (list) return list;
  const values = [];
  for (const b of occluders) {
    if (b.min.x > (i + 1) * s + reach || b.max.x < i * s - reach || b.min.y > (j + 1) * s + reach || b.max.y < j * s - reach ||
        b.min.z > (k + 1) * s + reach || b.max.z < k * s - reach) continue;
    values.push(b.min.x, b.max.x, b.min.y, b.max.y, b.min.z, b.max.z);
  }
  gridCache.set(key, list = Float32Array.from(values));
  return list;
}

const smooth = (a, b, v) => { v = Math.min(1, Math.max(0, (v - a) / (b - a))); return v * v * (3 - 2 * v); };
const REACH = 1.3, LAMP_REACH = 4.6;

function shade(px, py, pz, nx, ny, nz, out, at) {
  const ox = px + nx * .012, oy = py + ny * .012, oz = pz + nz * .012;
  // Tangent frame around the normal.
  let tx, ty, tz;
  if (Math.abs(ny) > .9) { tx = 1 - nx * nx; ty = -nx * ny; tz = -nx * nz; } else { tx = nz; ty = 0; tz = -nx; }
  const tl = Math.hypot(tx, ty, tz); tx /= tl; ty /= tl; tz /= tl;
  const bx = ny * tz - nz * ty, by = nz * tx - nx * tz, bz = nx * ty - ny * tx;
  const close = nearby(ox, oy, oz, REACH);
  let open = 0;
  for (const [a, b, c] of RAYS) {
    const t = blocked(close, ox, oy, oz, a * tx + b * bx + c * nx, a * ty + b * by + c * ny, a * tz + b * bz + c * nz, REACH);
    open += .42 + .58 * Math.sqrt(t / REACH);   // white surroundings return part of the light
  }
  const base = ambient(px + nx * .1, pz + nz * .1) * open / RAYS.length * (ny < -.5 ? 1.12 : 1);
  let direct = 0;
  const far = nearby(ox, oy, oz, LAMP_REACH - 1.6);
  for (const lamp of lamps) {
    if (Math.abs(lamp.x - ox) > LAMP_REACH || Math.abs(lamp.z - oz) > LAMP_REACH) continue;
    for (let s = 0; s < 4; s++) {
      const dx = lamp.x + (s & 1 ? .07 : -.07) - ox, dy = lamp.y - oy, dz = lamp.z + (s & 2 ? .07 : -.07) - oz;
      const r = Math.hypot(dx, dy, dz), facing = (dx * nx + dy * ny + dz * nz) / r, down = dy / r;
      if (facing <= 0 || down <= .3) continue;
      // Recessed fittings cut the light off, which leaves the upper wall in shade.
      const cone = smooth(.34, .56, down);
      if (!cone || blocked(far, ox, oy, oz, dx / r, dy / r, dz / r, r - .06) < r - .06) continue;
      direct += lamp.power * cone * facing * down / (r * r) / 4;
    }
  }
  const room = px + nx * .1, d = -(pz + nz * .1);
  const warm = room < -1.4 && d > 5.4 && d < 8.1 ? .87 : 1;           // the kitchen has warmer lamps
  const cool = room < -.8 && d > 8.25 ? 1.35 : smooth(10.8, 13, d) * .10 + 1;   // daylight from the courtyard
  out[at] = base * .985 + direct * 1.03;
  out[at + 1] = base * .975 + direct;
  out[at + 2] = (base * .985 + direct * .965) * warm * cool;
}

async function bake(progress) {
  const jobs = [...buckets].filter(([name]) => !materials[name].glow && !materials[name].glass);
  const total = jobs.reduce((n, [, b]) => n + b.position.length / 3, 0);
  let done = 0, last = performance.now();
  for (const [, b] of jobs) {
    const p = b.position, n = b.normal, colors = b.color = new Float32Array(p.length), seen = new Map();
    for (let i = 0; i < p.length; i += 3) {
      const key = (p[i] * 200 | 0) + "," + (p[i + 1] * 200 | 0) + "," + (p[i + 2] * 200 | 0) + "," + (n[i] * 9 | 0) + "," + (n[i + 1] * 9 | 0) + "," + (n[i + 2] * 9 | 0);
      const hit = seen.get(key);
      if (hit !== undefined) { colors[i] = colors[hit]; colors[i + 1] = colors[hit + 1]; colors[i + 2] = colors[hit + 2]; }
      else { shade(p[i], p[i + 1], p[i + 2], n[i], n[i + 1], n[i + 2], colors, i); seen.set(key, i); }
      if (!(++done & 255) && performance.now() - last > 60) {
        progress(done / total);
        await new Promise(r => setTimeout(r));
        last = performance.now();
      }
    }
  }
  gridCache.clear();
  return total;
}

function assemble(images) {
  for (const [name, b] of buckets) {
    const m = materials[name], g = new T.BufferGeometry();
    g.setAttribute("position", new T.Float32BufferAttribute(b.position, 3));
    g.setAttribute("normal", new T.Float32BufferAttribute(b.normal, 3));
    g.setAttribute("uv", new T.Float32BufferAttribute(b.uv, 2));
    if (b.color) g.setAttribute("color", new T.BufferAttribute(b.color, 3));
    g.setIndex(b.index);
    const p = { color: m.color, vertexColors: !!b.color, side: m.double || m.glass ? T.DoubleSide : T.FrontSide };
    if (m.glass) Object.assign(p, { transparent: true, opacity: m.glass, depthWrite: false });
    const source = m.image ? images[m.image] : m.draw && drawn(m);
    if (source) {
      const t = p.map = new T.Texture(source);
      t.colorSpace = T.SRGBColorSpace;
      t.wrapS = t.wrapT = T.RepeatWrapping;
      t.anisotropy = 8;
      t.needsUpdate = true;
    }
    const mat = new T.MeshBasicMaterial(p);
    if (m.sheen) addSheen(mat, m.sheen);
    const mesh = new T.Mesh(g, mat);
    mesh.name = name;
    mesh.userData.image = m.readable && m.image;
    if (m.glass) mesh.renderOrder = 2;
    scene.add(mesh);
  }
}

function drawn(m) {
  const c = document.createElement("canvas");
  [c.width, c.height] = m.size;
  m.draw(c.getContext("2d"), c.width, c.height);
  return c;
}

// Soft lamp reflections on semi-matt surfaces, evaluated per pixel.
function addSheen(mat, strength) {
  const near = lamps.filter(l => l.x > -1.5 && l.x < 1.5);
  mat.onBeforeCompile = s => {
    s.uniforms.lampSpots = { value: near.map(l => new T.Vector3(l.x, l.y, l.z)) };
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vSpot;")
      .replace("#include <begin_vertex>", "#include <begin_vertex>\nvSpot = position;");
    s.fragmentShader = s.fragmentShader.replace("#include <common>", `#include <common>
      varying vec3 vSpot; uniform vec3 lampSpots[${near.length}];`)
      .replace("#include <map_fragment>", `#include <map_fragment>
      vec3 eye = normalize(cameraPosition - vSpot);
      float graze = pow(1. - max(eye.y, 0.), 3.), gloss = 0.;
      for (int i = 0; i < ${near.length}; i++) {
        vec3 to = lampSpots[i] - vSpot; vec3 h = normalize(normalize(to) + eye);
        gloss += pow(max(h.y, 0.), 90.) * (.25 + graze) * 7. / (3. + dot(to, to));
      }
      vec3 sheen = vec3(1., .97, .95) * gloss * ${strength.toFixed(3)} * (.6 + 1.5 * diffuseColor.r);`)
      .replace("#include <opaque_fragment>", "outgoingLight += sheen;\n#include <opaque_fragment>");
  };
}
