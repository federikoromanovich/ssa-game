/* global require, __dirname, console, process */
// Sample the source photographs directly in surface coordinates. Only
// texels on the skin and inside its masks are included in the exported GLB.
'use strict';
const fs = require('node:fs');
const {PNG} = require('../../sus/materials/node_modules/pngjs');
const {execFileSync} = require('node:child_process');
const [lengths,grid]=JSON.parse(fs.readFileSync(0,'utf8'));
const [reader,front,closeup]=process.argv.slice(2);
function read(file){
  const rgb=execFileSync(reader,[file],{maxBuffer:55000000});
  if(rgb.length!==4032*3024*4 || rgb[0]+rgb[1]+rgb[2]===0)
    throw Error('Cannot read camera frame');
  return rgb;
}
const portrait=read(front), cheek=read(closeup);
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
// Apple orientation 6. The camera frame is 4032 by 3024 in sensor order.
function pixel(data,x,y,k){
  const i=floor(x),j=floor(y);
  const p=4*((3023-i)*4032+j)+k,b=4032*4;
  return mix(mix(data[p],data[p-b],x-i),mix(data[p+4],data[p+4-b],x-i),y-j);
}
function faceRGB(x,y,k){
  const X=x+1250,Y=y+1590;
  const mid=pixel(portrait,X,Y,k);
  // Local contrast at the reference's true sample spacing.
  const blur=(pixel(portrait,X-1.6,Y,k)+pixel(portrait,X+1.6,Y,k)
            +pixel(portrait,X,Y-1.6,k)+pixel(portrait,X,Y+1.6,k))*.25;
  return mid+Math.max(-14,Math.min(14,.56*(mid-blur)));
}
// A second, higher-sampled studio portrait supplies lid and lip details.
// Local correspondences keep the interocular distance from IMG_6250.
const guide=PNG.sync.read(fs.readFileSync(__dirname+'/../concept.png'));
function studio(x,y,k){
  const i=floor(x),j=floor(y),p=(j*guide.width+i)*4+k,d=guide.data,b=guide.width*4;
  return mix(mix(d[p],d[p+4],x-i),mix(d[p+b],d[p+b+4],x-i),y-j);
}
const W=4096,H=4096,faceRows=3072;
const skin=new PNG({width:W,height:H});
const points=[0,0,0,0];
const N=4096, relief=new Float32Array(N*N);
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
let lo=0;
for(let j=0;j<faceRows;j++){
  const row=(j+.5)/faceRows;
  while(row>lengths[lo+1] && lo<lengths.length-2)lo++;
  const hi=lo+1, v=lo+(row-lengths[lo])/(lengths[hi]-lengths[lo]);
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
    const axb=abs(x);
    const warm=G(y-368,51)*G(axb-117,56)*ease(c*3);
    const nearEar=G(y-368,68)*G(z-19,51)*side;
    const skinBase=[222-4*neck+2*warm+4*mottled,166-4*neck-3*warm-3*mottled-2*nearEar,143-4*neck-2*warm-2*mottled-2*nearEar];
    // Main landmarks in IMG_6250. Keep the natural left/right differences
    // and remove the roll between the eyes without mirroring the face.
    const fx=321+1.015*x-.019*(y-294)-2.9*G(y-396,45);
    const fy=311+(y-294)*1.019+x*(.033-.023*ease((y-310)/170));
    const edgeY=x<0 ? 196+65*ease(axb/47)+11*ease((axb-64)/46)
                     : 138+110*ease((axb-33)/49)+33*ease((axb-101)/33);
    const rimX=118+18*ease((y-324)/61)-50*ease((y-393)/104)-35*ease((y-493)/80);
    const face=ease((1.24-A)/.41)*ease((fy-edgeY)/20)*ease((609-y)/50)*ease((z-45)/94)*
      ease((rimX+10-axb)/22);
    // The second camera sees the cheek at a smaller incidence angle.
    // Blend that patch before front projection becomes tangent to the skin.
    const edgeBlend=ease((A-.47)/.36)*ease((1.59-A)/.39);
    const lateral=edgeBlend*ease((y-320)/38)*ease((542-y)/80);
    const sx=645+1.76*(axb-76)-.48*(z-178);
    const sy=617+(y-294)*1.95+.19*(axb-76);
    const sideMask=lateral*ease((804-sx)/51)*ease((sy-692)/51)*ease((911-sy)/85);
    // The two portraits have different scale, centre and lens perspective.
    const noseWeight=G(x,54)*G(y-391,59);
    const lipWeight=G(y-468,42);
    const gx=549.3+4.9*ease((y-310)/80)+x*(1.765-.043*lipWeight-.078*noseWeight)
      +.014*(y-294)*G(y-275,64);
    const gy=540.2+1.79*(y-294)+4.9*noseWeight-.8*lipWeight+x*.017*G(y-288,64);
    const socket=ease((y-241)/38)*ease((336-y)/30)*ease((126-axb)/16)*ease((axb-24)/17);
    const mouth=ease((y-437)/16)*ease((502-y)/18)*ease((82-axb)/21);
    const nose=ease((y-343)/31)*ease((434-y)/24)*ease((52-axb)/13);
    const features=Math.max(.78*socket,.69*mouth,.65*nose);
    const bare=1-Math.max(socket,mouth,nose,.94*G(y-248,16)*G(axb-82,48));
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
    const stubble=clamp(fade+((1-dense)*.5)*fine*fall)*(1-.18*ease((A-1.4)/.76)*ease((y-315)/65));
    const albedo=91+7*cos(a)*ease((y-56)/90)+5*noise(x*.075,z*.08)+3*noise(s*.03,t*.03)+straws+6*fine;
    // A small-scale relief layer for close shots. Retain the painted
    // features and add pores, fine stubble and a sharper iris rim.
    const facial=ease((y-112)/52)*ease((610-y)/70)*ease(c*3);
    const poreX=mix(x+.22*z,z,side*.4), poreY=y-.1*x;
    const pore=noise(poreX*1.56,poreY*1.6);
    const pores=facial*(6*pore-19*Math.max(0,noise(poreX*.74,poreY*.77)-.18));
    const eyeX=axb-78, eyeY=y-294, uEye=eyeX/38, sign=x>0?1:-1;
    const top=282+.6*sign+15.3*uEye*uEye+.6*uEye;
    const lower=305+1.3*sign-7.5*uEye*uEye+.9*uEye;
    const aperture=ease((y-top+1.2)/2.3)*ease((lower-y+1)/2.3)*face;
    const irisRadius=sqrt(eyeX*eyeX+eyeY*eyeY);
    const iris=ease((16.1-irisRadius)/2.2)*aperture;
    const fiber=noise(eyeX*12/(1+irisRadius),eyeY*12/(1+irisRadius));
    const eyeDetail=iris*(14*fiber-19*G(irisRadius-14,1.35)+6*G(irisRadius-10,2.4));

    const hairDetail=10*noise(x*1.25+.81*z-.18*y,(y+.27*z)*1.1);
    // Keep freckles and birthmarks out of the relief field. Use the
    // direction of the scalp strands and the same small pores as the albedo.
    const lips=G(y-470,19)*G(x,59)*face;
    const wet=1-(1-aperture*.75)*(1-lips*.42);
    const reliefIndex=j*N+i;
    const lipLine=lips*(.048*noise(x*1.05+sin(y*.19)*.43,y*.14)+.04*noise(x*.38,y*.11));
    const poresHeight=(pore*.135+fine*.065-.11*Math.max(0,pore-.19))*(1-.96*wet);
    relief[reliefIndex]=mix(poresHeight+lipLine,.009*straws+.003*hairDetail,stubble);

    if(!(i%4 || j%4)){
      const p=((j>>2)*1024+(i>>2))*4;
      const nose=G(y-361,55)*G(x,29)*face;
      response.data[p]=255;
      response.data[p+1]=Math.round(221-84*wet-24*nose+18*stubble+5*fine);
      response.data[p+2]=0;
      response.data[p+3]=255;
    }
    // Leave broad anatomical shadows to the renderer. The jaw, the neck
    // and both ears use the same local skin base even in unlit previews.
    const baseLight=1-.004*neck-.007*nearEar;
    for(let k=0;k<3;k++){
      let color=skinBase[k]+grain;
      if(sideMask>.0001){
        const patch=pixel(cheek,850+sx,1070+sy,k);
        const midtone=[223,161,128][k];
        color+=sideMask*(patch-midtone)*.25;
      }
      if(face>.0001) {
        let base=faceRGB(fx,fy,k);
        const lid=G(y-top,1.32)*ease((1.03-abs(uEye))/.32);
        const arch=G(y-top+10,1.6)*ease((1.09-abs(uEye))/.37);
        const brow=G(y-249-6*uEye*uEye,10)*ease((axb-36)/22)*ease((127-axb)/29);
        const high=studio(gx,gy,k);
        // Keep only small-scale relief from the key-lit reference on the cheeks.
        const low=(studio(gx-2.7,gy,k)+studio(gx+2.7,gy,k)+studio(gx,gy-2.7,k)+studio(gx,gy+2.7,k))*.25;
        const micro=Math.min(14,Math.max(-14,high-low));
        const orbit=G(y-266,48)*G(axb-80,67);
        const photo=base+([6,12,16][k]+orbit*17)*ease((base-25)/90);
        const detail=high+([2,4,7][k]+orbit*5)*ease((high-25)/93);
        base=mix(photo,detail,.25+.75*features);
        // Diffuse tone correction fades continuously across the brow, 
        // cheek and lower lip without lightening pupils or the mouth crease.
        const tint=skinBase[k]+grain;
        const softNose=G(y-414,16)*G(axb,46);
        const upper=G(y-268,28)*G(axb-64,45)*ease((top-y)/12);
        base=mix(base,tint,Math.min(.88,.63*bare+.188*softNose+.093*upper));
        base+=G(y-251,17)*G(axb-112,17)*ease((base-49)/90)*6;
        base+=(.88-.43*features)*micro+3.1*fine;
        base+=brow*(1+13*noise(x*.78+y*.55,y*.32))-6*lid-3*arch;
        base+=lips*(12*noise(x*.58+1.6*sin(y*.08),y*.09)+8*noise(x*.97,y*.22));
        base+=lips*(k===0?2:-1);
        base-=G(y-(468-.00042*x*x),1.18)*ease((65-axb)/22)*9;
        if(aperture>0) {
          const pupil=ease((9.7-irisRadius)/2.0);
          const irisRGB=mix([43,43,45][k]+eyeDetail+8*G(eyeY-8,6),[12,10,9][k],pupil);
          const sparkle=114*G(eyeX+1.7,1.33)*G(eyeY+6,1.27)
                       +77*G(eyeX-1,1.08)*G(eyeY+5,1.18);
          base=mix(base,irisRGB,iris*.47)+iris*sparkle;
          base-=aperture*(1-iris)*(7+9*G(y-top,4));
        }
        color=mix(color,base,face);
      }
      color=(color+pores*(1-.92*wet))*baseLight;
      const val=mix(color,albedo+hairDetail-[0,23,39][k],stubble);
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
  const shade=1-inner*(.105*bowl+.198*canal+.061*fold)-.037*scapha*(slot%2===0?1:0);
  const grain= r<1.04 ? 9*noise(x*1.36,y*1.36)+5*noise(x*.42,y*.38)+
      4*noise(x*.17,y*.17)+2*noise(x*.07,y*.07) : 0;
  if(r<1.035)relief[j*N+i]+=grain*.011;
  if(!(i%4 || j%4)){
    const index=((j>>2)*1024+(i>>2))*4;
    response.data[index]=255; response.data[index+1]=222;
    response.data[index+3]=255;
  }
  for(let k=0;k<3;k++){
    const skinTone=mix(bins[a][k],bins[a+1][k],ease(f-a))+[2,-5,-4][k]*inner;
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

