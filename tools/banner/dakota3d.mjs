// Renders the Dakota 1877 mine carts and meeples for the banner, from Eric's own 3D model
// (Prints/minecart 3p.obj in the MINE TOWNS folder) and his meeple outline (Symbols/meeple.svg),
// with Three.js in headless Chromium. Each piece is a transparent PNG with its own soft shadow,
// lit from the top left like the rest of the spread.
//
//   node tools/banner/dakota3d.mjs            (called by dakota_assets.py)
//
// Needs Playwright and three (npm i playwright three, in this repo or a folder above it).
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const HERE = path.dirname(fileURLToPath(import.meta.url));
const OUT = path.join(HERE, 'out', 'dakota');
const SRC = process.env.MINE_TOWNS || 'G:/My Drive/Boardgame Design/MINE TOWNS';
const THREE = path.dirname(path.dirname(require.resolve('three')));   // .../node_modules/three
fs.mkdirSync(OUT, { recursive: true });

// Wooden meeple colours, as in Eric's photos and pitch renders
const C = { red: '#b3261e', yellow: '#e9b913', blue: '#1f57a8', green: '#2f7d32', white: '#ece6d6', black: '#2a2622', orange: '#d8661a', purple: '#6b3b8f' };

// Each job: a file name and what goes in the scene. Meeples: colour, position (mm, cart
// coordinates: the cart is centred on 0,0 with its floor at z=0), and rotation (degrees, x y z).
// The cart inside: floor at z=10.6, 19.4 mm between the side walls, 30 mm between the end walls
// at the floor. A meeple is 16 x 17 mm and 10 mm thick, so three stand in a row along the cart.
const FLOOR = 10.6;
const row = (cols) => cols.map((c, i) => ({ c, p: [0, (i - (cols.length - 1) / 2) * 10.1, FLOOR], r: [0, 0, [3, -4, 2][i]] }));
const JOBS = [
  { name: 'cart-a', cart: true, yaw: 62, meeples: row([C.green, C.white, C.red]) },
  { name: 'cart-b', cart: true, yaw: -64, meeples: row([C.yellow, C.blue, C.black]) },
  ...Object.entries(C).map(([k, c]) => ({ name: `meeple-${k}`, meeples: [{ c, p: [0, 0, 0], r: [0, 0, 0] }], yaw: 18 })),
];

const server = http.createServer((req, res) => {
  const u = decodeURIComponent(req.url.split('?')[0]);
  let file;
  if (u.startsWith('/three/')) file = path.join(THREE, u.slice(7));
  else if (u === '/cart.obj') file = path.join(SRC, 'Prints', 'minecart 3p.obj');
  else if (u === '/meeple.svg') file = path.join(SRC, 'Symbols', 'meeple.svg');
  else if (u === '/') { res.setHeader('content-type', 'text/html'); return res.end(PAGE); }
  if (!file || !fs.existsSync(file)) { res.statusCode = 404; return res.end(); }
  res.setHeader('content-type', file.endsWith('.js') ? 'text/javascript' : 'text/plain');
  fs.createReadStream(file).pipe(res);
});

const PAGE = `<!doctype html><html><body style="margin:0">
<script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/addons/":"/three/examples/jsm/"}}</script>
<script type="module">
import * as THREE from 'three';
import { OBJLoader } from 'three/addons/loaders/OBJLoader.js';
import { SVGLoader } from 'three/addons/loaders/SVGLoader.js';
import { mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';
const S = 2400;
const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
renderer.setSize(S, S); renderer.setClearColor(0, 0);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.VSMShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
document.body.appendChild(renderer.domElement);

// the cart, centred, floor at z=0
const obj = await new OBJLoader().loadAsync('/cart.obj');
let cartGeo = obj.children[0].geometry;
cartGeo.rotateY(-Math.PI / 2);                      // the model's +x is up
cartGeo.deleteAttribute('normal'); cartGeo = mergeVertices(cartGeo, 1e-3); cartGeo.computeVertexNormals();
cartGeo.computeBoundingBox(); const bb = cartGeo.boundingBox;
cartGeo.translate(-(bb.min.x + bb.max.x) / 2, -(bb.min.y + bb.max.y) / 2, -bb.min.z);
const cartMat = new THREE.MeshStandardMaterial({ color: 0x9c9c98, roughness: 0.62, metalness: 0.05 });

// the meeple: Eric's outline, extruded with a soft bevel; 16 mm tall, 10 mm thick
const svg = new SVGLoader().parse(await (await fetch('/meeple.svg')).text());
const shapes = svg.paths.filter(p => p.color.getHex() === 0).flatMap(p => p.toShapes(true));
const mGeo = new THREE.ExtrudeGeometry(shapes, { depth: 196, bevelEnabled: true, bevelThickness: 26, bevelSize: 14, bevelSegments: 6, curveSegments: 24 });
mGeo.computeBoundingBox(); const mb = mGeo.boundingBox;
mGeo.translate(-(mb.min.x + mb.max.x) / 2, -mb.max.y, -(mb.min.z + mb.max.z) / 2);   // feet at y=0
const k = 16 / (mb.max.y - mb.min.y); mGeo.scale(k, k, k);
mGeo.rotateX(-Math.PI / 2);                                                            // stand up along z (svg y runs down)
mGeo.computeVertexNormals();

window.renderJob = (job) => {
  const scene = new THREE.Scene();
  scene.add(new THREE.HemisphereLight(0xfff6e8, 0x6b5a44, 1.15));
  const sun = new THREE.DirectionalLight(0xfff2dc, 2.6);
  sun.position.set(-45, 38, 190); sun.castShadow = true;
  sun.shadow.mapSize.set(4096, 4096); sun.shadow.radius = 28; sun.shadow.blurSamples = 25; sun.shadow.bias = -0.0005;
  Object.assign(sun.shadow.camera, { left: -60, right: 60, top: 60, bottom: -60, near: 1, far: 400 });
  scene.add(sun);
  const fill = new THREE.DirectionalLight(0xfff4e6, 1.1); fill.position.set(20, -120, 70); scene.add(fill);   // soft light on the faces towards the camera
  const g = new THREE.Group(); scene.add(g);
  if (job.cart) { const m = new THREE.Mesh(cartGeo, cartMat); m.castShadow = m.receiveShadow = true; g.add(m); }
  for (const e of job.meeples) {
    const m = new THREE.Mesh(mGeo, new THREE.MeshStandardMaterial({ color: e.c, roughness: 0.55 }));
    m.position.set(...e.p); m.rotation.set(...e.r.map(d => d * Math.PI / 180), 'XYZ');
    m.castShadow = m.receiveShadow = true; g.add(m);
  }
  g.rotation.z = (job.yaw || 0) * Math.PI / 180;
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), new THREE.ShadowMaterial({ opacity: 0.26 }));
  ground.receiveShadow = true; scene.add(ground);
  // a long lens from the front and above, as for a photograph of a table
  const cam = new THREE.PerspectiveCamera(12, 1, 10, 2000);
  const r = job.cart ? 420 : 230, el = 52 * Math.PI / 180;
  cam.up.set(0, 0, 1); cam.position.set(0, -r * Math.cos(el), r * Math.sin(el)); cam.lookAt(0, 0, job.cart ? 10 : 7);
  renderer.render(scene, cam);
  return renderer.domElement.toDataURL('image/png');
};
window.ready = true;
</script></body></html>`;

await new Promise(r => server.listen(0, r));
const port = server.address().port;
const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await browser.newPage();
page.on('console', m => console.log('page:', m.text()));
page.on('pageerror', e => console.log('page error:', e.message));
await page.goto(`http://localhost:${port}/`);
await page.waitForFunction(() => window.ready, null, { timeout: 300000 });
const only = process.argv.slice(2);
for (const job of JOBS) {
  if (only.length && !only.includes(job.name)) continue;
  const url = await page.evaluate(j => window.renderJob(j), job);
  fs.writeFileSync(path.join(OUT, job.name + '.png'), Buffer.from(url.split(',')[1], 'base64'));
  console.log('rendered', job.name);
}
await browser.close();
server.close();
