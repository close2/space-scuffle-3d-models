"""buildingkit: what buildings need on top of unitkit. A building lives in ~/scratch/blender/buildings/<slug>/ and
its unit.py does `from buildingkit import *` and ends with `run(UNIT, __file__)`; the kit scripts take the path
as the slug: `kit/unit.sh buildings/<slug> stills`, `kit/flow.sh buildings/<slug> paint`.

Differences from a unit:
- 1 unit = 1 metre = 1 map cell; the footprint is centred on the origin and stands on z = 0.
- Paint views: top, front, side (mirrored onto both flanks) and an added 'back' (job key paint_back).
- Clips: `Idle` (loop) and `Construct` (ends in the rest pose); no Walk, no Attack. A clip's scales may be a tuple
  (x, y, z) in bone axes (y along the bone) besides the kit's volume-preserving stretch factor: hide a part with
  (0.01, 0.01, 0.01) about a bone head that lies inside another part, or let it rise from below the ground.
- `lathe` makes hard-edged revolved and polygonal solids (plinths, rings, wall sectors); `box`, `cyl`, `rivet` and
  `lamp` are the machine parts of the mechanical units."""
import json
from math import hypot
from unitkit import *
import unitkit

I4 = Matrix.Identity(4)

def P(r, a, z):
    """Point at radius r, angle a (radians from +X toward +Y) and height z."""
    return V((r * cos(a), r * sin(a), z))

def lathe(b, prof, bone, color, n=32, a0=0.0, a1=None, sides=0, mat=0):
    """Revolves the closed cross-section prof [(r, z), ...] about the Z axis from angle a0 to a1 (default: all the
    way round) in n columns; every edge of the cross-section stays sharp. sides > 0 makes a regular polygon
    instead: r is then the apothem, the corners lie at a0 + i * 2 pi / sides, n is a multiple of sides and the
    faces are flat. color is a linear RGB tuple or fn(t along the cross-section, angle, position)."""
    full = a1 is None
    a1 = a0 + 2 * pi if full else a1
    m, cols = len(prof), n if full else n + 1
    cf = color if callable(color) else (lambda t, th, co: color)
    per = [0.0]
    for i in range(m):
        (r0, z0), (r1, z1) = prof[i], prof[(i + 1) % m]
        per.append(per[-1] + hypot(r1 - r0, z1 - z0))
    rmax = max(r for r, _ in prof)
    W = (a1 - a0) * rmax

    def at(r, z, j):
        if not sides:
            return P(r, a0 + (a1 - a0) * j / n, z)
        sub = n // sides
        s, u = divmod(j, sub)
        k = r / cos(pi / sides)
        c = P(k, a0 + 2 * pi * s / sides, z).lerp(P(k, a0 + 2 * pi * (s + 1) / sides, z), u / sub)
        return c
    b.charts.append([W, per[-1], []])
    vs = []
    for i, (r, z) in enumerate(prof):
        row = []
        for j in range(cols):
            co = at(r, z, j)
            row.append(b.vert(co, cf(per[i] / per[-1], atan2(co.y, co.x), co), bone, per[i] / per[-1]))
        vs.append(row)
    for i in range(m):
        i1 = (i + 1) % m
        for j in range(n):
            j1 = (j + 1) % cols
            uv = ((j / n * W, per[i]), ((j + 1) / n * W, per[i]), ((j + 1) / n * W, per[i + 1]), (j / n * W, per[i + 1]))
            b.face((vs[i][j], vs[i][j1], vs[i1][j1], vs[i1][j]), uv, mat, uv)
            b.charts[-1][2][-1].smooth = not sides
            b.bm.edges.get((vs[i][j], vs[i][j1])).smooth = False
    if not full:   # close the two cut ends
        rmin, zmin = min(r for r, _ in prof), min(z for _, z in prof)
        for j in (0, n):
            b.charts.append([rmax - rmin, max(z for _, z in prof) - zmin, []])
            uv = [(r - rmin, z - zmin) for r, z in prof]
            b.face([vs[i][j] for i in range(m)], uv, mat, uv)
            b.charts[-1][2][-1].smooth = False

def edge(c, r, e0=0.75):
    """Plate colour c with a worn border of colour r across the plate and at its ends."""
    return lambda t, th, co: mix(c, r, max(ss(e0, 0.98, abs(cos(th))), ss(0.42, 0.5, abs(t - 0.5))))

def box(b, p0, p1, a, c, bone, color, up, e=6, n=16, mat=0, k=2, bev=0.22, bend=0.0, caps=(True, True)):
    """A rounded-edge slab from p0 to p1: a across, c along `up`, flat bevelled ends."""
    p0, p1 = V(p0), V(p1)
    ln = (p1 - p0).length
    bl = min(min(a, c) * bev, ln * 0.3)
    ts = [0.0] + [bl / ln + (1 - 2 * bl / ln) * i / (k - 1) for i in range(k)] + [1.0]
    rad = [(a - bl, c - bl * min(1, c / a))] + [(a, c)] * k + [(a - bl, c - bl * min(1, c / a))]
    b.tube([p0.lerp(p1, t) for t in ts], rad, bone, color, n=n, up=up, e=e, mat=mat, capk=0.03, bend=bend, caps=caps)

def cyl(b, p0, p1, r, bone, color, up, n=14, mat=0, rings=0, k=2, bev=0.15):
    """A cylinder with flat ends and optional raised rings."""
    mod = (lambda t, th: 1 + 0.07 * ss(0.55, 0.9, sin(t * pi * rings) ** 2)) if rings else None
    p0, p1 = V(p0), V(p1)
    ln = (p1 - p0).length
    bl = min(r * bev, ln * 0.3)
    k = max(k, rings * 6 + 1) if rings else k
    ts = [0.0] + [bl / ln + (1 - 2 * bl / ln) * i / (k - 1) for i in range(k)] + [1.0]
    b.tube([p0.lerp(p1, t) for t in ts], [r - bl] + [r] * k + [r - bl], bone, color, n=n, up=up, mat=mat, capk=0.03, mod=mod)

def rivet(b, p, nrm, bone, r, color, mat=0):
    """A round bolt head lying on a surface with the given normal."""
    nrm = V(nrm).normalized()
    b.blob(V(p), nrm.orthogonal().normalized() * r, r, r * 0.7, bone, color, up=nrm, n=6, k=4, mat=mat)

def lamp(b, p, nrm, r, bone, lens_bone, hood, glow_mat, mat=0):
    """A round glowing lens (on lens_bone, so that a clip can sink it into the housing to switch it off) in a
    housing of colour `hood`."""
    nrm = V(nrm).normalized()
    ax = nrm.orthogonal().normalized()
    cyl(b, V(p) - nrm * r * 1.6, V(p) + nrm * r * 0.25, r * 1.5, bone, hood, ax, n=12, mat=mat)
    b.blob(V(p) + nrm * r * 0.3, ax * r, r, r * 0.5, lens_bone, (0, 0, 0), up=nrm, n=12, k=6, mat=glow_mat)

# ------------------------------------------------------------------ the fourth paint view
_set_views, _write_jobs = unitkit.set_views, unitkit.write_jobs

def set_views(ob, limb_bones):
    _set_views(ob, limb_bones)
    right, up, cr_, cu, W, _, _ = VIEWS['front']
    VIEWS['back'] = (-right, up, -cr_, cu, W, False, False)

def write_jobs(unit):
    back = VIEWS.pop('back')
    _write_jobs(unit)
    VIEWS['back'] = back
    path = os.path.join(unitkit.OUT, 'flow', 'jobs_paint.json')
    jobs = json.load(open(path))
    front = jobs['paint_front']
    jobs['paint_back'] = {'ref': [os.path.join(unitkit.OUT, 'paint', 'ref_back.png'), front['ref'][1]],
                          'prompt': front['prompt'].replace('an exact front view', 'an exact rear view, seen from directly behind')
                          .replace('Flat even #808080', 'This is the back of the building: paint only what the render shows there. Flat even #808080')}
    for n, note in unit.get('paint_notes', {}).items():   # optional {view: sentence} against parts Flow invents in that view
        jobs['paint_' + n]['prompt'] = jobs['paint_' + n]['prompt'].replace('Flat even #808080', note + ' Flat even #808080')
    json.dump(jobs, open(path, 'w'), indent=1)

def run(unit, file):
    """unitkit.run with the building's paint views."""
    unitkit.set_views, unitkit.write_jobs = set_views, write_jobs
    unitkit.run(unit, file)
