"""Kiem tra gimbal: va cham o cac goc xoay va do lech trong tam. Chi doc, khong sua ban ve."""
import math
import os
import adsk.core
import adsk.fusion

# khoi luong uoc tinh (g); hang in tinh theo PETG dac 1.27 g/cm3
MASS = {'MUA_Motor': 25.0, 'MUA_Camera': 4.0, 'MUA_AS5600': 2.5, 'MUA_IMU': 2.0, 'MUA_Bi': 4.0}


def check(design, B, parts=('static', 'pitch', 'roll', 'mass')):
    p = B['read_params'](design)
    L = B['layout'](p)
    tm = adsk.fusion.TemporaryBRepManager.get()
    P3, V3 = adsk.core.Point3D.create, adsk.core.Vector3D.create
    top = [o for o in design.rootComponent.occurrences if o.component.name.startswith('GIMBAL_2TRUC')][0]
    sets = {}
    for g in top.component.occurrences:
        for o in g.component.occurrences:
            for b in o.component.bRepBodies:
                sets.setdefault(g.component.name[0], []).append((o.component.name, b))
    frame = [(o.component.name, b) for o in design.rootComponent.allOccurrences
             if not o.fullPathName.startswith('GIMBAL') for b in o.bRepBodies
             if b.boundingBox.maxPoint.y > 2.0]
    # ban sao tam: nhanh hon nhieu so voi copy tu ban ve moi lan
    solid = {k: list(v) for k, v in sets.items()}
    sets = {k: [(n, tm.copy(b)) for n, b in v] for k, v in sets.items()}
    frame = [(n, tm.copy(b)) for n, b in frame] if 'static' in parts or 'roll' in parts else []

    def rot(body, moves):
        t = tm.copy(body)
        for ang, ax, org in moves:
            m = adsk.core.Matrix3D.create()
            m.setToRotation(math.radians(ang), ax, org)
            tm.transform(t, m)
        return t

    cache = {}                       # khung bao cua cac khoi dung yen
    still = {id(b) for v in sets.values() for _, b in v} | {id(b) for _, b in frame}

    def box(b):
        if id(b) not in still:
            return b.boundingBox
        if id(b) not in cache:
            cache[id(b)] = b.boundingBox
        return cache[id(b)]

    def hits(A, C):
        out = {}
        CB = [(nc, c, box(c)) for nc, c in C]
        for na, a in A:
            x = a.boundingBox
            for nc, c, y in CB:
                if not x.intersects(y):
                    continue
                t = tm.copy(a)
                try:
                    tm.booleanOperation(t, tm.copy(c), adsk.fusion.BooleanTypes.IntersectionBooleanType)
                    v = t.volume * 1000 if t.faces.count else 0
                except Exception:
                    v = -1
                if v > 0.05 or v < 0:
                    out[na + ' x ' + nc] = round(v, 2)
        return out
    yax, xax = V3(0, 1, 0), V3(1, 0, 0)
    ro, po = P3(0, 0, L['zr'] / 10), P3(0, L['yc'] / 10, L['zr'] / 10)
    F, R, C = sets['A'], sets['B'], sets['C']
    if 'static' in parts:
        print('TINH, gimbal co dinh x khung:', hits(F, frame))
        print('TINH, trong cum co dinh:', {k: v for i in range(len(F)) for k, v in hits([F[i]], F[i + 1:]).items()})
        print('TINH, trong cum roll:', {k: v for i in range(len(R)) for k, v in hits([R[i]], R[i + 1:]).items()})
        print('TINH, trong cum pitch:', {k: v for i in range(len(C)) for k, v in hits([C[i]], C[i + 1:]).items()})
    up, dn, rm = p['g_pitch_up'], p['g_pitch_down'], p['g_roll_max']
    pitches = [up, 0, -30, -60, -dn]
    n = 0
    zmin = zmax = L['zr'] / 10
    for a in (pitches + [15, -15, -45, -75]) if 'pitch' in parts else []:
        h = hits([(k, rot(b, [(a, xax, po)])) for k, b in C], R)
        n += 1
        if h: print('PITCH', a, h)
    for r in (-rm, -rm / 2, 0, rm / 2, rm) if 'roll' in parts else ():
        RR = [(k, rot(b, [(r, yax, ro)])) for k, b in R]
        h = hits(RR, F + frame)
        n += 1
        if h: print('ROLL', r, h)
        allb = list(RR)
        for a in pitches:
            CC = [(k, rot(b, [(a, xax, po), (r, yax, ro)])) for k, b in C]
            h = hits(CC, F + frame)
            n += 1
            if h: print('ROLL', r, 'PITCH', a, h)
            allb += CC
        for _, b in allb:
            zmin, zmax = min(zmin, b.boundingBox.minPoint.z), max(zmax, b.boundingBox.maxPoint.z)
    # chot chan co tac dung?
    if 'pitch' in parts:
        print('Chot chan pitch khi qua 8 do:', [bool(hits([(k, rot(b, [(a, xax, po)])) for k, b in C], R)) for a in (up + 8, -dn - 8)])
    if 'roll' in parts:
        print('Chot chan roll khi qua 6 do:', [bool(hits([(k, rot(b, [(s * (rm + 6), yax, ro)])) for k, b in R], F)) for s in (-1, 1)])
        print('z thap nhat %.1f, cao nhat %.1f mm' % (zmin * 10, zmax * 10))
    print('So to hop goc da kiem tra:', n)
    if 'mass' not in parts:
        return

    def com(items):
        M = [0, 0, 0, 0]
        cnt = {}
        for k, _ in items:
            cnt[k] = cnt.get(k, 0) + 1
        for k, b in items:
            m = next((v for q, v in MASS.items() if k.startswith(q)), None)
            m = b.volume * 1.27 if m is None else m / cnt[k]
            c = b.physicalProperties.centerOfMass
            for i, v in enumerate((c.x, c.y, c.z)):
                M[i] += m * v * 10
            M[3] += m
        return [M[i] / M[3] for i in range(3)] + [M[3]]
    F, R, C = solid['A'], solid['B'], solid['C']
    c = com(C)
    print('Cum pitch: %.1f g, lech truc pitch  y=%.2f z=%.2f mm' % (c[3], c[1] - L['yc'], c[2] - L['zr']))
    c = com(C + R)
    print('Cum roll+pitch: %.1f g, lech truc roll  x=%.2f z=%.2f mm' % (c[3], c[0], c[2] - L['zr']))
    c = com(C + R + F)
    print('Ca gimbal: %.1f g, trong tam x=%.1f y=%.1f z=%.1f' % (c[3], c[0], c[1], c[2]))


def run(context):
    app = adsk.core.Application.get()
    ns = {'__name__': 'gimbal_build'}
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gimbal_build.py')
    exec(compile(open(f, encoding='utf-8').read(), f, 'exec'), ns)
    check(adsk.fusion.Design.cast(app.activeProduct), ns)
