/* global require, __dirname, process */
'use strict';
// Project the two invented faces onto the common UV layout. Coordinates are
// interpolated on the loft grid in portrait units.
const fs = require('node:fs');
const {PNG} = require('../sus/materials/node_modules/pngjs');
const source = PNG.sync.read(fs.readFileSync(__dirname+'/faces.png'));
const grid = JSON.parse(fs.readFileSync(0,'utf8'));
const army = process.argv[3] === 'soldier';
const {floor, abs, sin, exp, sqrt, imul} = Math;
const size = 2048, end = size*3/4;
const skin = new PNG({width:size, height:size});
const normal = new PNG({width:size, height:size});
const rough = new PNG({width:size/2, height:size/2});
const heights = new Float32Array(size*size);
const tone = army ? [202,139,104] : [232,177,150];
const hair = army ? [48,34,29] : [112,53,28];
const mix = (a,b,t) => a+(b-a)*t;
const clamp = t => Math.max(0, Math.min(1,t));
const ease = t => (t=clamp(t), t*t*(3-2*t));
const gaussian = (x,w) => exp(-x*x/(w*w));
function noise(x,y) {
  let n = imul(x,1836311903)+imul(y,2971215073);
  n = imul(n^(n>>>16), 0x7feb352d);
  return ((n^(n>>>15))>>>0)/4294967296-.5;
}
function sample(x,y,c) {
  const i=floor(x), j=floor(y), p=(j*source.width+i)*4+c;
  const d=source.data, q=p+4*source.width;
  return mix(mix(d[p],d[p+4],x-i), mix(d[q],d[q+4],x-i), y-j);
}
// Each feature is independently registered to its anatomical cross-section.
const anchors = [
  [35, 18, 30], [155, 194, 215], [270, 382, 390], [304, 433, 440],
  [355, 511, 519], [410, 588, 605], [483, 691, 695], [594, 876, 865]
];
function project(y) {
  for (let i=1; i<anchors.length; i++) {
    const a=anchors[i-1], b=anchors[i], k=army?1:2;
    if (y<=b[0]) return mix(a[k],b[k],clamp((y-a[0])/(b[0]-a[0])));
  }
  return 876;
}
const point = new Float64Array(4);
for (let j=0; j<end; j++) {
  const v=(j+.5)/end*(grid.length-1), row=floor(v);
  for (let i=0; i<size; i++) {
    const u=(i+.5)/size*(grid[0].length-1), col=floor(u);
    for (let k=0; k<4; k++) {
      point[k]=mix(mix(grid[row][col][k],grid[row][col+1][k],u-col),
                   mix(grid[row+1][col][k],grid[row+1][col+1][k],u-col),v-row);
    }
    const [x,y,z,a]=point, angle=abs(a);
    const fx=(army ? 387+6*ease((y-310)/80) : 1157+4*ease((y-320)/98))
       +x*(1.441+.135*gaussian(y-475,67)+.045*gaussian(y-188,61));
    const fy=project(y);
    const grain=noise(floor(x*1.6+z*.76),floor(y*1.8-x*.2));
    const fuzz=noise(floor(x+.66*z),floor(y*.55-.38*z));
    const temple=ease((angle-.76)/.55);
    const hairline=148+13*sin(3*a)**2+114*temple+152*ease((angle-1.55)/.91)
       +6*sin(8*a)+grain*9;
    const cut=ease((hairline-y+18+fuzz*17)/(army ? 53 : 30));
    const fade=army ? 1-.52*temple*ease((y-hairline+150)/150) : 1;
    // Keep the outside of the civilian's jaw clear of the reference sideburns.
    const jaw=army ? 1 : 1-ease((y-366)/67)*ease((abs(x)-98)/35);
    const face=jaw*ease((1.36-angle)/.49)*ease((y-99)/45)*ease((595-y)/52)*ease((z-35)/79);
    const beard=army ? ease((y-424)/76)*ease((595-y)/48)*ease((z+38)/110) : 0;
    const neck=ease((y-532)/91);
    const shadow=.075*neck+.11*gaussian(y-576,34)*ease((z+47)/137);
    const pores=grain*8+fuzz*4;
    const iris=gaussian(abs(x)-83,15)*gaussian(y-304,10)*face;
    const lip=gaussian(y-483,17)*gaussian(x,56)*face;
    const p=j*size+i;
    for (let c=0; c<3; c++) {
      let value=tone[c]+pores-beard*(10+Math.max(0,fuzz-.19)*65);
      if (face>0) {
        const base=sample(fx,fy,c);
        const blur=(sample(fx-1,fy,c)+sample(fx+1,fy,c)+sample(fx,fy-1,c)+sample(fx,fy+1,c))*.25;
        value=mix(value,base+.48*(base-blur)+pores*.4,face);
      }
      value=mix(value*(1-shadow),hair[c]+fuzz*40+grain*21,cut*fade);
      skin.data[p*4+c]=Math.round(255*clamp(value/255));
    }
    skin.data[p*4+3]=255;
    heights[p]=mix(.075*grain+.045*fuzz,.27*fuzz+.1*grain,cut)*(1-.9*iris);
    if (!(i%2 || j%2)) {
      rough.data.set([255,Math.round(217-91*iris-49*lip+16*cut),0,255],(j/2*size/2+i/2)*4);
    }
  }
}
// Four small UV islands for the outer ears and the reverse of each pinna.
for (let j=end; j<size; j++) {
  for (let i=0; i<size; i++) {
    const p=j*size+i, x=(i%512-256)/175, y=(j-1792)/235;
    const grain=noise(i,j);
    const depth=(floor(i/512)%2===0 ? .22 : 0)*gaussian(x+.14,.45)*gaussian(y-.12,.36);
    for (let c=0; c<3; c++) {
      skin.data[p*4+c]=Math.round((tone[c]+(c===0 ? 2 : -7)+grain*9)*(1-depth));
    }
    skin.data[p*4+3]=255;
    heights[p]=grain*.08;
    if (!(i%2 || j%2)) rough.data.set([255,221,0,255],(j/2*size/2+i/2)*4);
  }
}
for (let p=0; p<heights.length; p++) {
  const dx=(heights[p-1]||0)-(heights[p+1]||0);
  const dy=(heights[p-size]||0)-(heights[p+size]||0);
  const f=127.5/sqrt(1+dx*dx+dy*dy);
  normal.data.set([Math.round(127.5+f*dx),Math.round(127.5+f*dy),Math.round(127.5+f),255],p*4);
}
for (const [file,png] of [['skin',skin],['skin_normal',normal],['skin_roughness',rough]]) {
  fs.writeFileSync(process.argv[2]+'/'+file+'.png',PNG.sync.write(png,{colorType:2}));
}
