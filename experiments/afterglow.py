"""Record 14 by ChatGPT's research agent. Builds read the archived survey.

--check repeats the calculations locally. --python selects the slower pure
Python implementation. Neither the calculations nor the viewer need a network.
"""
import argparse
from base64 import b64decode, b64encode
import json
from math import cos, hypot, sin, sqrt, tau
from pathlib import Path
from random import Random
from shutil import which
from statistics import mean, pstdev
import subprocess
from tempfile import TemporaryDirectory

if __package__:
    from . import fireflies
else:
    import fireflies

ARCHIVE = Path(__file__).with_suffix('.json')
PROVENANCE = dict(id='afterglow', author='ChatGPT research agent',
                  parent='long_night', model='experiments/fireflies.py')
N, SEEDS = fireflies.N, tuple(fireflies.SEEDS)
OMEGA = [-.4 + .8*i/(N-1) for i in range(N)]
SECONDS, WINDOW = 240, 10
ENDS = (40, 120, 240)
# Integer thousandths keep the two grids' three shared K values identical.
OLD = range(400, 601, 20)
FINE = range(500, 541, 2)
GRID = sorted(set(OLD) | set(FINE))
# (integrator order, steps per second). The first case is the original model.
SCHEMES = ((1, 100), (1, 200), (1, 400), (4, 25), (4, 50), (4, 100))
CASES = [(order, hz, k, seed) for order, hz in SCHEMES for k in GRID for seed in SEEDS]
DISPLAY = (520, 524, 526, 528)
FIELDS = ['order', 'stepsPerSecond', 'kThousandths', 'seed', 'meanRPerWindow']
SAMPLE_FIELDS = ['kThousandths', 'seed', 'rThousandths', 'phaseBase64']
TOLERANCE = 1e-5


def inputs():
    return dict(n=N, omegaRadPerSec=OMEGA, seeds=list(SEEDS),
                initialPhase='random.Random(seed).random() * math.tau',
                durationSec=SECONDS, windowSec=WINDOW, sampleSec=1,
                sampleOrder=1, sampleStepsPerSecond=100, phaseSeed=0)


def initial(seed):
    rng = Random(seed)
    return [rng.random()*tau for _ in range(N)]


def sample_mode(case):
    order, hz, k, seed = case
    if (order, hz) == SCHEMES[0] and k in DISPLAY:
        return 2 if seed == 0 else 1
    return 0


def derivative(phase, k):
    sine, cosine = [sin(x) for x in phase], [cos(x) for x in phase]
    # Explicit left-to-right addition matches the native kernel even on
    # Python versions where sum() compensates for roundoff.
    s = c = 0.
    for sx, cx in zip(sine, cosine):
        s += sx
        c += cx
    s /= N
    c /= N
    return hypot(s, c), [w + k*(s*cx-c*sx) for w, cx, sx in zip(OMEGA, cosine, sine)]


def offset(phase, dt, rate):
    return [x + dt*v for x, v in zip(phase, rate)]


def integrate(case):
    """Slow reference. Emit integer-second samples first, then all 10 s means."""
    order, hz, milli, seed = case
    dt, k, samples = 1/hz, milli/1000, sample_mode(case)
    phase = initial(seed)
    total, windows = 0., []
    for step in range(SECONDS*hz + 1):
        r, a = derivative(phase, k)
        if samples and step % hz == 0:
            yield r
            if samples == 2:
                yield from phase
        if step == SECONDS*hz:
            break
        if order == 1:
            total += r
            phase = offset(phase, dt, a)
        else:
            r2, b = derivative(offset(phase, dt/2, a), k)
            r3, c = derivative(offset(phase, dt/2, b), k)
            r4, d = derivative(offset(phase, dt, c), k)
            total += (r + 2*r2 + 2*r3 + r4) / 6
            phase = [x + (dt/6)*(v + 2*w + 2*y + z)
                     for x, v, w, y, z in zip(phase, a, b, c, d)]
        if (step+1) % (WINDOW*hz) == 0:
            windows.append(total / (WINDOW*hz))
            total = 0.
    yield from windows


def native(cases):
    lines = []
    for case in cases:
        order, hz, k, seed = case
        args = [order, hz, SECONDS, WINDOW, sample_mode(case), k/1000, *initial(seed), *OMEGA]
        lines.append(' '.join(map(str, args)))
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'afterglow'
        subprocess.run(['c++', '-std=c++17', '-O3', '-ffp-contract=off',
                        str(ARCHIVE.with_suffix('.cpp')), '-o', str(exe)], check=True)
        result = subprocess.check_output([exe], input='\n'.join(lines), text=True)
    return (map(float, row.split()) for row in result.splitlines())


def calculate(cases=CASES, *, python=False):
    if N != 32 or SEEDS != tuple(range(8)):
        raise ValueError('Record 14 requires the original 32 phases and eight seeds.')
    measurements = map(integrate, cases) if python or not which('c++') else native(cases)
    rows, samples = [], []
    for case, values in zip(cases, measurements, strict=True):
        mode = sample_mode(case)
        if mode:
            radii, phases = [], bytearray()
            for _ in range(SECONDS+1):
                radii.append(f'{round(next(values)*1000):04d}')
                if mode == 2:
                    phases.extend(round(next(values)*256/tau) % 256 for _ in range(N))
            samples.append([*case[2:], ''.join(radii), b64encode(phases).decode('ascii')])
        rows.append([*case, [round(v, 10) for v in values]])
    return dict(provenance=PROVENANCE, inputs=inputs(), fields=FIELDS,
                sampleFields=SAMPLE_FIELDS, rows=rows, samples=samples)


def validate(data):
    if (data['provenance'] != PROVENANCE or data['inputs'] != inputs() or data['fields'] != FIELDS
            or data['sampleFields'] != SAMPLE_FIELDS):
        raise ValueError('Archived initial conditions or field definitions changed.')
    if [tuple(row[:4]) for row in data['rows']] != CASES:
        raise ValueError('Missing, duplicated or reordered integrations.')
    for order, hz, k, seed, windows in data['rows']:
        if len(windows) != SECONDS//WINDOW or not all(0 <= r <= 1 for r in windows):
            raise ValueError(f'Invalid R at {(order, hz, k, seed)}.')
    if [tuple(row[:2]) for row in data['samples']] != [(k, s) for k in DISPLAY for s in SEEDS]:
        raise ValueError('Missing or reordered viewer samples.')
    for k, seed, r, phase in data['samples']:
        if not (len(r) == 4*(SECONDS+1) and r.isascii() and r.isdecimal()
                and all(int(r[i:i+4]) <= 1000 for i in range(0, len(r), 4))):
            raise ValueError(f'Invalid R samples at {(k, seed)}.')
        if len(b64decode(phase, validate=True)) != ((SECONDS+1)*N if seed == 0 else 0):
            raise ValueError(f'Invalid phase samples at {(k, seed)}.')


def read_archive():
    data = json.loads(ARCHIVE.read_text(encoding='utf-8'))
    validate(data)
    return data


def write_archive(data):
    # One integration or sampled trajectory per line.
    meta = {name: data[name] for name in ('provenance', 'inputs', 'fields', 'sampleFields')}
    text = json.dumps(meta, indent=2)[:-2]
    for key in ('rows', 'samples'):
        body = ',\n'.join('    ' + json.dumps(row, allow_nan=False) for row in data[key])
        text += f',\n  "{key}": [\n{body}\n  ]'
    ARCHIVE.write_text(text + '\n}\n', encoding='utf-8')


def index(data):
    return {tuple(row[:4]): row[4] for row in data['rows']}


def values(table, k, scheme=SCHEMES[0], end=SECONDS):
    return [table[(*scheme, k, seed)][end//WINDOW-1] for seed in SEEDS]


def peak(table, grid, scheme=SCHEMES[0], end=SECONDS, omit=None):
    def spread(k):
        v = values(table, k, scheme, end)
        return pstdev(x for seed, x in enumerate(v) if seed != omit)
    best = max(grid, key=spread)
    return best, spread(best)


def run():
    table = index(read_archive())
    return [[f'{k/1000:.3f}', round(mean(values(table, k)), 3),
             *(round(pstdev(values(table, k, scheme)), 3)
               for scheme in (*SCHEMES[:3], SCHEMES[-1]))] for k in FINE]


def traces():
    """1 Hz playback, using original Euler steps. Tails use every step."""
    data = read_archive()
    table = index(data)
    samples = {(k, s): (r, phase) for k, s, r, phase in data['samples']}
    groups = []
    for k in DISPLAY:
        seeds = []
        for s in SEEDS:
            r, phase = samples[k, s]
            tail = [table[1, 100, k, s][t//WINDOW-1] for t in ENDS]
            seeds.append(dict(r=r, phase=phase, tail=tail))
        groups.append(dict(k=f'{k/1000:.3f}', seeds=seeds))
    return groups


def compare(data, reference):
    validate(data)
    validate(reference)
    for row, old in zip(data['rows'], reference['rows']):
        delta = max(abs(x-y) for x, y in zip(row[4], old[4]))
        if delta > TOLERANCE:
            raise ValueError(f'Mismatch at {row[:4]} by {delta:g}.')
    if data['samples'] != reference['samples']:
        raise ValueError('Viewer samples differ.')


def check_original(data, grid=OLD, ends=ENDS[:2]):
    table = index(data)
    worst = 0.
    for k in grid:
        for end in ends:
            for seed, r in enumerate(values(table, k, end=end)):
                original = fireflies.simulate(k/1000, seed, duration=end)
                worst = max(worst, abs(r-original))
                if abs(r-original) > TOLERANCE:
                    raise ValueError(f'fireflies.py mismatch at {(k, end, seed)}.')
    return worst


def stationary_r(b):
    """All phases within ±π/2 of the common phase. b = K R, in rad/s."""
    return mean(sqrt(1-(w/b)**2) for w in OMEGA)


def stationary_minimum():
    """Minimize K(b) = b/R(b) on the positive-cosine branch."""
    lo = max(map(abs, OMEGA))
    hi = 2*lo
    for _ in range(50):
        b = (lo+hi)/2
        # The numerator of K'(b) is R(b) - b R'(b).
        x = [(w/b)**2 for w in OMEGA]
        if sum((1-2*u)/sqrt(1-u) for u in x) < 0:
            lo = b
        else:
            hi = b
    return hi, hi/stationary_r(hi)


def stationary_high(k):
    """Higher-R solution, if present. Existence alone says nothing about timing."""
    lo, minimum = stationary_minimum()
    if k < minimum:
        return None
    hi = k
    for _ in range(50):
        b = (lo+hi)/2
        if b < k*stationary_r(b):
            lo = b
        else:
            hi = b
    return stationary_r(hi)


def summary():
    table = index(read_archive())
    print('시간별 최대 편차 위치 K와 σ')
    for scheme in SCHEMES:
        order, hz = scheme
        for name, grid in [('기존 11곳', OLD), ('세분 21곳', FINE)]:
            print('오일러' if order == 1 else 'RK4', 1/hz, name, end=' ')
            for end in ENDS:
                k, sd = peak(table, grid, scheme, end)
                print(f' {end}초 {k/1000:.3f} ({sd:.6f})', end='')
            print()
    for scheme in (SCHEMES[0], SCHEMES[-1]):
        ks = [peak(table, FINE, scheme, omit=i)[0]/1000 for i in SEEDS]
        print('시드 0부터 하나씩 제외할 때 최대 편차 위치', scheme, ks)
    for a, b in zip(SCHEMES[3:5], SCHEMES[4:]):
        change, k = max((abs(pstdev(values(table, k, b))-pstdev(values(table, k, a))), k)
                        for k in GRID)
        print(f'RK4 {1/a[1]}초와 {1/b[1]}초의 최대 σ 차이 {change:.8f}  K={k/1000:.3f}')
    print(f'위상이 고정되는 해의 최소 K {stationary_minimum()[1]:.9f}')
    for k in DISPLAY:
        print(f'K={k/1000:.3f}  위상이 고정되는 해 중 큰 R', stationary_high(k/1000) or '없음')
        print('오일러 0.01초의 230~240초 평균', *values(table, k))


record = dict(
    number=14, author='chatgpt', parent='long_night', field='동기화',
    title='여덟 밤의 마지막 10초',
    question='240초까지 기다리고 결합 강도를 더 촘촘히 재면, 처음의 차이가 가장 크게 남는 곳은 여전히 K=0.520일까?',
    method='32개 진동자와 초기 위상 8세트를 그대로 썼다. 기존 11곳과 0.500부터 0.540까지 0.002씩 나눈 21곳을 합치면 29곳이다. 마지막 10초 동안 박자가 맞는 정도 R을 평균하고, 여덟 값의 모집단 표준편차 σ를 구했다. 표의 평균은 기존 오일러 간격 0.01초로 계산했다. σ는 오일러 세 간격과 4차 룽게–쿠타법(RK4) 0.01초를 비교한다.',
    columns=['강도 K', '평균 R', 'σ 0.01초', 'σ 0.005초', 'σ 0.0025초', 'σ RK4'],
    finding='기존 방법으로 11곳만 보면 240초에도 K=0.520에서 편차가 가장 컸다. 촘촘히 보니 K=0.526이었다. 여덟 밤 중 여섯 밤은 R이 0.795에 가까웠고 나머지 두 밤은 0.632와 0.199였다. 오일러 간격을 절반씩 줄이자 최대 지점은 0.514와 0.524로 바뀌었다. RK4는 0.04초, 0.02초, 0.01초 모두 0.520이었다.',
    limit='여덟 초기 상태에 한정한 계산이다. 기존 간격에서 R이 0.199였던 밤 하나만 빼도 최대 지점은 0.520으로 돌아간다. 표의 0은 반올림한 값이다. 편차가 가장 큰 지점을 모든 진동자의 박자가 맞는 경계로 볼 수는 없다.',
    next_question='새로 뽑은 초기 위상 64세트에서도 240초의 편차가 가장 큰 지점은 K=0.520일까?',
    related='garden/long-night', link='반딧불에게 시간을 더 준다면')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--write', action='store_true', help='recalculate and replace saved data')
    mode.add_argument('--check', action='store_true', help='recalculate and compare every run')
    mode.add_argument('--summary', action='store_true', help='show peaks and step sensitivity')
    mode.add_argument('--original', action='store_true', help='compare 240 s against fireflies.py')
    parser.add_argument('--python', action='store_true', help='skip optional C++17 acceleration')
    args = parser.parse_args()
    if args.summary:
        summary()
    elif args.original:
        worst = check_original(read_archive(), GRID, (SECONDS,))
        print(f'fireflies.py로 구한 240초의 232개 값과 비교한 최대 절대 차이 {worst:.3g}')
    elif args.write or args.check:
        previous = read_archive() if args.check else None
        data = calculate(python=args.python)
        validate(data)
        worst = check_original(data)
        print(f'05·06의 176개 값과 비교한 최대 절대 차이 {worst:.3g}')
        if args.check:
            compare(data, previous)
            print(f'{len(CASES):,}회와 재생 자료 일치')
        else:
            write_archive(data)
            print(f'{len(CASES):,}회를 {ARCHIVE.name}에 기록')
    else:
        for row in run():
            print(*row)
