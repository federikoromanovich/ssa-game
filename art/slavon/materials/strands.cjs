/* global require, __dirname */
// Along-lock modulation. Correlated filaments keep highlights together on
// curved locks even in viewers without tangent-space anisotropic shading.
'use strict';
const fs=require('node:fs');
const {PNG}=require('../../sus/materials/node_modules/pngjs');
const W=512,H=1024, map=new PNG({width:W,height:H});
let seed=54771;
function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296-.5;}
const grain=Array.from({length:W+80},()=>rand());
function band(x){
  const i=Math.floor(x), t=x-i;
  return grain[i]*(1-t)+grain[i+1]*t;
}
for(let j=0;j<H;j++){
  const t=j/H, swing=3.1*Math.sin(t*7)+1.4*Math.cos(t*18);
  for(let i=0;i<W;i++){
    const u=i/W,x=i+20+swing+3.9*Math.sin(t*9+u*12)+1.4*Math.cos(23*u+t*4);
    // Narrow strands drift within broader bundles. Keep contrast local to
    // individual filaments to avoid dark tracks down an entire clump.
    const bundles=band(x*.035)*30+band(x*.017)*22;
    const v=224+band(x*.51)*43+band(x*.188)*42+bundles+band(x)*30+
      6.1*Math.sin(t*9+5*u)+4*rand()+7*Math.cos(t*25+u*31);
    const p=(j*W+i)*4;
    for(let k=0;k<3;k++)map.data[p+k]=Math.round(Math.min(255,v+k*1.35));
    map.data[p+3]=255;
  }
}
fs.writeFileSync(__dirname+'/strands.png',PNG.sync.write(map,{colorType:2}));
