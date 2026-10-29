// E213: two-layer 8-direction A* for router/core/guided.py (same moves and costs as its Python astar()).
// State = (layer, i, j, dir). Cost (mm) = length + bend (45 deg: b, 90 deg: 3b) + via v + k * lane[cell] * length.
#include <cstdint>
#include <cmath>
#include <queue>
#include <vector>
#include <cstring>
static const int DI[8] = {1, 1, 0, -1, -1, -1, 0, 1};
static const int DJ[8] = {0, 1, 1, 1, 0, -1, -1, -1};
extern "C" int astar2(int nx, int ny, const uint8_t* m0, const uint8_t* m1, const uint8_t* mv, const float* lane,
                      int sx, int sy, int slm, int gx, int gy, int glm, float H, float b, float v, float k, float hw,
                      long maxpops, int* out, int outcap, long* pops_out) {
    const uint8_t* M[2] = {m0, m1};
    long ncell = (long)nx * ny;
    if (ncell > 4000000) return -3;
    std::vector<float> g(ncell * 16, 1e30f);
    std::vector<uint8_t> par(ncell * 16, 255);   // parent's dir (0..7) + 8 if the move was a via; 255 = start
    typedef std::pair<float, int64_t> Q;
    std::priority_queue<Q, std::vector<Q>, std::greater<Q> > pq;
    auto hf = [&](int i, int j) {
        float dx = std::abs(i - gx), dy = std::abs(j - gy);
        float mx = dx > dy ? dx : dy, mn = dx > dy ? dy : dx;
        return (mx + 0.41421356f * mn) * H * hw;
    };
    auto idx = [&](int L, int i, int j, int d) { return (((int64_t)L * nx + i) * ny + j) * 8 + d; };
    for (int L = 0; L < 2; L++) {
        if (!((slm >> L) & 1)) continue;
        for (int d = 0; d < 8; d++) {
            int64_t s = idx(L, sx, sy, d);
            g[s] = 0; par[s] = 254;
            pq.push(Q(hf(sx, sy), s));
        }
    }
    long pops = 0;
    int64_t done = -1;
    const float SQ2 = 1.41421356f;
    while (!pq.empty()) {
        Q t = pq.top(); pq.pop();
        int64_t st = t.second;
        int d = st % 8; int64_t r = st / 8; int j = r % ny; r /= ny; int i = r % nx; int L = r / nx;
        float gc = g[st];
        if (t.first - hf(i, j) > gc + 1e-5f) continue;
        if (++pops > maxpops) { *pops_out = pops; return -2; }
        if (i == gx && j == gy && ((glm >> L) & 1)) { done = st; break; }
        const uint8_t* m = M[L];
        for (int q = 0; q < 5; q++) {
            int nd = (q == 0) ? d : (q == 1) ? (d + 1) % 8 : (q == 2) ? (d + 7) % 8 : (q == 3) ? (d + 2) % 8 : (d + 6) % 8;
            int di = DI[nd], dj = DJ[nd];
            int ni = i + di, nj = j + dj;
            if (ni < 0 || nj < 0 || ni >= nx || nj >= ny || m[(long)ni * ny + nj]) continue;
            if (di && dj && (m[(long)(i + di) * ny + j] || m[(long)i * ny + j + dj])) continue;
            int tt = (nd - d + 8) % 8;
            float turn = tt == 0 ? 0.f : ((tt == 1 || tt == 7) ? b : 3 * b);
            float sl = ((nd & 1) ? SQ2 : 1.f) * H;
            float ng = gc + sl + turn + k * lane[(long)ni * ny + nj] * sl;
            int64_t ns = idx(L, ni, nj, nd);
            if (ng < g[ns] - 1e-6f) { g[ns] = ng; par[ns] = (uint8_t)d; pq.push(Q(ng + hf(ni, nj), ns)); }
        }
        if (!mv[(long)i * ny + j] && !M[1 - L][(long)i * ny + j]) {
            int64_t ns = idx(1 - L, i, j, d);
            float ng = gc + v;
            if (ng < g[ns] - 1e-6f) { g[ns] = ng; par[ns] = (uint8_t)(d + 8); pq.push(Q(ng + hf(i, j), ns)); }
        }
    }
    *pops_out = pops;
    if (done < 0) return -1;
    std::vector<int> rev;
    int64_t st = done;
    while (true) {
        int d = st % 8; int64_t r = st / 8; int j = r % ny; r /= ny; int i = r % nx; int L = r / nx;
        rev.push_back(L); rev.push_back(i); rev.push_back(j);
        uint8_t p = par[st];
        if (p >= 254) break;
        if (p >= 8) { st = idx(1 - L, i, j, p - 8); }
        else { st = idx(L, i - DI[d], j - DJ[d], p); }
    }
    int n = (int)rev.size() / 3;
    if (n * 3 > outcap) return -3;
    for (int q = 0; q < n; q++) { out[q * 3] = rev[(n - 1 - q) * 3]; out[q * 3 + 1] = rev[(n - 1 - q) * 3 + 1]; out[q * 3 + 2] = rev[(n - 1 - q) * 3 + 2]; }
    return n;
}
