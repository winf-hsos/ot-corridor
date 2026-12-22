// Start-up, walking and looking around.
const $ = id => document.getElementById(id);
const renderer = new T.WebGLRenderer({ antialias: true });
const camera = new T.PerspectiveCamera(64, 1, .03, 60);
const canvas = renderer.domElement;
const EYE = 1.68, RADIUS = .2;
const me = { x: .35, z: 2.6, yaw: 0, pitch: -.05, bob: 0 };
const keys = {};
let running = false, ready = false, freeView = null, dragging = false;

renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
scene.background = new T.Color("#a9c3d2");
document.body.prepend(canvas);
const resize = () => { renderer.setSize(innerWidth, innerHeight); camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix(); };
addEventListener("resize", resize);
resize();

function free(x, z) {
  for (const b of colliders) {
    if (b.min.y > 1.5 || b.max.y < .25) continue;
    const dx = x - Math.min(b.max.x, Math.max(b.min.x, x)), dz = z - Math.min(b.max.z, Math.max(b.min.z, z));
    if (dx * dx + dz * dz < RADIUS * RADIUS) return false;
  }
  return true;
}

function walk(dt) {
  const f = (keys.KeyW || keys.ArrowUp ? 1 : 0) - (keys.KeyS || keys.ArrowDown ? 1 : 0);
  const s = (keys.KeyD ? 1 : 0) - (keys.KeyA ? 1 : 0);
  me.yaw += ((keys.ArrowLeft ? 1 : 0) - (keys.ArrowRight ? 1 : 0)) * 1.7 * dt;
  if (!f && !s) return;
  const v = (keys.ShiftLeft || keys.ShiftRight ? 2.9 : 1.45) * dt / Math.hypot(f, s);
  const dx = (-Math.sin(me.yaw) * f + Math.cos(me.yaw) * s) * v, dz = (-Math.cos(me.yaw) * f - Math.sin(me.yaw) * s) * v;
  if (free(me.x + dx, me.z)) me.x += dx;   // axis by axis, so one slides along walls
  if (free(me.x, me.z + dz)) me.z += dz;
  me.bob += v * 4.2;
}

function look(e, k = .0021) {
  me.yaw -= e.movementX * k;
  me.pitch = Math.max(-1.45, Math.min(1.45, me.pitch - e.movementY * k));
}

let before = performance.now();
function frame(now) {
  const dt = Math.min(.05, (now - before) / 1000);
  before = now;
  if (running) walk(dt);
  if (freeView) {
    const [x, y, d, yaw, pitch] = freeView;
    camera.position.set(x, y, -d);
    camera.rotation.set(pitch, -yaw, 0, "YXZ");
  } else {
    camera.position.set(me.x, EYE + Math.sin(me.bob) * .008, me.z);
    camera.rotation.set(me.pitch, me.yaw, 0, "YXZ");
  }
  renderer.render(scene, camera);
  requestAnimationFrame(frame);
}

// ---------------------------------------------------------------- reading pictures
const ray = new T.Raycaster();
ray.far = 3;
function readPicture() {
  ray.setFromCamera(new T.Vector2(0, 0), camera);
  const hit = ray.intersectObjects(scene.children).find(h => !materials[h.object.name].glass);
  const image = hit && hit.object.userData.image;
  if (!image) return false;
  $("reader").querySelector("img").src = PICTURES[image];
  $("reader").hidden = false;
  running = false;
  document.exitPointerLock?.();
  return true;
}

function start() {
  if (!ready) return;
  $("start").hidden = $("reader").hidden = true;
  running = true;
  try { canvas.requestPointerLock()?.catch?.(() => {}); } catch { /* dragging still works */ }
}
function pause() {
  running = false;
  for (const k in keys) keys[k] = 0;
  if ($("reader").hidden) $("start").hidden = false;
}
$("go").onclick = start;
$("reader").onclick = start;
document.addEventListener("pointerlockchange", () => { if (!document.pointerLockElement && running) pause(); });
canvas.addEventListener("pointerdown", () => { dragging = !document.pointerLockElement; });
addEventListener("pointerup", () => { dragging = false; });
addEventListener("pointermove", e => { if (running && (document.pointerLockElement || dragging)) look(e, dragging ? .004 : undefined); });
canvas.addEventListener("click", () => { if (running && document.pointerLockElement) readPicture(); });
addEventListener("keydown", e => {
  if (e.code === "Escape" && !$("reader").hidden) return start();
  if (e.code === "Escape" && running) return pause();
  if (!running) return;
  keys[e.code] = 1;
  if (e.code === "KeyE") readPicture();
  if (/^(Arrow|Space)/.test(e.code)) e.preventDefault();
});
addEventListener("keyup", e => { keys[e.code] = 0; });
addEventListener("blur", () => { for (const k in keys) keys[k] = 0; });

// Used to compare the model with single video frames, from the console.
window.corridor = {
  view: (...v) => { freeView = v.length ? v : null; }, fov: v => { camera.fov = v; camera.updateProjectionMatrix(); }, free, me, keys, renderer, readPicture,
  start: () => { $("start").hidden = true; running = true; },
};

(async () => {
  const images = {};
  await Promise.all(Object.entries(PICTURES).map(async ([name, url]) => { const i = new Image(); i.src = url; await i.decode(); images[name] = i; }));
  const began = performance.now();
  const vertices = await bake(p => { $("bar").style.width = Math.round(p * 100) + "%"; });
  assemble(images);
  window.corridor.stats = { vertices, seconds: (performance.now() - began) / 1000, occluders: occluders.length };
  ready = true;
  $("progress").hidden = true;
  $("go").disabled = false;
  $("go").textContent = "Flur betreten";
  requestAnimationFrame(frame);
})().catch(error => { $("go").textContent = "Das Modell konnte nicht geladen werden"; console.error(error); });
