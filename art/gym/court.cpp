// Training court, in metres. The GLB maps (-4,-5) to (0,0), (+4,+5) to (1,1).
// Writes tightly packed RGB8: sRGB paint and linear AO/roughness/metallic.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <string>
#include <vector>

namespace {
constexpr int size = 4096;
constexpr double pi = 3.141592653589793;
using Pixels = std::vector<uint8_t>;

double mix(double a, double b, double t) { return a + (b - a) * t; }

double smooth(double t) {
    t = std::clamp(t, 0., 1.);
    return t * t * (3. - 2. * t);
}

uint8_t byte(double a) { return uint8_t(std::clamp(a + .5, 0., 255.)); }

// Coordinate-based noise keeps the same planks at any output resolution.
double random_at(int x, int y) {
    uint32_t v = uint32_t(x) * 0x4daa32e5u + uint32_t(y) * 0x9824bdbbu;
    v ^= v >> 16;
    v *= 0x94d049bbu;
    v ^= v >> 14;
    v *= 0xed5ad4bbu;
    v ^= v >> 15;
    return double(v) / 4294967296.;
}

double noise(double x, double z) {
    int i = int(std::floor(x)), j = int(std::floor(z));
    double u = smooth(x - i);
    return 2. * mix(mix(random_at(i, j), random_at(i+1, j), u),
                    mix(random_at(i, j+1), random_at(i+1, j+1), u),
                    smooth(z - j)) - 1.;
}

struct Color {
    double r, g, b;
    Color blend(Color other, double t) const {
        return {mix(r, other.r, t), mix(g, other.g, t), mix(b, other.b, t)};
    }
};

struct Plank {
    double tone, figure, pores, seam;
};

Plank parquet(double x, double z) {
    constexpr double width = 8. / 65.;
    double column = (x + 4.) / width;
    int i = int(column);
    double length = 1.65 + .72 * random_at(i, 13);
    double row = (z + 5.) / length + random_at(i, 11);
    int j = int(row);
    double u = column - i, v = row - j;
    double edge = std::min(width * std::min(u, 1.-u), length * std::min(v, 1.-v));
    double seam = 1. - smooth(edge / .0023);

    // A shallow cathedral in the growth rings. Run the fine grain along it.
    double a = random_at(i, j+100), b = random_at(i, j+200);
    double s = u - .2 - 1.7 * a + .032 * noise(7. * v, i+j);
    double t = (v - b) * (1. + a);
    double grain = std::sqrt(s*s + .54*t*t + .03) + .016 * noise(s*6., v*12.);
    double rings = std::cos(grain * (90. + 55.*b));
    double vein = smooth((rings - .15) * 1.2);
    double pores = noise(27.*grain + 19.*i, 42.*v) + .45 * noise(50.*u, 118.*v);
    double figure = 5.2 * noise(5.*grain, 7.*v + i) - 5.4 * (vein - .32);
    return {2.*random_at(i+17, j+300)-1., figure, pores, seam};
}

// Short rubber skid marks. Apply them mostly to the gloss of the lacquer.
std::vector<float> shoe_marks() {
    std::vector<float> marks(size * size);
    for (int n = 0; n < 180; ++n) {
        double x = 5.9 * (random_at(n, 21)-.5);
        double z = 9.0 * (random_at(n, 22)-.5);
        double angle = 2.*pi * random_at(n, 23);
        double turn = random_at(n, 24) * 3. - 1.5;
        double length = .025 + random_at(n, 25) * .19;
        double width = .004 + random_at(n, 26) * .02;
        double dark = .1 + std::pow(random_at(n, 27), 3);
        for (double d = 0; d < length; d += .0008) {
            double u = d / length, theta = angle + u * turn;
            double c = std::cos(theta), s = std::sin(theta);
            x += .0008*c;
            z += .0008*s;
            for (double w = -width; w <= width; w += .0009) {
                int i = int((.5 + (x - w*s)/8.) * size);
                int j = int((.5 + (z + w*c)/10.) * size);
                double rub = dark * std::sin(pi*u) * (1.-std::abs(w/width));
                rub *= .65 + .35 * noise(500.*w + n, u*6.);
                auto &m = marks[j*size+i];
                m = std::max(m, float(rub));
            }
        }
    }
    return marks;
}

struct Paint {
    Color color;
    double opacity, white;
};

Paint markings(double x, double z, double wear) {
    x = std::abs(x);
    z = std::abs(z);
    constexpr double side = 2.63, end = 4.45, hoop = 4.15, stripe = .016;
    constexpr double foul = 2.57, radius = .64;
    // Signed distances for the painted areas and the narrow stripes.
    double lane = x - mix(radius, 1.00, (z-foul)/(end-foul));
    double key = std::max(lane, foul-z);
    double circle = std::sqrt(x*x+z*z)-.74;
    double field = std::max(x-side, z-end);
    double d = std::min(std::abs(field), std::abs(x-3.115) + .004);
    d = std::min(d, std::max(z, x-side-.135));

    if (field <= 0.) {
        d = std::min({d, std::abs(circle), std::abs(key)});
        double dz = std::min(z-hoop, 0.);
        double arc = std::sqrt(x*x+dz*dz);
        d = std::min({d, std::abs(arc-2.37), std::abs(arc-.455)+.003});
        // The inner half of the free-throw circle is dashed.
        double line = std::abs(std::sqrt(x*x+(z-foul)*(z-foul))-radius);
        if (z > foul && line < .025) {
            double phase = std::atan2(z-foul, x) * 10. / pi;
            line = std::max(line, (.22 - std::abs(phase-std::round(phase))) * .20);
        }
        d = std::min(d, line);
        for (double y : {2.96, 3.32, 3.68, 3.80})
            d = std::min(d, std::max(std::abs(lane-.047)-.035, std::abs(z-y)+.003));
    }

    // Translucent enamel over beech. Paint is thinner near brushed edges.
    double white = smooth(.5 + (stripe - d - .0015 * wear) / .003);
    white *= .975 - .29 * smooth((wear-.67)*2.) - .09 * smooth(d/stripe);
    if (x > 3.03) return {{124, 68, 42}, 0., white};
    if (field > 0.) return {{35, 91, 174}, .86, white};
    if (key < 0. || circle < 0.) return {{164, 71, 45}, .65, white};
    return {{240, 171, 45}, .60, white};
}
} // namespace

int main(int argc, char **argv) {
    if (argc != 2) {
        std::fprintf(stderr, "Usage: court OUTPUT_DIRECTORY\n");
        return 2;
    }
    std::ofstream color(std::string(argv[1]) + "/court.rgb", std::ios::binary);
    std::ofstream orm(std::string(argv[1]) + "/varnish.rgb", std::ios::binary);
    if (!color || !orm) return 1;
    auto marks = shoe_marks();
    Pixels rgb(3 * size), varnish(3 * size);
    for (int j = 0; j < size; ++j) {
        for (int i = 0; i < size; ++i) {
            double x = 8. * ((i+.5)/size - .5), z = 10. * ((j+.5)/size - .5);
            Plank board = parquet(x, z);
            double wear = .65 * noise(221.*x, 231.*z) + .58 * noise(63.*x, 71.*z);
            double stain = noise(x*4.5, z*3.1);
            double brush = noise(x*85., z*7.);
            double rub = marks[j*size+i];
            Paint p = markings(x, z, wear);
            Color base = p.color.blend({252, 246, 223}, p.white);
            double tint = (board.tone*15. + board.figure*1.6 + board.pores*5.) *
                          (1.-p.opacity*.74) * (1.-p.white*.87);
            double patina = 3.*stain + 2.3*brush + 1.6*wear - 57.*rub;
            double indent = 1. - board.seam * (.22 - .065*p.white);
            rgb[i*3]   = byte((base.r + .9*tint + patina)*indent);
            rgb[i*3+1] = byte((base.g + tint + patina)*indent);
            rgb[i*3+2] = byte((base.b + .71*tint + patina)*indent);

            double rough = .294 + .022*board.tone + .014*stain + .022*brush
                           + .016*board.pores + .04*p.white + .12*board.seam + .16*rub;
            varnish[i*3]   = byte(255. - 38.*board.seam);
            varnish[i*3+1] = byte(255. * std::clamp(rough, .21, .43));
            varnish[i*3+2] = 0;
        }
        color.write(reinterpret_cast<const char*>(rgb.data()), rgb.size());
        orm.write(reinterpret_cast<const char*>(varnish.data()), varnish.size());
    }
    color.close();
    orm.close();
    return color && orm ? 0 : 1;
}
