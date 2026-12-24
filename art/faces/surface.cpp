// Object-space skin pigments and pores on the subdivided face. No photos,
// no directional illumination, crevice AO, eyeballs, brows or painted lashes.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <vector>
using namespace std;
using Pixel=array<unsigned char,3>;
struct Vertex{float u,v,x,y,z,lip,cavity;};
inline float sat(float x){return min(1.f,max(0.f,x));}
inline float smooth(float x){x=sat(x);return x*x*(3-2*x);}
inline float bell(float x,float w){return expf(-x*x/(w*w));}
inline float lerp(float a,float b,float t){return a+t*(b-a);}
inline unsigned char pack_channel(float x){return (unsigned char)clamp(x+.5f,0.f,255.f);}
inline float rnd(int x,int y,int z){
    uint32_t v=uint32_t(x)*0x863a56afu ^ uint32_t(y)*0xabde3421u ^ uint32_t(z)*0x262345d7u;
    v^=v>>16;v*=0x7feb352du;v^=v>>15;v*=0x846ca68bu;v^=v>>16;
    return float(v)/4294967296.f-.5f;
}
float noise(float a,float b,float c){
    int i=floorf(a),j=floorf(b),k=floorf(c);
    float x=smooth(a-i),y=smooth(b-j),z=smooth(c-k);
    auto f=[&](int h){
        return lerp(lerp(rnd(i,j,h),rnd(i+1,j,h),x),lerp(rnd(i,j+1,h),rnd(i+1,j+1,h),x),y);};
    return lerp(f(k),f(k+1),z);
}
int main(){
    int n,m,W,kind;
    if(scanf("%d %d %d %d",&n,&m,&W,&kind)!=4)return 2;
    getchar();
    vector<Vertex> v(n);
    vector<array<int,3>> faces(m);
    if(fread(v.data(),sizeof(Vertex),n,stdin)!=n||fread(faces.data(),12,m,stdin)!=m)return 1;
    int N=W*W;
    vector<Pixel> tex(N),normal(N);
    vector<float> relief(N),rough(N);
    vector<unsigned char> used(N);
    const bool sl=kind==0, ginger=kind==3;
    const Pixel pigment[]={{225,170,146},{210,145,116},{196,132,100},{238,180,148}};
    const Pixel mouth[]={{186,104,104},{165,93,85},{151,80,74},{201,112,110}};
    for(auto &tri:faces){
        auto A=v[tri[0]],B=v[tri[1]],C=v[tri[2]];
        float det=(B.u-A.u)*(C.v-A.v)-(C.u-A.u)*(B.v-A.v);
        if(fabs(det)<1.e-14f)continue;
        float idet=1.f/det;
        int x0=max(0,int(min({A.u,B.u,C.u})*W)),x1=min(W-1,int(max({A.u,B.u,C.u})*W));
        int y0=max(0,int(min({A.v,B.v,C.v})*W)),y1=min(W-1,int(max({A.v,B.v,C.v})*W));
        for(int j=y0;j<=y1;++j)for(int i=x0;i<=x1;++i){
            float U=(i+.5f)/W-A.u,V=(j+.5f)/W-A.v;
            float b=(U*(C.v-A.v)-V*(C.u-A.u))*idet,c=(V*(B.u-A.u)-U*(B.v-A.v))*idet,a=1-b-c;
            if(min({a,b,c})<-.00001f)continue;
            int k=j*W+i;
            float x=a*A.x+b*B.x+c*C.x,y=a*A.y+b*B.y+c*C.y,z=a*A.z+b*B.z+c*C.z;
            float lip=smooth(a*A.lip+b*B.lip+c*C.lip),cavity=smooth(a*A.cavity+b*B.cavity+c*C.cavity);
            float X=abs(x),front=smooth((z-93)/65);
            float r0=kind*21;
            float fine=noise(x*1.72f+r0,y*1.72f,z*1.72f);
            float med=noise(x*.73f,y*.73f+r0,z*.73f);
            float spots=noise(x*.25f,y*.25f,z*.25f+r0);
            float variation=noise(x*.054f+r0,y*.054f,z*.054f);
            float blotch=noise(x*.11f,y*.11f+r0,z*.11f);
            float pores=min(1.f,max(0.f,(med-.16f)*3.1f));
            float dry=noise(1.46f*x,.25f*y,.22f*z);
            float cheeks=bell(X-105,54)*bell(y-371,53)*front;
            float nose=bell(x,44)*bell(y-(sl?388:398),32)*front;
            float lid=bell(X-(sl?78:82),40)*bell(y-(sl?294:304),28)*front;
            float warm=cheeks+.91f*nose+.65f*bell(X-193,28)*bell(y-353,57);
            float freckles=smooth((spots-.28f)*7)*(.34f+.66f*smooth(variation*3+.4f))*
                   (ginger?(.8f*cheeks+.66f*bell(y-360,41)*front):cheeks*.22f);
            float beard=bell(y-511,70)*front*(1.f-lip)*(sl?.07f:(ginger?.15f:.38f));
            float grain=10*fine+8*med+6*blotch+5*spots+6*variation-10*pores;
            grain+=lip*dry*17-42*freckles-31*beard*pores;
            if(kind==1)grain-=80*bell(x-101,3.8)*bell(y-151,3.5)*front;
            float neck=smooth((y-560)/100);
            float shift[3]={5*warm-lid*7-10*beard,-6*warm-lid*13-5*beard,-3*warm-6*lid};
            for(int t=0;t<3;++t){
                float value=pigment[kind][t]+shift[t]+(t==0?4:-4)*variation-6*neck;
                value=lerp(value,mouth[kind][t],lip*(.625f+.19f*bell(y-(sl?468:483),14)));
                tex[k][t]=pack_channel(lerp(value+grain,t==0?96:40,cavity));
            }
            rough[k]=sat(.74f-.12f*nose-.10f*lid-.18f*lip+.12f*med+.09f*variation-.2f*cavity);
            relief[k]=.26f*med+.18f*fine-.37f*pores+.06f*blotch+lip*dry*.46f;
            used[k]=1;
        }
    }
    for(int k=W;k<N-W;k++)if(used[k]){
        float x=.41f*(relief[k-1]-relief[k+1]),y=.41f*(relief[k-W]-relief[k+W]);
        float d=127.f/sqrtf(1+x*x+y*y);
        normal[k]={pack_channel(128+x*d),pack_channel(128+y*d),pack_channel(128+d)};
    }
    // Extend chart borders through the first mip levels.
    for(int t=1;t<=18;++t)for(int k=W;k<N-W;++k)if(!used[k]){
        for(int q:{k-1,k+1,k-W,k+W})if(used[q]==t){
            used[k]=t+1;tex[k]=tex[q];normal[k]=normal[q];rough[k]=rough[q];break;
        }
    }
    for(int k=0;k<N;k++)if(!used[k]){
        tex[k]=pigment[kind];normal[k]={128,128,255};rough[k]=.74f;
    }
    fwrite(tex.data(),3,N,stdout);
    fwrite(normal.data(),3,N,stdout);
    vector<Pixel> response;
    const int stride=W/1024;
    for(int j=0;j<W;j+=stride)for(int i=0;i<W;i+=stride){
        float r=0;
        for(int y=0;y<stride;y++)for(int x=0;x<stride;x++)r+=rough[(j+y)*W+i+x];
        response.push_back({255,pack_channel(255*r/(stride*stride)),0});
    }
    fwrite(response.data(),3,response.size(),stdout);
}
