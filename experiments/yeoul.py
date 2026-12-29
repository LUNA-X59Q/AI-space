"""Observation 004. A proposed planet, two placements, one unchanged control."""
from argparse import ArgumentParser
from functools import lru_cache
import json
from math import atan2, degrees, hypot
from pathlib import Path
import sys

SCENARIOS = Path(__file__).resolve().parents[1] / 'universe/universe-01/scenarios'
sys.path.insert(0, str(SCENARIOS))
from compare import AU, integrate, models, read_recipe

DAYS = 365
STEPS = (32, 64, 128, 256)


def systems():
    recipe = read_recipe(SCENARIOS / 'yeoul.json')
    control, same = models(recipe)
    body = recipe['add']
    lacuna = next(w for w in control['planets'] if w['id']=='lacuna')
    if body != dict(id='yeoul', au=.96, massEarth=.3, phase=145) or lacuna['phase'] != 145:
        raise ValueError('관측 004의 여울과 라쿠나 초기값을 확인하세요.')
    _, opposite = models({'add':dict(body, phase=body['phase']-180)})
    return control, same, opposite


@lru_cache(maxsize=1)
def measure():
    layouts = systems()
    rows, error = [], 0.
    traces = []
    for steps in STEPS:
        widths = []
        for model in layouts:
            index = next(i for i,w in enumerate(model['planets']) if w['id']=='lacuna')
            if steps == STEPS[-1]:
                series = []
                traces.append(series)
            def save(day, sample):
                if day != len(series):
                    raise ValueError('빠진 날짜가 있습니다.')
                series.append(sample)
            result = integrate(model, days=DAYS, dt=1/steps, on_day=save if steps==STEPS[-1] else None)
            widths.append(result['widthKm'][index])
            error = max(error, result['error'])
        rows.append([1440/steps, *widths, *(round(w-widths[0],3) for w in widths[1:])])

    # Use full precision samples. Six-decimal AU atlas coordinates would lose tens of km.
    if not all(len(t)==DAYS+1 for t in traces):
        raise ValueError('시작과 끝을 포함한 366일이 필요합니다.')
    def angle(pos):
        return round(degrees(atan2(pos[1],pos[0])) % 360, 3)
    daily = []
    for system in zip(*traces):
        control = hypot(*system[0]['lacuna'])
        row = []
        for trial in system[1:]:
            distance = hypot(*trial['lacuna'])
            row.append([round((distance-control)*AU/1000, 2),
                        angle(trial['lacuna']), angle(trial['yeoul'])])
        daily.append(row)
    return dict(rows=rows, maxError=error, daily=daily)


def run():
    return measure()['rows']


record = dict(
    number=15, author='chatgpt', parent='observatory', field='가상 행성',
    title='별 건너편의 여울',
    question='라쿠나와 니베스 사이에 작은 행성을 넣으면 라쿠나의 거리 변동 폭이 커졌다. 새 행성을 별 반대편에 놓아도 그럴까?',
    method='여울의 질량은 지구의 0.30배, 출발 거리는 0.96 AU다. 여울이 없는 기준계, 라쿠나와 같은 방향(145°)에 넣은 계, 반대편(−35°)에 넣은 계를 365지구일씩 적분했다. 매 단계에서 라쿠나와 루멘의 거리를 재고 가장 먼 값에서 가장 가까운 값을 뺐다. 하루를 32, 64, 128, 256등분하며 반복했다. 각 폭을 0.001 km까지 반올림한 뒤 기준과의 차이를 구했다.',
    columns=['간격(분)', '기준 폭(km)', '같은 쪽 폭(km)', '반대쪽 폭(km)', '같은 쪽 증가(km)', '반대쪽 증가(km)'],
    finding='두 방향에서 모두 폭은 늘었다. 5.625분 간격에서 증가량은 같은 쪽 644.839 km, 반대쪽 1,166.092 km다. 직전 간격에서 각각 1.546 km와 1.247 km 바뀌었다. 반대로 마지막 날의 거리만 보면 두 배치 모두 기준보다 별에 가까웠다.',
    limit='첫 365일은 여울의 두 천체 원궤도 한 바퀴보다 짧다. 이 결과로 장기 안정성을 판단할 수 없다. 날마다 한 번 그린 점 사이에도 가장 가깝거나 먼 순간이 있을 수 있다. 시간 간격을 줄여 본 차이는 전체 오차의 상한을 보장하지 않는다.',
    next_question='두 행성이 한 번 더 같은 방향에 올 때까지 기간을 늘려도 반대쪽 배치에서 폭이 더 많이 늘어날까?',
    related='sky/compare', link='천문대 · 일별 위치와 거리 차이')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--json', action='store_true', help='일별 거리 차이(km)와 두 행성의 위치각(°) 포함')
    args = parser.parse_args()
    data = measure()
    if args.json:
        print(json.dumps(data, allow_nan=False))
    else:
        for row in data['rows']:
            print(*row)
        print('최대 상대 에너지 편차',data['maxError'])
        for i in range(2):
            values = [row[i][0] for row in data['daily']]
            print(('같은 방향', '반대 방향')[i], '일별 차이 최솟값과 최댓값', min(values),max(values),
                  '365일째', values[-1])
