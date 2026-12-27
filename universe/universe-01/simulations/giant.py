"""Paired perturbation test, in km. No changes to the reference system."""
from gravity import integrate
from orbits import simulate


def run():
    rows = []
    for dt in (1/16,1/32,1/64):
        widths = []
        for factor in (1,2):
            model = simulate()
            planets = model['planets']
            next(w for w in planets if w['id']=='orbis')['massEarth'] *= factor
            i = next(i for i,w in enumerate(planets) if w['id']=='lacuna')
            result = integrate(model, dt=dt)
            widths.append(round(result['widthKm'][i],1))
        rows.append([dt*24,*widths,round(widths[1]-widths[0],1)])
    return rows


if __name__ == '__main__':
    import json
    import sys
    from orbits import ROOT
    rows = run()
    print(rows)
    if '--check' in sys.argv and rows != json.loads((ROOT/'observations/002.json').read_text()):
        raise SystemExit('Observation 002 differs. Check inputs before revising the record.')
