import {
  Color, DepthTexture, DirectionalLight, DoubleSide, HalfFloatType, HemisphereLight,
  Mesh, MeshStandardMaterial, NearestFilter, OrthographicCamera, PCFShadowMap,
  PlaneGeometry, Scene, ShaderMaterial, UnsignedByteType, Vector2, Vector3, WebGLRenderTarget,
} from 'three';

// Clay is a single constant material. There is intentionally no vertex tint,
// environment map, normal map, curvature texture or albedo input on this path.
export const clay = new MeshStandardMaterial({
  color: 0xb7b7b7, roughness: .81, metalness: 0, side: DoubleSide,
});

// Store skin membership in the unused alpha channel of the opaque offscreen
// frame. Eye, hair and mouth fragments retain their ordinary opaque alpha.
export function markSkin(material) {
  material.onBeforeCompile = shader => {
    shader.fragmentShader = shader.fragmentShader.replace('#include <opaque_fragment>',
      '#include <opaque_fragment>\n gl_FragColor.a = 0.5;');
  };
}

// Analytic reflection of a round softbox, 1.15 m from the portrait. Intersect
// the corneal reflection ray with its plane and attenuate by the air/tear-film
// Fresnel term. No iris UV, vertex tint, or screen-space eye coordinates.
const panelNormal = {value:new Vector3()};
export function cornea(material) {
  material.onBeforeCompile = shader => {
    shader.uniforms.panelNormal = panelNormal;
    shader.fragmentShader = 'uniform vec3 panelNormal;\n' +
      shader.fragmentShader.replace('#include <opaque_fragment>', `
      vec3 center = vec3(0.,0.,-3.) + 1.15 * panelNormal;
      vec3 reflected = reflect(-geometryViewDir, normal);
      float incidence = dot(reflected,panelNormal);
      if (incidence > .01) {
        float distanceToPanel = dot(center - geometryPosition,panelNormal)/incidence;
        float radial = length(geometryPosition + reflected*distanceToPanel - center);
        float edge = .023 + .32 * roughnessFactor * roughnessFactor;
        float coverage = 1. - smoothstep(.115-edge,.115+edge,radial);
        float fresnel = .022 + .978*pow(1.-clamp(dot(normal,geometryViewDir),0.,1.),5.);
        outgoingLight += vec3(.90,.96,1.)*coverage*fresnel*49.;
      }
      #include <opaque_fragment>
      `);
  };
}

const vertexShader = `
varying vec2 p;
void main(){
  p = uv;
  gl_Position = vec4(position.xy,0.,1.);
}`;

// Camera-space reconstruction is linear for an orthographic camera. Distances
// and diffusion radii here are in metres, so zooming does not scale pores.
const fragmentShader = `
uniform sampler2D image;
uniform sampler2D depth;
uniform float zRange;
uniform vec2 size;
uniform vec2 texel;
uniform float ao;
uniform bool diffusion;
varying vec2 p;
float z(vec2 q){return (1.-texture2D(depth,q).r)*zRange;}
float derivative(vec2 d, float center){
  float lo = center - z(p-d);
  float hi = z(p+d) - center;
  return abs(lo) < abs(hi) ? lo : hi;
}
vec3 scatter(vec4 center, float z0) {
  // A normalized depth-guided disk diffusion kernel, wider in red than blue.
  vec3 rgb = center.rgb;
  vec3 weight = vec3(1.);
  vec2 dir = vec2(.707,.707);
  for(int j=0; j<16; j++){
    float r = .00019 + .00018 * float(j);
    vec2 uv = p + dir*r/size;
    vec4 c = texture2D(image, uv);
    float dz = z(uv)-z0;
    float d2 = (dz*dz+r*r)*1e6;
    vec3 profile = exp(-d2*vec3(.59,2.50,5.4));
    vec3 w = profile * (r*1800.) * (1.-step(.025,abs(c.a-.5)));
    rgb += w*c.rgb;
    weight += w;
    dir = mat2(-.73737,.67549,-.67549,-.73737)*dir;
  }
  return mix(center.rgb, rgb/weight, vec3(.54,.44,.34));
}
float obscurance(float z0) {
  vec2 du=vec2(texel.x,0.), dv=vec2(0.,texel.y);
  vec2 slopes=vec2(derivative(du,z0),derivative(dv,z0))/(size*texel);
  vec3 normal=normalize(vec3(-slopes,1.));
  float seed=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
  float phi=.27*seed;
  vec2 dir=vec2(cos(phi),sin(phi));
  float occlusion=0.;
  float pixel=size.y*texel.y;
  for(int i=0;i<24;i++){
    float f=(float(i)+.5)/24.;
    float radius=max(1.5*pixel,.0006 + .015*f*f);
    vec2 offset=round(dir*radius/pixel)*texel;
    vec3 delta = vec3(offset*size,z(p+offset)-z0);
    float l = length(delta);
    float cover = max(0.,dot(normal,delta)/l - .09 - .07*pixel/l);
    occlusion += cover * (1.-smoothstep(.002,.021,l));
    dir=mat2(-.73737,.67549,-.67549,-.73737)*dir;
  }
  return max(.25,1.-ao*occlusion/24.);
}
void main() {
  vec4 raw=texture2D(image,p);
  float z0=z(p);
  vec3 outColor=raw.rgb;
  if (z0 > 0.) {
    if(diffusion && abs(raw.a-.5)<.025) outColor=scatter(raw,z0);
    outColor *= obscurance(z0);
  } else {
    vec2 d=(p-vec2(.5,.53))*vec2(size.x/size.y,1.);
    float halo=exp(-dot(d,d)*3.1);
    outColor=mix(vec3(.023,.03,.033),vec3(.106,.122,.125),halo);
  }
  gl_FragColor=vec4(outColor,1.);
  #include <colorspace_fragment>
}`;

export function studio(renderer, scene, camera) {
  scene.background = new Color(0x444b4c);
  scene.add(camera);
  const hemisphere = new HemisphereLight(0xfffcf8, 0xddd4cb);
  scene.add(hemisphere);
  function spot(x, y, z) {
    const source = new DirectionalLight();
    source.position.set(x,y,z-3);
    source.target.position.set(0,0,-3);
    camera.add(source.target, source);
    return source;
  }
  const key = spot(-1,1,1);
  const fill = spot(2,.3,2);
  const rim = spot(1,.7,-1.2);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = PCFShadowMap;
  key.castShadow = true;
  key.shadow.mapSize.set(1536,1536);
  key.shadow.radius = 3.5;
  key.shadow.bias = -.00012;
  key.shadow.normalBias = .00038;
  key.shadow.intensity = .69;
  const target = new WebGLRenderTarget(1,1,{
    type: renderer.extensions.has('EXT_color_buffer_float') ? HalfFloatType : UnsignedByteType,
    minFilter:NearestFilter, magFilter:NearestFilter, depthTexture:new DepthTexture(1,1),
    samples:Math.min(4,renderer.capabilities.maxSamples)
  });
  const pass = new Scene();
  const flat = new OrthographicCamera(-1,1,1,-1,0,2);
  const uniforms = {
    image:{value:target.texture},depth:{value:target.depthTexture},
    zRange:{value:camera.far-camera.near},texel:{value:new Vector2()},
    size:{value:new Vector2()}, ao:{value:1}, diffusion:{value:false}
  };
  pass.add(new Mesh(new PlaneGeometry(2,2),new ShaderMaterial({
    uniforms, vertexShader, fragmentShader, depthTest:false, depthWrite:false
  })));
  return (unpainted, angle, full) => {
    const right = full ? 1.15 : .225;
    const lens = key.shadow.camera;
    Object.assign(lens,{left:-right,right,top:right,bottom:-right,near:.1,far:4.7});
    lens.updateProjectionMatrix();
    panelNormal.value.set(Math.sin(angle*.38),.23,Math.cos(angle*.38)).normalize();
    key.position.set(2*Math.sin(angle),1.33,2*Math.cos(angle)-3);
    key.color.setHex(unpainted ? 0xffffff : 0xfff8f2);
    key.intensity = unpainted ? 2.45 : 2.31;
    fill.color.setHex(unpainted ? 0xffffff : 0xdde8ff);
    fill.intensity = unpainted ? .38 : .47;
    rim.color.setHex(unpainted ? 0xffffff : 0xffeee0);
    rim.intensity = unpainted ? 2.92 : 2.46;
    hemisphere.color.setHex(unpainted ? 0xffffff : 0xfffcf8);
    hemisphere.groundColor.setHex(unpainted ? 0xefefef : 0xe7dcd3);
    hemisphere.intensity = unpainted ? .77 : .99;
    const {width:w, height:h} = renderer.domElement;
    target.setSize(w,h);
    uniforms.texel.value.set(1/w,1/h);
    uniforms.size.value.set(camera.right-camera.left,camera.top-camera.bottom)
      .multiplyScalar(1/camera.zoom);
    uniforms.diffusion.value = !unpainted && !full;
    uniforms.ao.value = unpainted ? 2.3 : 2.08;
    renderer.setRenderTarget(target);
    renderer.render(scene,camera);
    renderer.setRenderTarget(null);
    renderer.render(pass,flat);
  };
}
