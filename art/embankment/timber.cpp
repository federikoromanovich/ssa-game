// Four-metre periodic larch deck. Raw RGB8: sRGB albedo, ORM and OpenGL normal.
// The first board is uninterrupted, so its grain can also wrap around bench slats.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <string>
#include <vector>

namespace {
constexpr int boards = 24;
constexpr double tile = 4000; // millimetres
constexpr double tau = 6.283185307179586;

double rnd(int i, int j) {
    uint32_t n = 0x9e3779b9u * i + 0x85ebca6bu * j + 0x249d71abu;
    n ^= n >> 16;
    n *= 0x7feb352du;
    n ^= n >> 15;
    n *= 0x846ca68bu;
    n ^= n >> 16;
    return n / 4294967296.0;
}

double mix(double x, double y, double t) { return x + (y-x)*t; }
double ease(double t) { return t*t*(3.-2.*t); }
double ramp(double lo, double hi, double x) {
    return ease(std::clamp((x-lo)/(hi-lo), 0., 1.));
}
double wrap(double x) { return x-std::floor(x+.5); }

// Signed lattice noise periodic along the board. Leave U free for bending grain.
double noise(double x, double v, int period) {
    int i = int(std::floor(x));
    double y = v*period;
    int j = int(y);
    int k = (j+1)%period;
    double t = ease(x-i);
    return mix(mix(rnd(i,j),rnd(i+1,j),t), mix(rnd(i,k),rnd(i+1,k),t), ease(y-j))-.5;
}

struct RGB {
    uint8_t c[3];
    RGB() = default;
    RGB(double r, double g, double b) : c{byte(r),byte(g),byte(b)} {}
    static uint8_t byte(double x) { return uint8_t(std::clamp(x+.5, 0., 255.)); }
};

struct Surface {
    RGB wood, orm;
    float height;
};

Surface sample(double u, double v) {
    int board = int(u*boards);
    double x = u*boards-board;
    // End joints staggered on a half-metre joist grid. A second joint on short planks.
    int count = board%3 == 2 ? 2 : 1;
    double joint = wrap((v-(board*3%8)*.125)*count)/count;
    double end = board == 0 ? tile : std::abs(joint)*tile;
    int piece = board + (count == 2 && wrap(v-(board*3%8)*.125) < 0 ? boards : 0);
    int seed = 193*(piece+1);
    double tint = rnd(seed,2)-.5, honey = rnd(seed,3)-.5;
    double grit = noise(x*117+seed,v,3024);
    double dust = noise(x*29+seed,v,508);
    double wash = noise(x*4+seed,v,23);

    // Grain fans out around elliptical knots and rejoins on the far side.
    double bend = 0, knot = 0, heart = 0;
    for (int n=0; n<3; ++n) {
        double dy = wrap(v-(n+rnd(board,17+n))/3.)*boards;
        if (std::abs(dy) > 1.4) continue;
        double dx = x-rnd(board,n+77);
        double scale = .32+.74*rnd(board,31+n);
        dy *= .38+.24*rnd(board,n+33);
        dx += dy*(rnd(board,51+n)-.5)*.51;
        double d2 = (dx*dx+dy*dy)/(scale*scale);
        bend += dx*1.28*std::exp(-d2*20.);
        double r = std::sqrt(d2)+.007*dust;
        double rings = std::cos(125*r);
        knot += (1-ramp(.06,.17,r))*(.5+.47*rings);
        heart += 1-ramp(.048,.068,r);
    }
    double wave = noise(seed+x*1.8,v,6)*.14 + noise(seed+x*5,v,15)*.024;
    double grain = x - bend + wave + noise(seed+x*11,v,57)*.007;
    double late = grain*(9.+6.*rnd(board,27)) + noise(seed+grain*5,v,5)*1.6;
    double growth = .5+.5*std::cos(tau*late);
    double vein = growth*growth*growth;
    double fibre = noise(seed+grain*63,v,27);
    double pores = noise(seed+grain*95,v,115);
    double score = ramp(.31,.49,noise(seed+grain*56,v,11));
    double scratch = ramp(.34,.48,noise(seed+x*90,v,42)+.10*dust);

    // Sun-bleached bevel on each edge. Recessed gaps stay dark in albedo and AO.
    double side = std::min(x,1.-x)*tile/boards;
    double edge = std::min(side,end)+.6*grit+.55*dust+.46*fibre;
    double gap = 1.-ramp(1.05,2.95,edge);
    double bevel = 1.-ramp(1.8,5.25,edge);
    double attrition = (1.-ramp(3.,10.,edge))*(1.-gap);
    double dark = 1.-ramp(.3,11.,end);
    double shade = 33*tint + 18*wash + 25*noise(seed+grain*8,v,4)
                 + 31*fibre + 19*pores + 10*dust + 8*grit - 18*vein
                 - 22*knot - 52*heart - 34*score + 34*scratch + 15*attrition - 20*dark;
    double patina = 18*noise(seed+x*2,v,4) + 10*wash;
    double red = 154+shade+10*honey;
    double green = 104+.86*shade+.32*patina;
    double blue = 68+.73*shade+.58*patina-15*honey;
    double height = .052*grit+.13*pores+.21*fibre-.086*vein-.23*score
                  - .12*scratch-.30*heart-1.6*bevel-2.6*gap+.31*wash;
    double rough = .315+.11*tint+.1*wash+.13*fibre+.08*grit+.06*vein
                 + .09*scratch+.13*score+.12*heart+.2*bevel+.29*gap;
    double ao = 1.-.71*gap-.12*bevel-.065*score;

    // Countersunk fasteners with a dark slot and a weathered halo at butt joints.
    if (end < 68) {
        double fx = (x-(joint<0 ? .77 : .23))*tile/boards;
        double fy = end-38.+6.*(rnd(board,108)-.5);
        double d = std::sqrt(fx*fx+fy*fy);
        double rim = 1.-ramp(4.5,8.,d);
        double cap = 1.-ramp(3.2,5.3,d);
        double angle = tau*rnd(board,52);
        double slot = 1.-ramp(.28,1.3,std::abs(std::cos(angle)*fx+std::sin(angle)*fy));
        double steel = 136.-88.*slot+27*grit;
        double stain = 1.-.62*rim-.16*(1.-ramp(6.,17.+dust*6,d));
        red = mix(red*stain,steel,cap);
        green = mix(green*stain,steel*.95,cap);
        blue = mix(blue*stain,steel*.9,cap);
        height += -1.15*rim+cap*(1.09-.55*slot);
        rough = mix(rough,.26+.16*slot,cap);
        ao -= .29*rim-.24*cap;
    }
    double k = 1.-.82*gap;
    return {{k*red,k*green,k*blue},{255*ao,255*rough,0},float(height)};
}

bool write(const std::string& path, const std::vector<RGB>& pixels) {
    std::ofstream out(path,std::ios::binary);
    out.write(reinterpret_cast<const char*>(pixels.data()), pixels.size()*sizeof(RGB));
    out.close();
    return out.good();
}
} // namespace

int main(int argc, char** argv) {
    if (argc != 2 && argc != 3) return 2;
    const std::string dir = std::string(argv[1])+"/";
    if (argc==3 && std::string(argv[2])!="2048" && std::string(argv[2])!="4096") return 2;
    const int size = argc==3 && std::string(argv[2])=="4096" ? 4096 : 2048;
    std::vector<float> h(size*size);
    std::vector<RGB> wood(size*size), grain(size*size);
    for (int y=0; y<size; ++y) for (int x=0; x<size; ++x) {
        Surface s = sample((x+.5)/size,(y+.5)/size);
        int i = y*size+x;
        wood[i] = s.wood;
        grain[i] = s.orm;
        h[i] = s.height;
    }
    if (!write(dir+"wood.rgb",wood) || !write(dir+"grain.rgb",grain)) return 1;
    // Centred differences wrap around both axes. Image rows grow down, tangent Y up.
    auto height = [&](int x, int y) { return h[(y+size)%size*size+(x+size)%size]; };
    for (int y=0; y<size; ++y) for (int x=0; x<size; ++x) {
        double nx = height(x-1,y)-height(x+1,y);
        double ny = height(x,y+1)-height(x,y-1);
        double nz = 2.*tile/size;
        double f = 127.5/std::sqrt(nx*nx+ny*ny+nz*nz);
        wood[y*size+x] = RGB(127.5+nx*f,127.5+ny*f,127.5+nz*f);
    }
    return write(dir+"fibers.rgb",wood) ? 0 : 1;
}
