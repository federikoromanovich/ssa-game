// Vertex occlusion baker. Surface points, normals and indices from build.py,
// metres, little endian. Rays stop at local clothing/skin scale.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <vector>
#include <thread>
#include <atomic>
#include <cstdint>
using namespace std;
struct Vec {
    float x,y,z;
    float at(int i) const {return i==0?x:i==1?y:z;}
    Vec operator+(Vec b)const{return {x+b.x,y+b.y,z+b.z};}
    Vec operator-(Vec b)const{return {x-b.x,y-b.y,z-b.z};}
    Vec operator*(float s)const{return {x*s,y*s,z*s};}
    float dot(Vec b) const {return x*b.x+y*b.y+z*b.z;}
    Vec cross(Vec b)const{return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
    Vec unit()const{return *this*(1.f/sqrtf(max(1.e-24f,dot(*this))));}
};
struct Tri {Vec p,e,f,center;};
struct Box {
    Vec lo={10,10,10},hi={-10,-10,-10};
    int a=0,b=0,start=0,end=0;
    void add(Vec p){
        lo={min(lo.x,p.x),min(lo.y,p.y),min(lo.z,p.z)};
        hi={max(hi.x,p.x),max(hi.y,p.y),max(hi.z,p.z)};
    }
};
vector<Tri> ts;
vector<Box> boxes;
int make_tree(int l,int r){
    int id=int(boxes.size());boxes.emplace_back();
    Box b;
    for(int i=l;i<r;i++){auto &t=ts[i];b.add(t.p);b.add(t.p+t.e);b.add(t.p+t.f);}
    if(r-l<=7){b.start=l;b.end=r;}
    else{
        Vec extent=b.hi-b.lo;
        int k=extent.x>extent.y ? 0:1;
        if(extent.z>extent.at(k))k=2;
        int m=(l+r)/2;
        nth_element(ts.begin()+l,ts.begin()+m,ts.begin()+r,[k](const Tri& a,const Tri& b){
            return a.center.at(k)<b.center.at(k);});
        b.a=make_tree(l,m);b.b=make_tree(m,r);
    }
    boxes[id]=b;return id;
}
void intersect(int id,Vec p,Vec d,Vec inv,float& limit){
    const Box& b=boxes[id];
    float lo=0,hi=limit;
    for(int i=0;i<3;i++){
        float a=(b.lo.at(i)-p.at(i))*inv.at(i),z=(b.hi.at(i)-p.at(i))*inv.at(i);
        lo=max(lo,min(a,z));hi=min(hi,max(a,z));
    }
    if(hi<lo)return;
    if(b.a){intersect(b.a,p,d,inv,limit);intersect(b.b,p,d,inv,limit);return;}
    for(int i=b.start;i<b.end;i++){
        const auto& t=ts[i];Vec h=d.cross(t.f);float det=t.e.dot(h);
        if(fabsf(det)<1.e-13f)continue;
        Vec q=p-t.p;
        float u=q.dot(h)/det;
        if(u<0||u>1)continue;
        Vec v=q.cross(t.e);
        float w=d.dot(v)/det;
        if(w<0||w>1-u)continue;
        float dist=t.f.dot(v)/det;
        if(dist>0.00006f)limit=min(limit,dist);
    }
}
int main(){
    uint32_t count,nt;
    if(fread(&count,4,1,stdin)!=1||fread(&nt,4,1,stdin)!=1)return 1;
    vector<Vec> pos(count),norm(count);
    if(fread(pos.data(),12,count,stdin)!=count||fread(norm.data(),12,count,stdin)!=count)return 2;
    vector<uint32_t> indices(nt*3);
    if(fread(indices.data(),4,nt*3,stdin)!=nt*3)return 3;
    for(unsigned i=0;i<nt*3;i+=3){
        Vec a=pos.at(indices[i]),b=pos.at(indices[i+1]),c=pos.at(indices[i+2]);
        ts.push_back({a,b-a,c-a,(a+b+c)*(1.f/3)});
    }
    make_tree(0,nt);
    vector<float> ao(count);
    atomic<unsigned> next{0};
    auto work=[&](){
        for(;;){
            unsigned lo=next.fetch_add(256);if(lo>=count)break;
            for(unsigned i=lo;i<min(count,lo+256);++i){
                Vec n=norm[i],p=pos[i]+n*.00048f;
                Vec x=n.cross(abs(n.y)>.92f?Vec{1,0,0}:Vec{0,1,0}).unit(),y=n.cross(x);
                float sum=0;
                constexpr int rays=40;
                for(int r=0;r<rays;r++){
                    float a=2.39996323f*r+.003f,rad=sqrtf((r+.5f)/rays);
                    Vec d=n*sqrtf(1-rad*rad)+x*(cosf(a)*rad)+y*(sinf(a)*rad);
                    Vec inv={1/d.x,1/d.y,1/d.z};
                    float limit=.078f;
                    intersect(0,p,d,inv,limit);
                    sum+=1.f-sqrtf(limit/.078f);
                }
                ao[i]=sum/rays;
            }
        }
    };
    vector<thread> threads;
    for(int i=0;i<5;i++)threads.emplace_back(work);
    work();for(auto& t:threads)t.join();
    fwrite(ao.data(),4,count,stdout);
}
