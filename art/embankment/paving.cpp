// Tileable sawn granite. The beveled stone blocks themselves are geometry.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>

double sample(int x,int y,int n){
    uint32_t v = (x%n)*179424673u + (y%n)*228017639u;
    v ^= v>>16;
    v *= 0x7feb352du;
    v ^= v>>15;
    v *= 0x846ca68bu;
    v ^= v>>16;
    return v / 4294967296.0 - 0.5;
}
double mix(double a,double b,double t){ return a+(b-a)*t*t*(3.-2.*t); }
double field(double x,double y,int n){
    x*=n;
    y*=n;
    int a=int(x),b=int(y);
    return mix(mix(sample(a,b,n),sample(a+1,b,n),x-a),
               mix(sample(a,b+1,n),sample(a+1,b+1,n),x-a),y-b);
}
int main(){
    const int size=1024;
    for(int y=0;y<size;y++) for(int x=0;x<size;x++){
        double u=double(x)/size, v=double(y)/size;
        double salt=sample(x,y,size), mica=field(u,v,428);
        double fault = field(u,v,7)*.09 + field(u,v,39)*.032;
        double vein = fabs(field(u+1.+fault,v+1.+fault,8));
        double t=189+field(u,v,6)*22+field(u,v,26)*26+field(u,v,154)*39+
                 42*salt + 52*mica - 29*exp(-vein*49) - (mica<-.32?36:0);
        double rust=field(u,v,73)*18;
        for(double c:{t+rust,t,t-rust}) std::putchar(int(std::clamp(c,0.,255.)));
    }
}
