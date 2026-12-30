// 3D drawing of the cabinet for the steps that were not filmed. Sizes in cm, from the paper guide (panels 30x40, 30x45, 40x45). draw(t) is the whole film.
import * as T from "three";
const W = 42, D = 32, H = 47, NX = 2;
const r = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setSize(innerWidth, innerHeight); r.shadowMap.enabled = true; r.shadowMap.type = T.PCFSoftShadowMap; document.body.append(r.domElement);
const sc = new T.Scene(); sc.background = new T.Color("#dfe3da"); sc.fog = new T.Fog("#dfe3da", 420, 900);
const cam = new T.PerspectiveCamera(32, innerWidth / innerHeight, 1, 2000);
sc.add(new T.HemisphereLight("#ffffff", "#cdbb9d", 2.1)); const sun = new T.DirectionalLight("#fff6e8", 2.2); sun.position.set(-120, 260, 220); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -200, right: 200, top: 200, bottom: -200, far: 700 }); sun.shadow.bias = -.0006; sun.shadow.normalBias = .3; sc.add(sun);
const floor = new T.Mesh(new T.PlaneGeometry(3000, 3000), new T.MeshStandardMaterial({ color: "#d9bf97", roughness: 1 })); floor.rotation.x = -Math.PI / 2; floor.position.y = -3; floor.receiveShadow = true; sc.add(floor);
const M = (color, o = {}) => new T.MeshStandardMaterial({ color, roughness: .75, ...o });
const mP = M("#7a8698", { side: T.DoubleSide }), mW = M("#ffffff"), mK = M("#1d1e20", { roughness: .5 }), mO = M("#f39a1e", { roughness: .5 });
const lines = document.createElement("canvas"); lines.width = lines.height = 512; { const g = lines.getContext("2d"); g.fillStyle = "#6b7078"; g.fillRect(0, 0, 512, 512); g.lineWidth = 9; for (let i = -512; i < 1024; i += 36) { g.strokeStyle = "#50545b"; g.beginPath(); g.moveTo(i, 0); g.lineTo(i + 512, 512); g.stroke(); g.strokeStyle = "#858a93"; g.beginPath(); g.moveTo(i + 11, 0); g.lineTo(i + 523, 512); g.stroke(); } }
const tex = new T.CanvasTexture(lines); tex.colorSpace = T.SRGBColorSpace; tex.anisotropy = 8;
const mesh = (g, m, p) => { const x = new T.Mesh(g, m); x.castShadow = x.receiveShadow = true; p && p.add(x); return x; };
function plate(w, h, mat) { // a panel with cut corners and white wire showing at each corner, standing in the xy plane, centre at 0
  const g = new T.Group(), a = w / 2 - .6, b = h / 2 - .6, c = 3.2, s = new T.Shape(); [[-a + c, -b], [a - c, -b], [a, -b + c], [a, b - c], [a - c, b], [-a + c, b], [-a, b - c], [-a, -b + c]].forEach((p, i) => i ? s.lineTo(...p) : s.moveTo(...p));
  mesh(new T.ExtrudeGeometry(s, { depth: .7, bevelEnabled: false }).translate(0, 0, -.35), mat, g);
  for (const x of [-1, 1]) for (const y of [-1, 1]) { const u = mesh(new T.CylinderGeometry(.32, .32, 4), mW, g); u.position.set(x * a, y * (b - 1.9), 0); const v = mesh(new T.CylinderGeometry(.32, .32, 4), mW, g); v.rotation.z = Math.PI / 2; v.position.set(x * (a - 1.9), y * b, 0); }
  return g; }
const flat = (w, d) => { const g = new T.Group(), p = plate(w, d, mP); p.rotation.x = -Math.PI / 2; g.add(p); return g; };
const side = () => { const g = new T.Group(), p = plate(D, H, mP); p.rotation.y = Math.PI / 2; g.add(p); return g; };
const conn = () => { const g = new T.Group(), c = mesh(new T.CylinderGeometry(2.7, 2.7, 1.2, 40), mK, g); c.rotation.x = Math.PI / 2; const k = mesh(new T.CylinderGeometry(2, 2, 3, 24), mK, g); k.rotation.x = Math.PI / 2; k.position.z = -1.6; return g; }; // round face to the front
function handle() { const g = new T.Group(); mesh(new T.TubeGeometry(new T.CatmullRomCurve3([[0, -6, 0], [0, -5.4, 1.7], [0, 0, 2.3], [0, 5.4, 1.7], [0, 6, 0]].map(p => new T.Vector3(...p))), 40, .55, 10), mO, g); for (const y of [-6, 6]) { const c = mesh(new T.SphereGeometry(.95, 16, 12), mO, g); c.position.y = y; } return g; }
function door(dir) { // hinge at the outer side; dir -1 = left column, 1 = right column. Origin on the hinge line
  const g = new T.Group(), p = plate(W - 1, H - 1.4, M("#6b7078", { side: T.DoubleSide })); p.position.x = -dir * (W - 1) / 2; g.add(p);
  const rib = mesh(new T.PlaneGeometry(W - 11, H - 12), new T.MeshStandardMaterial({ map: tex, roughness: .8 }), p); rib.position.z = .5; rib.castShadow = false;
  const h = handle(); h.position.set(-dir * (W / 2 - 2.6), 0, .5); h.scale.setScalar(1.15); p.add(h); g.handle = h; g.dir = dir;
  for (const y of [-6.9, 6.9]) { const o = mesh(new T.CircleGeometry(.5, 16), M("#17181a"), p); o.position.set(-dir * (W / 2 - 2.6), y, .42); } return g; }
function baffle(w, rot, flip) { const s = new T.Shape(), a = w / 2 - 1; s.moveTo(-a, 0); s.lineTo(a, 0); s.lineTo(a, 13); for (let i = 1; i <= 40; i++) { const u = i / 40; s.lineTo(a - 2 * a * u, 10.5 + 2.5 * Math.cos(u * Math.PI * 2)); } s.lineTo(-a, 0); const g = new T.Group(), m = mesh(new T.ExtrudeGeometry(s, { depth: .7, bevelEnabled: false }).translate(0, 0, -.35), M("#26272a", { side: T.DoubleSide }), g); g.rotation.y = rot; if (flip) m.scale.x = -1; return g; }
// ---- parts, each with a home position, a start offset and a time it arrives
const parts = []; const add = (o, x, y, z, k) => { o.position.set(x, y, z); o.home = o.position.clone(); sc.add(o); parts.push(Object.assign(o, k)); return o; };
const X = [-W, 0, W], XC = [-W / 2, W / 2], F = D / 2, L = [];
for (const x of XC) add(flat(W, D), x, 0, 0, { at: -9 }); for (const x of X) { add(conn(), x, 0, F, { at: -9 }); const b = add(conn(), x, 0, -F, { at: -9 }); b.rotation.y = Math.PI; }
// times of each kind of part for the three layers
const TM = [{ body: -9, shelf: -9, back: .7, top: 4.7, door: 14, front: 18.4, d: .45, dur: .9 }, { body: 22.2, shelf: 23.2, back: 23.9, top: 24.1, door: 24.7, front: 25.3, d: .08, dur: .5 }, { body: 26, shelf: 27, back: 27.7, top: 27.9, door: 28.5, front: 29.1, d: .08, dur: .5 }];
const doors = [];
TM.forEach((q, l) => { const y = l * H; L.push(y);
  X.forEach((x, i) => add(side(), x, y + H / 2, 0, { at: q.body + i * .15, from: [0, 34, 0], dur: q.dur })); XC.forEach((x, i) => { const p = add(plate(W, H, mP), x, y + H / 2, -F, { at: q.body + .45 + i * .15, from: [0, 34, 0], dur: q.dur }); });
  [1, 2].forEach(s => XC.forEach((x, i) => add(flat(W - 1, D - 1), x, y + s * H / 3, 0, { at: q.shelf + (s - 1) * .25 + i * .1, from: [0, 0, 60], dur: q.dur })));
  X.forEach(x => [1, 2].forEach(s => [-1, 1].forEach(z => { const b = mesh(new T.BoxGeometry(x ? 1.8 : 3.4, 2, 1.4), mK); add(b, x - Math.sign(x) * .6, y + s * H / 3 - .9, z * (F - .6), { at: q.body + .3, from: [0, 34, 0], dur: q.dur }); })));
  X.forEach((x, i) => { const c = add(conn(), x, y + H, -F, { at: q.back + i * q.d * 1.4, from: [0, 16, 0], dur: q.dur }); c.rotation.y = Math.PI; });
  XC.forEach((x, i) => add(flat(W, D), x, y + H, 0, { at: q.top + i * q.d * 2, from: l ? [0, 26, 0] : [0, 7, 62], dur: l ? q.dur : 1.3 }));
  [-1, 1].forEach((d, i) => { const o = add(door(d), d * W, y + H / 2, F + .9, { at: q.door + i * (l ? .12 : 1.7), from: l ? [0, 26, 14] : [d * 6, 12, 34], dur: l ? .5 : 1.5, isDoor: true, lay: l }); doors.push(o); });
  X.forEach((x, i) => add(conn(), x, y + H, F + 1.4, { at: q.front + i * q.d, from: [0, 0, 22], dur: l ? q.dur : .7 })); });
XC.forEach((x, i) => add(baffle(W, 0, i), x, 3 * H + .3, -F, { at: 31.6 + i * .5, from: [0, 30, 0], dur: .8 })); [-1, 1].forEach((s, i) => add(baffle(D, Math.PI / 2, i), s * W, 3 * H + .3, 0, { at: 32.7 + i * .5, from: [0, 30, 0], dur: .8 }));
// orange rings on the three open corners
const rings = X.map(x => { const g = mesh(new T.TorusGeometry(4.6, .55, 12, 48), new T.MeshBasicMaterial({ color: "#f26b1d", transparent: true, depthTest: false })); g.castShadow = false; g.renderOrder = 9; g.position.set(x, H, F + 1.5); sc.add(g); return g; });
// the separate door for the handle step
const show = door(-1); sc.add(show);
const cl = x => Math.min(1, Math.max(0, x)), ease = x => { x = cl(x); return x * x * x * (x * (6 * x - 15) + 10); }, mix = (a, b, k) => a + (b - a) * k;
const CAM = [[0, 80.6, 87.8, 149.5, 0, 24, 0], [4, 80.6, 87.8, 149.5, 0, 24, 0], [4, 65.5, 98.2, 147.8, 0, 26, 0], [9, 50.4, 91.8, 144.5, 0, 28, 0], [9, 15.1, 32.6, 100.8, 0, 25, 0], [13, 22.5, 30.9, 87.4, 4, 25, 0], [13, -58.8, 66, 160.6, 0, 24, 6], [17.9, -47, 62.6, 153.8, 0, 24, 6], [18.4, 33.6, 73.4, 143.4, 0, 28, 4], [21, 40.3, 73.4, 140.1, 0, 28, 4], [21, 100, 110, 220, 0, 36, 0], [26, 130, 130, 300, 0, 62, 0], [31, 126, 150, 330, 0, 72, 0], [31, 96, 220, 250, 0, 122, 0], [35, 84, 212, 236, 0, 122, 0], [35, -60, 130, 330, 0, 78, 0], [41, 70, 120, 322, 0, 76, 0]];
window.draw = t => {
  const solo = t > 9 && t <= 13;
  for (const o of parts) { const k = ease((t - o.at) / (o.dur || 1)), v = o.from || [0, 0, 0]; o.visible = !solo && (o.at < -1 || t > o.at - .02); o.position.set(o.home.x + v[0] * (1 - k), o.home.y + v[1] * (1 - k), o.home.z + v[2] * (1 - k));
    if (o.isDoor) { let a = o.lay ? 0 : 1.15 * (1 - ease((t - o.at - 1.5) / .9)); if (t > 35) a = o.dir < 0 ? 1.95 * (ease((t - 36 - o.lay * .25) / 1.4)) : 0; o.rotation.y = o.dir * a; } }
  rings.forEach((g, i) => { const k = ease((t - 6.9 - i * .15) / .4) * (t < 9 ? 1 : 0); g.visible = k > 0; g.material.opacity = k; g.scale.setScalar(1 + .12 * Math.sin((t - 6.9) * 5)); });
  show.visible = solo; if (solo) { show.position.set(-W / 2 + .5, 25, 0); show.rotation.y = .18; const k = ease((t - 10) / 1.3); show.handle.position.z = .5 + 20 * (1 - k); }
  let i = CAM.findIndex((c, j) => j + 1 < CAM.length && t < CAM[j + 1][0]); if (i < 0) i = CAM.length - 2; const a = CAM[i], b = CAM[i + 1], k = ease((t - a[0]) / (b[0] - a[0])); cam.position.set(mix(a[1], b[1], k), mix(a[2], b[2], k), mix(a[3], b[3], k)); cam.lookAt(mix(a[4], b[4], k), mix(a[5], b[5], k), mix(a[6], b[6], k));
  r.render(sc, cam); };
draw(0); window.ready = true;
