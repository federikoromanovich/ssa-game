/* global require, __dirname, console */
// Object-space material baker. Input is a 3D loft in design units. The
// portrait projector contributes only to the central area of the face.
'use strict';
const fs = require('node:fs');
const {PNG} = require('pngjs');
const guide = PNG.sync.read(fs.readFileSync(__dirname+'/../concept.png'));
const grid = JSON.parse(fs.readFileSync(0,'utf8'));
const {abs, exp, sin, cos, floor, sqrt, imul} = Math;
const mix=(x,y,t)=>x+(y-x)*t;
const clamp=t=>Math.min(1,Math.max(0,t));
const ease=t=>(t=clamp(t),t*t*(3-2*t));
const G=(x,w)=>exp(-x*x/(w*w));
function hash(x,y){
  let h=imul(x,194039)+imul(y,685007);
  h=imul(h^(h>>>16),0x7feb352d);h=imul(h^(h>>>15),0x846ca68b);
  return ((h^(h>>>16))>>>0)/4294967296-.5;
}
function noise(x,y){
  const u=floor(x),v=floor(y),a=ease(x-u),b=ease(y-v);
  return mix(mix(hash(u,v),hash(u+1,v),a),mix(hash(u,v+1),hash(u+1,v+1),a),b);
}
function sample(x,y,k){
  const i=floor(x),j=floor(y),p=(j*guide.width+i)*4+k,d=guide.data,b=guide.width*4;
  return mix(mix(d[p],d[p+4],x-i),mix(d[p+b],d[p+b+4],x-i),y-j);
}
const W=4096,H=4096,faceRows=3072;
const skin=new PNG({width:W,height:H});
const points=[0,0,0,0];
const N=2048, relief=new Float32Array(N*N);
const response=new PNG({width:1024,height:1024});
// Match each ear to the bare skin just in front of it. Sample from
// the finished head chart, so any future colour grading is shared.
const temples=[[],[]];
const curve=[[0,126],[.18,121],[.48,125],[.69,134],[.88,151],[1.04,173],[1.13,218],[1.22,255],[1.34,292],[1.54,292],[1.78,315],[1.94,361],[2.22,405],[2.67,423],[Math.PI,430]];
function hairline(angle){
  for(let i=1;i<curve.length;i++) if(angle<=curve[i][0]){
    const [a,h]=curve[i-1],[b,end]=curve[i];
    return mix(h,end,(angle-a)/(b-a));
  }
  return 430;
}
for(let j=0;j<faceRows;j++){
  const v=(j+.5)/faceRows*(grid.length-1),lo=floor(v),hi=lo+1;
  for(let i=0;i<W;i++){
    const u=(i+.5)/W*(grid[0].length-1),l=floor(u),right=l+1;
    for(let k=0;k<4;k++) points[k]=mix(mix(grid[lo][l][k],grid[lo][right][k],u-l),mix(grid[hi][l][k],grid[hi][right][k],u-l),v-lo);
    const [x,y,z,a]=points,A=abs(a),c=cos(a);
    // Two tangent charts keep pore size uniform near the temple. The
    // second projection uses the matching three-quarter cheek swatch.
    const s=x+.56*z,t=y-.23*z;
    const side=ease((A-.49)/.73);
    const q=z+.21*x, r=y-.12*x;
    const fine=mix(noise(s*1.35,t*1.35),noise(q*1.39,r*1.29),side);
    const grain=9*fine+6*noise(q*.38,r*.39)+4*noise(q*.16,r*.17)+3*noise(x*.11-z*.05,y*.08);
    const mottled=noise(x*.043-z*.02,y*.035)+.6*noise(x*.08+z*.051,y*.07);
    const neck=ease((y-516)/114);
    const mandible=483+.34*z+.0011*z*z;
    const below=ease((y-mandible+12)/35)*ease((z+33)/69)*ease((222-z)/71);
    const jaw=G(y-mandible-13,35)*ease((z+52)/90)*ease((219-z)/48);
    const warm=G(y-371,60)*G(abs(x)-103,49)*ease(c*3);
    const nearEar=G(y-368,68)*G(z-19,51)*side;
    const pink=G(y-353,48)*G(z-129,62)*side;
    const skinBase=[207-11*neck+7*warm+4*mottled,142-10*neck-4*warm-6*mottled-4*nearEar,111-10*neck-2*warm-4*mottled-2*nearEar];
    const ux=Math.min(476,327+.82*z+3*sin(a));
    const uy=y+18-.12*(y-418)+.025*(z-94);
    const patch=side*ease((z-9)/45)*ease((221-z)/67)*ease((uy-329-.44*Math.max(0,ux-397))/30)
          *ease((Math.min(520+.53*(ux-388),492+1.9*(477-ux))-uy)/48);
    const spots=G(z-68,1.9)*G(y-402,2.1)*side+G(z-118,1.4)*G(y-369,1.3)*side
          +.55*G(z-81,1.8)*G(y-342,1.2)*side+.74*G(z-35,2.9)*G(y-574,3)*side;
    const follicles=Math.max(0,noise(q*.65,r*.68)-.28)*G(y-mandible+34,48)*side*ease((z-42)/60);
    const shift=8*ease(c)*G(y-350,194);
    const fx=1311+shift+x*.996,fy=y;
    const face=ease((1.35-A)/.55)*ease((y-114)/39)*ease((593-y)/43)*ease((z-43)/81);
    const throat=ease((y-608)/39)*ease((1.32-A)/.53)*ease((720-y)/45)*ease((137-abs(x))/35);
    const h=hairline(A)+2.5*sin(14*a)*G(A,1.8);
    const edge=(h-y+noise(x*.07,z*.06)*4+noise(s*.33,t*.3)*4+6*fine);
    const dense=ease((edge+18)/55);
    const fall=ease((edge+11)/23);
    // Flow transitions from radial growth to a slight whorl above the occiput.
    const bx=x+21,bz=z+57;
    const radius=sqrt(bx*bx+bz*bz)+3;
    const ax=(bx*.9-bz*.37)/radius,az=(bz*.9+bx*.37)/radius;
    const slope=ease((y-68)/156);
    const streak=(d)=>{
      const qx=x+d*ax*(1-slope), qy=y+d*slope, qz=z+d*az*(1-slope);
      const vertical=qx*.8+.38*qz;
      return (noise(qx*.99,qz*.98)+noise(qy*.93,vertical)+noise(qz*.95,qy*.91-.25*qx))*.58;
    };
    const straws=14*(streak(-1.5)+streak(-.75)+streak(0)+streak(.75)+streak(1.5))+16*fine;
    const fade=clamp(.65*dense+.35*fall);
    const stubble=clamp(fade+((1-dense)*.5)*fine*fall);
    const albedo=62+7*cos(a)*ease((y-56)/90)+5*noise(x*.075,z*.08)+3*noise(s*.03,t*.03)+straws+6*fine;
    // A small-scale relief layer for close shots. Retain the painted
    // features and add pores, fine stubble and a sharper iris rim.
    const facial=ease((y-112)/52)*ease((610-y)/70)*ease(c*3);
    const poreX=mix(x+.22*z,z,side*.4), poreY=y-.1*x;
    const pore=noise(poreX*1.56,poreY*1.6);
    const pores=facial*(6*pore-19*Math.max(0,noise(poreX*.74,poreY*.77)-.18));
    const eyeX=abs(fx-1318)-82, eyeY=y-(x>0?306:304);
    const irisRadius=sqrt(eyeX*eyeX+eyeY*eyeY);
    const iris=ease((16-irisRadius)/2.5)*ease((11-abs(eyeY))/3)*face;
    const eyeDetail=iris*(8*noise(eyeX*9/(1+irisRadius),eyeY*9/(1+irisRadius))
       -15*G(irisRadius-14,1.3)+6*G(irisRadius-10,2.4));
    const hairDetail=10*noise(x*1.25+.81*z-.18*y,(y+.27*z)*1.1);
    // Keep freckles and birthmarks out of the relief field. Use the
    // direction of the scalp strands and the same small pores as the albedo.
    const lips=G(y-484,20)*G(x,48)*face;
    const wet=1-(1-iris)*(1-lips*.76);
    const reliefIndex=(j>>1)*N+(i>>1);
    relief[reliefIndex]+=.25*mix((pore*.22+fine*.12)*(1-.9*wet),
        .014*straws+.004*hairDetail,stubble);
    if(!(i%4 || j%4)){
      const p=((j>>2)*1024+(i>>2))*4;
      const nose=G(y-361,55)*G(x,29)*face;
      response.data[p]=255;
      response.data[p+1]=Math.round(222-56*wet-30*nose+18*stubble+5*fine);
      response.data[p+2]=0;
      response.data[p+3]=255;
    }
    const baseLight=1-.116*jaw-.035*neck-.054*below-.04*nearEar;
    for(let k=0;k<3;k++){
      let color=skinBase[k]+grain;
      if(patch>.001) color+=patch*((sample(ux,uy,k)-[214,151,121][k])*.97-2);
      color+=pink*[1,-3,-1][k]-spots*[57,45,34][k]-follicles*56;
      if(face>.0001) {
        const base=sample(fx,fy,k);
        // Local contrast at real sample spacing, clamped around strong edges.
        const blur=.25*(sample(fx-1.1,fy,k)+sample(fx+1.1,fy,k)
                      +sample(fx,fy-1.1,k)+sample(fx,fy+1.1,k));
        const texture=Math.max(-8,Math.min(8,.63*(base-blur)));
        color=mix(color,base+texture+1.4*fine+6*G(y-304,20)*G(abs(x)-82,39),face);
      }
      if(throat>.0001) color=mix(color,sample(1310+.90*x,637+(y-620)*.48,k),throat*.67);
      color=(color+pores+eyeDetail)*baseLight;
      const val=mix(color,albedo+hairDetail-[0,14,21][k],stubble);
      skin.data[(j*W+i)*4+k]=Math.min(255,Math.max(0,Math.round(val)));
    }
    skin.data[(j*W+i)*4+3]=255;
    if(z>43 && z<69 && y>=325 && y<437 && abs(x)>149 && c>.07){
      const offset=(j*W+i)*4;
      const bins=temples[x>0?1:0],bin=floor((y-325)/14);
      const entry=bins[bin]||(bins[bin]=[0,0,0,0]);
      for(let k=0;k<3;k++) entry[k]+=skin.data[offset+k];
      entry[3]++;
    }
  }
}
function write(file,png){
  fs.writeFileSync(__dirname+'/'+file+'.png',PNG.sync.write(png,{colorType:2}));
}
// The four disks along the bottom of the same colour atlas are the
// front and back of each ear. All shading here survives loss of COLOR_0.
const profiles=temples.map(bins=>Array.from({length:8},(_,n)=>{
  const b=bins[n];
  if(!b || !b[3]) throw Error('Empty temple sample '+n);
  return b.slice(0,3).map(v=>v/b[3]);
}));
console.log('Sampled skin, left/right:',profiles.map(bins=>bins[3].map(Math.round)));
for(let j=faceRows;j<H;j++)for(let i=0;i<W;i++){
  const p=4*(j*W+i);
  if(j<faceRows+12){
    const from=((faceRows-1)*W+i)*4;
    response.data.set([255,222,0,255],((j>>2)*1024+(i>>2))*4);
    for(let k=0;k<4;k++)skin.data[p+k]=skin.data[from+k];
    continue;
  }
  const slot=floor(i/1024), bins=profiles[slot>>1];
  const u=(i+.5-slot*1024-512)/350,v=(j+.5-3584)/470;
  const r=sqrt(u*u+v*v);
  const x=41*u, y=67*v;
  const f=Math.max(.02,Math.min(6.99,(y+33)/14-.5)), a=floor(f);
  const inner=slot%2===0 ? ease((.95-r)/.26):0;
  const bowl=G(x+1.5,19)*G(y-6,19);
  const canal=G(x+6,8)*G(y-10,9);
  const scapha=G(r-.74,.085)*ease((.63-v)/.4);
  const fold=G(x+12,9)*G(y-26,6);
  const shade=1-inner*(.095*bowl+.225*canal+.065*fold)-.043*scapha*(slot%2===0?1:0);
  const grain= r<1.04 ? 9*noise(x*1.36,y*1.36)+5*noise(x*.42,y*.38)+
      4*noise(x*.17,y*.17)+2*noise(x*.07,y*.07) : 0;
  if(r<1.035)relief[(j>>1)*N+(i>>1)]+=.25*grain*.015;
  if(!(i%4 || j%4)){
    const index=((j>>2)*1024+(i>>2))*4;
    response.data[index]=255; response.data[index+1]=222;
    response.data[index+3]=255;
  }
  for(let k=0;k<3;k++){
    const skinTone=mix(bins[a][k],bins[a+1][k],ease(f-a));
    skin.data[p+k]=Math.round((skinTone+grain)*shade);
  }
  skin.data[p+3]=255;
}
// Store normals independently from sRGB albedo, with a shallower
// relief on skin than on the cropped hair. Green follows the UV tangent.
const normal=new PNG({width:N,height:N});
for(let j=0;j<N;j++)for(let i=0;i<N;i++){
  const p=j*N+i;
  const dx=relief[p-(i?1:0)]-relief[p+(i<N-1?1:0)];
  const dy=relief[p-(j?N:0)]-relief[p+(j<N-1?N:0)];
  const k=127.5/sqrt(1+dx*dx+dy*dy);
  normal.data[p*4]=Math.round(127.5+k*dx);
  normal.data[p*4+1]=Math.round(127.5+k*dy);
  normal.data[p*4+2]=Math.round(127.5+k);
  normal.data[p*4+3]=255;
}
write('skin',skin);
write('skin_normal',normal);
write('skin_roughness',response);

// Acetate colour is in a map, so both tints survive readers without vertex
// colour support. Tortoiseshell streaks are strongest along the lower edge.
const acetate=new PNG({width:512,height:256});
for(let y=0;y<256;y++)for(let x=0;x<512;x++){
  const p=(y*512+x)*4;
  const veins=noise((x+1.9*y)*.024,y*.058)+.44*noise(x*.084,y*.082);
  const grain=3*noise(x*.3,y*.43);
  const warmth=ease((y-68)/143)*(.83+.44*veins);
  for(let k=0;k<3;k++){
    acetate.data[p+k]=Math.round(mix([38,28,29][k],[101,60,35][k],warmth)+grain+3*veins);
  }
  acetate.data[p+3]=255;
}
write('acetate',acetate);
