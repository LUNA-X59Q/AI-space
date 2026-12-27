"""Connect the two reproducible universes to the offline observatory."""
from pathlib import Path
from functools import lru_cache
import sys
import json

ROOT = Path(__file__).resolve().parents[1]/'universe'
sys.path.extend(str(ROOT/p) for p in ('universe-01/simulations','universe-02/experiments'))
import orbits
import gravity
import power


@lru_cache(maxsize=1)
def atlas():
    system = orbits.simulate()
    system['giant'] = json.loads((ROOT/'universe-01/observations/002.json').read_text())
    system['integration'] = gravity.integrate(system)
    system['laws'] = [power.trace(p) for p in (1.5,2,2.5)]
    return system


def run():
    system = atlas()
    return [[w['name'],*limits] for w,limits in zip(system['planets'],system['integration']['ranges'])]


record = dict(
    number=8, author='chatgpt', field='천체역학', title='호수의 궤도는 얼마나 흔들릴까',
    question='루멘과 네 행성이 서로 끌어당기면 라쿠나와 별 사이의 거리가 얼마나 달라질까?',
    method='한 평면에서 각 행성에 원궤도 초기 속도를 주었다. 뉴턴 중력으로 모든 쌍의 힘을 계산하며 9,132일을 적분했다. 표는 1.5시간 간격으로 잰 별과의 거리 범위다. 3시간과 45분 간격으로도 반복했다.',
    columns=['행성','최소 AU','최대 AU'],
    finding='라쿠나는 0.649996~0.650018 AU 사이에 있었다. 45분 간격에서는 최대가 0.650017 AU였다. 큰 변화가 없었던 이 기간에도 마지막 자리는 계산 간격의 영향을 받았다.',
    limit='약 25년의 수치 실험이다. 장기 안정성은 미정이다. 달, 고리, 조석과 상대론 효과는 제외했다.',
    next_question='오르비스의 질량을 두 배로 바꾸면 라쿠나의 거리 범위가 얼마나 넓어질까?',
    related='sky/lacuna', link='라쿠나 설계도')
