#!/usr/bin/env python3
"""Reads a unit's .glb back and checks its clips against kit/CLIPS.md. No Blender needed.

    python3 kit/glbcheck.py <slug>/<slug>.glb [old.glb]

Prints every clip with its length in frames (24 per second) and checks:
- loops (Idle, Walk, Cast, <Mode>Idle, <Mode>Walk, <Mode>Cast): the last pose equals the first;
- Attack and Cast start and end in the pose Idle starts in; <Mode>Attack and <Mode>Cast in the pose <Mode>Idle starts in;
- <Mode>Enter runs from Idle's first pose to <Mode>Idle's first pose, <Mode>Leave the other way.
With the .glb from before the change as second argument it also checks that nothing old moved: the old mesh
primitives, the old joints with their bind matrices, and every channel of every old clip.
A part that looks the same after a turn of 360/n degrees (a rotor, a ring) may end such a step away from where it
started: list it in kit/symmetry.json as {"<slug>": {"<bone>": n}}. Only for parts whose mesh and paint repeat.
n = 0 takes a bone out of the pose comparison: only for a tread whose cleats advance exactly one pitch per loop, so
that each cleat ends where its neighbour started (a slide or a hand-over the checker cannot express as a turn).
Every line starts with OK or FAIL; the exit status is 1 if anything failed."""
import json, math, os, struct, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SYM = json.load(open(os.path.join(HERE, 'symmetry.json'))).get(os.path.splitext(os.path.basename(sys.argv[1]))[0], {})

FPS, TOL, HID = 24, 2e-3, 0.002
SLICES = ('Enter', 'Leave', 'Idle', 'Walk', 'Attack', 'Cast')
COMP = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5121: np.uint8}
WIDTH = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}

class Glb:
    def __init__(self, path):
        raw = open(path, 'rb').read()
        n = struct.unpack_from('<I', raw, 12)[0]
        self.j = json.loads(raw[20:20 + n])
        self.bin = raw[28 + n:]
        self.nodes = self.j.get('nodes', [])

    def acc(self, i):
        a = self.j['accessors'][i]
        v = self.j['bufferViews'][a['bufferView']]
        w, t = WIDTH[a['type']], COMP[a['componentType']]
        off = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        stride = v.get('byteStride') or np.dtype(t).itemsize * w
        out = np.ndarray((a['count'], w), t, self.bin, off, (stride, np.dtype(t).itemsize))
        return np.array(out)

    def clips(self):
        """{clip: {(node name, path): (times, values)}}"""
        out = {}
        for an in self.j.get('animations', []):
            ch = {}
            for c in an['channels']:
                s = an['samplers'][c['sampler']]
                ch[(self.nodes[c['target']['node']].get('name'), c['target']['path'])] = (self.acc(s['input'])[:, 0], self.acc(s['output']))
            out[an['name']] = ch
        return out

    def rest(self):
        d = {'translation': [0, 0, 0], 'rotation': [0, 0, 0, 1], 'scale': [1, 1, 1]}
        return {n.get('name'): {k: np.array(n.get(k, v), np.float32) for k, v in d.items()} for n in self.nodes}

def pose(g, clip, last):
    """{node: {path: value}} at the first or last key of a clip; channels without keys take the node's rest value."""
    p = {n: dict(v) for n, v in g.rest().items()}
    for (n, path), (_, vals) in clip.items():
        p[n][path] = vals[-1 if last else 0]
    return p

def differ(a, b):
    """Nodes whose pose differs between a and b. A node scaled to nothing in both counts as equal."""
    bad = []
    for n in a:
        if n not in b:
            continue
        if max(abs(a[n]['scale']).max(), abs(b[n]['scale']).max()) <= HID:
            continue
        if SYM.get(n) == 0:
            continue
        q = 1 - abs(float(np.dot(a[n]['rotation'], b[n]['rotation'])))
        if n in SYM:
            step = 2 * math.pi / SYM[n]
            turn = 2 * math.acos(min(1.0, 1 - q))
            q = 1 - math.cos((turn - round(turn / step) * step) / 2)
        d = max(abs(a[n]['translation'] - b[n]['translation']).max(), abs(a[n]['scale'] - b[n]['scale']).max(), q * 10)
        if d > TOL:
            bad.append('%s %.3f' % (n, d))
    return bad

def main():
    g = Glb(sys.argv[1])
    clips = g.clips()
    ok = True

    def say(cond, text, bad=()):
        nonlocal ok
        ok &= bool(cond)
        print(('OK   ' if cond else 'FAIL ') + text + ('' if cond else ': ' + ', '.join(list(bad)[:6])))
    frames = {n: round((max(t.max() for t, _ in ch.values()) - min(t.min() for t, _ in ch.values())) * FPS) for n, ch in clips.items()}
    print('CLIPS', ', '.join('%s %d' % (n, f) for n, f in frames.items()))
    first = {n: pose(g, ch, False) for n, ch in clips.items()}
    last = {n: pose(g, ch, True) for n, ch in clips.items()}
    for n in clips:
        mode = next((n[:-len(s)] for s in SLICES if n.endswith(s) and len(n) > len(s)), None)
        sl = n[len(mode):] if mode else n
        home = (mode + 'Idle') if mode else 'Idle'
        if sl in ('Idle', 'Walk', 'Cast'):
            b = differ(first[n], last[n]); say(not b, '%s loops: last pose = first pose' % n, b)
        if sl in ('Attack', 'Cast') and home in clips:
            b = differ(first[n], first[home]) + differ(last[n], first[home])
            say(not b, '%s starts and ends in the first pose of %s' % (n, home), b)
        if sl in ('Enter', 'Leave') and mode and 'Idle' in clips and home in clips:
            src, dst = ('Idle', home) if sl == 'Enter' else (home, 'Idle')
            b = differ(first[n], first[src]); say(not b, '%s starts in the first pose of %s' % (n, src), b)
            b = differ(last[n], first[dst]); say(not b, '%s ends in the first pose of %s' % (n, dst), b)
    if len(sys.argv) > 2:
        o = Glb(sys.argv[2])
        oc = o.clips()
        for n, ch in oc.items():
            bad = []
            for key, (t, v) in ch.items():
                if n not in clips or key not in clips[n]:
                    bad.append('%s.%s missing' % key); continue
                t2, v2 = clips[n][key]
                if t.shape != t2.shape or abs(t - t2).max() > 1e-5 or abs(v - v2).max() > 1e-5:
                    bad.append('%s.%s' % key)
            say(not bad, 'old clip %s: %d channels unchanged, %d frames' % (n, len(ch), frames.get(n, -1)), bad)
        om, nm = o.j['meshes'][0]['primitives'], g.j['meshes'][0]['primitives']
        bad = []
        for i, p in enumerate(om):
            for attr, ai in p['attributes'].items():
                a = o.acc(ai)
                b = g.acc(nm[i]['attributes'][attr]) if i < len(nm) and attr in nm[i]['attributes'] else None
                if b is None or a.shape != b.shape or abs(a.astype(np.float64) - b).max() > 1e-6:
                    bad.append('primitive %d %s' % (i, attr))
        say(not bad, 'old mesh: %d primitives unchanged (%d vertices); new: %d primitives, %d vertices' % (
            len(om), sum(o.j['accessors'][p['attributes']['POSITION']]['count'] for p in om),
            len(nm), sum(g.j['accessors'][p['attributes']['POSITION']]['count'] for p in nm)), bad)
        oj = [o.nodes[i].get('name') for i in o.j['skins'][0]['joints']]
        nj = [g.nodes[i].get('name') for i in g.j['skins'][0]['joints']]
        ob_, nb = o.acc(o.j['skins'][0]['inverseBindMatrices']), g.acc(g.j['skins'][0]['inverseBindMatrices'])
        bad = [n for i, n in enumerate(oj) if i >= len(nj) or nj[i] != n or abs(ob_[i] - nb[i]).max() > 1e-5]
        say(not bad, 'old joints: %d unchanged in place and bind pose; new joints: %s' % (len(oj), ', '.join(nj[len(oj):]) or 'none'), bad)
        ot = [(i.get('uri') or len(o.bin[o.j['bufferViews'][i['bufferView']]['byteOffset']:][:o.j['bufferViews'][i['bufferView']]['byteLength']])) for i in o.j.get('images', [])]
        nt = [(i.get('uri') or len(g.bin[g.j['bufferViews'][i['bufferView']]['byteOffset']:][:g.j['bufferViews'][i['bufferView']]['byteLength']])) for i in g.j.get('images', [])]
        say(ot == nt, 'old images: %d unchanged in size' % len(ot), ['%s -> %s' % (ot, nt)])
    sys.exit(0 if ok else 1)

main()
