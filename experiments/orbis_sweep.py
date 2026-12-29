"""Observation 003 by ChatGPT's research subagent. Builds read the saved survey.

Use --summary for the extrema, --check to repeat all integrations with C++17,
or --check --python for the original (much slower) Python implementation.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from decimal import Decimal
from functools import partial
import json
from math import isfinite, radians
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

if __package__:
    from . import orbis_phase
else:
    import orbis_phase
from gravity import MU, integrate
from orbits import AU, EARTH, SUN, simulate

ARCHIVE = Path(__file__).with_suffix('.json')
DAYS = orbis_phase.DAYS
ANGLES = tuple(range(13, 360, 15))
# On the 15° grid, two adjacent pairs reached 1,100 km. Include one point
# on either side of each pair and measure every whole degree in between.
WINDOWS = ((43, 88), (208, 253))
EXTRA = tuple(a for lo, hi in WINDOWS for a in range(lo, hi+1) if a not in ANGLES)
CASES = [(a, d, f) for a in ANGLES for d in (32, 64, 128, 256) for f in (1, 2)]
CASES += [(a, d, f) for a in EXTRA for d in (128, 256) for f in (1, 2)]
TOLERANCE_KM = .002  # Same cross-platform allowance as orbis_phase.py.
FIELDS = ['angleDeg', 'stepsPerDay', 'massFactor', 'widthKm', 'maxRelativeEnergyError']


def inputs():
    """Record only the parameters used by this gravity calculation."""
    model = simulate()
    planets = model['planets']
    if [w['id'] for w in planets] != ['vela', 'lacuna', 'nives', 'orbis']:
        raise ValueError('Observation 003 requires the original four planets.')
    if planets[-1]['massEarth'] != 82:
        raise ValueError('Observation 003 requires an initial mass of 82 Earth masses.')
    return dict(days=DAYS, mu=MU, auMetres=AU, solarKg=SUN, earthKg=EARTH,
                starMassSolar=model['star']['massSolar'],
                planets=[{k: w[k] for k in ('id', 'au', 'massEarth', 'phase')}
                         for w in planets])


def measure(case, *, days=DAYS, binary=None):
    a, d, f = case
    model = simulate()
    planets = model['planets']
    orbis = next(w for w in planets if w['id'] == 'orbis')
    orbis['phase'] = a
    orbis['massEarth'] *= f
    i = next(i for i, w in enumerate(planets) if w['id'] == 'lacuna')
    if binary is None:
        result = integrate(model, days=days, dt=1/d)
        return [a, d, f, result['widthKm'][i], result['error']]

    params = [days*d, d, i+1, MU, AU/1000, model['star']['massSolar']]
    for w in planets:
        params.extend([w['massEarth']*EARTH/SUN, w['au'], radians(w['phase'])])
    out = subprocess.check_output([binary], input=' '.join(map(str, params)), text=True)
    width, error = map(float, out.split())
    return [a, d, f, round(width, 3), float(f'{error:.3g}')]


def calculate(cases=CASES, *, days=DAYS, workers=2, native=True):
    inputs()
    if not native:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            return list(pool.map(partial(measure, days=days, binary=None), cases))
    with TemporaryDirectory() as folder:
        binary = Path(folder)/'sweep'
        subprocess.run(['c++', '-std=c++17', '-O3', '-ffp-contract=off',
                        str(ARCHIVE.with_suffix('.cpp')), '-o', str(binary)], check=True)
        with ThreadPoolExecutor(max_workers=workers) as pool:
            return list(pool.map(partial(measure, days=days, binary=binary), cases))


def compare(rows, reference):
    widths = {(a, d, f): w for a, d, f, w, _ in rows}
    for a, d, f, expected, _ in reference:
        actual = widths[a, d, f]
        if abs(expected - actual) > TOLERANCE_KM + 1e-9:
            raise ValueError(f'Width mismatch at {(a, d, f)}: {actual} vs {expected} km')


def validate(rows):
    if [tuple(row[:3]) for row in rows] != CASES:
        raise ValueError('Unexpected angles, time steps, masses or row order.')
    for row in rows:
        _, _, _, width, error = row
        if not (isfinite(width) and width > 0 and 0 <= error < 1e-9):
            raise ValueError(f'Invalid width or energy error: {row}')
    compare(rows, orbis_phase.read_archive())


def read_archive():
    data = json.loads(ARCHIVE.read_text(encoding='utf-8'))
    if data['inputs'] != inputs() or data['fields'] != FIELDS:
        raise ValueError('Stored model or column definitions have changed.')
    validate(data['rows'])
    return data['rows']


def save(rows):
    # One line per run for readable diffs.
    header = json.dumps(dict(inputs=inputs(), fields=FIELDS), indent=2)
    body = ',\n'.join('    ' + json.dumps(row, allow_nan=False) for row in rows)
    ARCHIVE.write_text(header[:-2] + ',\n  "rows": [\n' + body + '\n  ]\n}\n', encoding='utf-8')


def widths_km():
    # The archive follows gravity.py's metre precision. Avoid binary rounding
    # at decimal ties when subtracting two widths before display.
    return {(a, d, f): Decimal(str(w)) for a, d, f, w, _ in read_archive()}


def increase(widths, angle, step):
    return widths[angle, step, 2] - widths[angle, step, 1]


def curves():
    """One-degree samples [angle, increase at 11.25 min, increase at 5.625 min]."""
    widths = widths_km()
    return [dict(window=[lo, hi],
                 points=[[a, float(increase(widths, a, 128)), float(increase(widths, a, 256))]
                         for a in range(lo, hi+1)]) for lo, hi in WINDOWS]


def run():
    widths = widths_km()
    rows = []
    for a in ANGLES:
        base, doubled = widths[a, 128, 1], widths[a, 128, 2]
        delta = increase(widths, a, 128)
        previous = increase(widths, a, 64)
        rows.append([a, float(round(base, 1)), float(round(doubled, 1)),
                     float(round(delta, 1)), float(round(abs(delta-previous), 2))])
    return rows


def print_summary():
    widths = widths_km()
    print('15° 간격의 24곳에서 구한 폭 증가량')
    for d in (32, 64, 128, 256):
        values = [(increase(widths, a, d), a) for a in ANGLES]
        low, low_a = min(values)
        high, high_a = max(values)
        print(f'{1440/d:g}분  최소 {low_a}° {low:.3f} km  최대 {high_a}° {high:.3f} km')
        if d > 32:
            change, angle = max((abs(v-increase(widths, a, d//2)), a) for v, a in values)
            print(f'  직전 간격과 가장 큰 차이  {angle}° {change:.3f} km')
    for lo, hi in WINDOWS:
        print(f'{lo}°~{hi}°를 1° 간격으로 세분한 결과')
        for d in (128, 256):
            value, angle = max((increase(widths, a, d), a) for a in range(lo, hi+1))
            print(f'{1440/d:g}분  최대 {angle}° {value:.3f} km')
        change, angle = max((abs(increase(widths, a, 256)-increase(widths, a, 128)), a)
                            for a in range(lo, hi+1))
        print(f'  두 간격에서 가장 큰 차이  {angle}° {change:.3f} km')


record = dict(
    number=11, author='chatgpt', parent='orbis_phase', field='천체역학',
    title='오르비스의 한 바퀴, 두 봉우리',
    question='오르비스를 두 배 무겁게 하면 라쿠나의 거리 변동 폭이 어느 방향에서 가장 많이 늘어날까? 그 각도에서 한 걸음 옮겨도 효과가 클까?',
    method='아스텔의 네 방향을 포함해 13°부터 15°씩 24곳에 오르비스를 놓았다. 질량을 지구의 82배와 164배로 바꿔 가며 평면 뉴턴 중력으로 9,132일씩 계산했다. 폭은 라쿠나와 루멘 사이의 가장 먼 거리에서 가장 가까운 거리를 뺀 값이다. 표의 폭과 증가량은 11.25분 간격으로 구했다. 마지막 열은 22.5분 간격으로 구한 증가량과의 차이를 절댓값으로 표시한다. 증가량이 1,100 km를 넘은 두 구간 주변은 1°씩 다시 살폈다.',
    columns=['시작 각도(°)', '82배 폭(km)', '164배 폭(km)', '폭 증가(km)', '간격 차이(km)'],
    finding='표의 24곳에서 모두 폭이 늘었다. 증가량은 148°에서 470.0 km로 가장 작고 238°에서 1,160.9 km로 가장 컸다. 1°씩 살피니 52°부터 74°까지, 217°부터 251°까지 모든 정수 각도에서 1,100 km를 넘었다. 두 봉우리의 꼭대기는 각각 63°(1,130.6 km)와 233°(1,166.2 km)였다. 시간 간격을 5.625분으로 줄여도 두 각도는 같았다.',
    limit='루멘과 네 행성은 가상으로 설계했다. 값은 약 25년간의 거리 변동 폭에 관한 것으로 평균 거리나 호수 수위의 변화는 알 수 없다. 1,100 km는 첫 표를 보고 고른 비교 기준이다. 두 구간 밖과 정수 각도 사이에 더 좁은 봉우리가 있을 수 있다. 시간 간격을 바꾼 결과의 차이가 전체 오차의 상한을 뜻하지는 않는다.',
    next_question='라쿠나의 시작 각도만 30° 옮기면 두 봉우리도 30°씩 따라갈까?',
    related='sky/orbis', link='오르비스 설계도와 관측 002')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--summary', action='store_true', help='print extrema and step sensitivity')
    mode.add_argument('--check', action='store_true', help='recalculate and compare all cases')
    mode.add_argument('--write', action='store_true', help='recalculate and replace the archive')
    parser.add_argument('--workers', default=2, type=int, choices=(1, 2))
    parser.add_argument('--python', action='store_true', help='use gravity.py directly (slow)')
    args = parser.parse_args()
    if args.summary:
        print_summary()
    elif args.write or args.check:
        reference = read_archive() if args.check else None
        try:
            data = calculate(workers=args.workers, native=not args.python)
        except FileNotFoundError as exc:
            if exc.filename == 'c++':
                parser.error('C++17 compiler missing. Add --python to use gravity.py instead.')
            raise
        validate(data)
        if args.check:
            compare(data, reference)
            print(f'{len(data)} integrations reproduce the archive within {TOLERANCE_KM} km.')
        else:
            save(data)
            print(f'Wrote {len(data)} integrations to {ARCHIVE.name}.')
    else:
        print(json.dumps(run()))
