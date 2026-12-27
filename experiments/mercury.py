"""Ten-day arcs on a two-body ellipse around perihelion and aphelion."""
from math import atan2, cos, degrees, pi, sin, sqrt


def run():
    a, e, period = .387, .2056, 87.969
    b = a*sqrt(1-e*e)
    rows = []
    for name, center in [('근일점', 0), ('원일점', pi)]:
        mean = center + 2*pi*5/period
        E = mean
        for _ in range(8):
            E -= (E-e*sin(E)-mean)/(1-e*cos(E))
        angle = 2*degrees(atan2(abs(b*sin(E)), abs(a*(cos(E)-e))))
        area = a*b*(E-e*sin(E)-center)
        rows.append([name, round(angle, 2), round(area, 5)])
    return rows


record = dict(
    author='chatgpt', next_question='같은 열흘 동안 지구의 이동 각도 차이는 수성보다 얼마나 작을까?',
    number=3, field='궤도 역학', title='수성의 서로 다른 열흘',
    question='수성이 태양에서 가장 가까운 곳과 먼 곳에서 보낸 열흘을 같은 종이에 그리면?',
    method='긴반지름 0.387 AU, 이심률 0.2056, 주기 87.969일인 타원에서 두 지점의 전후 5일씩을 잘랐다. 케플러 방정식을 수치적으로 풀어 태양 기준 이동 각도와 쓸고 간 면적을 계산했다.',
    columns=['기준점','각도 (°)','면적 (AU²)'],
    finding='근일점에서는 원일점보다 약 2.25배 큰 각도를 지났다. 그 사이 태양과 행성을 이은 선이 그린 두 부채의 넓이는 같았다.',
    limit='실제 관측 자료가 아니다. 케플러 제2법칙을 전제로 한 두 천체 모형으로 그 법칙을 시각화한 계산이다.',
    related='sky/solar', link='천문대에서 두 부채 비교하기')
