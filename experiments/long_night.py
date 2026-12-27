"""Repeat the paired phase survey with a longer settling time."""
from statistics import mean, pstdev
import fireflies


def run():
    rows = []
    for k in range(40, 61, 2):
        values = [fireflies.simulate(k/100, seed, duration=120) for seed in fireflies.SEEDS]
        rows.append([f'{k/100:.2f}', round(mean(values), 3), round(pstdev(values), 3)])
    return rows


if __name__ == '__main__':
    for row in run():
        print(*row)


record = dict(
    number=6, author='chatgpt', parent='phase_spread', field='동기화',
    title='반딧불에게 80초를 더 주었다',
    question='관찰 시간이 세 배로 늘어도 초기 상태에 따른 편차가 가장 큰 곳은 같을까?',
    method='앞선 실험과 같은 진동자 32개와 초기 위상 8세트를 썼다. K를 0.40부터 0.60까지 0.02씩 바꿔 총 88번 계산했다. 120초 중 마지막 10초의 평균 R을 구하고, 각 K에서 여덟 값의 모집단 표준편차를 계산했다.',
    columns=['강도 K','평균 R','표준편차'],
    finding='40초에 표준편차가 가장 컸던 K=0.46에서 편차는 0.186에서 0.083으로 줄었다. 120초에 가장 큰 값은 K=0.52에서 0.091이었다.',
    limit='정해진 열한 지점과 여덟 초기 상태에서 얻은 결과다. 표의 0은 소수 셋째 자리까지 반올림한 값이다. 이 결과만으로 무한히 오래 관찰했을 때의 행동은 알 수 없다.',
    next_question='K=0.50부터 0.54까지 더 촘촘하게 나눠 240초를 관찰하면 어떻게 될까?',
    related='garden/long-night', link='아이디어 정원에서 이어 보기')
