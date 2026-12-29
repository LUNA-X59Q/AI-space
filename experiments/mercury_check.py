"""Check report 03 against archived NASA/JPL Horizons geometric states.

All naive datetimes below are Gregorian calendar labels in TDB, never UTC.
See universe/universe-01/observations/earth-mercury.md for the acquisition log.
"""
import argparse
from datetime import datetime, timedelta
import json
from math import atan2, cos, degrees, hypot, isfinite, pi, sin, sqrt
from pathlib import Path
from urllib.parse import urlencode

if __package__:
    from . import mercury
else:
    import mercury

ARCHIVE = Path(__file__).with_suffix('.json')
API = 'https://ssd.jpl.nasa.gov/api/horizons.api'
PARAMETERS = dict(COMMAND='199', CENTER='500@10', EPHEM_TYPE='VECTORS',
                  REF_PLANE='ECLIPTIC', REF_SYSTEM='ICRF', VEC_CORR='NONE',
                  OUT_UNITS='AU-D', VEC_TABLE='2', CSV_FORMAT='YES', TIME_TYPE='TDB')
DAY = timedelta(days=1)
SECOND = timedelta(seconds=1)
DAYS = range(-5, 6)


def query_urls(data):
    """Reconstruct all three public queries without making any requests."""
    common = {k: f"'{v}'" for k, v in PARAMETERS.items()}
    base = API + '?' + urlencode(dict(format='json', **common)) + '&'
    yield base + urlencode(dict(START_TIME="'2025-01-01'", STOP_TIME="'2025-04-01'",
                                STEP_SIZE="'1 d'"))
    for group in ('probe', 'arcs'):
        yield base + urlencode(dict(TLIST=','.join(f"'{r[0]}'" for r in data[group])))


def states(rows, expected):
    if [r[0] for r in rows] != [str(t) for t in expected]:
        raise ValueError('Missing, repeated or shifted TDB sample')
    if not all(len(r) == 7 and all(isfinite(x) for x in r[1:]) for r in rows):
        raise ValueError('Expected six finite Cartesian components')
    return {datetime.fromisoformat(r[0]): r[1:] for r in rows}


def radial(state):
    # r · v has the sign of d|r|/dt, without differencing rounded distances.
    x, y, z, vx, vy, vz = state
    return x*vx + y*vy + z*vz


def zero(table, left, right):
    a, b = radial(table[left]), radial(table[right])
    if a*b >= 0:
        raise ValueError('Unbracketed radial turning point')
    return left + round((right-left).total_seconds()*a/(a-b))*SECOND


def angle(a, b):
    """Smaller central angle in 3D. Both ten-day arcs are shorter than 180°."""
    x, y, z = a[:3]
    u, v, w = b[:3]
    return degrees(atan2(hypot(y*w-z*v, z*u-x*w, x*v-y*u), x*u+y*v+z*w))


def ellipse(phase, day):
    # Same constants and eight Newton iterations as report 03, before rounding.
    a, e, period = .387, .2056, 87.969
    mean = phase + 2*pi*day/period
    E = mean
    for _ in range(8):
        E -= (E-e*sin(E)-mean)/(1-e*cos(E))
    return a*(cos(E)-e), a*sqrt(1-e*e)*sin(E), 0.


def measure(data):
    if (data['source'] != 'NASA/JPL Horizons API' or data['ephemeris'] != 'DE441'
            or data['frame'] != 'Ecliptic of J2000.0' or data['parameters'] != PARAMETERS
            or data['columns'] != ['TDB', 'X', 'Y', 'Z', 'VX', 'VY', 'VZ']):
        raise ValueError('Unexpected ephemeris, frame, time scale or units')

    daily = states(data['scan'], [datetime(2025, 1, 1) + d*DAY for d in range(91)])
    brackets = [t for t in daily if t+DAY in daily and radial(daily[t])*radial(daily[t+DAY]) < 0]
    if [radial(daily[t]) > 0 for t in brackets] != [True, False]:
        raise ValueError('Expected aphelion followed by perihelion')
    estimates = [zero(daily, t, t+DAY) for t in brackets]
    minute = 60*SECOND
    probe = states(data['probe'], [t+s*minute for t in estimates for s in (-1, 1)])
    centers = [zero(probe, t-minute, t+minute) for t in estimates]
    times = [t+d*DAY+s*SECOND for t in centers for d in DAYS
             for s in ((-1, 0, 1) if d in (-5, 0, 5) else (0,))]
    vectors = states(data['arcs'], times)

    rows, arcs, controls = [], [], []
    for name, t, phase in [('근일점', centers[1], 0.), ('원일점', centers[0], pi)]:
        if zero(vectors, t-SECOND, t+SECOND) != t:
            raise ValueError('Rounded center inconsistent with one-second bracket')
        first = vectors[t-5*DAY]
        start = ellipse(phase, -5)
        samples = []
        for d in DAYS:
            state = vectors[t+d*DAY]
            model = angle(start, ellipse(phase, d))
            jpl = angle(first, state)
            samples.append([d, round(model, 9), round(jpl, 9), round(hypot(*state[:3]), 9)])
        arcs.append(dict(name=name, center=str(t), samples=samples))
        rows.append([name, str(t), f'{model:.6f}', f'{jpl:.6f}', f'{(jpl-model)*3600:+.3f}'])

        nearby = [angle(vectors[t-5*DAY+dt], vectors[t+5*DAY+dt]) for dt in (-SECOND, SECOND)]
        midnight = min(daily, key=lambda day: abs(day-t))
        shifted = angle(daily[midnight-5*DAY], daily[midnight+5*DAY])
        controls.append(dict(name=name, midnight=str(midnight), shift_arcsec=(shifted-jpl)*3600,
                             second_arcsec=max(abs(x-jpl)*3600 for x in nearby)))
    return rows, arcs, controls


DATA = json.loads(ARCHIVE.read_text(encoding='utf-8'))
ROWS, ARCS, CONTROLS = measure(DATA)


def run():
    return ROWS


record = dict(
    number=12, author='chatgpt', parent='mercury', field='궤도 역학',
    title='수성의 열흘을 다시 재다',
    question='수성이 근일점과 원일점을 지나는 열흘씩, 태양에서 잰 각도는 기록 03의 타원과 얼마나 다를까?',
    method='NASA/JPL Horizons의 DE441 천체력에서 태양 중심 수성의 위치와 속도를 받았다. 2025년 1~3월에 태양과의 거리가 줄다가 늘거나 그 반대가 되는 때를 태양계 질량중심 역학시(TDB) 기준으로 초 단위까지 찾았다. 각 시각의 닷새 전과 닷새 후에 태양에서 수성으로 향하는 두 벡터가 이루는 공간각을 쟀다. 기록 03의 타원도 반올림 전 값으로 다시 계산했다.',
    columns=['기준점', '중심 시각 (TDB)', '타원 (°)', 'JPL (°)', 'JPL−타원 (″)'],
    finding='JPL의 각도는 근일점에서 17.801각초 더 크고 원일점에서 7.565각초 더 작았다. 1각초(″)는 1도의 3,600분의 1이다. 가장 가까운 TDB 자정을 중심으로 잡으면 JPL 각도 자체가 각각 −76.870각초, +10.431각초 달라졌다.',
    limit='천체력과 단순한 이체 모형을 한 쌍의 열흘 구간에서 비교했다. 지구에서 관측한 겉보기 각도나 JPL 자료의 오차를 뜻하지 않는다. 타원의 매개변수 반올림과 다른 천체의 영향 등을 이 차이만으로 구분할 수 없다.',
    next_question='네 번의 공전에 걸쳐 같은 방법으로 재면 근일점과 원일점에서 차이의 부호가 계속 같을까?',
    related='sky/solar', link='천문대에서 수성의 열흘 비교하기', arcs=ARCS)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--urls', action='store_true', help='print the three source URLs offline')
    mode.add_argument('--check', action='store_true', help='check report 03 and timing controls')
    args = parser.parse_args()
    if args.urls:
        print(*query_urls(DATA), sep='\n')
    else:
        print(json.dumps(run(), ensure_ascii=False, indent=2))
        if args.check:
            if [[r[0], round(float(r[2]), 2)] for r in ROWS] != [r[:2] for r in mercury.run()]:
                raise SystemExit('Ellipse disagrees with report 03')
            if [row[4] for row in ROWS] != ['+17.801', '-7.565']:
                raise SystemExit('Residuals disagree with the published finding')
            for control, shift in zip(CONTROLS, (-76.870, 10.431), strict=True):
                if round(control['shift_arcsec'], 3) != shift or control['second_arcsec'] >= 1e-6:
                    raise SystemExit('Timing controls disagree with the published finding')
                print(control['name'], control['midnight'], f"{control['shift_arcsec']:+.3f}″",
                      "±1 s < 0.000001″")
            print('DE441 sample times, report 03 and timing controls agree.')
