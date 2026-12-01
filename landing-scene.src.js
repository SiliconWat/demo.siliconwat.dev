// The siliconwat.dev landing's 3D scene, prototype (A775(a), /build phase 3). Bundled by build-landing.py's README step:
//   npm i --no-save three@0.187.0 esbuild@0.25 && npx esbuild landing-scene.src.js --bundle --minify --format=esm --outfile=landing-scene.js
// The temple is generated here from Angkor Wat's plan proportions (approximate, after published plans; drawn, not surveyed):
// moat about 1,500 x 1,300 m, outer wall about 1,025 x 800 m, galleries about 187 x 215, 100 x 115 and 60 x 60 m, the central
// tower about 65 m. Nothing is downloaded but this file. One scroll drives one camera: the plan in lines of light (0) → the
// lines rise into glass, seen from the west causeway (1) → inside the central tower, the light is pages (2) → first light (3).
import {
  WebGLRenderer, Scene, PerspectiveCamera, Group, Mesh, LineSegments, BoxGeometry, EdgesGeometry, LatheGeometry, PlaneGeometry,
  ShapeGeometry, Shape, Path, CylinderGeometry, BufferGeometry, Float32BufferAttribute, MeshStandardMaterial, MeshBasicMaterial,
  LineBasicMaterial, PointsMaterial, SpriteMaterial, Sprite, Points, InstancedMesh, Object3D, CanvasTexture, Color, Vector2,
  Vector3, PointLight, AmbientLight, AdditiveBlending, DoubleSide, MathUtils,
} from "three";

const C = JSON.parse(document.getElementById("scene-colors").textContent);
const U = 0.1; // one unit = 10 metres
const canvas = document.getElementById("scene");
const root = document.documentElement;
const debug = /[?&]debug\b/.test(location.search);
const snap = /[?&]beat=\d/.test(location.search); // screenshots: jump straight to the scroll position, no easing

function gl2() {
  try { return !!document.createElement("canvas").getContext("webgl2"); } catch (e) { return false; }
}
const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
const saveData = !!(navigator.connection && navigator.connection.saveData);
if (reduce || saveData || !gl2() || /[?&]stills\b/.test(location.search)) {
  root.classList.add("stills"); // the four drawn stills stand in; nothing below runs
} else {
  try { start(); } catch (e) { root.classList.add("stills"); console.error(e); }
}

function seeded(seed) {
  let s = seed;
  return () => ((s = (s * 1103515245 + 12345) % 2147483648) / 2147483648);
}
const sstep = (a, b, x) => { const t = MathUtils.clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };

function glowTexture(inner, outer) {
  const c = document.createElement("canvas"); c.width = c.height = 128;
  const g = c.getContext("2d"), r = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  r.addColorStop(0, inner); r.addColorStop(1, outer);
  g.fillStyle = r; g.fillRect(0, 0, 128, 128);
  return new CanvasTexture(c);
}

function pageTexture() {
  const c = document.createElement("canvas"); c.width = 64; c.height = 84;
  const g = c.getContext("2d");
  g.fillStyle = "#fffaf0"; g.fillRect(0, 0, 64, 84);
  g.strokeStyle = "rgba(138,106,58,.55)"; g.lineWidth = 2;
  for (let k = 0; k < 7; k++) { g.beginPath(); g.moveTo(8, 14 + k * 9); g.lineTo(56 - (k % 3) * 7, 14 + k * 9); g.stroke(); }
  return new CanvasTexture(c);
}

function start() {
  const renderer = new WebGLRenderer({ canvas, antialias: true, powerPreference: "high-performance" });
  const scene = new Scene();
  const camera = new PerspectiveCamera(50, 1, 0.5, 4000);
  const bg = new Color(C.NIGHT), night = new Color(C.NIGHT), dawn = new Color(C.DAWN);
  scene.background = bg;

  // ── materials ────────────────────────────────────────────────────────────────────────────────────────────────────
  const glass = new MeshStandardMaterial({ color: C.GLASS, transparent: true, opacity: 0.16, roughness: 0.15, metalness: 0,
                                           depthWrite: false, side: DoubleSide });
  const edge = new LineBasicMaterial({ color: C.LIGHT, transparent: true, opacity: 0.95 });
  const siteLine = new LineBasicMaterial({ color: C.LIGHT, transparent: true, opacity: 0.55 });
  const doorMat = new MeshBasicMaterial({ color: C.LIGHT, side: DoubleSide });

  const rise = new Group(); // everything that rises from its plan; scale.y goes from flat to full
  scene.add(rise);

  function box(cx, base, cz, sx, sy, sz) { // metres; base = height of the box's floor
    const g = new BoxGeometry(sx * U, sy * U, sz * U);
    const m = new Mesh(g, glass); m.position.set(cx * U, (base + sy / 2) * U, cz * U);
    const e = new LineSegments(new EdgesGeometry(g), edge); e.position.copy(m.position);
    rise.add(m, e);
  }
  function ring(cx, cz, lx, lz, w, base, h) { // a gallery that runs round a court
    box(cx, base, cz - lz / 2 + w / 2, lx, h, w); box(cx, base, cz + lz / 2 - w / 2, lx, h, w);
    box(cx - lx / 2 + w / 2, base, cz, w, h, lz - 2 * w); box(cx + lx / 2 - w / 2, base, cz, w, h, lz - 2 * w);
  }
  function tower(cx, base, cz, hw, h) { // a lotus-bud tower, square in plan: a lathe of four sides, turned to face the axes
    const r0 = hw / Math.SQRT1_2, body = h * 0.27, bud = h - body, pts = [new Vector2(0, 0), new Vector2(r0 * 0.88, 0), new Vector2(r0 * 0.88, body)];
    const N = 9;
    for (let i = 0; i <= N; i++) {
      const t = i / N;
      const r = r0 * Math.pow(1 - Math.pow(t, 1.9), 0.6) * (1 + 0.12 * Math.sin(Math.PI * t));
      const y = body + t * bud;
      if (i < N) { pts.push(new Vector2(r, y)); pts.push(new Vector2(r * 0.94, y + bud / N * 0.25)); }
      else pts.push(new Vector2(0.001, y));
    }
    const g = new LatheGeometry(pts.map((p) => new Vector2(p.x * U, p.y * U)), 4, Math.PI / 4);
    const m = new Mesh(g, glass); m.position.set(cx * U, base * U, cz * U);
    const e = new LineSegments(new EdgesGeometry(g, 16), edge); e.position.copy(m.position);
    const door = new Mesh(new PlaneGeometry(hw * 0.42 * U, body * 0.6 * U), doorMat);
    door.rotation.y = Math.PI / 2; door.position.set((cx - hw * 0.9 - 0.2) * U, (base + body * 0.3) * U, cz * U); // faces west
    const fin = new LineSegments(new EdgesGeometry(new BoxGeometry(0.01, 6 * U, 0.01)), edge); fin.position.set(cx * U, (base + h + 3) * U, cz * U);
    rise.add(m, e, door, fin);
  }

  // ── the temple, centre at the origin; x runs east, z runs south ─────────────────────────────────────────────────
  box(0, 0, 0, 194, 3.5, 222);                                   // the first terrace
  ring(0, 0, 187, 215, 10, 3.5, 7);                              // third gallery, the long one with the carved walls
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) box(sx * 93.5, 3.5, sz * 107.5, 16, 12, 16); // its corner pavilions
  box(-93.5, 3.5, 0, 14, 12, 44); box(93.5, 3.5, 0, 14, 10, 30); box(0, 3.5, -107.5, 30, 10, 14); box(0, 3.5, 107.5, 30, 10, 14);
  box(-71.75, 3.5, 0, 33.5, 6, 8); box(-71.75, 3.5, 0, 8, 6, 70);   // the cross-shaped cloister
  box(0, 3.5, 0, 104, 6.5, 119);                                 // the second terrace
  ring(0, 0, 100, 115, 8, 10, 6);                                // second gallery
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) box(sx * 50, 10, sz * 57.5, 10, 9, 10);
  box(0, 10, 0, 64, 13, 64);                                     // the high central terrace
  box(-36, 10, 0, 8, 13, 10);                                    // its steep west stair
  ring(0, 0, 60, 60, 7, 23, 6);                                  // first gallery
  tower(0, 23, 0, 9, 42);                                        // the central tower, top about 65 m
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) tower(sx * 30, 23, sz * 30, 6, 30);

  // the approach from the west: an entrance, two libraries, a cross terrace, a raised causeway, the moat crossing
  const ex = -20; // the enclosure's centre sits a little west of the temple's
  box(ex - 512, 0, 0, 12, 8, 236);
  for (const z of [-100, 0, 100]) tower(ex - 512, 8, z, 7, 14);
  box(-341, 0, 0, 382, 1.5, 9.5);                                // the raised causeway, naga rails
  box(ex - 655, 0, 0, 190, 0.8, 12);                             // over the moat
  for (const z of [-57, 57]) box(-420, 0, z, 34, 8, 26);         // the two libraries
  box(-140, 0, 0, 20, 3, 48); box(-140, 0, 0, 58, 3, 18);        // the cross terrace
  for (const [x, z, lx, lz] of [[ex, -400, 1025, 2], [ex, 400, 1025, 2], [ex - 512, 0, 2, 800], [ex + 512, 0, 2, 800]]) {
    if (lz === 800 && x < 0) { box(x, 0, -259, lx, 4.5, 282); box(x, 0, 259, lx, 4.5, 282); } // the wall, open for the entrance
    else box(x, 0, z, lx, 4.5, lz);
  }

  // ── the site on the ground: the moat (a band, never water in motion), field banks, sugar palms ───────────────────
  const ground = new Mesh(new PlaneGeometry(8000 * U, 8000 * U), new MeshBasicMaterial({ color: C.GROUND }));
  ground.rotation.x = -Math.PI / 2; ground.position.y = -0.02; scene.add(ground);
  const moatShape = new Shape();
  moatShape.moveTo((ex - 750) * U, -650 * U); moatShape.lineTo((ex + 750) * U, -650 * U); moatShape.lineTo((ex + 750) * U, 650 * U); moatShape.lineTo((ex - 750) * U, 650 * U);
  const hole = new Path(); hole.moveTo((ex - 560) * U, -460 * U); hole.lineTo((ex - 560) * U, 460 * U); hole.lineTo((ex + 560) * U, 460 * U); hole.lineTo((ex + 560) * U, -460 * U);
  moatShape.holes.push(hole);
  const moatMat = new MeshBasicMaterial({ color: C.NIGHT_2 });
  const moat = new Mesh(new ShapeGeometry(moatShape), moatMat); moat.rotation.x = Math.PI / 2; moat.position.y = -0.01; scene.add(moat);
  const rectLine = (cx, hx, hz) => {
    const v = [cx - hx, -hz, cx + hx, -hz, cx + hx, -hz, cx + hx, hz, cx + hx, hz, cx - hx, hz, cx - hx, hz, cx - hx, -hz];
    const p = []; for (let i = 0; i < v.length; i += 2) p.push(v[i] * U, 0.01, v[i + 1] * U);
    const g = new BufferGeometry(); g.setAttribute("position", new Float32BufferAttribute(p, 3)); scene.add(new LineSegments(g, siteLine));
  };
  rectLine(ex, 750, 650); rectLine(ex, 560, 460);
  const rnd = seeded(7), banks = [];
  for (let i = -20; i <= 20; i++) {
    const a = i * 160 + rnd() * 40;
    banks.push(a * U, 0.005, -3000 * U, (a + rnd() * 60 - 30) * U, 0.005, 3000 * U, -3000 * U, 0.005, a * U, 3000 * U, 0.005, (a + rnd() * 60 - 30) * U);
  }
  const bankGeo = new BufferGeometry(); bankGeo.setAttribute("position", new Float32BufferAttribute(banks, 3));
  const bankMat = new LineBasicMaterial({ color: C.LIGHT, transparent: true, opacity: 0.06 });
  scene.add(new LineSegments(bankGeo, bankMat));
  // palms, placed by a seed outside the moat, never by a map
  const crown = new BufferGeometry(), cp = [];
  for (let k = 0; k < 9; k++) {
    const a = (k / 9) * Math.PI * 2, b = a + 0.22;
    cp.push(0, 0, 0, Math.cos(a) * 5.5 * U, -1.6 * U, Math.sin(a) * 5.5 * U, Math.cos(b) * 2.6 * U, 0.5 * U, Math.sin(b) * 2.6 * U);
  }
  crown.setAttribute("position", new Float32BufferAttribute(cp, 3));
  const palmMat = new MeshBasicMaterial({ color: C.PALM, side: DoubleSide });
  const NP = 260, trunks = new InstancedMesh(new CylinderGeometry(0.22 * U, 0.32 * U, 13 * U, 5), palmMat, NP), crowns = new InstancedMesh(crown, palmMat, NP);
  const o = new Object3D();
  for (let i = 0; i < NP; i++) {
    let x, z;
    do { x = (rnd() * 2 - 1) * 1700; z = (rnd() * 2 - 1) * 1500; } while (Math.abs(x - ex) < 780 && Math.abs(z) < 680);
    const s = 0.8 + rnd() * 0.5;
    o.position.set(x * U, 6.5 * s * U, z * U); o.scale.set(s, s, s); o.rotation.set(0, rnd() * 6, 0); o.updateMatrix(); trunks.setMatrixAt(i, o.matrix);
    o.position.y = 13 * s * U; o.updateMatrix(); crowns.setMatrixAt(i, o.matrix);
  }
  scene.add(trunks, crowns);

  // ── light: inside the temple, the stars, the sun in the east at dawn, the pages ─────────────────────────────────────
  scene.add(new AmbientLight(0xffffff, 0.6));
  const lamp = new PointLight(C.LIGHT, 0, 140 * U, 1.2); lamp.position.set(0, 32 * U, 0); scene.add(lamp);
  const glow = new Sprite(new SpriteMaterial({ map: glowTexture("rgba(255,211,138,.95)", "rgba(255,211,138,0)"), blending: AdditiveBlending,
                                               transparent: true, depthWrite: false }));
  glow.position.set(0, 34 * U, 0); glow.scale.set(95 * U, 95 * U, 1); scene.add(glow);
  const sun = new Sprite(new SpriteMaterial({ map: glowTexture("rgba(255,244,214,.8)", "rgba(255,226,163,0)"), blending: AdditiveBlending,
                                             transparent: true, depthWrite: false }));
  // on the line from the dawn camera through the temple: the sun rises behind it, in the east
  sun.position.set(835 * U, 105 * U, 334 * U); sun.scale.set(380 * U, 380 * U, 1); scene.add(sun);
  const sp = [];
  for (let i = 0; i < 700; i++) {
    const a = rnd() * Math.PI * 2, e = 0.34 + rnd() * 1.1, r = 2600; // above the towers as the causeway camera sees them: never specks behind the glass
    sp.push(Math.cos(a) * Math.cos(e) * r * U, Math.sin(e) * r * U, Math.sin(a) * Math.cos(e) * r * U);
  }
  const starGeo = new BufferGeometry(); starGeo.setAttribute("position", new Float32BufferAttribute(sp, 3));
  const starMat = new PointsMaterial({ color: C.DUSK_INK, size: 1.4, sizeAttenuation: false, transparent: true, opacity: 0.8 });
  scene.add(new Points(starGeo, starMat));
  const NPG = 90, pageMat = new MeshBasicMaterial({ map: pageTexture(), color: "#fff3dc", side: DoubleSide, transparent: true, opacity: 0, depthWrite: false });
  const pages = new InstancedMesh(new PlaneGeometry(1.5 * U, 2 * U), pageMat, NPG), pagesBox = new Group();
  for (let i = 0; i < NPG; i++) {
    const t = i / NPG, a = i * 2.39, rr = 1.5 + 4.6 * (0.45 + 0.55 * rnd()) * (1 - 0.55 * t);
    o.position.set(Math.cos(a) * rr * U, (33 + t * 30) * U, Math.sin(a) * rr * U);
    o.rotation.set(rnd() * 0.6 - 0.3, -a + Math.PI / 2, rnd() * 0.5 - 0.25); o.scale.set(1, 1, 1); o.updateMatrix(); pages.setMatrixAt(i, o.matrix);
  }
  pagesBox.add(pages); scene.add(pagesBox);

  // ── the four camera stops (metres); the phone fits the towers, a wide screen the whole front ───────────────────────
  const K = [
    { pos: [-60, 2100, 0], at: [-60, 0, 0], up: [1, 0, 0], fov: 50, fit: [950, 1700] },      // 0 plan, east at the top
    { pos: [-300, 3.2, 0], at: [0, 22, 0], up: [0, 1, 0], fov: 32, fit: [90, 210] },         // 1 from the west causeway
    { pos: [-1.5, 24.5, 1], at: [0, 64, 0], up: [1, 0, 0], fov: 70, fit: null },             // 2 inside the central tower, at its foot
    { pos: [-950, 40, -380], at: [0, 24, 0], up: [0, 1, 0], fov: 38, fit: [270, 720] },      // 3 first light
  ];
  const V = (a) => new Vector3(a[0], a[1], a[2]);
  function placed(k) { // pull the camera back along its line until the fit width shows on this screen
    const pos = V(k.pos), at = V(k.at);
    if (!k.fit) return { pos, at };
    const want = camera.aspect < 1 ? k.fit[0] : k.fit[1];
    const d = want / (2 * Math.tan(MathUtils.degToRad(k.fov) / 2) * camera.aspect);
    const dir = pos.clone().sub(at).normalize();
    if (k.up[0] === 1) { // top-down: keep the plan high on the screen, above the words
      const span = 2 * d * Math.tan(MathUtils.degToRad(k.fov) / 2);
      return { pos: new Vector3(at.x - span * 0.14, Math.max(pos.y, d), at.z), at: new Vector3(at.x - span * 0.14, 0, at.z) };
    }
    return { pos: at.clone().add(dir.multiplyScalar(Math.max(d, pos.distanceTo(at) * 0.5))), at };
  }

  const cEdge = new Color(C.LIGHT), cGlass = new Color(C.GLASS_EDGE), cWhite = new Color("#ffffff"), cGround = new Color(C.GROUND), cDawnGround = new Color("#3b2f3c");
  function apply(p, t) {
    const i = Math.min(2, Math.floor(p)), f = sstep(0, 1, p - i);
    camera.fov = MathUtils.lerp(K[i].fov, K[i + 1].fov, f);
    camera.updateProjectionMatrix();
    const a = placed(K[i]), b = placed(K[i + 1]);
    camera.position.lerpVectors(a.pos, b.pos, f).multiplyScalar(U);
    camera.up.lerpVectors(V(K[i].up), V(K[i + 1].up), f).normalize();
    camera.lookAt(new Vector3().lerpVectors(a.at, b.at, f).multiplyScalar(U));
    const up = sstep(0.12, 0.95, p), inside = sstep(1.35, 2, p) * (1 - sstep(2.3, 2.85, p)), day = sstep(2.35, 3, p);
    rise.scale.y = Math.max(0.002, up);
    edge.color.copy(cEdge).lerp(cGlass, up).lerp(cWhite, day);
    glass.opacity = 0.16 + 0.14 * day;
    glass.color.set(C.GLASS).lerp(cWhite, day * 0.6);
    bg.copy(night).lerp(dawn, day);
    ground.material.color.copy(cGround).lerp(cDawnGround, day);
    moatMat.color.set(C.NIGHT_2).lerp(cDawnGround, day);
    palmMat.color.set(C.PALM).lerp(new Color("#2a2130"), day);
    siteLine.opacity = 0.55 * (1 - day); bankMat.opacity = 0.06 * (1 - day);
    glow.material.opacity = (0.12 + 0.5 * up) * (1 - day) * (1 - inside);
    lamp.intensity = 40 * up * (1 - day) * (1 - 0.75 * inside);
    starMat.opacity = 0.8 * (1 - day);
    sun.material.opacity = day;
    pageMat.opacity = inside;
    pagesBox.visible = inside > 0.01;
    if (pagesBox.visible && !reduce) pagesBox.rotation.y = t * 0.00004;
  }

  // ── scroll → p, from the four beat sections' tops ─────────────────────────────────────────────────────────────────
  const beats = [...document.querySelectorAll("[data-beat]")].sort((x, y) => +x.dataset.beat - +y.dataset.beat);
  let tops = [];
  function measure() { tops = beats.map((el) => el.getBoundingClientRect().top + scrollY); }
  function target() {
    const y = scrollY;
    for (let i = 0; i < 3; i++) if (y < tops[i + 1]) return MathUtils.clamp(i + (y - tops[i]) / (tops[i + 1] - tops[i]), 0, 3);
    return 3;
  }
  function resize() {
    const w = innerWidth, h = innerHeight;
    renderer.setPixelRatio(Math.min(devicePixelRatio, 1.75));
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    measure(); dirty = true;
  }
  let dirty = true, pCur = 0, pWant = 0, frames = 0, last = performance.now(), fps = 0;
  const hud = debug ? document.body.appendChild(Object.assign(document.createElement("div"), { className: "hud" })) : null;
  addEventListener("resize", resize);
  addEventListener("scroll", () => { pWant = target(); }, { passive: true });
  resize(); pWant = pCur = target();
  root.classList.add("live");
  function frame(t) {
    if (!document.hidden) {
      const d = pWant - pCur;
      if (snap && d !== 0) { pCur = pWant; dirty = true; }
      else if (Math.abs(d) > 1e-4) { pCur += d * 0.16; dirty = true; } else if (pCur !== pWant) { pCur = pWant; dirty = true; }
      if (dirty || pagesBox.visible) { apply(pCur, t); renderer.render(scene, camera); dirty = false; frames++; }
      if (hud && t - last > 500) { fps = Math.round((frames * 1000) / (t - last)); frames = 0; last = t; hud.textContent = "p " + pCur.toFixed(2) + " · " + fps + " fps · dpr " + renderer.getPixelRatio(); }
    }
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
}
