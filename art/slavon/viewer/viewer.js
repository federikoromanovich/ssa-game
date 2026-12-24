/* global document, window, atob, ResizeObserver, URLSearchParams */
'use strict';
const statusLabel = document.getElementById('status');
const presets = {
  full:     { target:[0, .75, 0],   height:1.665, width:.77, yaw:-19 },
  portrait: { target:[0, 1.368, 0], height:.337, width:.286, yaw:0 },
  tattoo:   { target:[-.20,.79,.03],height:.559,  width:.28, yaw:-82 },
  compare:  { target:[0, .92, 0],   height:2,    width:1.43,yaw:0 }
};
const params = new URLSearchParams(window.location.search);
const clean = params.get('clean') === '1';
const radians = Math.PI / 180;
const stage = document.querySelector('main');
stage.classList.toggle('clean',clean);

async function start() {
  const T = window.SusRenderer;
  const canvas = document.querySelector('canvas');
  const renderer = new T.WebGLRenderer({ canvas, antialias: true, alpha: true });
  const scene = new T.Scene();
  const camera = new T.PerspectiveCamera(20, 1, .01, 50);
  const orbit = new T.OrbitControls(camera, canvas);
  orbit.enablePan = false;
  orbit.rotateSpeed = .72;
  orbit.zoomSpeed = .82;
  scene.add(new T.HemisphereLight(0xfffdfa, 0xede9e5, 1.98));
  function light(rgb, intensity, x, y, z) {
    const source = new T.DirectionalLight(rgb, intensity);
    source.position.set(x,y,z);
    scene.add(source);
  }
  light(0xfff9f2, 1.32, -4, 5, 6);
  light(0xf4f8ff, 1.51, 3, 3, -4);
  light(0xeaf0ff, .56, 4, 1, 5);
  const loader = new T.GLTFLoader();
  const actors = [];
  let frame = 'full';
  async function load(key, height, side) {
    const element = document.getElementById(key);
    const raw = atob(element.textContent.trim());
    const bytes = new Uint8Array(raw.length);
    for (let i=0; i<raw.length; i++) bytes[i] = raw.charCodeAt(i);
    element.remove();
    const { scene: model } = await loader.parseAsync(bytes.buffer, '');
    actors.push({model, height, side, floor:document.getElementById('floor-'+key),
      tag:document.getElementById('tag-'+key)});
    scene.add(model);
  }
  function place(element, point) {
    point.project(camera);
    element.style.left = (1+point.x)*50+'%';
    element.style.top = (1-point.y)*50+'%';
  }
  function render() {
    // Separate the two origins along camera-right, so both feet stay on the
    // same baseline at equal depth even as the comparison rotates.
    const compare = frame === 'compare';
    const a = orbit.getAzimuthalAngle();
    for (const {model, side} of actors) {
      const dx = compare ? side*.345 : 0;
      model.position.set(dx*Math.cos(a),0,-dx*Math.sin(a));
      model.visible = compare || side<0;
    }
    renderer.render(scene,camera);
    for (const {model, floor, tag, height} of actors) {
      tag.hidden = clean || !compare;
      if (!tag.hidden) place(tag,model.position.clone().add(new T.Vector3(0,height,0)));
      floor.hidden = !compare && (frame !== 'full' || !model.visible || orbit.getPolarAngle()>Math.PI*.52);
      if (!floor.hidden) {
        place(floor,model.position.clone());
        const width = canvas.clientHeight*1.95 / orbit.getDistance();
        floor.style.width = width+'px';
        floor.style.height = width*.13+'px';
      }
    }
  }
  function fit() {
    const w=canvas.clientWidth, h=canvas.clientHeight;
    if (!w || !h) return;
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setSize(w,h,false);
    const compare = frame === 'compare';
    const preset = presets[frame];
    camera.fov = frame === 'portrait' ? 13 : 20;
    const card = document.querySelector('.card').getBoundingClientRect();
    const cameraPad = document.querySelector('.camera').getBoundingClientRect();
    const gap = Math.min(w/2-card.right,cameraPad.left-w/2);
    const needsRoom = gap < h * (compare ? .35 : frame==='full' ? .16 : .26);
    const top = clean ? 0 : (needsRoom ? card.bottom+6 : 10) + (compare ? 32 : 0);
    const bottom = clean ? 0 : h-document.querySelector('footer').getBoundingClientRect().top+4;
    const height = Math.max(preset.height*h/Math.max(h*.34,h-top-bottom), preset.width*h/w);
    // Offset the projection so the camera still orbits about the actual focus.
    camera.setViewOffset(w,h,0,(bottom-top)/2,w,h);
    const param = (name,fallback) => {
      const n = Number(params.get(name));
      return clean && params.has(name) && Number.isFinite(n) ? n : fallback;
    };
    const [x,y,z] = preset.target;
    orbit.target.set(param('x',x),param('y',y),param('z',z));
    const yaw = radians*param('yaw',preset.yaw);
    const pitch = compare ? 0 : radians*param('pitch',0);
    const d = height/(2*Math.tan(camera.fov*radians/2));
    const radius = d / Math.max(.25,param('zoom',1));
    camera.position.set(Math.sin(yaw)*Math.cos(pitch),Math.sin(pitch),
      Math.cos(yaw)*Math.cos(pitch)).multiplyScalar(radius).add(orbit.target);
    orbit.minPolarAngle = compare ? Math.PI/2 : .08;
    orbit.maxPolarAngle = compare ? Math.PI/2 : Math.PI*.73;
    orbit.minDistance = frame==='portrait' ? .43 : .48;
    orbit.enablePan = !compare;
    orbit.maxDistance = Math.max(10, d*4);
    orbit.update();
    render();
  }
  orbit.addEventListener('change', render);
  function zoom(factor) {
    camera.position.sub(orbit.target).multiplyScalar(factor).add(orbit.target);
    orbit.update();
  }
  const buttons = document.querySelectorAll('[data-view]');
  function select(value) {
    frame = value;
    for (const b of buttons) b.setAttribute('aria-pressed',String(b.dataset.view===value));
    document.querySelector('.bio').textContent = ({
      full:'150 см  ·  42 кг', portrait:'150 см  ·  42 кг',
      tattoo:'Правая рука', compare:'На 34 см ниже Суса'
    })[frame];
    fit();
  }
  for (const button of buttons) button.onclick=()=>select(button.dataset.view);
  document.getElementById('minus').onclick = () => zoom(1.2);
  document.getElementById('plus').onclick = () => zoom(1/1.2);
  document.getElementById('reset').onclick = fit;
  canvas.addEventListener('keydown', e => {
    if (e.key === 'Home') fit();
    else if (['=', '+', '-'].includes(e.key)) zoom(e.key === '-' ? 1.15 : 1/1.15);
    else if (e.key.startsWith('Arrow')) {
      const offset = camera.position.clone().sub(orbit.target);
      const angle = {ArrowLeft:.15,ArrowRight:-.15,ArrowUp:.08,ArrowDown:-.08}[e.key];
      const axis = e.key === 'ArrowLeft' || e.key === 'ArrowRight'
        ? new T.Vector3(0,1,0) : new T.Vector3(-1,0,0).applyQuaternion(camera.quaternion);
      camera.position.copy(offset.applyAxisAngle(axis,angle)).add(orbit.target);
      orbit.update();
    } else return;
    e.preventDefault();
  });
  const initial = params.get('view');
  select(Object.hasOwn(presets,initial) ? initial : 'portrait');
  new ResizeObserver(fit).observe(canvas);
  await Promise.all([load('slavon',1.50,-1),load('sus',1.84,1)]);
  render();
  statusLabel.hidden = true;
}
start().catch(err => {
  statusLabel.textContent = 'Не удалось открыть модели. Проверьте поддержку WebGL 2 в браузере.';
  window.console.error(err);
});
