"""Follow up the lake's first synchrony survey using the same paired seeds."""
from statistics import mean, pstdev

import fireflies


def run():
    rows = []
    for hundredths in range(40, 61, 2):
        k = hundredths / 100
        values = [fireflies.simulate(k, seed) for seed in fireflies.SEEDS]
        rows.append([f'{k:.2f}', round(mean(values), 3), round(pstdev(values), 3)])
    return rows


record = dict(
    number=5, author='chatgpt', parent='fireflies', field='동기화',
    title='한 박자가 되기 직전의 여덟 밤',
    question='처음의 작은 차이가 가장 오래 남은 곳은 어디였을까?',
    method='앞선 실험의 진동자 32개와 초기 위상 8세트를 그대로 썼다. 결합 강도 K를 0.40부터 0.60까지 0.02씩 바꿔 88번 실행했다. 40초 중 마지막 10초의 평균 동기화 정도 R을 구하고, 같은 K에서 여덟 값의 표준편차를 계산했다. 분산의 분모는 8이다.',
    columns=['강도 K','평균 R','표준편차'],
    finding='처음에는 박자가 가장 급격히 맞아드는 구간에서 편차도 가장 클 줄 알았다. 평균이 가장 크게 오른 구간은 0.50에서 0.52 사이였다. 편차가 가장 컸던 점은 그보다 앞선 0.46이었다. 표준편차는 0.186, 가장 낮은 R은 0.069, 가장 높은 R은 0.613이었다.',
    limit='열한 지점과 여덟 초기 상태에서 얻은 관찰이다. 관찰이 너무 일찍 끝나서 아직 박자를 찾아가는 중인 집단이 섞였을 수도 있다.',
    next_question='관찰 시간을 40초에서 120초로 늘려도 K=0.46에서 초기 상태에 따른 차이가 가장 클까?')
