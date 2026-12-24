/* global require, __dirname */
// Bake the uniform's print, cotton jersey and tangent-space weave.
// One UV tile spans 620 mm on both the tunic and the trousers.
'use strict';
const fs = require('node:fs');
const {PNG} = require('pngjs');
const source = PNG.sync.read(fs.readFileSync(__dirname+'/../camo.png'));
const {floor, round, imul, sin, cos, sqrt, abs, min, max, PI} = Math;
const tau = PI*2;
const mix = (a,b,t) => a+(b-a)*t;
const byte = n => min(255,max(0,round(n)));
function save(name, map) {
  fs.writeFileSync(__dirname+'/'+name+'.png',PNG.sync.write(map,{colorType:2}));
}
function hash(x,y){
  let h=imul(x,194039)+imul(y,685007);
  h=imul(h^(h>>>16),0x7feb352d);h=imul(h^(h>>>15),0x846ca68b);
  return ((h^(h>>>16))>>>0)/4294967296-.5;
}
function noise(u,v,nx,ny){
  const x=u*nx,y=v*ny,i=floor(x),j=floor(y);
  const a=x-i,b=y-j, s=a*a*(3-2*a),t=b*b*(3-2*b);
  const l=(i+nx)%nx,r=(l+1)%nx,p=(j+ny)%ny,q=(p+1)%ny;
  return mix(mix(hash(l,p),hash(r,p),s),mix(hash(l,q),hash(r,q),s),t);
}

// Fit the two outer half-threads at a wrap boundary to a common dye value.
// Leave the pattern's interior and its physical repeat distance untouched.
const {width:w,height:h,data}=source;
function join(count,length,across,along) {
  for(let i=0;i<count;i++)for(let k=0;k<3;k++){
    const l=across*i+k,r=l+along*(length-1);
    const delta=(data[r]-data[l])*.5;
    for(let j=0;j<12;j++){
      const d=delta*(.5+.5*cos(j*PI/12));
      data[l+j*along]=byte(data[l+j*along]+d);
      data[r-j*along]=byte(data[r-j*along]-d);
    }
  }
}
join(h,w,4*w,4);
join(w,h,4,4*w);
const print=new Float32Array(w*h*3);
for(let y=0;y<h;y++)for(let x=0;x<w;x++){
  const p=y*w+x;
  // Limit local print contrast so there are no halos along dark branches.
  let surround=0;
  for(let j=-4;j<=4;j+=4)for(let i=-4;i<=4;i+=4){
    surround+=data[4*(((y+h+j)%h)*w+(x+w+i)%w)+1];
  }
  const pigment=1+max(-.045,min(.045,(data[4*p+1]-surround/9)*.0015));
  for(let k=0;k<3;k++)print[3*p+k]=data[4*p+k]*pigment;
}
function cubic(a,b,c,d,t){
  return b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a)));
}
function row(i,y,f,k){
  const p=3*w*((y+h)%h)+k;
  return cubic(print[p+3*((i+w-1)%w)],print[p+3*((i+w)%w)],
    print[p+3*((i+1)%w)],print[p+3*((i+2)%w)],f);
}
function dye(u,v,k){
  const x=u*w-.5,y=v*h-.5,i=floor(x),j=floor(y),f=x-i;
  return cubic(row(i,j-1,f,k),row(i,j,f,k),row(i,j+1,f,k),row(i,j+2,f,k),y-j);
}

// An integer number of thread repeats closes each tile. Low frequency
// perturbations create slack yarn without shifting any neighbouring UV seam.
function twill(u,v){
  const a=tau*(256*u+.13*noise(u,v,55,17)+.045*noise(u,v,91,73));
  const b=tau*(248*v+.12*noise(u,v,19,51)+.055*noise(u,v,101,83));
  const over=.5+.46*sin(a-b);
  return mix(cos(2*b),cos(2*a),over)*.49+.51*cos(a-b);
}
const N=1024, M=2048;
const camo=new PNG({width:M,height:M});
for(let y=0;y<M;y++)for(let x=0;x<M;x++){
  const u=(x+.5)/M,v=(y+.5)/M,p=4*(y*M+x);
  const slub=noise(u,v,55,1024)+noise(u,v,1024,46);
  const fiber=hash(x,y)*.044+slub*.035+.058*twill(u,v);
  const wash=.038*noise(u,v,10,10)+.026*noise(u,v,34,32);
  for(let k=0;k<3;k++)camo.data[p+k]=byte(dye(u,v,k)*(1+fiber+wash));
  camo.data[p+3]=255;
}
save('camo_hi',camo);

// Cotton stock is tinted at material level. Opposed knitted loops form
// small chevrons, with a second thread showing through each valley.
const cotton=new PNG({width:N,height:N}), relief=new Float32Array(N*N);
for(let y=0;y<N;y++)for(let x=0;x<N;x++){
  const p=x+y*N,u=(x+.5)/N,v=(y+.5)/N;
  const a=tau*(202*u+.1*noise(u,v,48,16)),b=tau*(218*v+.09*noise(u,v,12,65));
  const loops=cos(b-2.2*abs(sin(a*.5)));
  const slub=noise(u,v,53,654)+noise(u,v,711,41);
  const yarn=7*cos(a)+9*loops+8*slub+14*hash(x,y)+7*noise(u,v,39,39);
  cotton.data.fill(byte(231+yarn),4*p,4*p+3);
  cotton.data[4*p+3]=255;
  // Prefilter the two finer yarns before deriving the normal at half size.
  const d=.23/N;
  relief[p]=.25*(twill(u-d,v-d)+twill(u-d,v+d)+twill(u+d,v-d)+twill(u+d,v+d))
    +.17*slub+.08*hash(x,y);
}
save('cotton_hi',cotton);
const normal=new PNG({width:N,height:N});
for(let y=0;y<N;y++)for(let x=0;x<N;x++){
  const p=4*(y*N+x);
  const dx=.18*(relief[y*N+(x+N-1)%N]-relief[y*N+(x+1)%N]);
  const dy=.18*(relief[((y+1)%N)*N+x]-relief[((y+N-1)%N)*N+x]);
  const nz=1/sqrt(1+dx*dx+dy*dy);
  normal.data[p]=byte(127.5*(1+dx*nz));
  normal.data[p+1]=byte(127.5*(1+dy*nz));
  normal.data[p+2]=byte(127.5*(1+nz));
  normal.data[p+3]=255;
}
save('weave',normal);
