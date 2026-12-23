// Shows the corridor made in Blender. Takes the place of engine.js, building.js and
// furnishing.js; app.js (walking, reading, start-up) is the same for both versions.
// BAKED = { scene, geometry, textures } is filled in by build.py.
const T = THREE;
const scene = new T.Scene();
const materials = {};   // mesh name -> { glass }, used by app.js
const colliders = BAKED.scene.colliders.map(([x0, x1, y0, y1, z0, z1]) => new T.Box3(new T.Vector3(x0, y0, z0), new T.Vector3(x1, y1, z1)));
const occluders = [];
const lamps = BAKED.scene.lamps.map(([x, y, z]) => ({ x, y, z }));

const loadImage = async url => { const i = new Image(); i.src = url; await i.decode(); return i; };
function photo(image) {
  const t = new T.Texture(image);
  t.colorSpace = T.SRGBColorSpace;
  t.anisotropy = 8;
  t.needsUpdate = true;
  return t;
}

async function unpack(base64) {
  const bytes = Uint8Array.from(atob(base64), c => c.charCodeAt(0));
  return new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer();
}

function geometry(raw, m) {
  let o = m.offset;
  const n = m.vertices, padded = v => v + (4 - v % 4) % 4, g = new T.BufferGeometry();
  const q = new Uint16Array(raw, o, n * 3), p = new Float32Array(n * 3); o += padded(n * 6);
  for (let i = 0; i < p.length; i++) p[i] = m.low[i % 3] + q[i] / 65535 * m.span;
  g.setAttribute("position", new T.BufferAttribute(p, 3));
  g.setAttribute("normal", new T.BufferAttribute(new Int8Array(raw, o, n * 3), 3, true)); o += padded(n * 3);
  g.setAttribute("uv", new T.BufferAttribute(new Uint16Array(raw, o, n * 2), 2, true)); o += n * 4;
  if (m.second) { g.setAttribute("uv1", new T.BufferAttribute(new Uint16Array(raw, o, n * 2), 2, true)); o += n * 4; }
  g.setIndex(new T.BufferAttribute(new Uint32Array(raw, o, m.indices), 1));
  return g;
}

// Panorama rendered by Blender, as reflection for metal and glass.
async function reflections(name, range) {
  const image = await loadImage(BAKED.textures["panorama-" + name]), w = image.width, h = image.height;
  const c = document.createElement("canvas");
  c.width = w; c.height = h;
  const ctx = c.getContext("2d", { willReadFrequently: true });
  ctx.drawImage(image, 0, 0);
  const src = ctx.getImageData(0, 0, w, h).data, data = new Float32Array(w * h * 4);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    // Blender's image centre looks along the corridor, three.js expects +x there.
    const from = (y * w + (x + w / 4) % w) * 4, to = ((h - 1 - y) * w + x) * 4;
    for (let k = 0; k < 3; k++) data[to + k] = (src[from + k] / 255) ** 2 * range;
    data[to + 3] = 1;
  }
  const t = new T.DataTexture(data, w, h, T.RGBAFormat, T.FloatType);
  t.mapping = T.EquirectangularReflectionMapping;
  t.magFilter = t.minFilter = T.LinearFilter;
  t.needsUpdate = true;
  const generator = new T.PMREMGenerator(renderer), env = generator.fromEquirectangular(t).texture;
  t.dispose();
  return env;
}

// Soft lamp reflections on the semi-matt floor tiles, evaluated per pixel.
function addSheen(mat, strength) {
  mat.onBeforeCompile = s => {
    s.uniforms.lampSpots = { value: lamps.map(l => new T.Vector3(l.x, l.y, l.z)) };
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vSpot;")
      .replace("#include <begin_vertex>", "#include <begin_vertex>\nvSpot = position;");
    s.fragmentShader = s.fragmentShader.replace("#include <common>", `#include <common>
      varying vec3 vSpot; uniform vec3 lampSpots[${lamps.length}];`)
      .replace("#include <opaque_fragment>", `
      vec3 eye = normalize(cameraPosition - vSpot);
      float graze = pow(1. - max(eye.y, 0.), 3.), gloss = 0.;
      for (int i = 0; i < ${lamps.length}; i++) {
        vec3 to = lampSpots[i] - vSpot; vec3 h = normalize(normalize(to) + eye);
        float near = smoothstep(5., 3., length(to.xz));   // walls would hide lamps further away
        gloss += near * pow(max(h.y, 0.), 90.) * (.25 + graze) * 7. / (3. + dot(to, to));
      }
      outgoingLight += vec3(1., .97, .95) * gloss * ${strength.toFixed(3)} * (.4 + 2.5 * diffuseColor.r);
      #include <opaque_fragment>`);
  };
}

const PICTURE_LIGHT = 1 / .6 * 1.12;   // textures.py stores the light times .6

async function bake(progress) {
  const raw = await unpack(BAKED.geometry), env = {};
  for (const name of ["kitchen", "corridor"]) env[name] = await reflections(name, 16);
  const maps = {}, wanted = Object.keys(BAKED.textures).filter(n => !n.startsWith("panorama"));
  let done = 0;
  await Promise.all(wanted.map(async n => { maps[n] = photo(await loadImage(BAKED.textures[n])); progress(++done / wanted.length); }));
  maps.pictures.channel = 1;
  let vertices = 0;
  for (const m of BAKED.scene.meshes) {
    let mat;
    if (m.kind === "bake") {
      mat = new T.MeshBasicMaterial({ map: maps[m.name], side: T.DoubleSide });
      if (m.name === "floor") addSheen(mat, .16);
      if (["units", "props", "fittings", "doors"].includes(m.name))   // lacquer and china shine a little
        mat = new T.MeshStandardMaterial({ color: 0, emissive: 0xffffff, emissiveMap: maps[m.name], envMap: env[m.name === "units" || m.name === "props" ? "kitchen" : "corridor"], roughness: .4, envMapIntensity: .35, side: T.DoubleSide });
    } else if (m.kind === "metal" || m.kind === "chrome") {
      const map = maps[m.name], chrome = m.kind === "chrome";
      mat = new T.MeshStandardMaterial({ map, metalness: 1, roughness: chrome ? .12 : .34, envMap: env[m.area], envMapIntensity: chrome ? 1.1 : .75,
        emissive: 0xffffff, emissiveMap: map, emissiveIntensity: chrome ? .05 : .12, side: T.DoubleSide });
    } else if (m.kind === "shiny") {
      mat = new T.MeshStandardMaterial({ color: m.color, metalness: m.metal, roughness: m.rough, envMap: env[m.area], envMapIntensity: m.name.includes("darkGlass") ? 1.6 : .6 });
      if (m.alpha < 1) Object.assign(mat, { transparent: true, opacity: m.alpha, depthWrite: false, side: T.DoubleSide });
    } else if (m.kind === "picture") {
      const map = photo(await loadImage(PICTURES[m.image]));
      mat = new T.MeshBasicMaterial(m.glow ? { map, side: T.DoubleSide } : { map, lightMap: maps.pictures, lightMapIntensity: Math.PI * PICTURE_LIGHT, side: T.DoubleSide });
    } else mat = new T.MeshBasicMaterial({ color: m.color });
    const mesh = new T.Mesh(geometry(raw, m), mat);
    mesh.name = m.name;
    mesh.userData.image = m.readable && m.image;
    materials[m.name] = { glass: m.alpha < 1 };
    if (m.alpha < 1) mesh.renderOrder = 2;
    scene.add(mesh);
    vertices += m.vertices;
  }
  return vertices;
}

const assemble = () => {};   // everything is in place after bake()
