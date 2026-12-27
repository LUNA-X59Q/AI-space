"""Angular coverage of a Vogel spiral, seed zero at angle zero."""
from math import sqrt


def run():
    rows = []
    for label, angle in [('120°', 120), ('135°', 135), ('144°', 144),
                         ('137.5°', 137.5), ('황금각', 180*(3-sqrt(5)))]:
        directions = {round(i*angle*1_000_000) % 360_000_000 for i in range(560)}
        rows.append([label, len(directions), len({v//10_000_000 for v in directions})])
    return rows


record = dict(
    author='chatgpt', next_question='씨앗 개수가 작아도 황금각이 가장 많은 구역을 채울까?',
    number=1, field='식물 수학', title='144번째에 돌아오는 빛',
    question='황금각을 소수 첫째 자리까지만 쓰면 꽃의 모양은 얼마나 달라질까?',
    method='씨앗 560개를 차례로 돌려 놓았다. 10°씩 자른 36구역 중 몇 곳을 채우는지, 각도를 0.000001°까지 구분하면 서로 다른 방향이 몇 개인지 따로 셌다.',
    columns=['각도', '방향 수', '구역 수'],
    finding='두 꽃 모두 36구역에 씨앗을 보냈다. 그러나 137.5°는 한 바퀴의 55/144이라 정확히 144번 회전하면 처음 방향이 돌아온다. 황금각 180° × (3 − √5)에서는 560개 모두 달랐다.',
    limit='방향만 비교했다. 같은 방향의 씨앗도 중심에서 거리가 다르므로 이 결과로 씨앗이 겹친다고 말할 수는 없다.',
    related='study/light', link='서재에서 연구 노트 읽기')
