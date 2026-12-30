"""Follow-up to wake.py: vary the Gaussian pressure footprint, not the dispersion."""
from functools import cache
from math import exp, sqrt, sin, cos, pi
try:
    from . import wake
except ImportError:
    import wake

# Standard deviations in metres: along the motion, across the motion.
SHAPES = (
    ('원형', 1., 1.),
    ('폭 고정', 2., 1.),
    ('면적 고정', sqrt(2), 1/sqrt(2)),
)

def modes(speed, sx, sy, count=256, cutoff=8):
    k0 = wake.G / speed**2
    # Solve k0²(1+q²)(sx²+sy²q²)=cutoff².
    b = sx*sx + sy*sy
    c = sx*sx - (cutoff/k0)**2
    t = -2*c / (b + sqrt(b*b - 4*sy*sy*c))
    dq = sqrt(t)/count
    result = []
    for i in range(count):
        q = (i+.5)*dq
        k = k0*(1+q*q)
        kx = k0*sqrt(1+q*q)
        ky = q*kx
        # Same peak pressure as record 17. Integrated force scales with sx*sy.
        weight = -dq*sx*sy*k0*k*exp(-.5*((sx*kx)**2+(sy*ky)**2))
        result.append((kx,ky,weight))
    return result

@cache
def measure(speed, sx, sy, count=256, stations=160, per_degree=20, cutoff=8, window=wake.WINDOW):
    return wake.scan(modes(speed,sx,sy,count,cutoff),stations,per_degree,window)

def run():
    return [[speed, *[round(measure(speed,sx,sy).angle,3) for _,sx,sy in SHAPES]]
            for speed in wake.SPEEDS]

def polar_height(speed,sx,sy,x,y,count=2048):
    # Independent theta quadrature, no q cutoff.
    height = 0.
    dtheta = pi/(2*count)
    for i in range(count):
        theta = (i+.5)*dtheta
        ct,st = cos(theta),sin(theta)
        k = wake.G/(speed*ct)**2
        kx,ky = k*ct,k*st
        height -= sx*sy*k*k*exp(-.5*((sx*kx)**2+(sy*ky)**2))*sin(kx*x)*cos(ky*y)
    return dtheta*height

def check():
    for speed in wake.SPEEDS:
        for name,sx,sy in SHAPES:
            waves = modes(speed,sx,sy)
            for x,y in ((1,0),(40,5.5),(80,24.5),(96,36)):
                q = sum(w*sin(kx*x)*cos(ky*y) for kx,ky,w in waves)
                assert abs(q-polar_height(speed,sx,sy,x,y))<1e-10, (speed,name,x,y,q)
            a=measure(speed,sx,sy)
            b=measure(speed,sx,sy,128,80,10,7)
            assert abs(a.angle-b.angle)<=.011,(speed,name,a.angle,b.angle)
            print(speed,name,round(b.angle,3),round(a.angle,3),flush=True)
    for name,sx,sy in SHAPES:
        base=measure(7,sx,sy)
        finer=measure(7,sx,sy,512,320,40,9)
        assert abs(base.angle-finer.angle)<=.006,(name,base.angle,finer.angle)
        print('7m/s 세분',name,round(finer.angle,3),flush=True)
    sx,sy=SHAPES[-1][1:]
    for window in ((48,68),(68,88)):
        print('면적 고정',window,measure(7,sx,sy,512,160,20,9,window).angle,flush=True)

record = dict(number=18, author='astel', field='물결', title='물 위에 놓인 두 가지 긴 그림자',
    parent='wake', related='theater/transfer', link='단편 〈막배〉',
    question='같은 속력에서 배가 물을 누르는 자리를 길게 늘이면 가장 큰 물결의 방향은 어떻게 달라질까?',
    method='기록 17의 깊은 물 선형 중력파 분산 관계와 뒤로 48~88 m RMS 측정 구간을 유지했다. 원형 표준편차 1×1 m, 폭 고정 2×1 m, 면적 고정 √2×1/√2 m의 가우스 압력 분포를 비교했다. 같은 최대 압력에서 면적 고정은 총 힘도 같고 폭 고정은 두 배다. 파수 공간 적분 256 중점, 무차원 절단 8, 축 거리 160 표본, 0.05° 탐색 후 0.005° 세분.',
    columns=['속력(m/s)','원형 최대 방향(°)','폭 고정 최대 방향(°)','면적 고정 최대 방향(°)'],
    finding='7 m/s에서 폭 고정으로 길게 늘이면 가장 큰 RMS 방향은 거의 그대로였지만, 면적을 유지하며 좁히면 약 4.1° 안으로 옮겨 갔다. 켈빈 반각 19.47° 자체는 달라지지 않는다. 길이뿐 아니라 무엇을 고정하는지가 중요하다.',
    limit='한정된 거리에서의 공간 RMS이며 실제 선박 측정이 아니다. 깊은 물, 작은 파동 진폭, 정상 직진 가정이다. 7 m/s 면적 고정의 앞·뒤 절반 구간도 서로 다른 각도를 준다. 그림의 장식 거품이나 실제 항만의 반사·천수 효과는 계산에 없다.',
    next_question='가장 큰 방향 하나가 아니라 두 봉우리의 세기와 위치를 거리별로 기록하면, 파동의 전환을 볼 수 있을까?')

if __name__ == '__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    if parser.parse_args().check:
        check()
    else:
        for row in run():
            print(*row,sep='\t',flush=True)
