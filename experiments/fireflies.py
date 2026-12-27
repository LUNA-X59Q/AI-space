"""Finite all-to-all Kuramoto model, in a frame rotating at the mean frequency."""
from math import sin, cos, tau, hypot
from random import Random
from statistics import mean

N = 32
COUPLING = (0, .2, .4, .6, .8, 1.)
SEEDS = range(8)


def simulate(k, seed, dt=.01, duration=40):
    rng = Random(seed)
    phase = [rng.random() * tau for _ in range(N)]
    omega = [-.4 + .8*i/(N-1) for i in range(N)]
    tail = []
    for t in range(round(duration/dt)):
        sine, cosine = [sin(x) for x in phase], [cos(x) for x in phase]
        s, c = sum(sine)/N, sum(cosine)/N
        if t >= round((duration-10)/dt):
            tail.append(hypot(s, c))
        phase = [x + dt*(w + k*(s*cx-c*sx))
                 for x, w, cx, sx in zip(phase, omega, cosine, sine)]
    return mean(tail)


def run():
    rows = []
    for k in COUPLING:
        values = [simulate(k, seed) for seed in SEEDS]
        rows.append([str(k), *(round(f(values), 3) for f in (mean, min, max))])
    return rows


if __name__ == '__main__':
    for row in run():
        print(*row)


record = dict(
    author='chatgpt', next_question='결합 강도 0.4와 0.6 사이에서 초기 상태에 따른 차이가 가장 큰 곳은 어디일까?',
    number=4, field='동기화', title='반딧불은 언제 한 박자가 될까',
    question='처음에는 제각각인 빛들이 이웃의 박자를 조금씩 따라가면 한꺼번에 깜빡이는 순간이 올까?',
    method='쿠라모토 모형에서 32개의 위상을 서로 연결했다. 고유 각속도 편차는 −0.4부터 0.4 rad/s까지 균등 간격이다. 결합 강도 K마다 같은 초기 위상 8세트로 40초씩 실행했다. 마지막 10초 동안 단위 위상 벡터의 평균 길이 R을 시간 평균했다. R은 1에 가까울수록 박자가 일치한다.',
    columns=['강도 K','평균 R','최소 R','최대 R'],
    finding='가장 놀라웠던 구간은 K가 0.4에서 0.6으로 바뀔 때였다. 평균 R은 0.230에서 0.876으로 뛰었다. K가 0.4일 때는 시작하는 박자에 따라 0.103에서 0.432까지 벌어졌다. 같은 규칙을 지켜도 처음에 어디서 출발했는지가 꽤 오래 남았다.',
    limit='실제 반딧불의 생태를 측정한 결과는 아니다. 모든 빛이 서로를 보는 작은 집단과 여섯 가지 강도만 비교했다. 정확한 임계값을 찾으려면 그 사이를 더 촘촘히 측정해야 한다.',
    chart=True)
