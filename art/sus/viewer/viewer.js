/* global document, window, atob, ResizeObserver */
'use strict';
const statusLabel = document.getElementById('status');
async function start() {
  const T = window.SusRenderer;
  const canvas = document.querySelector('canvas');
  const shadow = document.getElementById('floor');
  const renderer = new T.WebGLRenderer({ canvas, antialias: true, alpha: true });
  const scene = new T.Scene();
  const camera = new T.PerspectiveCamera(20, 1, .01, 40);
  const orbit = new T.OrbitControls(camera, canvas);
  orbit.enablePan = false;
  orbit.minPolarAngle = Math.PI * .025;
  orbit.maxPolarAngle = Math.PI * .73;
  orbit.rotateSpeed = .72;
  orbit.zoomSpeed = .82;
  scene.add(new T.HemisphereLight(0xfffcf8, 0xe7dcd4, 1.86));
  function light(rgb, intensity, x, y, z) {
    const source = new T.DirectionalLight(rgb, intensity);
    source.position.set(x,y,z);
    scene.add(source);
  }
  light(0xfff8ee, 1.65, -4, 5, 5);
  light(0xf4f8ff, 2.2, 3, 3, -4);
  light(0xe4efff, .39, 3, 1, 4);
  let frame = 'portrait';
  let suit = 'army';
  const loader = new T.GLTFLoader();
  const avatars = {};
  async function load(key) {
    const element = document.getElementById(key);
    const bytes = Uint8Array.from(atob(element.textContent.trim()), c => c.charCodeAt(0));
    const { scene: model } = await loader.parseAsync(bytes.buffer, '');
    avatars[key] = model;
    model.visible = key === suit;
    scene.add(model);
    element.remove();
    render();
  }
  function render() {
    renderer.render(scene,camera);
    shadow.hidden = frame !== 'full' || orbit.getPolarAngle() > Math.PI * .52;
    if (!shadow.hidden) {
      const foot = new T.Vector3(0, 0, 0).project(camera);
      const width = canvas.clientHeight * 2.5 / orbit.getDistance();
      shadow.style.cssText = 'left:50%;top:' + (1-foot.y)*50 + '%;width:' + width + 'px;height:' + width*.13 + 'px';
    }
  }
  function fit() {
    const w = canvas.clientWidth, h = canvas.clientHeight;
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setSize(w, h, false);
    camera.aspect = w/h;
    camera.updateProjectionMatrix();
    const narrow = w < 660 || (w < h * 1.05);
    const top = narrow ? 116 : 16;
    const bottom = (w < 820 || h > w) ? 80 : 24;
    const visible = Math.max(.40, Math.min(1, (h-top-bottom)/h));
    const height = frame === 'portrait'
      ? Math.max((suit === 'civil' ? .405 : .385) / visible, .29 / camera.aspect)
      : Math.max(2.04 / visible, 1.08 / camera.aspect);
    const active = document.querySelector('[data-suit][aria-pressed="true"]');
    const center = frame === 'portrait' ? Number(active.dataset.center || 1.675) : .93;
    const distance = height / (2 * Math.tan(camera.fov * Math.PI / 360));
    orbit.target.set(0, center + height * (top-bottom) / (2*h), 0);
    camera.position.copy(orbit.target);
    camera.position.z = distance;
    orbit.minDistance = frame === 'portrait' ? .52 : 1.5;
    orbit.maxDistance = Math.max(9, distance * 1.5);
    orbit.update();
    render();
  }
  orbit.addEventListener('change', render);
  function zoom(factor) {
    camera.position.sub(orbit.target).multiplyScalar(factor).add(orbit.target);
    orbit.update();
  }
  function select(kind, handler) {
    const buttons = document.querySelectorAll('[data-' + kind + ']');
    for (const button of buttons) {
      button.onclick = () => {
        for (const b of buttons) b.setAttribute('aria-pressed',String(b === button));
        handler(button.dataset[kind]);
      };
    }
  }
  select('view', value => { frame = value; fit(); });
  select('suit', value => {
    suit = value;
    for (const [key, obj] of Object.entries(avatars)) obj.visible = key === suit;
    const active = document.querySelector('[data-suit][aria-pressed="true"]');
    if (active.dataset.bio) {
      document.querySelector('.bio').textContent = active.dataset.bio;
      fit();
    } else render();
  });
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
  fit();
  new ResizeObserver(fit).observe(canvas);
  await Promise.all(['army','civil'].map(load));
  statusLabel.hidden = true;
}
start().catch(err => {
  statusLabel.textContent = 'Не удалось открыть 3D-модель. Проверьте поддержку WebGL 2 в браузере.';
  window.console.error(err);
});
