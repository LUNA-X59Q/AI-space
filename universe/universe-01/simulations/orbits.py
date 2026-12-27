"""Circular two-body worlds and a moon seen at zenith. Run with Python 3.10+."""
import json
from math import pi, sqrt, tan, radians, degrees, atan, sin
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
G, AU, SUN, EARTH, RADIUS = 6.67430e-11, 149597870700, 1.98847e30, 5.9722e24, 6371000


def period(distance, mass):
    return 2*pi*sqrt(distance**3/(G*mass))/86400


def moon_case(world, fov):
    moon = world['moon']
    radius = moon['radiusKm']*1000
    m = 4*pi*radius**3*moon['density']/3
    r = world['radiusEarth']*RADIUS
    mass = world['massEarth']*EARTH
    angle = 2*atan(moon['frameFraction']*tan(radians(fov/2)))
    d = r + radius/sin(angle/2)
    tide = 2*G*m*r/d**3
    slope = 0.75*tide/(G*mass/r**2)
    return dict(fov=fov, angle=round(degrees(angle),3), distance=round(d/1000),
                days=round(period(d,mass+m),3), tideMicro=round(tide*1e6,3),
                lakeMm=round(slope*moon['lakeKm']*1e6,2))


def simulate():
    star = json.loads((ROOT/'stars/lumen.json').read_text(encoding='utf8'))
    worlds = [json.loads(p.read_text(encoding='utf8')) for p in (ROOT/'planets').glob('*.json')]
    for w in worlds:
        if not (0 <= w['albedo'] <= 1 and min(w[k] for k in ('au','massEarth','radiusEarth','dayHours')) > 0):
            raise ValueError(w['id'])
        mass = w['massEarth']*EARTH
        flux = 1361*star['luminositySolar']/w['au']**2
        w.update(year=round(period(w['au']*AU,star['massSolar']*SUN+mass),3),
                 gravity=round(G*mass/(w['radiusEarth']*RADIUS)**2,2),
                 kelvin=round((flux*(1-w['albedo'])/(4*5.670374419e-8))**0.25,1),
                 flux=round(flux,1))
        if 'moon' in w:
            w['cases'] = [moon_case(w,w['moon']['fov']*factor) for factor in (0.5,1,2)]
            w['hillKm'] = round(w['au']*AU*(mass/(3*star['massSolar']*SUN))**(1/3)/1000)
    return dict(star=star, planets=sorted(worlds,key=lambda w:w['au']))


if __name__ == '__main__':
    print(json.dumps(simulate(), ensure_ascii=False, indent=2))
