import * as THREE from 'three';
import { OrbitControls } from './vendor/OrbitControls.js';
import { STLLoader } from './vendor/STLLoader.js';
import { RoomEnvironment } from './vendor/RoomEnvironment.js';

const $ = (id) => document.getElementById(id);
const stage = $('stage');
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const dark = matchMedia('(prefers-color-scheme: dark)');
const SECONDS_PER_STEP = 1.8;

const fail = (message) => {
  $('count').textContent = 'The 3D view could not start';
  $('text').textContent = message;
};

let renderer;
try {
  renderer = new THREE.WebGLRenderer({ antialias: true });
} catch (error) {
  fail('This browser has 3D graphics (WebGL) turned off. Try another browser or device.');
  throw error;
}
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.shadowMap.enabled = true;
stage.append(renderer.domElement);

const scene = new THREE.Scene();
const room = new THREE.PMREMGenerator(renderer);
scene.environment = room.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.75;
const camera = new THREE.PerspectiveCamera(32, 1, 10, 12000);
camera.up.set(0, 0, 1);
const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.minDistance = 120;
controls.maxDistance = 6000;
controls.autoRotateSpeed = 1.6;

const paint = () => {
  scene.background = new THREE.Color(getComputedStyle(document.documentElement).getPropertyValue('--bg').trim());
};
paint();
dark.addEventListener('change', paint);

const smooth = (t) => t * t * (3 - 2 * t);
const parts = [];
let data;
let progress = 0; // 0 is fully apart, steps.length is assembled
let goal = null;
let flight = null;

/* The model */

async function load() {
  const response = await fetch('models/scene.json');
  if (!response.ok) throw new Error(`scene.json: ${response.status}`);
  data = await response.json();
  const loader = new STLLoader();
  const names = [...new Set(data.items.map((item) => item.mesh))];
  const shapes = Object.fromEntries(await Promise.all(names.map(async (name) => {
    const geometry = await loader.loadAsync(`models/${name}.stl`);
    return [name, { geometry, edges: new THREE.EdgesGeometry(geometry, 28) }];
  })));

  for (const item of data.items) {
    const { geometry, edges } = shapes[item.mesh];
    const metal = item.group === 'rack' || item.group === 'rail' || /screw|nut|washer/.test(item.mesh);
    const material = new THREE.MeshStandardMaterial({ color: item.color, roughness: metal ? 0.42 : 0.62, metalness: metal ? 0.55 : 0.05, flatShading: true });
    const mesh = new THREE.Mesh(geometry, material);
    mesh.castShadow = mesh.receiveShadow = true;
    mesh.add(new THREE.LineSegments(edges, new THREE.LineBasicMaterial({ color: 0x14171a, transparent: true, opacity: 0.35 })));
    if (item.mirror) mesh.scale.set(...item.mirror);
    mesh.position.set(...item.at);
    mesh.userData = item;
    scene.add(mesh);
    if (item.path) {
      parts.push({
        mesh, item,
        home: new THREE.Vector3(...item.at),
        path: item.path.map((p) => new THREE.Vector3(...p)),
      });
    }
  }

  const sun = new THREE.DirectionalLight(0xffffff, 2.2);
  sun.position.set(-900, -1500, 1700);
  sun.target.position.set(...data.focus);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  sun.shadow.bias = -0.0006;
  sun.shadow.normalBias = 1.5;
  Object.assign(sun.shadow.camera, { left: -900, right: 900, top: 900, bottom: -900, near: 200, far: 4500 });
  scene.add(sun, sun.target);
}

/* Assembly */

function place(value) {
  progress = Math.min(Math.max(value, 0), data.steps.length);
  for (const { mesh, item, home, path } of parts) {
    const t = Math.min(Math.max(progress - item.step, 0), 1);
    const along = smooth(t) * (path.length - 1);
    const leg = Math.min(Math.floor(along), path.length - 2);
    mesh.position.copy(path[leg]).lerp(path[leg + 1], along - leg).add(home);
    if (item.turns) mesh.rotation.y = -(1 - Math.min(Math.max(along - 1, 0), 1)) * item.turns * 2 * Math.PI;
  }
  $('scrub').value = progress / data.steps.length;
  caption();
}

function caption() {
  const last = data.steps.length;
  const done = progress > last - 0.001;
  const apart = progress < 0.001;
  let count = 'Assembled';
  let title = 'The PDU on its rear rail';
  let text = 'Two brackets hold it top and bottom, with four M6 screws and wide washers into standard rack holes.';
  if (apart) {
    count = 'Taken apart';
    title = 'Everything in the kit';
    text = 'Two mirrored brackets, each folded from one piece of 2 mm steel, with four screws, washers and cage nuts. The PDU needs no drilling.';
  } else if (!done) {
    const step = Math.ceil(progress - 0.001);
    count = `Step ${step} of ${last}`;
    ({ title, text } = data.steps[step - 1]);
  }
  for (const [id, value] of Object.entries({ count, title, text })) {
    if ($(id).textContent !== value) $(id).textContent = value;
  }
  const label = goal !== null ? 'Pause' : progress > 0.001 && !apart && !done ? 'Put together' : done ? 'Take apart' : 'Put together';
  if ($('play').textContent !== label) $('play').textContent = label;
  $('back').disabled = apart;
  $('next').disabled = done;
}

function go(target) {
  $('tag').hidden = true;
  goal = Math.min(Math.max(target, 0), data.steps.length);
  if (calm) {
    const end = goal;
    goal = null;
    place(end);
  } else caption();
}

/* Camera */

const VIEWS = {
  rack: () => ({ at: data.rack.centre, from: [0.62, -1, 0.28], size: [900, data.rack.height + 420] }),
  kit: () => ({ at: [data.focus[0], -60, data.focus[2] + 50], from: [0.55, -1, 0.22], size: [360, 1080] }),
  top: () => ({ at: [data.focus[0], -30, data.upperEnd + 15], from: [0.5, -1, 0.75], size: [200, 230] }),
  bottom: () => ({ at: [data.focus[0], -30, data.lowerEnd - 5], from: [0.5, -1, 0.35], size: [200, 230] }),
};

function freeArea() {
  const panel = $('panel').getBoundingClientRect();
  const bar = $('views').getBoundingClientRect();
  const narrow = innerWidth <= 760;
  return narrow
    ? { left: 0, top: bar.bottom, right: innerWidth, bottom: panel.top }
    : { left: panel.right, top: 64, right: innerWidth, bottom: innerHeight };
}

function frame(name, instant) {
  const view = VIEWS[name]();
  const area = freeArea();
  const [w, h] = view.size;
  const perPixel = Math.max(w / (area.right - area.left), h / (area.bottom - area.top)) * 1.08;
  const distance = (perPixel * innerHeight) / (2 * Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)));
  const at = new THREE.Vector3(...view.at);
  const eye = new THREE.Vector3(...view.from).normalize().multiplyScalar(distance).add(at);
  for (const button of $('views').children) button.setAttribute('aria-pressed', String(button.dataset.view === name));
  $('tag').hidden = true;
  if (instant || calm) {
    controls.target.copy(at);
    camera.position.copy(eye);
    flight = null;
  } else flight = { t: 0, fromAt: controls.target.clone(), fromEye: camera.position.clone(), at, eye };
}

function resize() {
  const area = freeArea();
  renderer.setSize(innerWidth, innerHeight);
  camera.aspect = innerWidth / innerHeight;
  // Centre the model in the space that the panel leaves free
  camera.setViewOffset(innerWidth, innerHeight, innerWidth / 2 - (area.left + area.right) / 2, innerHeight / 2 - (area.top + area.bottom) / 2, innerWidth, innerHeight);
  camera.updateProjectionMatrix();
}

/* Controls */

const show = (group, on) => scene.children.forEach((child) => {
  if (child.userData.group === group) child.visible = on;
});

function listen() {
  $('play').onclick = () => {
    if (goal !== null) { goal = null; caption(); return; }
    go(progress > data.steps.length - 0.001 ? 0 : data.steps.length);
  };
  $('next').onclick = () => go(Math.floor((goal ?? progress) + 0.001) + 1);
  $('back').onclick = () => go(Math.ceil((goal ?? progress) - 0.001) - 1);
  $('scrub').oninput = (event) => { goal = null; $('tag').hidden = true; place(event.target.value * data.steps.length); };
  $('show-rack').onchange = (event) => show('rack', event.target.checked);
  $('show-gear').onchange = (event) => show('gear', event.target.checked);
  $('spin').onchange = (event) => { controls.autoRotate = event.target.checked; };
  $('views').onclick = (event) => event.target.dataset.view && frame(event.target.dataset.view);
  controls.addEventListener('start', () => { flight = null; $('tag').hidden = true; });
  addEventListener('resize', resize);

  const ray = new THREE.Raycaster();
  let down = null;
  renderer.domElement.addEventListener('pointerdown', (event) => { down = event.isPrimary ? [event.clientX, event.clientY] : null; });
  renderer.domElement.addEventListener('pointerup', (event) => {
    if (!down || Math.hypot(event.clientX - down[0], event.clientY - down[1]) > 6) return;
    ray.setFromCamera(new THREE.Vector2((event.clientX / innerWidth) * 2 - 1, 1 - (event.clientY / innerHeight) * 2), camera);
    const hit = ray.intersectObjects(scene.children.filter((child) => child.isMesh && child.visible), false)[0];
    $('tag').hidden = !hit;
    if (!hit) return;
    $('tag').textContent = hit.object.userData.name;
    $('tag').style.left = `${Math.min(Math.max(event.clientX, 90), innerWidth - 90)}px`;
    $('tag').style.top = `${event.clientY}px`;
  });
}

const clock = new THREE.Timer();
function tick(now) {
  clock.update(now);
  const dt = Math.min(clock.getDelta(), 0.05);
  if (goal !== null) {
    const move = dt / SECONDS_PER_STEP;
    const left = goal - progress;
    if (Math.abs(left) <= move) {
      const end = goal;
      goal = null;
      place(end);
    } else place(progress + Math.sign(left) * move);
  }
  if (flight) {
    flight.t = Math.min(flight.t + dt / 0.9, 1);
    const k = smooth(flight.t);
    controls.target.lerpVectors(flight.fromAt, flight.at, k);
    camera.position.lerpVectors(flight.fromEye, flight.eye, k);
    if (flight.t === 1) flight = null;
  }
  controls.update(dt);
  renderer.render(scene, camera);
}

try {
  await load();
  place(data.steps.length);
  resize();
  frame('kit', true);
  listen();
  for (const id of ['scrub', 'play']) $(id).disabled = false;
  renderer.setAnimationLoop(tick);
  document.documentElement.dataset.ready = 'true';
} catch (error) {
  fail('The model files did not load. Refresh the page to try again. If you opened index.html straight from disk, run "python -m http.server -d docs" instead.');
  throw error;
}
