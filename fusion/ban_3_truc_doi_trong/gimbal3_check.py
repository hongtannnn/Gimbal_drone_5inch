"""Kiem tra gimbal 3 truc: va cham theo goc xoay va do lech trong tam. Chi doc, khong sua ban ve.
Goi check(design, B, parts); parts gom: static, pitch, roll, yaw, mass."""
import math
import os
import adsk.core
import adsk.fusion

# khoi luong uoc tinh (g); hang in tinh theo PETG dac 1.27 g/cm3
MASS = {'MUA_Motor': 25.0, 'MUA_Camera': 4.0, 'MUA_AS5600': 2.5, 'MUA_IMU': 2.0, 'MUA_Bi': 4.0,
        'MUA_Rasp': 46.0, 'MUA_MTF': 4.5, 'MUA_Mach': 10.0,
        'MUA_O_bi': 1.0, 'MUA_Doi': 25.0}
ALL = ('static', 'pitch', 'roll', 'yaw', 'mass')


def check(design, B, parts=ALL):
    p = B['read_params'](design)
    L = B['layout'](p)
    tm = adsk.fusion.TemporaryBRepManager.get()
    P3, V3 = adsk.core.Point3D.create, adsk.core.Vector3D.create
    solid = {}
    for o in design.rootComponent.allOccurrences:         # khop phai dang o 0 do
        path = [k.rsplit(':', 1)[0] for k in o.fullPathName.split('+')]
        key = 'E' if path[0] in ('GIMBAL_PHU_KIEN', 'PI4_RASPBERRY') else path[1][0] if path[0] == 'GIMBAL_3TRUC' and len(path) > 2 else None
        if key and o.bRepBodies.count:
            name = path[2] + ' ' + key if key != 'E' else path[1]    # 3 motor trung ten, phan biet theo cum
            solid.setdefault(key, []).extend((name, b) for b in o.bRepBodies if b.isSolid)
    sets = {k: [(n, tm.copy(b)) for n, b in v] for k, v in solid.items()}
    frame = []
    if 'static' in parts or 'yaw' in parts:
        zcut = 100 if 'static' in parts else 0.0         # phan xoay luon nam duoi z = 0
        frame = [(o.component.name, tm.copy(b)) for o in design.rootComponent.allOccurrences
                 if o.fullPathName.startswith('KHUNG') for b in o.bRepBodies
                 if b.boundingBox.minPoint.z < zcut]
    boxes = {id(b): b.boundingBox for v in list(sets.values()) + [frame] for _, b in v}

    def rot(items, *moves):
        out = []
        for n, body in items:
            t = tm.copy(body)
            for ang, ax, org in moves:
                if ang:
                    m = adsk.core.Matrix3D.create()
                    m.setToRotation(math.radians(ang), ax, org)
                    tm.transform(t, m)
            out.append((n, t))
        return out

    def hits(A, C):
        out = {}
        CB = [(nc, c, boxes.get(id(c)) or c.boundingBox) for nc, c in C]
        for na, a in A:
            x = a.boundingBox
            for nc, c, y in CB:
                if not x.intersects(y):
                    continue
                t = tm.copy(a)
                try:
                    tm.booleanOperation(t, c, adsk.fusion.BooleanTypes.IntersectionBooleanType)
                    v = t.volume * 1000 if t.faces.count else 0
                except Exception:
                    v = -1
                if v > 0.05 or v < 0:
                    out[na + ' x ' + nc] = round(v, 2)
        return out
    X, Y, Z = V3(1, 0, 0), V3(0, 1, 0), V3(0, 0, 1)
    op, oy = P3(0, L['yc'] / 10, L['zr'] / 10), P3(0, L['Y'] / 10, 0)
    F, W, R, C, E = [sets[k] for k in 'ABCDE']
    up, dn, rm, ym = p['g3_pitch_up'], p['g3_pitch_down'], p['g3_roll_max'], p['g3_yaw_max']
    n = 0
    if 'static' in parts:
        fixed = F + E
        print('Co dinh x khung:', hits(fixed, frame))
        for name, S in (('co dinh', fixed), ('yaw', W), ('roll', R), ('pitch', C)):
            print('Trong cum', name + ':', {k: v for i in range(len(S))
                                              for k, v in hits([S[i]], [q for q in S[i + 1:] if q[0] != S[i][0]]).items()})
    if 'pitch' in parts:
        for a in (up, 15, 0, -15, -30, -45, -60, -75, -dn):
            h = hits(rot(C, (a, X, op)), R)
            n += 1
            if h: print('PITCH', a, h)
        print('Chot chan pitch khi qua 8 do:', [bool(hits(rot(C, (a, X, op)), R)) for a in (up + 8, -dn - 8)])
    if 'roll' in parts:
        for r in (-rm, -rm / 2, 0, rm / 2, rm):
            h = hits(rot(R, (r, Y, op)), W)
            n += 1
            if h: print('ROLL', r, h)
            for a in (up, 0, -30, -60, -dn):
                h = hits(rot(C, (a, X, op), (r, Y, op)), W)
                n += 1
                if h: print('ROLL', r, 'PITCH', a, h)
        print('Chot chan roll khi qua 6 do:', [bool(hits(rot(R, (k * (rm + 6), Y, op)), W)) for k in (-1, 1)])
    if 'yaw' in parts:
        still = F + E + frame
        lo = 1e9
        for y in (-ym, -60, -30, 0, 30, 60, ym):
            h = hits(rot(W, (y, Z, oy)), still)
            n += 1
            if h: print('YAW', y, h)
            for r in (-rm, 0, rm):
                RR = rot(R, (r, Y, op), (y, Z, oy))
                h = hits(RR, still)
                n += 1
                if h: print('YAW', y, 'ROLL', r, h)
                for a in (up, 0, -45, -dn):
                    CC = rot(C, (a, X, op), (r, Y, op), (y, Z, oy))
                    h = hits(CC, still)
                    n += 1
                    if h: print('YAW', y, 'ROLL', r, 'PITCH', a, h)
                    lo = min([lo] + [b.boundingBox.minPoint.z for _, b in RR + CC])
        print('Chot chan yaw khi qua 6 do:', [bool(hits(rot(W, (k * (ym + 6), Z, oy)), F)) for k in (-1, 1)])
        print('Diem thap nhat cua gimbal: %.1f mm' % (lo * 10))
    print('So to hop goc da kiem tra:', n)
    if 'mass' not in parts:
        return

    def com(items):
        M = [0, 0, 0, 0]
        cnt = {}
        for k, b in items:
            cnt[k] = cnt.get(k, 0) + b.volume
        for k, b in items:
            m = next((v for q, v in MASS.items() if k.startswith(q)), None)
            m = b.volume * 1.27 if m is None else m * b.volume / cnt[k]
            c = b.physicalProperties.centerOfMass
            for i, v in enumerate((c.x, c.y, c.z)):
                M[i] += m * v * 10
            M[3] += m
        return [M[i] / M[3] for i in range(3)] + [M[3]]
    F, W, R, C, E = [solid[k] for k in 'ABCDE']
    c = com(C)
    print('Cum pitch %.1f g, lech truc: y=%.2f z=%.2f' % (c[3], c[1] - L['yc'], c[2] - L['zr']))
    c = com(C + R)
    print('Cum roll %.1f g, lech truc: x=%.2f z=%.2f' % (c[3], c[0], c[2] - L['zr']))
    c = com(C + R + W)
    print('Cum yaw %.1f g, lech truc: x=%.2f y=%.2f' % (c[3], c[0], c[1] - L['Y']))
    c = com(C + R + W + F)
    print('Ca gimbal %.1f g, trong tam x=%.1f y=%.1f z=%.1f' % (c[3], c[0], c[1], c[2]))
    c = com(E)
    print('Phu kien %.1f g, trong tam y=%.1f' % (c[3], c[1]))
    c = com(C + R + W + F + E)
    print('Tong %.1f g, trong tam y=%.1f z=%.1f' % (c[3], c[1], c[2]))


def run(context):
    app = adsk.core.Application.get()
    ns = {'__name__': 'gimbal3_build'}
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gimbal3_build.py')
    exec(compile(open(f, encoding='utf-8').read(), f, 'exec'), ns)
    check(adsk.fusion.Design.cast(app.activeProduct), ns)
