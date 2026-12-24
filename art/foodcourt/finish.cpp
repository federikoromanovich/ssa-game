// Surface samples in sRGB, tileable in two axes. The tile is one metre across.
#include <cstdint>
#include <cmath>
#include <algorithm>
#include <fstream>
#include <string>

constexpr double tau = 6.28318530718;
double seed(int i, int j) {
    uint32_t v=i*0x3c6ef35fu+j*0x8da6b343u;
    v^=v>>15; v*=0x846ca68bu; v^=v>>16;
    return v/4294967296.-.5;
}
double mix(double a,double b,double t) { return a+(b-a)*t*t*(3.-2.*t); }
double n(double x,double y,int sx,int sy){
    x=(x-floor(x))*sx; y=(y-floor(y))*sy;
    int a=x,b=y,c=(a+1)%sx,d=(b+1)%sy;
    return mix(mix(seed(a,b),seed(c,b),x-a),mix(seed(a,d),seed(c,d),x-a),y-b);
}
void sample(std::ofstream& file,double r,double g,double b) {
    for(double channel:{r,g,b}) file.put(char(int(std::clamp(channel,0.,255.))));
}
int main(int argc,char** argv){
    if(argc!=2) return 1;
    auto stream=[&](const std::string& k){ return std::ofstream(std::string(argv[1])+"/"+k+".rgb",std::ios::binary); };
    auto cloth=stream("cloth"),leather=stream("leather"),oak=stream("wood"),steel=stream("metal");
    auto tile=stream("tile"),stone=stream("stone"), terrazzo=stream("terrazzo");
    for(int j=0;j<2048;j++)for(int i=0;i<2048;i++){
        double x=i/2048.,y=j/2048.;
        double dust=seed(i,j), low=n(x,y,9,10), fine=n(x,y,184,184);
        double u=x+n(x,y,6,3)*.035+n(x,y,34,11)*.006+n(x,y,159,27)*.0011;
        double growth=pow(.5+.5*cos(u*tau*84+5*n(x,y,9,7)),4.);
        double fibres=n(u,y,677,21)*25+n(u,y,177,6)*22;
        double l=228+18*low-18*growth+fibres+12*dust+n(u,y,1284,197)*28;
        sample(oak,l+12,l-7,l-25);
        double base=204+low*18+fine*12+18*dust;
        double quartz=std::max(n(x,y,104,121),n(x,y,40,47));
        double chip=quartz>.313?seed(int(x*23),int(y*32))*148-31:0;
        double chalk=n(x,y,245,242)<-.32?-32:0.;
        double light=base+chip+chalk;
        sample(terrazzo,light+17,light+6,light-12);
        sample(stone,base-4,base-7,base-8);
        if(i>=1024 || j>=1024) continue;
        double a=244+16*dust+31*n(x,y,32,1512)+9*n(x,y,4,50);
        sample(steel,a-5,a-3,a);
        double thread=sin(tau*324*x)*sin(tau*324*y);
        double weave=228+thread*24+sin((x+y)*tau*278)*9+low*14+dust*16;
        sample(cloth,weave,weave,weave);
        double skin=235+n(x,y,459,522)*32+dust*12+7*low;
        sample(leather,skin,skin,skin);
        double glaze=242+low*14+fine*6+dust*9;
        sample(tile,glaze,glaze,glaze);
    }
    return cloth && leather && oak && steel && tile && stone && terrazzo ? 0:2;
}
