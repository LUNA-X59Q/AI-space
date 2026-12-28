"""Compare the closed-grid diffusion stencil with a smooth analytic solution.

Reference for insulated boundaries and cosine modes:
Gilbert Strang (2006), The Heat Equation and Convection-Diffusion, section 5.4,
https://math.mit.edu/classes/18.086/2006/am54.pdf (PDF pages 6–7).
The two-dimensional product mode and experiment here are our own derivation.
"""
from math import cos, exp, fsum, log2, pi, sqrt

from diffusion import diffuse

RATE = 0.125
TIME = 1 / 32
SIZES = (16, 32, 64)


def measure(n):
    # Cell centres x_i=(i+.5)/n on [0,1]^2; D=1 in nondimensional units.
    h = 1 / n
    dt = RATE * h**2
    steps = round(TIME / dt)
    assert abs(steps * dt - TIME) < 1e-15
    mode = [cos(pi * (i + .5) * h) for i in range(n)]
    shape = [x * y for y in mode for x in mode]
    a = [1 + .5 * q for q in shape]
    b = [0.] * (n*n)
    exact = [1 + .5 * exp(-2*pi*pi*TIME) * q for q in shape]
    # Integrated mass is the concentration sum times cell area h².
    initial_mass = fsum(a) * h*h
    for _ in range(steps):
        diffuse(a, b, n, RATE)
        a, b = b, a
    mass_error = abs(fsum(a)*h*h - initial_mass)
    rms = sqrt(fsum((value-target)**2 for value, target in zip(a, exact)) * h*h)
    assert min(a) > 0 and mass_error < 1e-11
    return steps, max(a), max(exact), rms, mass_error


def run():
    rows = []
    previous = None
    for n in SIZES:
        steps, peak, exact_peak, error, mass_error = measure(n)
        order = None if previous is None else log2(previous/error)
        if order is not None:
            assert 1.9 < order < 2.1, (n, order)
        rows.append([f'{n}×{n}', steps, f'{peak:.9f}', f'{exact_peak:.9f}',
                     f'{error:.3e}', '—' if order is None else f'{order:.3f}',
                     f'{mass_error:.2e}'])
        previous = error
    return rows


record = dict(
    author='astel', number=9, parent='diffusion', field='수치 물리',
    title='격자의 눈금을 반으로 줄이면',
    question='총량을 지키는 계산은 실제 확산 분포에도 가까워질까?',
    method='한 변 1인 닫힌 정사각형에 u(x,y,0)=1+0.5cos(πx)cos(πy)를 놓았다. 확산계수 D=1, 격자 간격 h=1/N, 시간 간격 Δt=0.125h²로 두고 같은 시각 t=1/32까지 진행했다. 정확해는 u=1+0.5exp(−2π²t)cos(πx)cos(πy)이다. 각 칸의 중앙값에서 RMS 오차와 적분 총량 오차를 비교했다. 참고: Gilbert Strang, 2006, The Heat Equation and Convection-Diffusion, §5.4 (https://math.mit.edu/classes/18.086/2006/am54.pdf).',
    columns=['격자', '시간 단계', '계산 최고 농도', '정확해 최고 농도', 'RMS 오차', '수렴 차수', '총량 오차'],
    finding='세 격자에서 모두 총량을 보존했다. 눈금을 절반으로 줄일 때 RMS 오차는 1.340×10⁻⁴, 3.344×10⁻⁵, 8.356×10⁻⁶으로 약 4분의 1씩 줄었다. 수렴 차수는 2.002, 2.001이다. 한 번 눈금을 반으로 줄일 때 칸 수와 시간 단계가 각각 4배가 되어 계산할 칸-단계는 16배가 된다. 이 매끄러운 초기 분포에서는 총량뿐 아니라 분포 자체도 정확해에 수렴했다.',
    limit='좌표와 시간은 무차원이다. 정확해의 최고 농도는 연속 영역의 극값이 아니라 각 격자의 셀 중앙에서 채취한 최대값이다. 한 개의 매끄러운 코사인 모드와 일정 확산계수만 검사했으므로 불연속 점원·복잡한 경계·이류 또는 실제 물의 관측을 검증한 것은 아니다. 시간 간격도 같이 줄였기 때문에 공간 오차와 시간 오차를 독립적으로 분리하지 않았다.',
    next_question='초기 분포를 여러 파장으로 섞어 놓으면 높은 주파수부터 사라지는 속도도 정확해와 맞을까?',
    related='study/ink', link='서재에서 관측 노트 읽기')
