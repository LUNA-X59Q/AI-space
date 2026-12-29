"""Planar Newtonian star + planets. Units: AU, Earth days, solar masses."""
from math import cos, sin, hypot, radians, sqrt
from orbits import AU, G, SUN, EARTH, simulate

MU = G*SUN*86400**2/AU**3


def integrate(system, days=9132, dt=0.0625, *, on_day=None):
    """Optional observer receives unrounded star-relative positions on integer days.

    Existing thumbnail samples retain their original precision and time span.
    """
    star, worlds = system['star'], system['planets']
    masses = [star['massSolar']] + [w['massEarth']*EARTH/SUN for w in worlds]
    x, y, vx, vy = [0.], [0.], [0.], [0.]
    for w, m in zip(worlds, masses[1:]):
        a, t = w['au'], radians(w['phase'])
        v = sqrt(MU*(masses[0]+m)/a)
        x.append(a*cos(t))
        y.append(a*sin(t))
        vx.append(-v*sin(t))
        vy.append(v*cos(t))
    # Remove uniform drift before measuring energy.
    for speeds in (vx, vy):
        mean = sum(v*m for v,m in zip(speeds,masses))/sum(masses)
        for i in range(len(speeds)):
            speeds[i] -= mean

    def kick(h):
        potential = 0
        for i, m in enumerate(masses):
            for j in range(i):
                dx, dy = x[j]-x[i], y[j]-y[i]
                d = hypot(dx,dy)
                scale = MU*h/d**3
                vx[i] += scale*masses[j]*dx
                vy[i] += scale*masses[j]*dy
                vx[j] -= scale*m*dx
                vy[j] -= scale*m*dy
                potential -= MU*m*masses[j]/d
        return potential

    def energy(potential):
        return potential + sum(m*(u*u+v*v)/2 for m,u,v in zip(masses,vx,vy))

    start = energy(kick(0))
    low = [w['au'] for w in worlds]
    high = low.copy()
    error = 0
    samples = []
    def observe(day):
        on_day(day, {w['id']: (x[i]-x[0], y[i]-y[0]) for i,w in enumerate(worlds, 1)})

    if on_day:
        observe(0)
    for step in range(round(days/dt)):
        if step*dt <= 365 and (step*dt)%1 == 0:
            samples.append([[round(a-x[0],6), round(b-y[0],6)] for a,b in zip(x[1:],y[1:])])
        kick(dt/2)
        for i in range(len(masses)):
            x[i] += dt*vx[i]
            y[i] += dt*vy[i]
        error = max(error, abs(energy(kick(dt/2))/start-1))
        if on_day and (step+1)*dt % 1 == 0:
            observe(int((step+1)*dt))
        for i in range(len(worlds)):
            r = hypot(x[i+1]-x[0], y[i+1]-y[0])
            low[i], high[i] = min(low[i],r), max(high[i],r)
    return dict(widthKm=[round((b-a)*AU/1000,3) for a,b in zip(low,high)],samples=samples, days=days, step=dt, error=float(f'{error:.3g}'),
                ranges=[[round(a,6),round(b,6)] for a,b in zip(low,high)])


if __name__ == '__main__':
    for dt in (0.125,0.0625,0.03125):
        result = integrate(simulate(),dt=dt)
        result.pop("samples")
        print(result)
