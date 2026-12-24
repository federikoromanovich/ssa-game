// Offline vertex visibility. Little-endian input: uint32 counts (vertices, triangles),
// float32 XYZ positions in metres, float32 XYZ normals, uint32 triangle triples.
// Output: one linear float32 per vertex, 1 = fully exposed to the hemisphere.
#include <algorithm>
#include <array>
#include <atomic>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <thread>
#include <vector>

namespace {
constexpr float radius = 1.15f;
constexpr float bias = 0.00035f;  // Smaller than the thinnest fittings.
constexpr int samples = 64;

struct Vec {
    float x, y, z;
    float operator[](int axis) const { return axis == 0 ? x : axis == 1 ? y : z; }
    Vec operator+(Vec v) const { return {x+v.x, y+v.y, z+v.z}; }
    Vec operator-(Vec v) const { return {x-v.x, y-v.y, z-v.z}; }
    Vec operator*(float s) const { return {x*s, y*s, z*s}; }
    float dot(Vec v) const { return x*v.x + y*v.y + z*v.z; }
    Vec cross(Vec v) const { return {y*v.z-z*v.y, z*v.x-x*v.z, x*v.y-y*v.x}; }
    Vec normalized() const { return *this * (1.f/std::sqrt(dot(*this))); }
};
static_assert(sizeof(Vec) == 12);

struct Triangle {
    Vec a, edge1, edge2, center;
};

struct Node {
    Vec lo, hi;
    uint32_t first = 0, last = 0;
    uint32_t left = 0, right = 0;
    int axis = 0;
    void include(Vec p) {
        lo = {std::min(lo.x,p.x), std::min(lo.y,p.y), std::min(lo.z,p.z)};
        hi = {std::max(hi.x,p.x), std::max(hi.y,p.y), std::max(hi.z,p.z)};
    }
};

std::vector<Triangle> triangles;
std::vector<Node> nodes;

uint32_t build(uint32_t first, uint32_t last) {
    uint32_t id = nodes.size();
    nodes.emplace_back();
    Node box{triangles[first].a, triangles[first].a};
    for (uint32_t i = first; i < last; ++i) {
        const auto &t = triangles[i];
        box.include(t.a);
        box.include(t.a + t.edge1);
        box.include(t.a + t.edge2);
    }
    if (last-first <= 6) {
        box.first = first;
        box.last = last;
    } else {
        Vec size = box.hi - box.lo;
        int axis = size.x > size.y ? 0 : 1;
        if (size.z > size[axis]) axis = 2;
        box.axis = axis;
        uint32_t mid = first + (last-first)/2;
        auto base = triangles.begin();
        std::nth_element(base+first, base+mid, base+last,
            [axis](const Triangle &a, const Triangle &b) { return a.center[axis] < b.center[axis]; });
        box.left = build(first, mid);
        box.right = build(mid, last);
    }
    nodes[id] = box;
    return id;
}

void trace(uint32_t id, Vec origin, Vec dir, Vec inv, float &limit) {
    const Node &box = nodes[id];
    float near = 0, far = limit;
    for (int k = 0; k < 3; ++k) {
        float a = (box.lo[k] - origin[k]) * inv[k];
        float b = (box.hi[k] - origin[k]) * inv[k];
        near = std::max(near, std::min(a,b));
        far = std::min(far, std::max(a,b));
    }
    if (near > far) return;
    if (box.left) {
        bool reverse = dir[box.axis] < 0;
        trace(reverse ? box.right : box.left, origin, dir, inv, limit);
        trace(reverse ? box.left : box.right, origin, dir, inv, limit);
        return;
    }
    // Both sides cast shadows, including the single-sided walls.
    for (uint32_t i = box.first; i < box.last; ++i) {
        const Triangle &t = triangles[i];
        Vec h = dir.cross(t.edge2);
        float determinant = t.edge1.dot(h);
        if (std::abs(determinant) < 1.e-13f) continue;
        Vec delta = origin - t.a;
        float u = delta.dot(h) / determinant;
        if (u < 0 || u > 1) continue;
        Vec q = delta.cross(t.edge1);
        float v = dir.dot(q) / determinant;
        if (v < 0 || u+v > 1) continue;
        float dist = t.edge2.dot(q) / determinant;
        if (dist > .00003f) limit = std::min(limit, dist);
    }
}

// Project a golden-angle disk onto the hemisphere. Shared directions keep
// neighbouring samples coherent on broad, nearly flat surfaces.
const auto rays = [] {
    std::array<Vec, samples> directions;
    for (int i = 0; i < samples; i++) {
        float angle = 2.39996323f*i + .37f;
        float area = (i+.5f)/samples;
        float r = std::sqrt(area);
        directions[i] = {r*std::cos(angle), r*std::sin(angle), std::sqrt(1-area)};
    }
    return directions;
}();

float reciprocal(float v) { return v == 0 ? 1.e30f : 1.f/v; }

float visibility(Vec p, Vec normal) {
    Vec n = normal.normalized();
    Vec x = n.cross(std::abs(n.y) < .92f ? Vec{0,1,0} : Vec{1,0,0}).normalized();
    Vec y = n.cross(x);
    Vec origin = p + n*bias;
    float sum = 0;
    for (Vec ray : rays) {
        Vec dir = x*ray.x + y*ray.y + n*ray.z;
        Vec inv{reciprocal(dir.x), reciprocal(dir.y), reciprocal(dir.z)};
        float distance = radius;
        trace(0, origin, dir, inv, distance);
        // A close contact carries more weight than a large distant wall.
        float d = distance/radius;
        float weight = (1.f-d)*(1.f-d)/(1.f+2.f*d);
        sum += 1.f-weight;
    }
    return sum/samples;
}

int invalid(const char *message) {
    std::fprintf(stderr, "gym visibility: %s\n", message);
    return 1;
}
}  // namespace

int main() {
    uint32_t count, faces;
    if (std::fread(&count, 4, 1, stdin) != 1 || std::fread(&faces, 4, 1, stdin) != 1)
        return invalid("missing counts");
    if (count > 10000000 || faces > 10000000) return invalid("unexpected mesh size");
    std::vector<Vec> pos(count), norm(count);
    if (std::fread(pos.data(), sizeof(Vec), count, stdin) != count ||
        std::fread(norm.data(), sizeof(Vec), count, stdin) != count)
        return invalid("missing positions or normals");
    for (uint32_t i = 0; i < count; ++i) {
        float length2 = norm[i].dot(norm[i]);
        if (!std::isfinite(pos[i].dot(pos[i])) || !std::isfinite(length2) || length2 <= 0)
            return invalid("invalid position or normal");
    }
    triangles.reserve(faces);
    for (uint32_t i = 0; i < faces; ++i) {
        uint32_t indices[3];
        if (std::fread(indices, 4, 3, stdin) != 3) return invalid("missing triangle");
        for (auto index : indices) if (index >= count) return invalid("index outside mesh");
        Vec a = pos[indices[0]], b = pos[indices[1]], c = pos[indices[2]];
        triangles.push_back({a, b-a, c-a, (a+b+c)*(1.f/3)});
    }
    std::vector<float> result(count, 1.f);
    if (faces) {
        build(0, faces);
        std::atomic<uint32_t> next{0};
        auto run = [&] {
            for (;;) {
                uint32_t start = next.fetch_add(128, std::memory_order_relaxed);
                if (start >= count) return;
                for (uint32_t i = start; i < std::min(count,start+128); ++i)
                    result[i] = visibility(pos[i], norm[i]);
            }
        };
        unsigned workers = std::min(8u, std::thread::hardware_concurrency());
        std::vector<std::thread> threads;
        for (unsigned i = 1; i < workers; ++i) threads.emplace_back(run);
        run();
        for (auto &t : threads) t.join();
    }
    if (std::fwrite(result.data(), 4, count, stdout) != count || std::fflush(stdout))
        return invalid("write failed");
}
