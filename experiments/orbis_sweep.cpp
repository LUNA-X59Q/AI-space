// Optional C++17 kernel for orbis_sweep.py. Units and order match gravity.py:
// AU, days, solar masses, star first. Read model inputs from the Python driver.
#include <algorithm>
#include <array>
#include <cmath>
#include <iomanip>
#include <iostream>

namespace {
struct Body {
    double m, x, y, vx, vy;
};
using System = std::array<Body, 5>;  // Lumen and four planets

// Gravity at the end of one step is also the starting gravity of the next.
// Save the two half-kicks for each pair in the same order as gravity.integrate.
struct Pair {
    double ix, iy, jx, jy;
};
using Kicks = std::array<Pair, 10>;

double gravity(const System& s, double mu, double half_dt, Kicks& kicks) {
    double potential = 0;
    int n = 0;
    for (std::size_t a = 1; a < s.size(); ++a) {
        const auto& i = s[a];
        for (std::size_t b = 0; b < a; ++b) {
            const auto& j = s[b];
            const double dx = j.x - i.x, dy = j.y - i.y;
            const double d2 = dx * dx + dy * dy;
            const double d = std::sqrt(d2);
            const double scale = mu * half_dt / (d2 * d);
            kicks[n++] = {scale * j.m * dx, scale * j.m * dy,
                          scale * i.m * dx, scale * i.m * dy};
            potential -= mu * i.m * j.m / d;
        }
    }
    return potential;
}

void kick(System& s, const Kicks& kicks) {
    int n = 0;
    for (std::size_t a = 1; a < s.size(); ++a) {
        auto& i = s[a];
        for (std::size_t b = 0; b < a; ++b) {
            auto& j = s[b];
            const auto& k = kicks[n++];
            i.vx += k.ix;
            i.vy += k.iy;
            j.vx -= k.jx;
            j.vy -= k.jy;
        }
    }
}

double energy(const System& s, double potential) {
    double kinetic = 0;
    for (const auto& b : s)
        kinetic += b.m * (b.vx * b.vx + b.vy * b.vy) / 2;
    return potential + kinetic;
}
}  // namespace

int main() {
    int steps, per_day, target;
    double mu, au_km;
    System s{};
    if (!(std::cin >> steps >> per_day >> target >> mu >> au_km >> s[0].m)
        || steps < 1 || per_day < 1 || target < 1 || target >= int(s.size()))
        return 1;

    double lo = 0, mass = s[0].m, px = 0, py = 0;
    for (int i = 1; i < int(s.size()); ++i) {
        auto& b = s[i];
        double a, t;
        if (!(std::cin >> b.m >> a >> t)) return 1;
        const double speed = std::sqrt(mu * (s[0].m + b.m) / a);
        b.x = a * std::cos(t);
        b.y = a * std::sin(t);
        b.vx = -speed * std::sin(t);
        b.vy = speed * std::cos(t);
        mass += b.m;
        px += b.m * b.vx;
        py += b.m * b.vy;
        if (i == target) lo = a;
    }
    for (auto& b : s) {
        b.vx -= px / mass;
        b.vy -= py / mass;
    }

    const double dt = 1.0 / per_day;
    Kicks kicks;
    const double start = energy(s, gravity(s, mu, dt / 2, kicks));
    double hi = lo, error = 0;
    for (int n = 0; n < steps; ++n) {
        kick(s, kicks);
        for (auto& b : s) {
            b.x += dt * b.vx;
            b.y += dt * b.vy;
        }
        const double potential = gravity(s, mu, dt / 2, kicks);
        kick(s, kicks);
        const double deviation = std::abs(energy(s, potential) / start - 1);
        if (!std::isfinite(deviation)) return 1;
        error = std::max(error, deviation);
        const double dx = s[target].x - s[0].x, dy = s[target].y - s[0].y;
        const double r = std::sqrt(dx * dx + dy * dy);
        lo = std::min(lo, r);
        hi = std::max(hi, r);
    }
    std::cout << std::setprecision(17) << (hi - lo) * au_km << ' ' << error << '\n';
}
