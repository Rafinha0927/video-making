import * as THREE from "three";
import { Pen, bodyFront, townsfolk, INK } from "./toon.js";

const W = 1080, H = 1920, FPS = 30;
const SHOTS = await (await fetch("../work/shots.json")).json(); // [{id,a,b}] in frames
const TOTAL = SHOTS[SHOTS.length - 1].b;

// ---------------- helpers ----------------
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, t) => a + (b - a) * t;
const ss = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const eo = (t) => 1 - Math.pow(1 - clamp(t), 3);
const v3 = (x, y, z) => new THREE.Vector3(x, y, z);
const lv = (a, b, t) => a.clone().lerp(b, t);
const rnd = (s) => { const x = Math.sin(s * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

// ---------------- renderer ----------------
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = false;
document.body.appendChild(renderer.domElement);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(40, W / H, 0.1, 3000);

// ---------------- toon materials + ink hull ----------------
const grad = (() => { const d = new Uint8Array([90, 90, 90, 255, 255, 255, 255, 255, 255, 255, 255, 255]); const t = new THREE.DataTexture(d, 3, 1, THREE.RGBAFormat); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t; })();
const matCache = {};
const toon = (c, opt = {}) => { const k = c + JSON.stringify(opt); return matCache[k] ??= new THREE.MeshToonMaterial({ color: c, gradientMap: grad, ...opt }); };
const inkMat = new THREE.ShaderMaterial({
  uniforms: { th: { value: 0.035 } }, side: THREE.BackSide,
  vertexShader: `uniform float th; void main(){ vec4 mv = modelViewMatrix*vec4(position,1.0); vec3 n = normalize(normalMatrix*normal); float d = -mv.z; mv.xyz += n*th*clamp(d*0.08,0.6,6.0); gl_Position = projectionMatrix*mv; }`,
  fragmentShader: `void main(){ gl_FragColor = vec4(0.141,0.09,0.149,1.0); }`,
});
function add(parent, geo, color, x, y, z, opt = {}) {
  const m = new THREE.Mesh(geo, opt.mat ?? toon(color, opt.m ?? {}));
  m.position.set(x, y, z); if (opt.ry) m.rotation.y = opt.ry; if (opt.rx) m.rotation.x = opt.rx; if (opt.rz) m.rotation.z = opt.rz;
  if (opt.s) m.scale.set(...opt.s);
  parent.add(m);
  if (opt.ink !== false) { const h = new THREE.Mesh(geo, inkMat); m.add(h); }
  return m;
}
const box = (w, h, d) => new THREE.BoxGeometry(w, h, d);
const cyl = (r1, r2, h, n = 16) => new THREE.CylinderGeometry(r1, r2, h, n);
const sph = (r, n = 16) => new THREE.SphereGeometry(r, n, n);

// painted canvas texture
function ctex(w, h, fn) { const c = document.createElement("canvas"); c.width = w; c.height = h; const g = c.getContext("2d"); fn(g, w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; }
const plaster = (base) => ctex(256, 256, (g, w, h) => { g.fillStyle = base; g.fillRect(0, 0, w, h); for (let i = 0; i < 260; i++) { g.fillStyle = `rgba(0,0,0,${0.03 + rnd(i) * 0.05})`; g.fillRect(rnd(i * 3) * w, rnd(i * 7) * h, 6 + rnd(i * 5) * 20, 3 + rnd(i * 11) * 8); } g.fillStyle = "rgba(60,40,30,0.25)"; g.fillRect(0, h - 22, w, 22); });
const roofTex = ctex(256, 256, (g, w, h) => { g.fillStyle = "#b5532f"; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 24) for (let x = (y / 24) % 2 * 16; x < w; x += 32) { g.fillStyle = "#8f3c22"; g.fillRect(x, y + 18, 30, 6); g.fillStyle = "rgba(255,255,255,0.08)"; g.fillRect(x + 4, y + 2, 20, 4); } });
const ashTop = ctex(256, 256, (g, w, h) => { g.fillStyle = "#9c9a96"; g.fillRect(0, 0, w, h); for (let i = 0; i < 400; i++) { g.fillStyle = `rgba(255,255,255,${rnd(i) * 0.12})`; g.beginPath(); g.arc(rnd(i * 3) * w, rnd(i * 7) * h, 2 + rnd(i * 9) * 6, 0, 7); g.fill(); } });
const groundTex = ctex(512, 512, (g, w, h) => { g.fillStyle = "#8d8a84"; g.fillRect(0, 0, w, h); for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(${rnd(i) > 0.5 ? "255,255,255" : "40,35,30"},${rnd(i * 2) * 0.08})`; g.beginPath(); g.arc(rnd(i * 3) * w, rnd(i * 7) * h, 2 + rnd(i * 9) * 9, 0, 7); g.fill(); } });
groundTex.wrapS = groundTex.wrapT = THREE.RepeatWrapping; groundTex.repeat.set(30, 30);

// ---------------- sky ----------------
const skyU = { top: { value: new THREE.Color("#6d7380") }, bot: { value: new THREE.Color("#b9b2a6") }, glow: { value: new THREE.Color("#000000") }, gdir: { value: v3(0, 0.1, -1).normalize() } };
const sky = new THREE.Mesh(new THREE.SphereGeometry(1500, 32, 16), new THREE.ShaderMaterial({
  uniforms: skyU, side: THREE.BackSide, depthWrite: false, fog: false,
  vertexShader: `varying vec3 vd; void main(){ vd = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
  fragmentShader: `uniform vec3 top,bot,glow,gdir; varying vec3 vd; void main(){ float t = smoothstep(-0.05,0.55,vd.y); vec3 c = mix(bot,top,t); float g = pow(max(dot(vd,gdir),0.0),6.0); c += glow*g; gl_FragColor = vec4(c,1.0); }`,
}));
scene.add(sky);
scene.fog = new THREE.Fog("#b9b2a6", 40, 900);

const hemi = new THREE.HemisphereLight("#ffffff", "#776655", 1.2); scene.add(hemi);
const sun = new THREE.DirectionalLight("#fff2dd", 1.6); sun.position.set(30, 60, 20); scene.add(sun); scene.add(sun.target);
const pt = new THREE.PointLight("#ffb36b", 0, 12, 2); scene.add(pt); // lamp / radio glow

const LIGHTS = {
  ash: { top: "#7c7f86", bot: "#c8bfae", fog: "#c2b9a8", f0: 30, f1: 700, hemi: 1.15, sky: "#f3ead8", gnd: "#6a5c4c", sun: 1.0, sc: "#ffe9c2" },
  room: { top: "#7c7f86", bot: "#c8bfae", fog: "#c2b9a8", f0: 30, f1: 700, hemi: 1.2, sky: "#fff4e2", gnd: "#7a6450", sun: 0.8, sc: "#ffe0b0" },
  night: { top: "#070b18", bot: "#1d2640", fog: "#141b2e", f0: 10, f1: 220, hemi: 0.55, sky: "#6a7fb8", gnd: "#1a1a24", sun: 0.25, sc: "#8fa4ff" },
  roomNight: { top: "#070b18", bot: "#1d2640", fog: "#141b2e", f0: 10, f1: 220, hemi: 0.45, sky: "#5a6a9a", gnd: "#1a1a24", sun: 0.1, sc: "#8fa4ff" },
  lab: { top: "#4f86c9", bot: "#cfe3f2", fog: "#cfe3f2", f0: 200, f1: 1400, hemi: 1.25, sky: "#ffffff", gnd: "#8a7a66", sun: 1.3, sc: "#fff3dd" },
  dawn: { top: "#5d6fa3", bot: "#f2b48a", fog: "#d9a88c", f0: 60, f1: 900, hemi: 1.0, sky: "#ffd9c0", gnd: "#5a4a48", sun: 1.1, sc: "#ffb784" },
  paper: { top: "#7c7f86", bot: "#c8bfae", fog: "#c2b9a8", f0: 30, f1: 700, hemi: 1.35, sky: "#fff7ea", gnd: "#8a7464", sun: 0.7, sc: "#ffe7c4" },
};
function applyLight(k, flash = 0) {
  const L = LIGHTS[k];
  skyU.top.value.set(L.top); skyU.bot.value.set(L.bot);
  scene.fog.color.set(L.fog); scene.fog.near = L.f0; scene.fog.far = L.f1;
  hemi.color.set(L.sky); hemi.groundColor.set(L.gnd); hemi.intensity = L.hemi + flash * 2.5;
  sun.color.set(L.sc); sun.intensity = L.sun + flash * 2;
  if (flash > 0) { skyU.top.value.lerp(new THREE.Color("#c9d6ff"), flash); skyU.bot.value.lerp(new THREE.Color("#ffffff"), flash); }
}

// ---------------- character cards ----------------
const OUT = {
  andres: { jacket: "#f2c230", pants: "#34466e", boots: "#5a3b2a", hat: "hair", hair: "#2b1d14", buttons: "#c8962a" },
  papa: { jacket: "#efe7d3", pants: "#5b4a3a", boots: "#3a2a20", hat: "cap", cap: "#cdb67a", moustache: "#2b1d14", build: "stout", buttons: "#bfb49a" },
  sofia: { jacket: "#e86e9a", dress: "#e86e9a", pants: "#7a4a3a", boots: "#c0353a", hat: "hair", hair: "#3a2418", build: "kid" },
  cura: { jacket: "#24262c", pants: "#24262c", boots: "#141414", hat: "hair", hair: "#a7a7a7", buttons: "#f4f1ea" },
};
class Card {
  constructor(outfit, seed, extra) {
    this.o = outfit; this.seed = seed; this.extra = extra;
    this.cv = document.createElement("canvas"); this.cv.width = 600; this.cv.height = 1000;
    this.g = this.cv.getContext("2d"); this.pen = new Pen(this.g);
    this.tex = new THREE.CanvasTexture(this.cv); this.tex.colorSpace = THREE.SRGBColorSpace;
    const geo = new THREE.PlaneGeometry(1.35, 2.25); geo.translate(0, 2.25 / 2 - 0.06, 0);
    this.mesh = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ map: this.tex, transparent: true, alphaTest: 0.4, fog: true }));
    this.blob = new THREE.Mesh(new THREE.CircleGeometry(0.38, 24), new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.28, depthWrite: false }));
    this.blob.rotation.x = -Math.PI / 2;
    this.root = new THREE.Group(); this.root.add(this.mesh); this.root.add(this.blob); this.blob.position.y = 0.02;
    this.key = "";
  }
  draw(opts, tint = "#ffffff", deco) {
    const k = JSON.stringify(opts) + tint + (deco ? deco.k : "");
    if (k !== this.key) {
      this.key = k; const g = this.g; g.clearRect(0, 0, 600, 1000);
      bodyFront(this.pen, this.o, { seed: this.seed, ...opts });
      if (deco) deco.fn(this.pen, g);
      this.tex.needsUpdate = true;
    }
    this.mesh.material.color.set(tint);
  }
  place(x, y, z, scale = 1) { this.root.position.set(x, y, z); this.root.scale.setScalar(scale); }
  face(cam) { const d = cam.position.clone().sub(this.root.position); this.mesh.rotation.y = Math.atan2(d.x, d.z); }
}
const q = (x, s = 20) => Math.round(x * s) / s;
const blinkAt = (f, seed) => { const p = (f + seed * 37) % 97; return p < 3 ? (p === 1 ? 1 : 0.5) : 0; };

const andres = new Card(OUT.andres, 3), papa = new Card(OUT.papa, 11), sofia = new Card(OUT.sofia, 5), cura = new Card(OUT.cura, 9);
const folk = [0, 1, 2, 3, 4, 5].map((i) => new Card(townsfolk(i), 20 + i));
const cast = [andres, papa, sofia, cura, ...folk];
cast.forEach((c) => scene.add(c.root));
const ashHands = { k: "ash", fn: (p) => { for (let i = 0; i < 26; i++) p.dot(250 + rnd(i) * 100, 640 + rnd(i * 3) * 50, 4 + rnd(i * 5) * 6, i % 2 ? "#8e8b86" : "#b9b6b0"); } };

// ---------------- sets ----------------
const sets = {};
const mkSet = (name, x) => { const g = new THREE.Group(); g.position.set(x, 0, 0); scene.add(g); sets[name] = g; return g; };

// radio prop (shared builder)
function radio(parent, x, y, z, s = 1) {
  const r = new THREE.Group(); r.position.set(x, y, z); r.scale.setScalar(s); parent.add(r);
  add(r, box(0.7, 0.42, 0.24), "#7a4b2a", 0, 0.21, 0);
  add(r, box(0.34, 0.3, 0.02), "#d9c9a0", -0.14, 0.22, 0.125, { ink: false });
  for (let i = 0; i < 5; i++) add(r, box(0.3, 0.015, 0.01), "#5a3b2a", -0.14, 0.12 + i * 0.05, 0.137, { ink: false });
  const dial = add(r, new THREE.CircleGeometry(0.09, 24), "#f3e6b8", 0.19, 0.25, 0.122, { ink: false, m: { emissive: "#000000" } });
  add(r, cyl(0.035, 0.035, 0.05), "#3a2a20", 0.19, 0.1, 0.13, { rx: Math.PI / 2 });
  add(r, cyl(0.008, 0.008, 0.6, 6), "#c9ccd2", 0.26, 0.6, -0.05, { rz: -0.35 });
  r.userData.dial = dial; return r;
}

// ROOM
const room = mkSet("room", 0);
add(room, box(8, 0.2, 8), "#8a5a3a", 0, -0.1, 0, { ink: false, mat: new THREE.MeshToonMaterial({ map: ctex(256, 256, (g, w, h) => { g.fillStyle = "#9a6a44"; g.fillRect(0, 0, w, h); for (let x = 0; x < w; x += 32) { g.fillStyle = "#6e4528"; g.fillRect(x, 0, 3, h); } }), gradientMap: grad }) });
const wallMat = new THREE.MeshToonMaterial({ map: plaster("#d8c49a"), gradientMap: grad });
add(room, box(8, 4, 0.2), "", 0, 2, -2.5, { mat: wallMat });
add(room, box(0.2, 4, 8), "", -3, 2, 0, { mat: wallMat });
// window with ash sky behind
const winG = new THREE.Group(); winG.position.set(-0.9, 2.1, -2.38); room.add(winG);
add(winG, box(1.5, 0.12, 0.12), "#6e4528", 0, 0.75, 0); add(winG, box(1.5, 0.12, 0.12), "#6e4528", 0, -0.75, 0);
add(winG, box(0.12, 1.6, 0.12), "#6e4528", -0.75, 0, 0); add(winG, box(0.12, 1.6, 0.12), "#6e4528", 0.75, 0, 0); add(winG, box(0.06, 1.5, 0.08), "#6e4528", 0, 0, 0);
const winPane = add(winG, new THREE.PlaneGeometry(1.4, 1.4), "", 0, 0, -0.05, { ink: false, mat: new THREE.MeshBasicMaterial({ color: "#a9a49b", fog: false }) });
// table + radio + tv + bed
add(room, box(1.6, 0.08, 0.8), "#7a4b2a", 0.9, 0.86, -1.6); for (const sx of [-1, 1]) for (const sz of [-1, 1]) add(room, box(0.08, 0.86, 0.08), "#6e4528", 0.9 + sx * 0.7, 0.43, -1.6 + sz * 0.32);
const roomRadio = radio(room, 1.2, 0.9, -1.55, 1);
const tv = new THREE.Group(); tv.position.set(0.35, 0.9, -1.7); room.add(tv);
add(tv, box(0.62, 0.5, 0.45), "#4a4f57", 0, 0.25, 0);
const tvScreen = add(tv, new THREE.PlaneGeometry(0.46, 0.34), "", -0.02, 0.26, 0.227, { ink: false, mat: new THREE.MeshBasicMaterial({ color: "#9fc6e8" }) });
add(room, box(2.2, 0.45, 1.2), "#b8562f", -1.7, 0.25, -0.9); add(room, box(2.2, 0.15, 1.2), "#f1ece0", -1.7, 0.53, -0.9); add(room, box(0.5, 0.15, 0.9), "#ffffff", -2.55, 0.66, -0.9);
add(room, box(0.6, 0.9, 0.02), "", 1.9, 2.4, -2.39, { ink: false, mat: new THREE.MeshBasicMaterial({ map: ctex(256, 384, (g, w, h) => { g.fillStyle = "#f4efe2"; g.fillRect(0, 0, w, h); g.fillStyle = "#c0353a"; g.font = "bold 44px sans-serif"; g.fillText("TOLIMA", 40, 80); g.fillStyle = "#2d7a3a"; g.fillRect(30, 120, 196, 200); g.fillStyle = "#f2c230"; g.beginPath(); g.arc(128, 220, 50, 0, 7); g.fill(); }) }) });
const roomAsh = makeParticles(room, 500, [-0.9, 2.1, -3.2], [1.6, 1.6, 0.8], "#e8e4dc", 0.035, 0.25);
const lampBulb = add(room, sph(0.08), "#fff4c8", 0.2, 3.6, -0.6, { ink: false, m: { emissive: "#ffcf7a" } });

// TOWN (plaza + streets, volcano far)
const town = mkSet("town", 200);
const gnd = add(town, new THREE.PlaneGeometry(600, 600), "", 0, 0, 0, { rx: -Math.PI / 2, ink: false, mat: new THREE.MeshToonMaterial({ map: groundTex, gradientMap: grad }) });
const houseCols = ["#f2e6c9", "#cfe3e0", "#f4d3b0", "#e7c6d6", "#d9e7bd", "#f6edd6"];
const houseWins = [];
function house(p, x, z, ry, i, w = 5, d = 5, h = 3.2) {
  const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; p.add(g);
  add(g, box(w, h, d), "", 0, h / 2, 0, { mat: new THREE.MeshToonMaterial({ map: plaster(houseCols[i % houseCols.length]), gradientMap: grad }) });
  const roof = new THREE.CylinderGeometry(0.01, w * 0.78, 1.5, 4, 1); roof.rotateY(Math.PI / 4); roof.scale(1, 1, d / w);
  add(g, roof, "", 0, h + 0.75, 0, { mat: new THREE.MeshToonMaterial({ map: roofTex, gradientMap: grad }) });
  const ashCap = new THREE.Mesh(roof, new THREE.MeshToonMaterial({ map: ashTop, gradientMap: grad, transparent: true, opacity: 0 })); ashCap.position.set(0, h + 0.78, 0); ashCap.scale.set(1.01, 1.02, 1.01); g.add(ashCap);
  add(g, box(1.0, 2.0, 0.1), ["#2d6a8a", "#7a3b2a", "#3a7a4a"][i % 3], 0, 1.0, d / 2 + 0.02);
  for (const sx of [-1, 1]) { const wm = add(g, box(0.9, 0.9, 0.08), "", sx * 1.6, 1.8, d / 2 + 0.03, { mat: new THREE.MeshToonMaterial({ color: "#36404d", gradientMap: grad, emissive: "#000000" }) }); houseWins.push(wm); }
  g.userData.ash = ashCap; return g;
}
const houses = [];
let hi = 0;
for (let r = 0; r < 4; r++) for (let k = -3; k <= 3; k++) {
  if (r < 2 && Math.abs(k) < 2) continue;
  for (const side of [-1, 1]) houses.push(house(town, k * 7, side * (12 + r * 12), side > 0 ? Math.PI : 0, hi++));
}
// church
const church = new THREE.Group(); church.position.set(0, 0, -16); town.add(church);
add(church, box(9, 6, 10), "", 0, 3, -2, { mat: new THREE.MeshToonMaterial({ map: plaster("#f3efe6"), gradientMap: grad }) });
add(church, box(3.4, 12, 3.4), "", 0, 6, 3.3, { mat: new THREE.MeshToonMaterial({ map: plaster("#f3efe6"), gradientMap: grad }) });
const spire = new THREE.CylinderGeometry(0.01, 2.6, 3, 4); spire.rotateY(Math.PI / 4); add(church, spire, "#b5532f", 0, 13.5, 3.3);
add(church, box(0.15, 1.4, 0.15), "#3a2a20", 0, 15.7, 3.3); add(church, box(0.8, 0.15, 0.15), "#3a2a20", 0, 15.9, 3.3);
add(church, box(1.8, 3, 0.1), "#6e4528", 0, 1.5, 5.05);
const speaker = add(church, cyl(0.15, 0.6, 0.9, 12), "#9aa0a8", 1.2, 9.5, 5.2, { rx: Math.PI / 2 - 0.25 });
// plaza trees
for (let i = 0; i < 6; i++) { const a = (i / 6) * Math.PI * 2; add(town, cyl(0.2, 0.28, 2.4, 8), "#6e4528", Math.cos(a) * 8, 1.2, Math.sin(a) * 6); add(town, sph(1.6, 12), "#4f8a3a", Math.cos(a) * 8, 3.4, Math.sin(a) * 6); }
// distant mountains + volcano
const volc = new THREE.Group(); volc.position.set(-40, 0, -520); town.add(volc);
add(volc, new THREE.ConeGeometry(160, 150, 40, 1, true), "#6a6e6a", 0, 75, 0, { ink: false });
const snow = add(volc, new THREE.ConeGeometry(48, 46, 40, 1, true), "#f5f7fb", 0, 127, 0, { ink: false });
const crater = add(volc, sph(14, 16), "#ff6a2a", 0, 148, 0, { ink: false, mat: new THREE.MeshBasicMaterial({ color: "#ff5a1a", fog: false, transparent: true, opacity: 0 }) });
for (let i = 0; i < 7; i++) add(town, new THREE.ConeGeometry(60 + rnd(i) * 40, 50 + rnd(i * 2) * 50, 24, 1, true), "#6f7d6a", -300 + i * 100, 30, -420 - rnd(i * 3) * 80, { ink: false });
// plume (billboard puffs)
const puffTex = ctex(128, 128, (g) => { const gr = g.createRadialGradient(64, 64, 4, 64, 64, 62); gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(0.7, "rgba(255,255,255,0.9)"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; g.beginPath(); g.arc(64, 64, 62, 0, 7); g.fill(); });
const plume = [];
for (let i = 0; i < 40; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: puffTex, color: "#55524e", transparent: true, depthWrite: false })); volc.add(s); plume.push(s); }
const townAsh = makeParticles(town, 2500, [0, 12, 0], [60, 24, 60], "#d8d4cc", 0.12, 0.6);
const rain = makeRain(town, 5000, [0, 10, 0], [30, 20, 30]);

// MAP diorama (explanation)
const dio = mkSet("dio", 600);
const TER = 240;
const terGeo = new THREE.PlaneGeometry(TER, TER * 2.2, 120, 260); terGeo.rotateX(-Math.PI / 2);
const PEAK = v3(0, 0, -200), TOWNP = v3(10, 0, 220);
const pathPts = [v3(0, 0, -185), v3(-14, 0, -120), v3(8, 0, -60), v3(-10, 0, 10), v3(12, 0, 80), v3(0, 0, 150), v3(10, 0, 215)];
const pathC = new THREE.CatmullRomCurve3(pathPts);
const pathSamp = pathC.getSpacedPoints(400);
const distToPath = (x, z) => { let m = 1e9; for (let i = 0; i < pathSamp.length; i += 2) { const p = pathSamp[i]; const d = (p.x - x) ** 2 + (p.z - z) ** 2; if (d < m) m = d; } return Math.sqrt(m); };
const hAt = (x, z) => {
  const dp = Math.hypot(x - PEAK.x, z - PEAK.z);
  let h = 60 * Math.exp(-dp * dp / (2 * 45 * 45)) + 6 * Math.sin(x * 0.05) * Math.cos(z * 0.04) + 10 * clamp((Math.abs(x) - 40) / 80) * (1 - clamp((z - 120) / 80));
  const dc = distToPath(x, z); h -= 7 * Math.exp(-dc * dc / (2 * 6 * 6)) * clamp((z + 170) / 40);
  if (z > 180) h *= 0.3;
  return h;
};
{ const p = terGeo.attributes.position; const col = []; for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), h = hAt(x, z); p.setY(i, h); const c = new THREE.Color(h > 46 ? "#f4f6fb" : h > 25 ? "#7a7268" : "#6f9a4a"); col.push(c.r, c.g, c.b); } terGeo.setAttribute("color", new THREE.Float32BufferAttribute(col, 3)); terGeo.computeVertexNormals(); }
const terMesh = add(dio, terGeo, "", 0, 0, 0, { ink: false, mat: new THREE.MeshToonMaterial({ vertexColors: true, gradientMap: grad }) });
const glacier = add(dio, new THREE.SphereGeometry(28, 32, 12, 0, Math.PI * 2, 0, Math.PI / 2), "#ffffff", PEAK.x, 42, PEAK.z, { ink: false, s: [1, 0.55, 1], m: { emissive: "#223344" } });
const dioCrater = add(dio, sph(7, 16), "", PEAK.x, 60, PEAK.z, { ink: false, mat: new THREE.MeshBasicMaterial({ color: "#ff5a1a", transparent: true, opacity: 0 }) });
// mini town at the end
const mini = new THREE.Group(); mini.position.set(TOWNP.x, hAt(TOWNP.x, TOWNP.z), TOWNP.z); dio.add(mini);
for (let i = 0; i < 30; i++) { const x = (rnd(i) - 0.5) * 30, z = (rnd(i * 3) - 0.5) * 24; add(mini, box(1.6, 1.4, 1.6), houseCols[i % 6], x, 0.7, z); add(mini, new THREE.ConeGeometry(1.3, 0.8, 4), "#b5532f", x, 1.8, z, { ry: Math.PI / 4 }); }
// lahar ribbon along path
const LAH_N = 400;
const lahGeo = (() => { const pos = [], uv = [], idx = []; for (let i = 0; i <= LAH_N; i++) { const t = i / LAH_N, p = pathC.getPointAt(t), tg = pathC.getTangentAt(t), nx = -tg.z, nz = tg.x; for (const s of [-1, 1]) { pos.push(p.x + nx * s, 0, p.z + nz * s); uv.push(t, (s + 1) / 2); } if (i < LAH_N) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } } const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); return g; })();
const lahU = { prog: { value: 0 }, time: { value: 0 }, width: { value: 4 } };
const lahMat = new THREE.ShaderMaterial({
  uniforms: lahU, transparent: true, side: THREE.DoubleSide,
  vertexShader: `uniform float prog,time,width; varying vec2 vu; varying float vt;
    void main(){ vu = uv; vec3 p = position; vt = uv.x; gl_Position = projectionMatrix*modelViewMatrix*vec4(p,1.0); }`,
  fragmentShader: `uniform float prog,time; varying vec2 vu; varying float vt;
    float h(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }
    float n(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
    void main(){ if (vt > prog) discard; float e = abs(vu.y-0.5)*2.0; float nn = n(vec2(vt*160.0 - time*6.0, vu.y*6.0)); if (e > 0.8 + 0.2*nn) discard;
      vec3 c = mix(vec3(0.36,0.27,0.19), vec3(0.55,0.45,0.34), nn); float front = smoothstep(prog-0.01, prog, vt); c = mix(c, vec3(0.25,0.19,0.14), front);
      if (e > 0.72 + 0.2*nn) c = vec3(0.141,0.09,0.149); gl_FragColor = vec4(c,1.0); }`,
});
const lahPos = lahGeo.attributes.position;
const lahar = new THREE.Mesh(lahGeo, lahMat); dio.add(lahar);
function updateLahar(prog, width) {
  for (let i = 0; i <= LAH_N; i++) { const t = i / LAH_N, p = pathC.getPointAt(t), tg = pathC.getTangentAt(t), nx = -tg.z, nz = tg.x; const w = width * (0.35 + 0.65 * t) * (1 + 0.15 * Math.sin(t * 40)); for (const [j, s] of [[0, -1], [1, 1]]) { const x = p.x + nx * s * w, z = p.z + nz * s * w; lahPos.setXYZ(i * 2 + j, x, hAt(x, z) * 0.5 + hAt(p.x, p.z) * 0.5 + 0.8, z); } }
  lahPos.needsUpdate = true; lahU.prog.value = prog;
}
// water streams off glacier
const streams = [];
for (let i = 0; i < 8; i++) { const a = (i / 8) * Math.PI * 2; const pts = []; for (let k = 0; k <= 12; k++) { const r = 22 + k * 4.5, x = PEAK.x + Math.cos(a) * r, z = PEAK.z + Math.sin(a) * r; pts.push(v3(x, hAt(x, z) + 0.6, z)); } const g = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 24, 0.9, 6); const m = new THREE.Mesh(g, new THREE.MeshToonMaterial({ color: "#5fb2e8", gradientMap: grad, transparent: true, opacity: 0 })); dio.add(m); streams.push(m); }
// rocks that tumble in flow
const rocks = []; for (let i = 0; i < 26; i++) { const r = add(dio, new THREE.DodecahedronGeometry(0.5 + rnd(i) * 0.8), "#6a625a", 0, -50, 0); r.userData.o = rnd(i * 7); rocks.push(r); }

// HILL at dawn
const hill = mkSet("hill", 1000);
add(hill, new THREE.PlaneGeometry(1200, 1200), "#7d7770", 0, -6, 0, { rx: -Math.PI / 2, ink: false, mat: new THREE.MeshToonMaterial({ map: groundTex, gradientMap: grad, color: "#b2aaa0" }) });
add(hill, new THREE.SphereGeometry(30, 40, 20, 0, Math.PI * 2, 0, Math.PI / 2), "#5f8a42", 0, -27.5, 20, { ink: false, s: [1, 1, 1] });
for (let i = 0; i < 9; i++) add(hill, box(1.5 + rnd(i) * 2, 0.6, 1.5), "#9a8c7e", -40 + rnd(i * 2) * 80, -5.7, -60 - rnd(i * 5) * 120, { ry: rnd(i) });
for (let i = 0; i < 6; i++) add(hill, new THREE.ConeGeometry(90 + rnd(i) * 40, 70 + rnd(i * 2) * 60, 24, 1, true), "#5d6e57", -400 + i * 160, 20, -520, { ink: false });
const hillVolc = add(hill, new THREE.ConeGeometry(160, 150, 40, 1, true), "#6a6e6a", -120, 69, -700, { ink: false });
add(hill, new THREE.ConeGeometry(48, 46, 40, 1, true), "#dfe3ea", -120, 121, -700, { ink: false });
const flowers = []; for (let i = 0; i < 30; i++) { const a = rnd(i) * 6.28, r = 2 + rnd(i * 3) * 8; flowers.push(add(hill, sph(0.12, 6), ["#f2c230", "#ffffff", "#e86e9a"][i % 3], Math.cos(a) * r, 2.4, 20 - 26 + Math.sin(a) * r * 0.5, { ink: false })); }

// MAP PAPER (newspaper + hazard map) on a table
const paper = mkSet("paper", 1400);
add(paper, box(6, 0.2, 4), "#7a4b2a", 0, -0.1, 0, { ink: false });
let mapState = { red: 0, green: 1 };
const mapCanvas = document.createElement("canvas"); mapCanvas.width = 1024; mapCanvas.height = 1400;
const mapTex = new THREE.CanvasTexture(mapCanvas); mapTex.colorSpace = THREE.SRGBColorSpace;
function drawMap(red, newspaper) {
  const g = mapCanvas.getContext("2d"), w = 1024, h = 1400;
  g.fillStyle = newspaper ? "#efe9dc" : "#f3ecd6"; g.fillRect(0, 0, w, h);
  if (newspaper) { g.fillStyle = "#222"; g.font = "bold 92px serif"; g.fillText("EL DIARIO", 250, 120); g.fillRect(40, 150, w - 80, 6); for (let i = 0; i < 14; i++) g.fillRect(60 + (i % 2) * 480, 1000 + Math.floor(i / 2) * 50, 420, 14); }
  const ox = 120, oy = newspaper ? 220 : 120, mw = 780, mh = 720;
  g.fillStyle = "#e4dcc0"; g.fillRect(ox, oy, mw, mh); g.strokeStyle = "#5a4a3a"; g.lineWidth = 6; g.strokeRect(ox, oy, mw, mh);
  // volcano
  g.fillStyle = "#6a625a"; g.beginPath(); g.moveTo(ox + 120, oy + 230); g.lineTo(ox + 190, oy + 110); g.lineTo(ox + 260, oy + 230); g.fill(); g.fillStyle = "#fff"; g.beginPath(); g.moveTo(ox + 168, oy + 150); g.lineTo(ox + 190, oy + 110); g.lineTo(ox + 212, oy + 150); g.fill();
  // river
  g.strokeStyle = "#3e7cc0"; g.lineWidth = 10; g.beginPath(); g.moveTo(ox + 200, oy + 240); g.bezierCurveTo(ox + 330, oy + 350, ox + 380, oy + 460, ox + 560, oy + 560); g.stroke();
  // red zone along river
  if (red > 0) { g.strokeStyle = `rgba(214,46,46,${0.55 * red})`; g.lineWidth = 90; g.lineCap = "round"; g.beginPath(); g.moveTo(ox + 200, oy + 240); g.bezierCurveTo(ox + 330, oy + 350, ox + 380, oy + 460, ox + 580, oy + 580); g.stroke(); }
  // town circle
  const tx = ox + 590, ty = oy + 585; g.lineWidth = 10;
  g.strokeStyle = red > 0.5 ? "#c62020" : "#2e8b3a"; g.fillStyle = red > 0.5 ? "rgba(214,46,46,0.35)" : "rgba(46,139,58,0.35)";
  g.beginPath(); g.arc(tx, ty, 60, 0, 7); g.fill(); g.stroke();
  g.fillStyle = "#222"; g.font = "bold 54px sans-serif"; g.fillText("ARMERO", tx - 100, ty + 120);
  g.font = "bold 40px sans-serif"; g.fillText("NEVADO DEL RUIZ", ox + 60, oy + 290);
  if (!newspaper) { g.font = "bold 50px sans-serif"; g.fillStyle = "#c62020"; g.fillText("MAPA DE RIESGO · 1985", 150, 1000); g.fillStyle = "#333"; g.font = "36px sans-serif"; g.fillText("Zona roja: flujos de lodo", 150, 1070); }
  else { g.fillStyle = "#2e8b3a"; g.font = "bold 44px sans-serif"; g.fillText("zona verde: segura", 160, 980); }
  mapTex.needsUpdate = true;
}
const mapSheet = add(paper, new THREE.PlaneGeometry(2.4, 3.3), "", 0, 0.02, 0, { rx: -Math.PI / 2, ink: false, mat: new THREE.MeshToonMaterial({ map: mapTex, gradientMap: grad }) });
add(paper, cyl(0.18, 0.15, 0.4, 16), "#d0d4da", 1.7, 0.2, -1.1); // cup

// ---------------- particles ----------------
function makeParticles(parent, n, c, sz, col, size, speed) {
  const g = new THREE.BufferGeometry(), pos = new Float32Array(n * 3), seed = new Float32Array(n);
  for (let i = 0; i < n; i++) { pos[i * 3] = c[0] + (rnd(i) - 0.5) * sz[0]; pos[i * 3 + 1] = c[1] + (rnd(i * 2) - 0.5) * sz[1]; pos[i * 3 + 2] = c[2] + (rnd(i * 3) - 0.5) * sz[2]; seed[i] = rnd(i * 5); }
  g.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  const m = new THREE.Points(g, new THREE.PointsMaterial({ color: col, size, transparent: true, opacity: 0.9, depthWrite: false }));
  m.userData = { base: pos.slice(), seed, c, sz, speed }; parent.add(m); return m;
}
function stepParticles(m, t) {
  const { base, seed, c, sz, speed } = m.userData, p = m.geometry.attributes.position.array;
  for (let i = 0; i < seed.length; i++) {
    const y0 = base[i * 3 + 1] - c[1] + sz[1] / 2; let y = ((y0 - t * speed * (0.6 + seed[i] * 0.8)) % sz[1] + sz[1]) % sz[1];
    p[i * 3 + 1] = c[1] - sz[1] / 2 + y; p[i * 3] = base[i * 3] + Math.sin(t * 0.8 + seed[i] * 20) * 0.3 * speed;
  }
  m.geometry.attributes.position.needsUpdate = true;
}
var _streak; function streakTex() { return _streak ??= ctex(32, 128, (g) => { const gr = g.createLinearGradient(0, 0, 0, 128); gr.addColorStop(0, "rgba(220,230,255,0)"); gr.addColorStop(1, "rgba(220,230,255,0.9)"); g.fillStyle = gr; g.fillRect(14, 0, 4, 128); }); }
function makeRain(parent, n, c, sz) {
  const g = new THREE.BufferGeometry(), pos = new Float32Array(n * 3);
  g.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  const m = new THREE.Points(g, new THREE.PointsMaterial({ map: streakTex(), size: 0.5, transparent: true, depthWrite: false, opacity: 0.85 }));
  m.frustumCulled = false; m.userData = { n, c, sz }; parent.add(m); return m;
}
function stepRain(m, t, center) {
  const { n, sz } = m.userData, p = m.geometry.attributes.position.array;
  center = center.clone().sub(m.parent.position);
  for (let i = 0; i < n; i++) { const x = center.x + (rnd(i) - 0.5) * sz[0], z = center.z + (rnd(i * 3) - 0.5) * sz[2]; const y = ((rnd(i * 2) * sz[1] - t * 22) % sz[1] + sz[1]) % sz[1]; p.set([x, y, z], i * 3); }
  m.geometry.attributes.position.needsUpdate = true;
}

// ---------------- overlay (titles, flash) ----------------
const ovScene = new THREE.Scene(), ovCam = new THREE.OrthographicCamera(-W / 2, W / 2, H / 2, -H / 2, -1, 1);
const flashQ = new THREE.Mesh(new THREE.PlaneGeometry(W, H), new THREE.MeshBasicMaterial({ color: "#ffffff", transparent: true, opacity: 0 })); ovScene.add(flashQ);
const vig = new THREE.Mesh(new THREE.PlaneGeometry(W, H), new THREE.MeshBasicMaterial({ map: ctex(540, 960, (g, w, h) => { const gr = g.createRadialGradient(w / 2, h / 2, h * 0.3, w / 2, h / 2, h * 0.62); gr.addColorStop(0, "rgba(0,0,0,0)"); gr.addColorStop(1, "rgba(10,5,15,0.55)"); g.fillStyle = gr; g.fillRect(0, 0, w, h); }), transparent: true })); ovScene.add(vig);
const titleCv = document.createElement("canvas"); titleCv.width = 1080; titleCv.height = 420;
const titleTex = new THREE.CanvasTexture(titleCv); titleTex.colorSpace = THREE.SRGBColorSpace;
const titleQ = new THREE.Mesh(new THREE.PlaneGeometry(1080, 420), new THREE.MeshBasicMaterial({ map: titleTex, transparent: true, opacity: 0 })); titleQ.position.y = 560; ovScene.add(titleQ);
let titleKey = "";
function setTitle(lines, alpha, y = 560) {
  const k = lines.join("|");
  if (k !== titleKey) {
    titleKey = k; const g = titleCv.getContext("2d"); g.clearRect(0, 0, 1080, 420);
    g.textAlign = "center"; g.lineJoin = "round";
    lines.forEach((ln, i) => { const sz = i === 0 ? 92 : 64; g.font = `900 ${sz}px "Arial Black", Arial, sans-serif`; const y0 = 130 + i * 110; g.lineWidth = 18; g.strokeStyle = INK; g.strokeText(ln, 540, y0); g.fillStyle = i === 0 ? "#fff3c4" : "#ffffff"; g.fillText(ln, 540, y0); });
    titleTex.needsUpdate = true;
  }
  titleQ.material.opacity = alpha; titleQ.position.y = y;
}

// ---------------- story ----------------
const S = Object.fromEntries(SHOTS.map((s) => [s.id, s]));
const shotAt = (f) => SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1];
const loc = (s, f) => clamp((f - s.a) / Math.max(1, s.b - s.a));
const wobble = (f, a = 0.03) => v3(Math.sin(f * 0.031) * a, Math.sin(f * 0.023 + 1) * a, 0);

function hideAll() { Object.values(sets).forEach((g) => (g.visible = false)); cast.forEach((c) => (c.root.visible = false)); rain.visible = false; townAsh.visible = false; }
function show(c, x, y, z, opts, sc = 1, tint, deco) { c.root.visible = true; c.place(x, y, z, sc); c.draw(opts, tint, deco); }

function renderFrame(f) {
  const s = shotAt(f), t = loc(s, f), sec = f / FPS;
  hideAll(); pt.intensity = 0; let flash = 0, light = "ash", title = null, titleA = 0;
  flashQ.material.opacity = 0;
  const camPos = v3(0, 0, 0), look = v3(0, 0, 0); let fov = 40;
  const T = (set) => sets[set].position;
  switch (s.id) {
    case "hook": case "end": {
      sets.room.visible = true; light = "room"; const o = T("room");
      roomAsh.visible = true; stepParticles(roomAsh, sec);
      winPane.material.color.set("#a9a49b");
      roomRadio.userData.dial.material.emissive.set("#ffb347"); pt.position.set(o.x + 1.2, 1.4, -1.2); pt.intensity = 2.5 + 0.6 * Math.sin(f * 0.7);
      show(andres, o.x + 0.45, 0, -0.9, { mode: "stand", expr: s.id === "hook" ? "nervous" : "stern", facing: 1, look: 0.6, blink: blinkAt(f, 3), headTilt: Math.sin(f * 0.05) * 2 });
      andres.face(camera);
      const p0 = s.id === "hook" ? v3(o.x + 0.7, 1.7, 3.4) : v3(o.x + 0.9, 1.5, 2.4), p1 = s.id === "hook" ? v3(o.x + 0.9, 1.4, 1.6) : v3(o.x + 1.2, 1.15, -0.5);
      camPos.copy(lv(p0, p1, ss(t))).add(wobble(f)); look.copy(lv(v3(o.x + 0.75, 1.45, -1.2), s.id === "hook" ? v3(o.x + 0.85, 1.25, -1.4) : v3(o.x + 1.2, 1.1, -1.55), ss(t))); fov = 42;
      break;
    }
    case "armero": case "ceniza": {
      sets.town.visible = true; townAsh.visible = true; light = "ash"; const o = T("town");
      stepParticles(townAsh, sec); houses.forEach((h) => (h.userData.ash.material.opacity = 0.85));
      plume.forEach((p, i) => { const k = ((i / plume.length) + sec * 0.02) % 1; p.position.set(Math.sin(i * 1.7) * 30 * k, 150 + k * 260, Math.cos(i * 2.3) * 20 * k); p.scale.setScalar(40 + k * 160); p.material.color.set("#5a5652"); p.material.opacity = 0.85 * (1 - k * 0.6); });
      if (s.id === "armero") {
        title = ["ARMERO, TOLIMA", "13 NOV 1985"]; titleA = clamp(t * 6) * clamp((1 - t) * 6);
        camPos.copy(lv(v3(o.x + 30, 40, 60), v3(o.x + 10, 8, 34), ss(t))); look.copy(lv(v3(o.x, 0, -20), v3(o.x, 5, -40), ss(t))); fov = 45;
        flash = 0; flashQ.material.opacity = clamp(1 - (f - s.a) / 8);
      } else {
        title = ["3:00 P. M."]; titleA = clamp(t * 6) * clamp((1 - t) * 6);
        folk.slice(0, 4).forEach((c, i) => { show(c, o.x + 8 + i * 1.6, 0, 7 + (i % 2) * 1.5, { mode: "stand", expr: i % 2 ? "neutral" : "nervous", facing: i % 2 ? -1 : 1, blink: blinkAt(f, 20 + i), look: Math.sin(f * 0.03 + i), headTilt: Math.sin(f * 0.1 + i) * 4 }); c.face(camera); });
        camPos.copy(lv(v3(o.x + 11, 1.8, 15), v3(o.x + 11, 2.4, 13), ss(t))).add(wobble(f, 0.05)); look.copy(lv(v3(o.x + 10.5, 1.6, 7), v3(o.x - 40, 140, -520), ss(t * 1.3 - 0.2))); fov = 44;
      }
      break;
    }
    case "cura": {
      sets.town.visible = true; townAsh.visible = true; light = "ash"; const o = T("town"); stepParticles(townAsh, sec);
      houses.forEach((h) => (h.userData.ash.material.opacity = 0.85));
      show(cura, o.x - 0.5, 0, -10.3, { mode: "stand", expr: "smile", facing: 0, blink: blinkAt(f, 9), wave: 0.5 + 0.5 * Math.sin(f * 0.25) });
      cura.face(camera);
      folk.slice(0, 3).forEach((c, i) => { show(c, o.x - 3 + i * 2.6, 0, -5 + (i % 2), { mode: "stand", expr: "neutral", facing: 0, blink: blinkAt(f, 30 + i) }); c.face(camera); });
      speaker.scale.setScalar(1 + 0.06 * Math.sin(f * 1.3));
      camPos.copy(lv(v3(o.x + 0.9, 1.5, -5.2), v3(o.x + 0.3, 1.7, -7.4), ss(t))); look.copy(lv(v3(o.x + 0.8, 8.5, -11), v3(o.x - 0.4, 1.4, -10.3), ss(t * 1.4))); fov = 42;
      title = ["\"¡CALMA!", "QUÉDENSE EN SUS CASAS\""]; titleA = clamp((t - 0.45) * 6) * clamp((1 - t) * 8);
      break;
    }
    case "manos": {
      sets.town.visible = true; townAsh.visible = true; light = "ash"; const o = T("town"); stepParticles(townAsh, sec);
      houses.forEach((h) => (h.userData.ash.material.opacity = 0.85));
      show(andres, o.x + 2, 0, 20, { mode: "stand", expr: t < 0.5 ? "neutral" : "nervous", facing: 0, blink: blinkAt(f, 3), headTilt: -4, look: 0 }, 1, "#ffffff", ashHands);
      andres.face(camera);
      camPos.copy(lv(v3(o.x + 2, 1.9, 23.2), v3(o.x + 2, 1.55, 22.0), ss(t))).add(wobble(f, 0.02)); look.set(o.x + 2, 1.35, 20); fov = 38;
      break;
    }
    case "papa": {
      sets.town.visible = true; townAsh.visible = true; light = "ash"; const o = T("town"); stepParticles(townAsh, sec);
      houses.forEach((h) => (h.userData.ash.material.opacity = 0.85));
      const laugh = t < 0.35, ask = t > 0.75;
      show(papa, o.x + 0.75, 0, 18.5, { mode: "sit", expr: laugh ? "laugh" : ask ? "grin" : "smile", facing: 1, blink: blinkAt(f, 11), headTilt: laugh ? Math.sin(f * 0.9) * 5 : 0 });
      show(andres, o.x + 1.85, 0, 18.9, { mode: "stand", expr: "stern", facing: -1, blink: blinkAt(f, 3), look: -0.6 });
      papa.face(camera); andres.face(camera);
      const p0 = v3(o.x + 1.4, 1.6, 25), p1 = v3(o.x + 1.2, 1.45, 23.4);
      camPos.copy(lv(p0, p1, ss(t))).add(wobble(f, 0.02)); look.set(o.x + 1.3, 1.2, 18.6); fov = 40;
      if (t > 0.55) { title = ["48 KM"]; titleA = clamp((t - 0.55) * 8) * clamp((1 - t) * 8); }
      break;
    }
    case "erupcion": {
      sets.town.visible = true; light = "night"; const o = T("town");
      crater.material.opacity = 1; crater.scale.setScalar(1 + 0.3 * Math.sin(f * 0.4));
      plume.forEach((p, i) => { const k = ((i / plume.length) + sec * 0.06) % 1; p.position.set(Math.sin(i * 1.7) * 40 * k, 150 + k * 320, Math.cos(i * 2.3) * 25 * k); p.scale.setScalar(40 + k * 200); p.material.color.set(k < 0.25 ? "#ff7a3a" : "#3a3440"); p.material.opacity = 0.9 * (1 - k * 0.5); });
      skyU.glow.value.set("#ff4a10"); skyU.gdir.value.copy(v3(-0.08, 0.2, -1).normalize());
      title = ["9:09 P. M."]; titleA = clamp(t * 6) * clamp((1 - t) * 6);
      camPos.copy(lv(v3(o.x, 30, 40), v3(o.x - 10, 60, -40), ss(t))); look.set(o.x - 40, 160, -520); fov = lerp(30, 24, ss(t));
      flash = (f % 41 < 3) ? 0.3 : 0;
      break;
    }
    case "tormenta": {
      sets.town.visible = true; rain.visible = true; light = "night"; const o = T("town");
      stepRain(rain, sec, v3(o.x + 9, 0, 24));
      const dark = t > 0.55;
      houseWins.forEach((w, i) => { w.material.emissive.set(dark ? "#000000" : "#ffc46b"); });
      flash = (t > 0.5 && t < 0.56) ? 1 : (Math.abs(t - 0.2) < 0.02 ? 0.6 : 0);
      if (t < 0.5) { camPos.copy(lv(v3(o.x + 12, 5, 34), v3(o.x + 6, 3, 28), ss(t * 2))); look.set(o.x, 2, 12); }
      else { sets.room.visible = true; rain.visible = false; houseWins.forEach((w) => w.material.emissive.set("#000000")); const r = T("room"); sets.town.visible = false; light = "roomNight"; winPane.material.color.set(flash > 0.2 ? "#e6ecff" : "#141b2e"); lampBulb.material.emissive.set(dark ? "#000000" : "#ffcf7a"); roomRadio.userData.dial.material.emissive.set("#000000"); tvScreen.material.color.set("#111111");
        show(andres, r.x + 0.45, 0, -0.9, { mode: "stand", expr: "shock", facing: 1, blink: 0, look: 0.6 }, 1, flash > 0.2 ? "#ffffff" : "#56608a"); andres.face(camera);
        camPos.copy(lv(v3(r.x + 0.8, 1.6, 2.6), v3(r.x + 0.8, 1.5, 1.7), ss((t - 0.5) * 2))); look.set(r.x + 0.75, 1.4, -1.2); }
      fov = 42;
      break;
    }
    case "como": case "glaciar": case "lahar": case "crece": {
      sets.dio.visible = true; light = "lab"; const o = T("dio");
      let prog = 0, width = 3, melt = 0;
      if (s.id === "como") { camPos.copy(lv(v3(o.x + 25, 30, 290), v3(o.x + 70, 130, 340), ss(t))); look.copy(lv(v3(o.x + 5, 25, 120), v3(o.x, 30, -150), ss(t))); fov = 45; title = ["48 KM"]; titleA = clamp((t - 0.3) * 5) * clamp((1 - t) * 6); }
      if (s.id === "glaciar") { melt = ss(t); camPos.copy(lv(v3(o.x + 110, 120, -60), v3(o.x + 80, 95, -110), ss(t))); look.set(o.x, 45, -200); fov = 40; dioCrater.material.opacity = 1; prog = 0.05 * ss((t - 0.6) * 2.5); title = ["AGUA + CENIZA + ROCA"]; titleA = clamp((t - 0.7) * 8); }
      if (s.id === "lahar") { melt = 1; prog = lerp(0.05, 0.6, ss(t)); width = lerp(3, 5, t); const p = pathC.getPointAt(Math.max(0.02, prog)); camPos.set(o.x + p.x + 45, hAt(p.x, p.z) + 38, p.z + 55); look.set(o.x + p.x, hAt(p.x, p.z), p.z - 10); fov = 42; title = ["LAHAR", "+50 KM/H"]; titleA = clamp(t * 6) * clamp((0.7 - t) * 6); }
      if (s.id === "crece") { melt = 1; prog = lerp(0.6, 1.0, ss(t)); width = lerp(5, 11, ss(t)); camPos.copy(lv(v3(o.x + 50, 45, 290), v3(o.x + 40, 70, 300), ss(t))); look.copy(lv(v3(o.x, 5, 120), v3(o.x + 8, 0, 200), ss(t))); fov = 44; }
      dioCrater.material.opacity = s.id === "como" ? 0 : 1;
      glacier.scale.set(1 - melt * 0.75, 0.55 * (1 - melt * 0.8), 1 - melt * 0.75); glacier.visible = melt < 0.98;
      streams.forEach((m, i) => (m.material.opacity = clamp(melt * 3 - i * 0.15) * (prog > 0.3 ? 0.4 : 1)));
      updateLahar(prog, width); lahU.time.value = sec;
      rocks.forEach((r, i) => { const tt = prog - r.userData.o * 0.12; if (tt <= 0.02) { r.position.y = -50; return; } const p = pathC.getPointAt(clamp(tt)); r.position.set(p.x + Math.sin(i * 3) * width * 0.4, hAt(p.x, p.z) + 1.4, p.z); r.rotation.set(sec * 2 + i, sec * 1.3, 0); });
      break;
    }
    case "rugido": {
      sets.town.visible = true; rain.visible = true; light = "night"; const o = T("town"); stepRain(rain, sec, v3(o.x, 0, 12));
      houseWins.forEach((w) => w.material.emissive.set("#000000"));
      title = ["11:30 P. M."]; titleA = clamp(t * 6) * clamp((0.5 - t) * 6);
      folk.slice(0, 3).forEach((c, i) => { show(c, o.x - 1.4 + i * 1.4, 0, 16 - (i % 2) * 0.6, { mode: "stand", expr: i === 1 ? "smile" : "neutral", facing: i === 0 ? 1 : -1, blink: blinkAt(f, 40 + i), headTilt: i === 1 ? 6 : 0, wave: i === 1 ? 0.2 : undefined }, 1, "#7d88b8"); c.face(camera); });
      flash = (f % 53 < 2) ? 0.5 : 0;
      camPos.copy(lv(v3(o.x, 1.7, 22.5), v3(o.x, 1.7, 21), ss(t))).add(v3(Math.sin(f * 1.7) * 0.03 * t, Math.sin(f * 2.3) * 0.03 * t, 0)); look.set(o.x, 1.4, 15); fov = 44;
      break;
    }
    case "corre": {
      sets.town.visible = true; rain.visible = true; light = "night"; const o = T("town");
      const z = lerp(20, 2, t), x = o.x + lerp(14, 21, t), ph = (sec * 2.2) % 1;
      stepRain(rain, sec, v3(x, 0, z));
      houseWins.forEach((w) => w.material.emissive.set("#000000"));
      show(andres, x, 0, z, { mode: "march", phase: ph, expr: "nervous", facing: 0, blink: 0 }, 1, flash > 0.3 ? "#ffffff" : "#8a95c8");
      show(sofia, x - 0.85, 0, z + 0.3, { mode: "march", phase: (ph + 0.25) % 1, expr: "shock", facing: 0, blink: 0, lift: 50 }, 0.95, flash > 0.3 ? "#ffffff" : "#8a95c8");
      andres.face(camera); sofia.face(camera);
      flash = (f % 47 < 2) ? 0.6 : 0;
      camPos.set(x + 0.5, 1.6 + Math.sin(f * 0.9) * 0.05, z - 4.5); look.set(x - 0.3, 1.2, z); fov = 44;
      break;
    }
    case "amanecer": case "cifras": {
      sets.hill.visible = true; light = "dawn"; const o = T("hill");
      skyU.glow.value.set("#ff9a5a"); skyU.gdir.value.copy(v3(0.4, 0.08, -1).normalize());
      show(andres, o.x - 0.1, 2.42, 19.6, { mode: "stand", expr: "pained", facing: 0, blink: blinkAt(f, 3) }, 1);
      show(sofia, o.x - 0.95, 2.42, 19.7, { mode: "stand", expr: "pained", facing: 0, blink: blinkAt(f, 5) }, 0.95);
      andres.face(camera); sofia.face(camera);
      if (s.id === "amanecer") { camPos.copy(lv(v3(o.x - 0.5, 3.6, 25.5), v3(o.x - 0.5, 3.9, 24.2), ss(t))); look.set(o.x - 0.5, 3.0, -40); fov = 40; }
      else { camPos.copy(lv(v3(o.x - 0.5, 3.9, 24.2), v3(o.x + 3, 12, 34), ss(t))); look.copy(lv(v3(o.x - 0.5, 3.0, -40), v3(o.x - 2, -2, -100), ss(t))); fov = 44; title = ["29.000 HABITANTES", "MÁS DE 20.000 MURIERON"]; titleA = clamp((t - 0.15) * 6) * clamp((1 - t) * 6); }
      break;
    }
    case "mapa": {
      sets.paper.visible = true; light = "paper"; const o = T("paper");
      const red = ss((t - 0.35) * 3); drawMap(red, false);
      camPos.copy(lv(v3(o.x + 0.2, 4.2, 1.6), v3(o.x + 0.3, 2.4, 0.6), ss(t))); look.set(o.x + 0.25, 0, 0.1); fov = 40;
      break;
    }
    case "periodico": {
      sets.paper.visible = true; light = "paper"; const o = T("paper");
      drawMap(0, true);
      camPos.copy(lv(v3(o.x, 4.4, 1.0), v3(o.x + 0.2, 2.6, 0.5), ss(t))); look.set(o.x + 0.15, 0, 0.1); fov = 40;
      break;
    }
  }
  if (!["erupcion"].includes(s.id)) skyU.glow.value.set(["amanecer", "cifras"].includes(s.id) ? "#ff9a5a" : "#000000");
  if (s.id !== "erupcion") crater.material.opacity = 0;
  if (s.id !== "tormenta") { lampBulb.material.emissive.set("#ffcf7a"); tvScreen.material.color.set("#9fc6e8"); }
  applyLight(light, flash);
  if (light === "room") { hemi.intensity = 1.25; }
  // flash on time-jump cuts (6 frames)
  if (["erupcion", "como", "rugido", "amanecer", "mapa", "end"].includes(s.id)) flashQ.material.opacity = Math.max(flashQ.material.opacity, clamp(1 - (f - s.a) / 6) * 0.9);
  camera.position.copy(camPos); camera.lookAt(look); camera.fov = fov; camera.updateProjectionMatrix();
  sun.target.position.copy(look); sun.position.copy(look).add(v3(30, 60, 20));
  cast.forEach((c) => c.root.visible && c.face(camera));
  if (title) setTitle(title, titleA, 560); else titleQ.material.opacity = 0;
  renderer.autoClear = true; renderer.render(scene, camera);
  renderer.autoClear = false; renderer.render(ovScene, ovCam);
}
window.renderFrame = renderFrame; window.TOTAL = TOTAL; window.ready = true;
