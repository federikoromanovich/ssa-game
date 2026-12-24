// Tileable limewash, beech grain and stippled ball leather, in sRGB.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <string>

constexpr double tau = 6.283185307179586;
constexpr int side = 1024;

double hash(int x, int y) {
    uint32_t t = x*0x3c6ef35fu+y*0x2545f491u;
    t ^= t>>15;
    t *= 0xac4c1b51u;
    t ^= t>>13;
    return double(t)/4294967296.-.5;
}

double lerp(double a, double b, double u) {return a + (b-a)*u*u*(3-2*u);}

double noise(double x, double y, int w, int h) {
    x = (x - floor(x))*w;
    y = (y - floor(y))*h;
    int a = int(x), b = int(y);
    int c = (a+1)%w, d = (b+1)%h;
    return lerp(lerp(hash(a,b),hash(c,b),x-a), lerp(hash(a,d),hash(c,d),x-a),y-b);
}

void pixel(std::ofstream& file, double r, double g, double b) {
    for (double channel : {r,g,b}) file.put(char(int(std::clamp(channel,0.,255.))));
}

int main(int argc, char** argv) {
    if (argc != 2) return 2;
    std::string dir = std::string(argv[1]) + "/";
    std::ofstream paint(dir+"paint.rgb",std::ios::binary);
    std::ofstream wood(dir+"wood.rgb",std::ios::binary);
    std::ofstream rubber(dir+"rubber.rgb",std::ios::binary);
    for (int j=0; j<side; ++j) for (int i=0; i<side; ++i) {
        double x = double(i)/side, y = double(j)/side;
        double grit = hash(i,j);
        double wash = noise(x,y,7,9)*13 + noise(x,y,37,29)*9;
        double a = 243 + wash + noise(x,y,116,76)*8 + noise(x,y,350,410)*9 + grit*12;
        pixel(paint,a,a,a);
        double u = x + noise(x,y,6,3)*.039 + noise(x,y,28,5)*.004;
        double grain = sin(tau*50*u + noise(x,y,9,3)*9);
        double ring = pow(.5+.5*grain,5);
        double pores = noise(u,y,311,18);
        double t = 4+noise(u,y,71,3)*15 + noise(u,y,226,11)*19 + 21*pores +
                   noise(u,y,497,32)*13 - 13*ring + wash*.35 + grit*6;
        pixel(wood,241+.73*t,226+t,199+1.15*t);
        double dx = std::remainder(126*x+.5*(int(y*144+.5)%2),1.);
        double dy = std::remainder(144*y,1.);
        double r = std::sqrt(dx*dx+.79*dy*dy);
        double t2 = 249-46*std::clamp((r-.32)*6.,0.,1.)+grit*12+wash;
        pixel(rubber,t2,t2,t2);
    }
    return paint && wood && rubber ? 0 : 1;
}
