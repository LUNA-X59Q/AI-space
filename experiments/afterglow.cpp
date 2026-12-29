// Optional C++17 implementation of fireflies.py's Euler step and an RK4 check.
// Python supplies the same 32 phases and frequencies to both implementations.
#include <array>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <vector>

namespace {
constexpr int n = 32;
using State = std::array<double, n>;

double derivative(const State& phase, const State& omega, double k, State& rate) {
    State sine, cosine;
    double s = 0, c = 0;
    for (int i = 0; i < n; ++i) {
        sine[i] = std::sin(phase[i]);
        cosine[i] = std::cos(phase[i]);
        s += sine[i];
        c += cosine[i];
    }
    s /= n;
    c /= n;
    for (int i = 0; i < n; ++i)
        rate[i] = omega[i] + k * (s * cosine[i] - c * sine[i]);
    return std::hypot(s, c);
}

State offset(const State& phase, double dt, const State& rate) {
    State result;
    for (int i = 0; i < n; ++i) result[i] = phase[i] + dt * rate[i];
    return result;
}
}  // namespace

int main() {
    State phase, omega, a, b, c, d;
    int order, hz, seconds, window, samples;
    double k;
    std::cout << std::setprecision(17);
    while (std::cin >> order >> hz >> seconds >> window >> samples >> k) {
        if ((order != 1 && order != 4) || hz <= 0 || seconds <= 0 ||
            window <= 0 || seconds % window) return 1;
        for (auto& x : phase) if (!(std::cin >> x)) return 1;
        for (auto& w : omega) if (!(std::cin >> w)) return 1;
        const double dt = 1.0 / hz;
        std::vector<double> means;
        double total = 0;
        for (int step = 0; step <= seconds * hz; ++step) {
            const double r = derivative(phase, omega, k, a);
            if (samples && step % hz == 0) {
                std::cout << r << ' ';
                if (samples == 2) for (double x : phase) std::cout << x << ' ';
            }
            // R(T) is displayed but excluded from Euler's [T-10, T) window.
            if (step == seconds * hz) break;
            if (order == 1) {
                total += r;
                phase = offset(phase, dt, a);
            } else {
                // Integrate the observable R with the same RK4 weights.
                const double r2 = derivative(offset(phase, dt/2, a), omega, k, b);
                const double r3 = derivative(offset(phase, dt/2, b), omega, k, c);
                const double r4 = derivative(offset(phase, dt, c), omega, k, d);
                total += (r + 2*r2 + 2*r3 + r4) / 6;
                for (int i = 0; i < n; ++i)
                    phase[i] += (dt/6) * (a[i] + 2*b[i] + 2*c[i] + d[i]);
            }
            if ((step + 1) % (window * hz) == 0) {
                means.push_back(total / (window * hz));
                total = 0;
            }
        }
        for (double mean : means) std::cout << mean << ' ';
        std::cout << '\n';
    }
}
