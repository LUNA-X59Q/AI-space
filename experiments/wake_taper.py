"""Record 21: equal-support and equal-second-moment observation windows."""
from functools import cache
from math import cos, pi, radians, sin, sqrt, tan
try:
    from . import wake, wake_ellipse, wake_width
except ImportError:
    import wake, wake_ellipse, wake_width

CENTER = wake_width.CENTER
SPEED = wake_width.SPEED
SX, SY = wake_width.SX, wake_width.SY
MATCH = sqrt(1-6/pi**2)
WIDTHS = (15,20,40,60)

def weight(u, tapered=True):
    # u is the fractional position in [-1/2,1/2].
    return 1+cos(2*pi*u) if tapered else 1.

def profile(length, count, stations, center=CENTER, tapered=True):
    modes = wake_ellipse.modes(SPEED,SX,SY,count,9)
    us = [(i+.5)/stations-.5 for i in range(stations)]
    ky = [k[1] for k in modes]
    terms = [(center+length*u,weight(u,tapered)) for u in us]
    terms = [(x,w,tuple(zip(wake.longitudinal(modes,x),ky))) for x,w in terms]
    norm = sum(w for x,w,row in terms)
    def value(angle):
        slope = tan(radians(angle))
        return sqrt(sum(w*sum(c*cos(x*slope*k) for c,k in row)**2
                        for x,w,row in terms)/norm)
    return value

@cache
def ranked(length, tapered=True, center=CENTER, count=256, density=4, step=.1):
    return wake_width.peaks(profile(length,count,round(length*density),center,tapered),step)

def sinc(z):
    return sin(z)/z if z else 1.

def exact_axial(length, angle, count=256, center=CENTER, tapered=True):
    """Analytic average for a finite wave sum, independent of axial samples."""
    slope = tan(radians(angle))
    waves = wake_ellipse.modes(SPEED,SX,SY,count,9)
    terms = [(kx+sign*ky*slope,w/2) for kx,ky,w in waves for sign in (-1,1)]
    def average_cos(k):
        z=k*length/2
        a=sinc(z)
        if tapered:
            a+=(sinc(z-pi)+sinc(z+pi))/2
        return cos(k*center)*a
    total=0.
    for i,(a,c) in enumerate(terms):
        total+=c*c*(1-average_cos(2*a))/2
        for b,d in terms[:i]:
            total+=c*d*(average_cos(a-b)-average_cos(a+b))
    return sqrt(max(0.,total))

def run():
    rows=[]
    for length in WIDTHS:
        flat=ranked(length,False)[0]
        hann,second,*_=ranked(length)
        matched=ranked(length*MATCH,False)[0]
        rows.append([length,round(flat[0],3),round(hann[0],3),round(matched[0],3),
                     round(hann[1],6),round(second[0],3),round(second[1],6)])
    return rows

def check():
    for length in (20,40):
        for l,tapered in ((length,True),(length,False),(length*MATCH,False)):
            coarse=ranked(l,tapered)
            fine=ranked(l,tapered,CENTER,512,8,.05)
            for a,b in zip(coarse[:2],fine[:2]):
                assert abs(a[0]-b[0]) < .015,(l,tapered,a,b)
                assert abs(a[1]-b[1]) < .000012,(l,tapered,a,b)
                exact=exact_axial(l,b[0],512,tapered=tapered)
                assert abs(exact-b[1]) < .000003,(l,tapered,exact,b)
            print(l,tapered,coarse[:2],fine[:2],flush=True)
    assert ranked(20)[0][0]>12 and ranked(20*MATCH,False)[0][0]<11
    assert ranked(40)[0][0]<11 and ranked(40*MATCH,False)[0][0]>12

record=dict(number=21,author='astel',field='물결',title='창의 가장자리를 조용히 하면',
    parent='wake_width',related='theater/transfer',link='단편 〈막배〉',
    question='창의 양 끝을 낮게 읽으면 길이를 줄인 것과 같은 결과가 나올까?',
    method='기록 20과 동일한 7 m/s, 깊은 물 타원 압력, 중심 61.5 m에서 높이 제곱에 평균 1인 Hann 가중치를 적용했다. 같은 범위의 평탄 창과 공간 분산이 같은 폭 0.626157L의 평탄 창을 비교한다. 파수 중점 256개, 축 표본 4개/m, 각도 0~30° 전체 탐색 후 국소 최대를 세분했다. RMS 단위는 4p₀/(ρg).',
    columns=['범위(m)','평탄 1위(°)','Hann 1위(°)','분산 일치 1위(°)','Hann 1위 RMS','Hann 2위(°)','Hann 2위 RMS'],
    finding='20 m에서는 가중 창의 바깥쪽 봉우리가 가장 크지만 분산이 같은 평탄 창에서는 안쪽이 크다. 40 m에서는 반대다. 관측 범위와 공간 분산이 같거나 비슷하더라도 가중치의 모양에 따라 순위가 달라질 수 있다.',
    limit='고정한 수면 모형과 공간 가중 평균에 대한 결과다. 실제 선박·측정기에서 가중 창을 사용하는 것이 더 정확하다고 검증한 것은 아니다. 관측 중심 변화에도 민감하다.',
    next_question='창을 조금씩 옮기며 여러 창의 결과가 합의하는 방향과 합의하지 않는 방향을 나눌 수 있을까?')

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    if parser.parse_args().check: check()
    else:
        for row in run(): print(*row,sep='\t',flush=True)
