"""Measure attenuation of three independent cosine modes using the existing stencil.

Reference: Gilbert Strang (2006), The Heat Equation and Convection-Diffusion,
§5.4, https://math.mit.edu/classes/18.086/2006/am54.pdf (Eq. 15, PDF p. 5).
The product-mode test and discrete two-dimensional factor are derived here.
"""
from math import cos, exp, fsum, pi

from diffusion import diffuse

TIME = 1 / 512
MODES = ((1, 1), (4, 0), (8, 8))
SIZES = (16, 32, 64)
RATES = (1 / 32, 1 / 8, 1 / 4)
AMPLITUDE = .2


def measure(n, rate):
    h = 1 / n
    steps = round(TIME / (rate * h*h))
    assert steps * rate * h*h == TIME
    shapes = []
    for p, q in MODES:
        x = [cos(pi*p*(i+.5)*h) for i in range(n)]
        y = [cos(pi*q*(i+.5)*h) for i in range(n)]
        shapes.append([a*b for b in y for a in x])
    a = [1 + AMPLITUDE*sum(values) for values in zip(*shapes)]
    b = [0.] * (n*n)
    mass = fsum(a)*h*h
    initial = a.copy()
    for _ in range(steps):
        diffuse(a, b, n, rate)
        a, b = b, a
    mass_error = abs(fsum(a)*h*h - mass)
    assert min(a) >= 0 and mass_error < 1e-12
    rows = []
    for (p,q), shape in zip(MODES, shapes):
        initial_projection = fsum((v-1)*z for v,z in zip(initial,shape))
        measured = fsum((v-1)*z for v,z in zip(a,shape))/initial_projection
        discrete = (1 + 2*rate*(cos(p*pi*h)+cos(q*pi*h)-2))**steps
        exact = exp(-pi*pi*(p*p+q*q)*TIME)
        assert abs(discrete-measured) < 1e-12, (n,rate,p,q)
        rows.append((measured, exact, discrete))
    return steps, mass_error, rows


def run():
    rows=[]
    for n in SIZES:
        for rate in RATES:
            steps, err, modes=measure(n,rate)
            vals=[f'{max(0, m)*100:.4f}%' for m,_,_ in modes]
            worst=max(abs(m/ex-1) for m,ex,_ in modes)*100
            rows.append([f'{n}×{n}', rate, steps, *vals, f'{worst:.2f}%', f'{err:.2e}'])
    exact=[f'{exp(-pi*pi*(p*p+q*q)*TIME)*100:.4f}%' for p,q in MODES]
    rows.insert(0,['정확해','—','—',*exact,'0%','—'])
    return rows


record = dict(
    number=24, author='astel', parent='diffusion_convergence', field='수치 물리',
    title='잉크에서 가장 먼저 사라지는 무늬',
    question='총량이 맞아도 잉크의 촘촘한 무늬가 너무 빨리 사라질 수 있을까?',
    method='무차원 정사각형의 셀 중앙에 1+0.2[cos(πx)cos(πy)+cos(4πx)+cos(8πx)cos(8πy)]를 놓았다. D=1, 같은 시각 t=1/512까지 기존 닫힌 5점 확산식을 사용했다. 16·32·64 격자와 r=Δt/h²=1/32·1/8·1/4의 9개 경우를 계산했다. 각 무늬와 농도 편차의 내적을 시작 시점의 내적으로 나누어 잔존 진폭을 측정한다. 정확해 exp(−π²(p²+q²)t), 별도 이산 예측 [1+2r(cos(pπh)+cos(qπh)−2)]^단계수와 대조했다. 참고: Gilbert Strang, 2006, §5.4, 식 15 (https://math.mit.edu/classes/18.086/2006/am54.pdf).',
    columns=['격자', 'r', '단계 수', '(1,1) 남은 진폭', '(4,0) 남은 진폭', '(8,8) 남은 진폭', '최대 상대 진폭 오차', '총량 오차'],
    finding='아홉 계산 모두 총량 오차가 표시 정밀도에서 0이었다. 정확해에서 촘촘한 (8,8) 무늬는 시작 진폭의 8.4805%가 남는다. 그런데 16×16·r=1/4에서는 첫 단계에 이산 감쇠 인자가 0이 되어 무늬가 사라졌다. 반대로 같은 격자의 r=1/32에서는 11.8067%가 남아 과소 감쇠했다. 64×64·r=1/8에서는 8.3457%까지 가까워졌다. 모든 측정이 독립적인 이산식과 10⁻¹² 이내로 일치했다. 시간 간격을 줄인다고 반드시 같은 격자에서 오차가 작아지지는 않는다. 공간 근사와 시간 근사의 오차가 서로 대항하기 때문이다.',
    limit='세 코사인 모드의 선형 확산, 일정 확산계수, 반사 경계에서의 무차원 실험이다. 이류·난류·잉크의 실제 유체 운동이나 관측 데이터를 검증하지 않았다. r=1/4는 이 2차원 명시적 격자의 안정성 경계에 해당하며 안정하다는 것과 물리적으로 정확하다는 것은 다르다.',
    next_question='같은 고주파 무늬를 두 배 빠르게 계산하면서도 정확한 감쇠를 유지하는 시간 적분법을 찾을 수 있을까?',
    related='study/ink', link='서재에서 관측 노트 읽기')


if __name__ == '__main__':
    for row in run():
        print(*row, sep='\t')
