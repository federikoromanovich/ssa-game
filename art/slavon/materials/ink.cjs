/* global require, __dirname */
// Inverse projection from the curved dorsal surface into the source camera.
// Parametric strips match elbow, wrist, metacarpals and each visible digit.
// Only pigment density enters the albedo; the RGB reference is never embedded.
'use strict';
const fs=require('node:fs');
const {PNG}=require('../../sus/materials/node_modules/pngjs');
const source=fs.readFileSync(0);
if(source.length!==960*1280*4)throw new Error('Expected 960x1280 raw sample grid');
const sat=t=>Math.max(0,Math.min(1,t));
const ease=t=>(t=sat(t),t*t*(3-2*t));
const mix=(a,b,t)=>a+(b-a)*t;
const body=[
 [1290,580,14,787,125],[1250,548,85,754,208],
 [1200,499,181,715,296],[1150,459,300,666,396],
 [1100,430,408,619,500],[1050,407,511,570,605],
 [1000,378,615,533,699],[950,350,706,503,788],
 [900,315,808,485,875],[872,298,873,476,927],
 [850,269,916,476,970],[818,235,964,475,1028],
 [792,211,1005,453,1082],[774,201,1026,421,1128],[758,194,1041,407,1154]
];
// Index, middle, ring and pinky, in the same order as the anatomical loft.
const fingers=[
 [[0,364,1066,448,1096],[.26,347,1099,409,1148],[.54,336,1152,386,1184],[.88,321,1217,354,1233],[1,324,1220,339,1234]],
 [[0,310,1040,380,1082],[.24,285,1076,354,1118],[.52,271,1131,322,1165],[.86,253,1181,281,1198],[1,257,1194,271,1201]],
 [[0,250,1012,318,1053],[.27,232,1043,297,1087],[.56,219,1091,262,1119],[.9,204,1125,231,1150],[1,211,1147,223,1153]],
 [[0,213,983,266,1020],[.28,196,1012,239,1045],[.56,178,1040,219,1060],[1,176,1071,195,1080]]
];
function value(x,y) {
  const p=4*(y*960+x);
  return .8*source[p]+.14*source[p+1]+.06*source[p+2];
}
function ink(x,y){
  let i=Math.floor(x),j=Math.floor(y);
  const a=mix(value(i,j),value(i+1,j),x-i), b=mix(value(i,j+1),value(i+1,j+1),x-i);
  const lum=mix(a,b,y-j);
  // Local skin brightness absorbs the flash and falloff on both sides.
  let peak=0;
  for(let dy=-9;dy<=9;dy+=3)for(let dx=-9;dx<=9;dx+=3)
    peak=Math.max(peak,value(i+dx,j+dy));
  return Math.pow(sat(((peak-lum)/Math.max(peak,64)-.067)*1.59),.87);
}
function strip(rows,t,angle){
  let i=1;
  while(i<rows.length-1 && (t-rows[i][0])*(rows[i][0]-rows[i-1][0])>0)i++;
  const r=rows[i-1],s=rows[i],q=sat((t-r[0])/(s[0]-r[0]));
  const [x0,y0,x1,y1]=r.slice(1).map((v,j)=>mix(v,s[j+1],q));
  const f=.5+.5*Math.sin(1.48*angle);
  const x=mix(x0,x1,f),y=mix(y0,y1,f);
  return ink(x,y)*ease((1-Math.abs(angle))/.105);
}
const W=1024,H=2048;
const map=new PNG({width:W,height:H});
let seed=7681;
const random=()=>((seed=Math.imul(seed,48271)>>>0)/4294967296)-.5;
for(let j=0;j<H;j++)for(let i=0;i<W;i++){
  const p=(j*W+i)*4;
  let density=0;
  if(j<1570){
    const y=1310-560*(j+.5)/1568;
    const a=2*Math.PI*((i+.5)/W-.5);
    // Let the ornament curve slightly past the lateral silhouette.
    const wrap=1.77+.20*ease((y-840)/80);
    if(Math.abs(a)<wrap) density=strip(body,y,a/wrap)*ease((1290-y)/20);
  } else {
    const digit=Math.floor(i/256),t=sat((j+.5-1600)/420);
    const a=Math.PI*2*((i%256+.5)/256-.5);
    if(Math.abs(a)<1.70) density=strip(fingers[digit],t,a/1.70)*ease((.97-t)/.16);
  }
  const grain=8*random()+3*random();
  for(let k=0;k<3;k++){
    const c=mix([227,166,138][k],[34,36,47][k],density);
    map.data[p+k]=Math.round(c+grain);
  }
  map.data[p+3]=255;
}
fs.writeFileSync(__dirname+'/ink.png', PNG.sync.write(map,{colorType:2}));
