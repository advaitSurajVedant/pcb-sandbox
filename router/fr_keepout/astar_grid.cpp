// E321: multi-source weighted A* on a cost grid (8 directions, no corner cutting). Built by scripts/build_astar.sh.
// cost: H*W floats, inf = wall. srcs: ns cell indices (i*W+j). Returns path length written to out (source ... goal),
// -1 = no path (queue empty), -2 = pop cap hit, -3 = goal or all sources blocked. *popped gets the pop count.
#include <queue>
#include <vector>
#include <cmath>
#include <cstdint>
extern "C" int astar_grid(const float* cost, int H, int W, const int* srcs, int ns, int gi, int gj, float hw,
                          int* out, int maxout, long maxpops, long* popped) {
    typedef std::pair<float, int> Q;
    std::priority_queue<Q, std::vector<Q>, std::greater<Q> > pq;
    std::vector<float> dist((size_t)H * W, INFINITY);
    std::vector<int> prev((size_t)H * W, -1);
    int goal = gi * W + gj;
    if (!std::isfinite(cost[goal])) return -3;
    auto h = [&](int i, int j) {
        float a = std::abs(i - gi), b = std::abs(j - gj);
        return hw * (std::max(a, b) + 0.414f * std::min(a, b));
    };
    int any = 0;
    for (int k = 0; k < ns; k++) {
        int s = srcs[k];
        if (!std::isfinite(cost[s])) continue;
        dist[s] = 0; any = 1;
        pq.push(Q(h(s / W, s % W), s));
    }
    if (!any) return -3;
    long pops = 0;
    static const int DI[8] = {0, 1, 1, 1, 0, -1, -1, -1}, DJ[8] = {1, 1, 0, -1, -1, -1, 0, 1};
    while (!pq.empty()) {
        Q t = pq.top(); pq.pop();
        int c = t.second, ci = c / W, cj = c % W;
        float dc = dist[c];
        if (t.first > dc + h(ci, cj) + 1e-3f) continue;
        if (c == goal) {
            int n = 0;
            for (int x = c; x >= 0 && n < maxout; x = prev[x]) out[n++] = x;
            for (int a = 0, b = n - 1; a < b; a++, b--) { int tmp = out[a]; out[a] = out[b]; out[b] = tmp; }
            *popped = pops;
            return n;
        }
        if (++pops > maxpops) { *popped = pops; return -2; }
        for (int d = 0; d < 8; d++) {
            int ni = ci + DI[d], nj = cj + DJ[d];
            if (ni < 0 || nj < 0 || ni >= H || nj >= W) continue;
            float cc = cost[(size_t)ni * W + nj];
            if (!std::isfinite(cc)) continue;
            bool diag = DI[d] && DJ[d];
            if (diag && (!std::isfinite(cost[(size_t)ci * W + nj]) || !std::isfinite(cost[(size_t)ni * W + cj]))) continue;
            float nc = dc + (diag ? 1.414f : 1.0f) * cc;
            int ni_ = ni * W + nj;
            if (nc < dist[ni_]) {
                dist[ni_] = nc; prev[ni_] = c;
                pq.push(Q(nc + h(ni, nj), ni_));
            }
        }
    }
    *popped = pops;
    return -1;
}
