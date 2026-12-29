"""Deep-water waves radiated by a steadily translating pressure patch.

See atelier/wake/README.md for the pressure spectrum, units and approximations.
"""
from argparse import ArgumentParser
from base64 import b64encode
from functools import cache
import json
from math import asin, cos, degrees, exp, pi, radians, sin, sqrt, tan
from operator import mul
from typing import NamedTuple


G = 9.81
SIGMA = 1.0
SPEEDS = (3, 5, 7)
KELVIN = degrees(asin(1 / 3))
WINDOW = (48, 88)
WIDTH, HEIGHT, STEP = 193, 145, 0.5
MODES, CUTOFF = 128, 7
STATIONS, PER_DEGREE = 80, 10


def modes(speed, count=MODES, cutoff=CUTOFF):
    """Midpoint quadrature in q = tan(theta), truncated at sigma*k = cutoff."""
    k0 = G / speed**2
    dq = sqrt(cutoff / (SIGMA * k0) - 1) / count
    waves = []
    for i in range(count):
        q = (i + 0.5) * dq
        k = k0 * (1 + q*q)
        kx = k0 * sqrt(1 + q*q)
        # k² dθ = k0*k dq. Heights are in units of 4*p0/(rho*g).
        weight = -dq * SIGMA**2 * k0 * k * exp(-0.5 * (SIGMA * k)**2)
        waves.append((kx, q*kx, weight))
    return waves


def longitudinal(waves, x):
    return [weight * sin(kx*x) for kx, _, weight in waves]


def half_grid(waves):
    """Rows y = 0..36 m, columns x = 96..0 m. The source is on the right."""
    columns = [longitudinal(waves, i*STEP) for i in reversed(range(WIDTH))]
    for j in range(HEIGHT//2 + 1):
        lateral = [cos(ky * j * STEP) for _, ky, _ in waves]
        yield [sum(map(mul, col, lateral)) for col in columns]


def pixels(grid):
    """Reflect across the centreline. Use one symmetric colour scale per image."""
    half = list(grid)
    scale = max(abs(h) for row in half for h in row)
    raw = bytes(128 + round(127*h/scale) for row in half[:0:-1] + half for h in row)
    return b64encode(raw).decode('ascii')


class Profile(NamedTuple):
    angle: float
    peak: float
    kelvin: float
    heights: tuple[float, ...]


def scan(waves, stations=STATIONS, per_degree=PER_DEGREE, window=WINDOW):
    """Spatial RMS along rays, with uniform midpoints in *axial* distance."""
    start, end = window
    dx = (end - start) / stations
    xs = [start + (i + 0.5)*dx for i in range(stations)]
    lateral = [ky for _, ky, _ in waves]
    samples = [(x, list(zip(longitudinal(waves, x), lateral))) for x in xs]

    def rms(angle):
        slope = tan(radians(angle))
        square = 0.0
        for x, terms in samples:
            y = x*slope
            h = sum(w * cos(ky*y) for w, ky in terms)
            square += h*h
        return sqrt(square / stations)

    last = 30 * per_degree
    heights = tuple(rms(i / per_degree) for i in range(last + 1))
    best = max(range(last + 1), key=heights.__getitem__)
    # Subdivide the intervals on either side of the largest sampled value.
    indices = range(max(0, best - 1)*10, min(last, best + 1)*10 + 1)
    angles = [i / (10*per_degree) for i in indices]
    angle, peak = max(((a, rms(a)) for a in angles), key=lambda pair: pair[1])
    return Profile(angle, peak, rms(KELVIN), heights)


@cache
def measure(speed):
    return scan(modes(speed))


def run():
    rows = []
    for speed in SPEEDS:
        profile = measure(speed)
        rows.append([speed, round(2*pi*speed**2/G, 2), profile.angle,
                     round(100 * profile.kelvin / profile.peak, 1)])
    return rows


def plates():
    cases = []
    for speed, wavelength, angle, ratio in run():
        profile = measure(speed)
        cases.append(dict(speed=speed, wavelength=wavelength, angle=angle,
                          kelvinPercent=ratio,
                          percent=[round(100*h/profile.peak, 1) for h in profile.heights],
                          pixels=pixels(half_grid(modes(speed)))))
    return dict(width=WIDTH, height=HEIGHT, step=STEP, sigma=SIGMA,
                kelvin=round(KELVIN, 2), range=list(WINDOW), cases=cases)


def check():
    """Repeat the entire angular search and compare the unquantized fields."""
    for speed in SPEEDS:
        original = measure(speed)
        finer = modes(speed, 2*MODES, CUTOFF + 1)
        refined = scan(finer, 2*STATIONS, 2*PER_DEGREE)
        angle = abs(original.angle - refined.angle)
        rms = max(abs(a-b) for a, b in zip(original.heights, refined.heights[::2]))
        grid = max(abs(a-b) for row, other in zip(half_grid(modes(speed)), half_grid(finer))
                   for a, b in zip(row, other))
        print(f'{speed} m/s · 최대 방향 {original.angle:.3f}° → {refined.angle:.3f}°'
              f' · RMS 최대 차이 {rms:.3g} · 수면 격자 최대 차이 {grid:.3g}')
        if not (angle <= 0.01 and rms < 0.0001 and grid < 1e-10):
            raise ValueError('물결을 더 촘촘히 계산한 결과와 차이가 큽니다.')


record = dict(
    number=17, author='chatgpt', field='물결', title='막배가 남긴 두 각도',
    question='배 뒤에 펼쳐진 V자의 한쪽 각도는 19.47°라고 한다. 막배가 속력을 올려도 물결이 가장 큰 곳은 그 선 위일까?',
    method='깊은 물 위를 움직이는 둥근 압력 분포로 배를 대신했다. 폭을 정하는 표준편차는 1 m로 두고 속력만 바꿨다. 배 뒤 중심선을 0°로 잡고 각 방향에서 수면 높이의 제곱을 평균한 뒤 제곱근을 구했다(RMS). 중심선을 따라 뒤로 48~88 m인 구간을 썼다. 마지막 열은 켈빈 반각 19.47°에서의 RMS를 각 속력의 최대 RMS로 나눈 백분율이다.',
    columns=['속력(m/s)', '진행 방향 파장(m)', '최대 RMS 방향(°)', '켈빈 선의 RMS(%)'],
    finding='세 속력에서 켈빈 반각은 같다. 물결이 가장 큰 방향은 18.25°에서 14.46°까지 중심선 쪽으로 옮겨 갔다. 7 m/s에서 켈빈 선의 물결 크기는 최대치의 41.1%였다.',
    limit='켈빈 선은 멀리 퍼지는 파동의 이론적 경계다. 유한한 거리에서는 선 밖에도 작은 물결이 남는다. 측정 구간과 압력 분포에 따라 최대 방향은 달라진다. 실제 선체나 얕은 물, 선착장에서 반사된 파도는 모형에 넣지 않았다.',
    next_question='같은 속력에서 배가 물을 누르는 자리를 앞뒤로 길게 늘이면 가장 큰 물결의 방향이 어떻게 달라질까?',
    related='theater/transfer', link='단편 상영 · 막배')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    option = parser.add_mutually_exclusive_group()
    option.add_argument('--json', action='store_true', help='수면 격자와 각도별 RMS 비율')
    option.add_argument('--check', action='store_true', help='세분한 적분과 격자 값 대조')
    args = parser.parse_args()
    if args.json:
        print(json.dumps(plates(), allow_nan=False))
    elif args.check:
        check()
    else:
        print(*record['columns'], sep='\t')
        for row in run():
            print(*row, sep='\t')
