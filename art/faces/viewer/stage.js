/* global document, window, atob, URLSearchParams, ResizeObserver */
import { OrthographicCamera, Scene, Vector3, WebGLRenderer } from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { studio, markSkin, cornea, clay } from './light.js';

const one = selector => document.querySelector(selector);
const all = selector => [...document.querySelectorAll(selector)];
const query = new URLSearchParams(window.location.search);
const clean = query.has('clean');
const deg = Math.PI / 180;
const message = one('#message');
const canvas = one('canvas');
const presets = {front:0, three:40, side:90, full:0};
const panes = all('[data-actor]');
const inputs = all('[data-shape]');
const actors = new Map();
const loader = new GLTFLoader();
const controls = one('aside');
const settings = one('#settings');
const visible = {hair:true, frames:false};
let unpainted = query.get('mode') !== 'color';
let view = query.get('view') in presets ? query.get('view') : 'front';
let actor;
document.body.classList.toggle('clean',clean);

async function load(button) {
  const {actor:key, height} = button.dataset;
  const element = one('#'+key);
  const data = atob(element.textContent.trim());
  element.remove();
  const bytes = new Uint8Array(data.length);
  for (let i=0; i<data.length; ++i) bytes[i] = data.charCodeAt(i);
  const {scene:model} = await loader.parseAsync(bytes.buffer,'');
  const parts = [], shapes = new Set(), groups = new Set();
  model.updateMatrixWorld(true);
  model.traverse(obj => {
    if (!obj.isMesh) return;
    const name = obj.material.name;
    let group = '';
    for (let p = obj; p; p = p.parent) {
      if (/^Hair($|_)/.test(p.name) && !/^(Brows|Lashes)/.test(name)) group='hair';
      if (/^Frames($|_)/.test(p.name)) group='frames';
    }
    groups.add(group);
    obj.castShadow = obj.receiveShadow = !obj.material.transparent;
    if (/^Face($|[_.])/.test(name)) markSkin(obj.material);
    if (/^Cornea($|[_.])/.test(name)) cornea(obj.material);
    for (const shape of Object.keys(obj.morphTargetDictionary || {})) shapes.add(shape);
    parts.push({obj, material:obj.material, group});
  });
  const eyes = ['Eye_L','Eye_R'].map(key=>model.getObjectByName(key)).filter(Boolean);
  if(eyes.length===2) shapes.add('Gaze');
  const eyeY = eyes.reduce((sum, eye)=>sum + eye.getWorldPosition(new Vector3()).y,0)/2;
  // The civilian hair can rise above the character's measured height.
  let top = Number(height)/100;
  for (const {obj,group} of parts) {
    if (group!=='hair') continue;
    if (!obj.geometry.boundingBox) obj.geometry.computeBoundingBox();
    top = Math.max(top, obj.geometry.boundingBox.clone().applyMatrix4(obj.matrixWorld).max.y);
  }
  const center = eyeY > top-.22 ? eyeY : top-(key==='slavon' ? .11 : .115);
  const lens = Math.max(.255, (top-center)*2.44);
  actors.set(key,{model, parts, key, eyes, shapes, groups, top, center, lens});
}

async function start() {
  const renderer = new WebGLRenderer({canvas, powerPreference:'high-performance'});
  const scene = new Scene();
  const camera = new OrthographicCamera(-1,1,1,-1,.1,6);
  const render = studio(renderer,scene,camera);
  const orbit = new OrbitControls(camera,canvas);
  orbit.rotateSpeed=.56;
  orbit.zoomSpeed=.84;
  orbit.zoomToCursor=true;
  orbit.maxZoom=6;
  orbit.minZoom=.19;
  const light=one('#light');
  for (const control of [light,...inputs]) {
    control.setAttribute('aria-label',control.parentElement.querySelector('span').textContent);
    control.previousElementSibling.setAttribute('aria-hidden','true');
  }
  let scheduled=false;
  function paint() {
    scheduled=false;
    const yaw = -orbit.getAzimuthalAngle()/deg;
    const pitch = 90-orbit.getPolarAngle()/deg;
    one('#angle').textContent = Math.abs(Math.round(yaw))+'°';
    for (const b of all('[data-view]')) {
      const match = b.dataset.view === view && Math.abs(yaw-presets[view])<.1 && Math.abs(pitch)<.1;
      b.setAttribute('aria-pressed',String(match));
    }
    one('#lightVal').textContent=light.value+'°';
    render(unpainted,Number(light.value)*deg,view==='full');
  }
  function schedule() {
    if (!scheduled) {
      scheduled=true;
      window.requestAnimationFrame(paint);
    }
  }
  function morph() {
    for (const input of inputs) {
      input.parentElement.hidden = !actor.shapes.has(input.dataset.shape);
      if (input.dataset.shape === 'Gaze') {
        input.previousElementSibling.textContent=input.value+'°';
        for (const eye of actor.eyes) eye.rotation.y=Number(input.value)*deg;
        continue;
      }
      input.previousElementSibling.textContent=input.value+' %';
      for (const {obj} of actor.parts) {
        const index=obj.morphTargetDictionary?.[input.dataset.shape];
        if (index!==undefined) obj.morphTargetInfluences[index]=Number(input.value)/100;
      }
    }
    one('#pose').hidden = !inputs.some(el=>!el.parentElement.hidden);
    schedule();
  }
  function sync() {
    for (const {obj, material, group} of actor.parts) {
      obj.visible = !group || visible[group];
      obj.material = unpainted ? clay : material;
    }
    for (const button of panes) button.setAttribute('aria-pressed',String(button.dataset.actor===actor.key));
    for (const button of all('[data-clay]')) button.setAttribute('aria-pressed',String(button.dataset.clay===String(unpainted)));
    for (const b of all('.toggles button')) {
      b.hidden = !actor.groups.has(b.id);
      b.setAttribute('aria-pressed',String(visible[b.id]));
    }
    morph();
  }
  function fit() {
    const w=canvas.clientWidth, h=canvas.clientHeight;
    if (!w || !h) return;
    const scale=Math.min(window.devicePixelRatio || 1,2,Math.sqrt(3200000/(w*h)));
    if(renderer.getPixelRatio()!==scale) renderer.setPixelRatio(scale);
    if(canvas.width!==Math.floor(w*scale)||canvas.height!==Math.floor(h*scale)) renderer.setSize(w,h,false);
    const aspect=w/h, full=view==='full';
    const height=full ? actor.top*1.07 : actor.lens*(clean ? 1 : 1.08);
    camera.top=Math.max(height,(full ? .82 : actor.lens*.9)/aspect)/2;
    camera.bottom=-camera.top;
    camera.right=camera.top*aspect;
    camera.left=-camera.right;
    camera.updateProjectionMatrix();
    schedule();
  }
  function pose(yaw=presets[view], pitch=0) {
    const full = view==='full';
    orbit.target.set(0,full ? actor.top*.5 : actor.center-.009,full ? 0 : -.012);
    const a=-yaw*deg, b=pitch*deg;
    camera.position.set(Math.sin(a)*Math.cos(b),Math.sin(b),Math.cos(a)*Math.cos(b))
      .multiplyScalar(3).add(orbit.target);
    camera.zoom=1;
    orbit.update();
    fit();
  }
  function choose(key) {
    if (actor) scene.remove(actor.model);
    actor=actors.get(key) || actors.get(panes[0].dataset.actor);
    scene.add(actor.model);
    sync();
    pose();
  }
  function zoom(factor) {
    camera.zoom=Math.max(orbit.minZoom,Math.min(orbit.maxZoom,camera.zoom*factor));
    camera.updateProjectionMatrix();
    orbit.update();
    schedule();
  }
  function panel(open) {
    controls.classList.toggle('open',open);
    settings.setAttribute('aria-expanded',String(open));
    if (open) one('#light').focus();
  }
  await Promise.all(panes.map(load));
  for (const b of panes) b.onclick=()=>choose(b.dataset.actor);
  for (const b of all('[data-clay]')) b.onclick=()=>{
    unpainted=b.dataset.clay==='true';
    visible.frames=!unpainted;
    sync();
  };
  for (const b of all('[data-view]')) b.onclick=()=>{view=b.dataset.view;pose();};
  for (const b of all('.toggles button')) b.onclick=()=>{visible[b.id]=!visible[b.id];sync();};
  for (const el of inputs) {
    el.value=0;
    el.oninput=morph;
  }
  light.oninput=schedule;
  settings.onclick=()=>panel(!controls.classList.contains('open'));
  one('#neutral').onclick=()=>{for(const el of inputs) el.value=0; morph();};
  one('#plus').onclick=()=>zoom(1.23);
  one('#minus').onclick=()=>zoom(1/1.23);
  one('#reset').onclick=()=>{view='front'; pose();};
  window.addEventListener('keydown',e=>{
    if (e.key==='Escape' && controls.classList.contains('open')) {
      panel(false); settings.focus();
    }
  });
  canvas.onkeydown = e => {
    if (e.key==='Home') one('#reset').click();
    else if (['=', '+', '-'].includes(e.key)) zoom(e.key==='-' ? .8 : 1.25);
    else if (e.key==='ArrowLeft' || e.key==='ArrowRight') orbit.rotateLeft(e.key==='ArrowLeft' ? -.13 : .13);
    else if (e.key==='ArrowUp' || e.key==='ArrowDown') orbit.rotateUp(e.key==='ArrowUp' ? .1 : -.1);
    else return;
    e.preventDefault();
  };
  orbit.addEventListener('change',schedule);
  new ResizeObserver(()=>{fit();paint();}).observe(canvas);
  function inspect(options={}) {
    if (options.view in presets) view=options.view;
    if (options.mode) unpainted=options.mode==='clay';
    visible.frames = options.frames===undefined ? !unpainted : !!options.frames;
    visible.hair = options.hair!==false;
    if (options.light!==undefined) light.value=options.light;
    for (const el of inputs) el.value=options[el.dataset.shape] || 0;
    choose(options.actor);
    pose(options.yaw,options.pitch);
    if (options.zoom) zoom(options.zoom);
    paint();
    const active = new Set(actor.parts.filter(p=>p.obj.visible).map(p=>p.obj.material));
    const neutral = active.size===1 && active.has(clay)
      && !clay.vertexColors && !clay.map && !clay.normalMap && !clay.roughnessMap
      && !clay.aoMap && !clay.bumpMap && !clay.displacementMap;
    return {actor:actor.key,clay:unpainted,neutral,shapes:[...actor.shapes],materialCount:active.size};
  }
  if(clean) window.inspectFace=inspect;
  const options=Object.fromEntries(query);
  for(const key of ['frames','hair']) if (key in options) options[key]=options[key]!=='0';
  if (!options.mode) options.mode='clay';
  inspect(options);
  message.hidden=true;
}
start().catch(err=>{
  message.textContent='Не удалось открыть модели. Проверьте поддержку WebGL 2 в браузере.';
  window.console.error(err);
});
