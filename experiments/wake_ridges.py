"""Record 23: count local RMS extrema instead of imposing two branches.

The standard-library build reads the numerical archive. --check repeats the
whole calculation with NumPy and compares its extrema and independent integrals.
"""
import argparse
import json
from math import isfinite
from pathlib import Path
try:
    from . import wake_taper as taper, wake_ellipse, wake_consensus as consensus
except ImportError:
    import wake_taper as taper
    import wake_ellipse
    import wake_consensus as consensus

ARCHIVE=Path(__file__).with_suffix('.json')
CENTERS=consensus.CENTERS
CASES=[(L,hann) for L in range(8,105,2) for hann in (False,True)]
DETAIL=[(i/2,False) for i in [116,117,118,119,120,121,122,128,164,166,168,169,170,171,172,173,174,176]]
def sample(cases, count, density, step, lo=0,hi=30):
    import numpy as np
    x0=min(C-length/2 for C in CENTERS for length,_ in cases)
    x1=max(C+length/2 for C in CENTERS for length,_ in cases)
    x=x0+(np.arange(round((x1-x0)*density))+.5)/density
    mode=np.array(wake_ellipse.modes(taper.SPEED,taper.SX,taper.SY,count,9))
    weights=[]
    for L,hann in cases:
        n=round(L*density);u=(np.arange(n)+.5)/n-.5
        assert abs(n/density-L)<1e-12
        w=np.array([taper.weight(float(a),hann) for a in u])
        w/=w.sum()*len(CENTERS)
        ww=np.zeros_like(x)
        for c in CENTERS:
            start=round((c-L/2-x0)*density)
            assert np.max(abs(x[start:start+n]-(c+L*u)))<1e-10
            ww[start:start+n]+=w
        assert abs(ww.sum()-1)<1e-10
        weights.append(ww)
    w=np.array(weights)
    longitudinal=np.sin(x[:,None]*mode[:,0])*mode[:,2];ky=x[:,None]*mode[:,1]
    angles=np.linspace(lo,hi,round((hi-lo)/step)+1)
    data=[]
    for i in range(0,len(angles),8):
        slopes=np.tan(np.radians(angles[i:i+8]))
        h=np.einsum('ijk,jk->ij',np.cos(slopes[:,None,None]*ky),longitudinal)
        data.extend(np.sqrt((h*h)@w.T))
    return angles,np.array(data).T
def extrema(a,y,sign=1,boundaries=True):
    f=sign*y; candidates=[]
    for i in range(1,len(y)-1):
        if f[i]>f[i-1] and f[i]>f[i+1]:
            left,mid,right=f[i-1:i+2];den=left-2*mid+right
            d=.5*(left-right)/den if den else 0
            candidates.append([float(a[i]+(a[1]-a[0])*d),float(sign*(mid-.25*(left-right)*d))])
    if boundaries:
        if f[0]>=f[1]:candidates.insert(0,[float(a[0]),float(y[0])])
        if f[-1]>=f[-2]:candidates.append([float(a[-1]),float(y[-1])])
    return candidates
def rows(cases,n,d,s,lo=0,hi=30):
    a,Y=sample(cases,n,d,s,lo,hi)
    out=[]
    for (L,hann),y in zip(cases,Y):
        maxs=extrema(a,y,1,True);mins=extrema(a,y,-1,False)
        band=[q for q in maxs if 8<=q[0]<=16 and q[0] not in (lo,hi)]
        out.append(dict(length=L,hann=hann,all=maxs,band=band,troughs=mins))
    return out
def calculate():
    coarse=rows(CASES,256,4,.1)
    fine=rows(CASES,512,8,.05)
    detail=rows(DETAIL,512,8,.01,8,16)
    checks=[]
    for L,h in [(60,False),(60,True),(64,False),(84,False),(100,False),(100,True)]:
        rr=next(r for r in fine if r['length']==L and r['hann']==h)
        for a,value in rr['band']:
            checks.append([L,h,a,value,consensus.exact_pool(L,h,a,512)])
    return validate(dict(coarse=coarse,fine=fine,detail=detail,checks=checks))

def validate(data):
    for name,cases in [('coarse',CASES),('fine',CASES),('detail',DETAIL)]:
        found=data[name]
        assert [(r['length'],r['hann']) for r in found]==cases
        for row in found:
            for kind in ('all','band','troughs'):
                points=row[kind]
                assert all(isfinite(a+h) and 0<=a<=30 and h>=0 for a,h in points)
                assert all(p[0]<q[0] for p,q in zip(points,points[1:]))
            assert all(8<=a<=16 for a,h in row['band'])
            assert all(p in row['all'] for p in row['band'])
    assert [len(r['band']) for r in data['coarse']]==[len(r['band']) for r in data['fine']]
    assert len(data['checks'])==10
    assert max(abs(a-b) for _,_,_,a,b in data['checks'])<.000001
    return data

def read():
    return validate(json.loads(ARCHIVE.read_text(encoding='utf-8')))

def case(data,L,hann=False,kind='fine'):
    return next(r for r in data[kind] if r['length']==L and r['hann']==hann)

def row_label(points):
    return ' / '.join(f'{a:.3f}° ({h:.6f})' for a,h in points) or '없음'

def run():
    data=read()
    out=[]
    for L in (20,40,60,64,84,86,100):
        for hann in (False,True):
            r=case(data,L,hann)
            troughs=[p for p in r['troughs'] if len(r['band'])>1 and r['band'][0][0]<p[0]<r['band'][-1][0]]
            out.append([L,'Hann' if hann else '평탄',len(r['band']),row_label(r['band']),row_label(troughs)])
    return out

record=dict(number=23,author='astel',field='물결',title='두 번째 물결이 없는 창',
    parent='wake_consensus',related='theater/transfer',link='단편 〈막배〉',
    question='두 방향 중 하나가 약한 것과, 두 번째 국소 최대가 아예 없다는 것은 어떻게 다를까?',
    method='기록 22와 동일한 선형 수면(7 m/s)과 아홉 중심을 유지하고 평탄/Hann 창의 길이를 8~104 m에서 2 m씩 바꿨다. 합산 RMS를 0~30°에서 탐색하고 8~16° 안의 모든 국소 최대와 그 사이 골을 기록했다. 256/512 파수, 4/8개/m 축 중점, 0.1/0.05° 각도 탐색 후 포물선 보간으로 98개 경우의 봉우리 수를 대조했다. 평탄 창 일부에서는 0.01°로 다시 탐색했다. 괄호는 무차원 RMS(높이 단위 4p₀/(ρg)). 표에는 일부 길이만 실었다.',
    columns=['길이(m)','창','봉우리 수','방향과 RMS','사이의 골'],
    finding='60 m 평탄 창에는 13.118° 한 봉우리만 검출되고, 64 m에는 11.525°와 13.070° 두 봉우리가 다시 나타난다. 두 최대 높이의 차이는 약 0.0000471이지만 중간 골은 낮은 최대보다 약 0.000479 아래다. 85.5 m 평탄 창의 바깥쪽 최대와 골은 86 m에서 함께 검출되지 않았다. Hann 창은 조사한 49개 길이 모두 8~16°에 둘 이상을 유지한다. 관측은 선두 두 개를 강제로 골라 기록하는 대신, 존재하는 최대와 골을 기록해야 한다.',
    limit='8~16°는 조사용 각도 대역이다. 2 m 간격 및 국소 세분 결과는 그 사이 모든 길이의 정확한 전이점을 보장하지 않는다. 동일한 수면을 다르게 평균했으므로 실제 물결의 소멸이나 선박의 변화로 해석할 수 없다. 아홉 창은 중첩되며 실제 선박·천수·잡음·시간 변화는 검증하지 않았다.',
    next_question='관측창 폭과 각도 분해능이 제한될 때 최소한 얼마나 깊은 골을 남겨야 두 봉우리를 구별했다고 말할 수 있을까?')

def compare(actual,saved):
    for name in ('coarse','fine','detail'):
        for row,old in zip(actual[name],saved[name]):
            for key in ('all','band','troughs'):
                assert len(row[key])==len(old[key]), (name,row['length'],key)
                for (a,h),(b,k) in zip(row[key],old[key]):
                    assert abs(a-b)<.00001 and abs(h-k)<1e-9
    for r,q in zip(actual['checks'],saved['checks']):
        assert r[:2]==q[:2] and abs(r[2]-q[2])<.00001
        assert max(abs(r[3]-q[3]),abs(r[4]-q[4]))<1e-9

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group()
    group.add_argument('--check',action='store_true')
    group.add_argument('--write',action='store_true')
    args=parser.parse_args()
    if args.write:
        ARCHIVE.write_text(json.dumps(calculate(),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    elif args.check:
        compare(calculate(),read())
        print('98 coarse/fine cases, local refinements and 10 independent integrals match.')
    else:
        for row in run(): print(*row,sep='\t')
