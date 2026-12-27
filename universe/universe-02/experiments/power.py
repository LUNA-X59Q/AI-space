"""Compare central forces with the same acceleration at unit distance."""
from math import hypot, pi


def trace(p, steps=19200):
    x,y,vx,vy = 1.,0.,0.,0.85
    h = 8*pi/steps
    path = []
    nearest = 1.
    for i in range(steps+1):
        r = hypot(x,y)
        nearest = min(r,nearest)
        if i % (steps//240) == 0:
            path.append([round(x,4),round(y,4)])
        if i == steps:
            break
        vx -= h*x/(2*r**(p+1))
        vy -= h*y/(2*r**(p+1))
        x,y = x+h*vx,y+h*vy
        r = hypot(x,y)
        vx -= h*x/(2*r**(p+1))
        vy -= h*y/(2*r**(p+1))
    return dict(power=p, nearest=round(nearest,4), path=path)


if __name__ == '__main__':
    for p in (1.5,2,2.5):
        print(p, [trace(p,n)['nearest'] for n in (4800,9600,19200)])
