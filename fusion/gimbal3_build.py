"""Ve gimbal 3 truc (yaw + roll + pitch) treo duoi mui khung GEPRC MK4 5in,
kem khay Raspberry Pi 4, khay MTF-01 va cho dat mach gimbal.

Cach dung: doi so trong Modify > Change Parameters (tham so g3_*), roi chay lai.
Script XOA cac cum GIMBAL_* va ve lai; khong dung toi khung drone.
Moi thay doi ve tay ben trong cum GIMBAL_* se mat khi chay lai.

He truc: X = phai, Y = truoc (mui), Z = len. z = 0 la mat duoi Bottom Plate. Don vi: mm.
"""
import math
import os
import adsk.core
import adsk.fusion

PREFIX = 'GIMBAL_'
STL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'STL').replace('\\', '/') + '/'
MOTOR_STEP = STL + 'ML2204B 2204-260kv.step'    # goc = mat duoi stator; +z la phia stator, day ra huong -y
ENC_STEP = STL + 'AS5600_magnetic_encoder.step'  # goc = mat linh kien, tam chip; +z la phia chip
CAM_STEP = STL + 'raspberry-pi-camera-module-v3-2.snapshot.4/Camera Moudule 3 v8.step'  # goc o tam ong kinh, +z ra truoc, -y la dau CSI
IMU_STEP = STL + 'pcb_imu_ICM42688.stp'  # bo 20x15 goc o goc bo, z=0 la mat chip, 2 lo d3 tai (2.25|17.75, 12.5)
PI_STEP = STL + 'Raspberry Pi 4 Model B.STEP'
CABLE_TOP = 'GIMBAL_CAP_CAMERA'
PI_TOP = 'PI4_RASPBERRY'                        # nam ngoai cum GIMBAL_, chi nhap 1 lan
PI_FRONT = 14.0                                 # mep truoc bo Pi (y)
PI_Z = -7.8                                     # mat tren bo Pi (phia khung)
PITCH45 = True   # vit khay camera o goc 45 do de dua duoc tua-vit vao

PARAMS = {
    'g3_motor_d': (28.0, 'mm', 'Duong kinh motor 2204 (file ML2204B: 27.86)'),
    'g3_motor_h': (13.0, 'mm', 'Chieu cao motor 2204'),
    'g3_motor_pcd': (12.0, 'mm', 'Vong lo bat motor, 2 mat deu 12 theo file ML2204B'),
    'g3_motor_screw': (2.2, 'mm', 'Lo vit motor (M2)'),
    'g3_enc_hole': (16.0, 'mm', 'Khoang cach lo bo AS5600 (file STEP: 16, vit M3)'),
    'g3_imu_hole': (15.5, 'mm', 'khoang cach 2 lo bo IMU, theo file pcb_imu_ICM42688.stp'),
    'g3_damper_hole': (6.0, 'mm', 'CAN DO LAI: lo gan bi cao su'),
    'g3_damper_gap': (8.0, 'mm', 'Khe giua hai tam de bi cao su'),
    'g3_yaw_y': (77.0, 'mm', 'Vi tri truc yaw'),
    'g3_yaw_x': (-12.0, 'mm', 'Truc yaw lech ngang so voi ong kinh, gan trong tam cum yaw'),
    'g3_back': (20.1, 'mm', 'Tu truc yaw lui toi mat gan motor roll (can bang yaw)'),
    'g3_drop': (25.0, 'mm', 'Tu day tay yaw xuong truc roll'),
    'g3_pitch_clear': (20.5, 'mm', 'Tu tay roll toi truc pitch'),
    'g3_cam_x': (0.0, 'mm', 'Tam ong kinh theo phuong ngang (0 = truc giua drone)'),
    'g3_roll_x': (-21.4, 'mm', 'Truc roll lech ngang so voi ong kinh, trung trong tam cum roll (can bang roll)'),
    'g3_cam_y': (2.8, 'mm', 'Mat sau bo camera so voi truc pitch (can bang pitch)'),
    'g3_cam_z': (-3.1, 'mm', 'Tam ong kinh so voi truc pitch (can bang pitch)'),
    'g3_pitch_up': (30.0, 'deg', 'Goc ngang toi da'),
    'g3_pitch_down': (90.0, 'deg', 'Goc cui toi da'),
    'g3_roll_max': (20.0, 'deg', 'Goc roll toi da'),
    'g3_yaw_max': (90.0, 'deg', 'Goc yaw toi da'),
    'g3_flow_x': (29.3, 'mm', 'MTF-01: dai'),
    'g3_flow_y': (17.0, 'mm', 'MTF-01: rong'),
    'g3_flow_z': (15.0, 'mm', 'MTF-01: cao'),
}


def read_params(design):
    out = {}
    ups = design.userParameters
    for k, (v, unit, note) in PARAMS.items():
        p = ups.itemByName(k)
        if not p:
            p = ups.add(k, adsk.core.ValueInput.createByString('%s %s' % (v, unit)), unit, note)
        out[k] = p.value * 10 if unit == 'mm' else math.degrees(p.value)
    return out


class Part:
    """Mot component; ve bang sketch + extrude tren 3 mat goc, toa do the gioi (mm)."""

    def __init__(self, parent, name):
        self.occ = parent.component.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        self.c = self.occ.component
        self.c.name = name
        self.occ.isGroundToParent = True    # ghim vao cum, de linh kien xoay theo khop

    def _extrude(self, ax, shapes, a, b, op, label):
        c = self.c
        plane = {'x': c.yZConstructionPlane, 'y': c.xZConstructionPlane, 'z': c.xYConstructionPlane}[ax]
        sk = c.sketches.add(plane)
        sk.name = 'sk_' + label

        def pt(u, v):
            w = {'x': (0, u, v), 'y': (u, 0, v), 'z': (u, v, 0)}[ax]
            p = sk.modelToSketchSpace(adsk.core.Point3D.create(*[k / 10 for k in w]))
            p.z = 0
            return p
        sk.isComputeDeferred = True
        for s in shapes:
            if s[0] == 'c':
                sk.sketchCurves.sketchCircles.addByCenterRadius(pt(s[1], s[2]), s[3] / 10)
            else:
                pts = [pt(*q) for q in s[1]]
                ln = sk.sketchCurves.sketchLines
                first = prev = ln.addByTwoPoints(pts[0], pts[1])
                for q in pts[2:]:
                    prev = ln.addByTwoPoints(prev.endSketchPoint, q)
                ln.addByTwoPoints(prev.endSketchPoint, first.startSketchPoint)
        sk.isComputeDeferred = False
        col = adsk.core.ObjectCollection.create()
        for i in range(sk.profiles.count):
            col.add(sk.profiles.item(i))
        F = adsk.fusion.FeatureOperations
        oper = {'new': F.NewBodyFeatureOperation, 'join': F.JoinFeatureOperation, 'cut': F.CutFeatureOperation}[op]
        ex = c.features.extrudeFeatures
        inp = ex.createInput(col, oper)
        V = adsk.core.ValueInput.createByReal
        inp.startExtent = adsk.fusion.OffsetStartDefinition.create(V(min(a, b) / 10))
        inp.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(V(abs(b - a) / 10)),
                             adsk.fusion.ExtentDirections.PositiveExtentDirection)
        if op != 'new':
            inp.participantBodies = [c.bRepBodies.item(0)]
        f = ex.add(inp)
        f.name = label
        sk.isVisible = False
        return f

    def new(self, ax, shapes, a, b, label): return self._extrude(ax, shapes, a, b, 'new', label)
    def join(self, ax, shapes, a, b, label): return self._extrude(ax, shapes, a, b, 'join', label)
    def cut(self, ax, shapes, a, b, label): return self._extrude(ax, shapes, a, b, 'cut', label)


def frame(x, y, z, org):
    """Ma tran dat linh kien: huong the gioi cua 3 truc rieng va goc (mm)."""
    m = adsk.core.Matrix3D.create()
    v = [adsk.core.Vector3D.create(*k) for k in (x, y, z)]
    m.setWithCoordinateSystem(adsk.core.Point3D.create(*[k / 10 for k in org]), *v)
    return m


def pin(comp):
    """Ghim moi chi tiet con vao cum cha de xoay theo khop."""
    for o in list(comp.occurrences):
        o.isGroundToParent = True
        pin(o.component)
        if not o.isGroundToParent:
            raise RuntimeError('chua ghim duoc ' + o.name)


def import_step(path, comp):
    im = adsk.core.Application.get().importManager
    im.importToTarget(im.createSTEPImportOptions(path), comp)
    pin(comp)


def import_motor(parent, m):
    """Nhap motor 2204 that, cat ngan 3 day thang 50 mm trong file con 8 mm."""
    o = parent.component.occurrences.addNewComponent(m)
    o.isGroundToParent = True
    o.component.name = 'MUA_Motor_gimbal_2204'
    import_step(MOTOR_STEP, o.component)
    c = o.component.occurrences.item(0).component
    wires = [b for b in c.bRepBodies if b.boundingBox.minPoint.y < -3]
    s = c.sketches.add(c.xYConstructionPlane)
    s.sketchCurves.sketchLines.addTwoPointRectangle(adsk.core.Point3D.create(-1, -2.2, 0), adsk.core.Point3D.create(1, -6, 0))
    e = c.features.extrudeFeatures
    i = e.createInput(s.profiles.item(0), adsk.fusion.FeatureOperations.CutFeatureOperation)
    i.setSymmetricExtent(adsk.core.ValueInput.createByReal(1), True)
    i.participantBodies = wires
    e.add(i).name = 'cat_ngan_day'
    s.isVisible = False
    return o


def import_camera(parent, xc, zc, cb):
    """Camera Module 3 that: mat sau bo (z = -2.12) ap vao tru, dau CSI quay xuong."""
    o = parent.component.occurrences.addNewComponent(frame((-1, 0, 0), (0, 0, 1), (0, 1, 0), (xc, cb + 2.12, zc)))
    o.component.name = 'MUA_Camera_Module_3'
    o.isGroundToParent = True
    import_step(CAM_STEP, o.component)
    return o


def import_imu(parent, xc, zc, cb):
    """Bo ICM-42688 that: lung bo ap vao 2 tru, mat chip quay ra sau, hang chan han o duoi."""
    o = parent.component.occurrences.addNewComponent(frame((1, 0, 0), (0, 0, 1), (0, -1, 0), (xc - 10, cb - 8.05, zc - 1.5)))
    o.component.name = 'MUA_IMU_ICM42688'
    o.isGroundToParent = True
    import_step(IMU_STEP, o.component)
    design = parent.component.parentDesign
    lib = adsk.core.Application.get().materialLibraries.itemByName('Fusion Appearance Library')
    ap = [design.appearances.itemByName(n) or design.appearances.addByCopy(lib.appearances.itemByName(n), n)
          for n in ('Plastic - Matte (Blue)', 'Plastic - Matte (Black)')]
    for c in [o.component] + [k.component for k in o.component.allOccurrences]:
        for b in c.bRepBodies:
            b.appearance = ap[0]
            for f in b.faces:
                if f.boundingBox.maxPoint.z > 0.005:  # mat cua chip va linh kien
                    f.appearance = ap[1]
    return o


def ensure_pi(root):
    """Pi chi nhap lai khi vi tri thay doi."""
    # mat linh kien quay xuong, cong USB huong ra duoi
    m = frame((0, -1, 0), (0, 0, -1), (1, 0, 0), (0, PI_FRONT - 42.5, PI_Z - 0.8))
    for i in reversed(range(root.occurrences.count)):
        o = root.occurrences.item(i)
        if o.component.name == PI_TOP:
            if o.component.occurrences.item(0).transform2.isEqualTo(m):
                return
            o.deleteMe()
    top = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    top.component.name = PI_TOP
    top.isGroundToParent = True
    o = top.component.occurrences.addNewComponent(m)
    o.component.name = 'MUA_Raspberry_Pi_4'
    o.isGroundToParent = True
    import_step(PI_STEP, o.component)


def fillet_path(pts):
    """Duong gap khuc [(u, v, ban_kinh)] -> cac diem co bo tron, va chieu dai (mm)."""
    out = [pts[0][:2]]
    for (ax, ay, _), (bx, by, r), (cx, cy, _) in zip(pts, pts[1:], pts[2:]):
        d1, d2 = math.hypot(ax - bx, ay - by), math.hypot(cx - bx, cy - by)
        ux, uy, wx, wy = (ax - bx) / d1, (ay - by) / d1, (cx - bx) / d2, (cy - by) / d2
        half = math.acos(max(-1, min(1, ux * wx + uy * wy))) / 2
        k = r / math.tan(half)                           # khoang tu dinh toi tiep diem
        h = r / math.sin(half)
        m = math.hypot(ux + wx, uy + wy)
        ox, oy = bx + (ux + wx) / m * h, by + (uy + wy) / m * h
        s = math.atan2(by + uy * k - oy, bx + ux * k - ox)
        e = math.atan2(by + wy * k - oy, bx + wx * k - ox)
        da = (e - s + math.pi) % (2 * math.pi) - math.pi
        n = max(2, int(abs(da) / math.radians(18)) + 1)
        out += [(ox + r * math.cos(s + da * i / n), oy + r * math.sin(s + da * i / n)) for i in range(n + 1)]
    out.append(pts[-1][:2])
    out = [q for i, q in enumerate(out) if not i or math.dist(q, out[i - 1]) > 1e-4]
    return out, sum(math.dist(a, b) for a, b in zip(out, out[1:]))


def band(path, th):
    """Dai mong day `th` theo duong gap khuc -> da giac kin."""
    side = []
    for i, (x, y) in enumerate(path):
        a, b = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
        d = math.dist(a, b)
        side.append((-(b[1] - a[1]) / d * th / 2, (b[0] - a[0]) / d * th / 2))
    return ('p', [(x + n, y + m) for (x, y), (n, m) in zip(path, side)]
            + [(x - n, y - m) for (x, y), (n, m) in reversed(list(zip(path, side)))])


def cable_path(L, p):
    """Duong tam cap CSI trong mat phang YZ, tu dau camera toi khe duoi Pi (goc 0 do)."""
    yk, zk, zt = L['yc'] - 11.2, L['a0'] - 3.9, L['zr'] + 13.4
    cb, zc = L['yc'] + p['g3_cam_y'], L['zr'] + p['g3_cam_z']
    ya = L['h0'] - 17
    ra = (ya - 21) / 2 - 0.1
    return [(cb - 0.85, zc - 10.6, 0), (cb - 0.85, zc - 24.3, 2.5), (yk, L['zr'] - 0.7, 3), (yk, zt, 2.8),
            (L['yc'] + 1.4, zt, 2.8), (L['yc'] + 1.4, zk, 2.8), (ya, zk, 5), (ya, -75.8, ra), (21, -75.8, ra),
            (21, -19.5, 5), (14, -19.5, 0)]


def rect(u0, u1, v0, v1, ch=0.0):
    if not ch:
        return ('p', [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    return ('p', [(u0 + ch, v0), (u1 - ch, v0), (u1, v0 + ch), (u1, v1 - ch),
                  (u1 - ch, v1), (u0 + ch, v1), (u0, v1 - ch), (u0, v0 + ch)])


def circ(u, v, d): return ('c', u, v, d / 2)


def slot(u, v, half, d):
    """Lo dai theo truc u, ban hanh trinh `half`."""
    return ('p', [(u - half, v - d / 2), (u + half, v - d / 2), (u + half + d / 2, v),
                  (u + half, v + d / 2), (u - half, v + d / 2), (u - half - d / 2, v)])


def slotv(u, v, half, d):
    """Lo dai theo truc v."""
    return ('p', [(b, a) for a, b in slot(v, u, half, d)[1]])


def layout(p):
    L = {}
    L['up1'], L['up0'] = -6.3, -9.3                      # tam tren
    L['lo1'] = L['up0'] - p['g3_damper_gap']             # tam duoi
    L['lo0'] = L['lo1'] - 4
    L['Y'] = p['g3_yaw_y']                               # truc yaw
    L['a1'] = L['lo0'] - p['g3_motor_h']                 # tay yaw
    L['a0'] = L['a1'] - 4
    L['zr'] = L['a0'] - p['g3_drop']                     # truc roll / pitch
    L['h1'] = L['Y'] - p['g3_back']                      # mat gan motor roll
    L['h0'] = L['h1'] - 4
    L['b0'] = L['h1'] + p['g3_motor_h']                  # tay roll
    L['b1'] = L['b0'] + 4
    L['yc'] = L['b1'] + p['g3_pitch_clear']              # truc pitch
    L['xc'] = p['g3_cam_x']                              # tam ong kinh
    L['w1'] = L['xc'] - 12.6 - 3.5
    L['w0'] = L['w1'] - 3                                # vach khay camera
    L['xs'] = L['w0'] - p['g3_motor_h']                  # mat gan motor pitch
    L['X0'] = p['g3_yaw_x']                              # truc yaw
    L['xr'] = p['g3_roll_x']                             # truc roll
    L['rp'] = p['g3_motor_d'] / 2 + 3                    # ban kinh chot chan / lo khoa
    return L


def build(design):
    p = read_params(design)
    L = layout(p)
    root = design.rootComponent
    for i in reversed(range(root.occurrences.count)):
        if root.occurrences.item(i).component.name.startswith(PREFIX):
            root.occurrences.item(i).deleteMe()

    class G:
        pass

    def assembly(name):
        o = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        o.component.name = name
        o.isGroundToParent = True
        return o
    ensure_pi(root)
    top = assembly('GIMBAL_3TRUC')
    acc = assembly('GIMBAL_PHU_KIEN')

    def group(name):
        g = G()
        g.occ = top.component.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        g.component = g.occ.component
        g.component.name = name
        return g
    gF, gY, gR, gP = [group(n) for n in ('A_CO_DINH', 'B_XOAY_YAW', 'C_XOAY_ROLL', 'D_XOAY_PITCH')]
    gF.occ.isGroundToParent = True
    xr, X0 = L['xr'], L['X0']
    Y, zr, yc, xs, xc, rp = L['Y'], L['zr'], L['yc'], L['xs'], L['xc'], L['rp']
    lo0, lo1, a0, a1, h0, h1, b0, b1 = [L[k] for k in ('lo0', 'lo1', 'a0', 'a1', 'h0', 'h1', 'b0', 'b1')]
    r, s = p['g3_motor_pcd'] / 2, p['g3_motor_screw']
    q = r * math.sqrt(0.5)
    e = p['g3_enc_hole'] / 2
    dh = p['g3_damper_hole']
    dampers = [(X0 + sx * 15, Y + k * 21) for sx in (-1, 1) for k in (-1, 1)]
    nose = [(-15.7, 69), (15.7, 69)]
    rear = [(-10, 35), (10, 35)]
    mot = [(q, q), (q, -q), (-q, q), (-q, -q)]
    enc = [(i * e, j * e) for i in (-1, 1) for j in (-1, 1)]
    arm = math.asin((9 + 1.8) / rp)                      # nua goc chan cua tay rong 18 mm
    lug = math.asin((4 + 1.8) / rp)                      # nua goc chan cua tai rong 8 mm

    # ---- 1. Tam tren: bat cung vao khung bang 4 lo M3 co san
    a = Part(gF, 'IN3D_1_Tam_tren')
    a.new('z', [rect(-21, 21, 30.9, Y - 20), rect(X0 - 21, 21, Y - 27, Y + 27, 5)], L['up0'], L['up1'], 'tam')
    a.join('z', [circ(x, y, 9) for x, y in nose], L['up1'], -2.3, 'tru_mui')
    a.join('z', [circ(x, y, 8) for x, y in rear], L['up1'], 0, 'tru_sau')
    a.cut('z', [circ(x, y, 3.4) for x, y in nose + rear], L['up0'], 0, 'lo_M3')
    a.cut('z', [circ(x, y, dh) for x, y in dampers], L['up0'], L['up1'], 'lo_bi_cao_su')
    a.cut('z', [circ(x, y, 6.2) for x, y in nose], L['up0'], L['up1'], 'am_dau_vit_mui')
    a.cut('z', [rect(-8, 8, Y - 13, Y + 13, 3)], L['up0'], L['up1'], 'giam_nhe')

    # ---- 2. Tam duoi: treo qua bi cao su, giu motor yaw
    b = Part(gF, 'IN3D_2_Tam_duoi')
    b.new('z', [rect(X0 - 21, X0 + 21, Y - 27, Y + 27, 5)], lo0, lo1, 'tam')
    ang = math.radians(p['g3_yaw_max']) + arm            # tay yaw o 0 do huong ve sau (-Y)
    b.join('z', [circ(X0 + k * rp * math.sin(ang), Y - rp * math.cos(ang), 3.6) for k in (-1, 1)], a1 - 3, lo0, 'chot_chan_yaw')
    b.join('z', [circ(X0 + x, Y + y, 5) for x, y in enc], lo1, lo1 + 2, 'tru_encoder')
    b.cut('z', [circ(X0 + x, Y + y, 2.6) for x, y in enc], lo0 + 1, lo1 + 2, 'lo_encoder')
    b.cut('z', [circ(x, y, dh) for x, y in dampers], lo0, lo1, 'lo_bi_cao_su')
    b.cut('z', [circ(X0 + x, Y + y, s) for x, y in mot], lo0, lo1, 'lo_motor')
    b.cut('z', [circ(X0 + x, Y + y, 4.2) for x, y in mot], lo1 - 2, lo1, 'am_dau_vit')
    b.cut('z', [circ(X0, Y, 7)], lo0, lo1, 'lo_nam_cham')
    b.cut('z', [circ(X0, Y - rp, 2.2)], lo0, lo1, 'lo_khoa_yaw')

    # ---- 3. Tay yaw: noi motor yaw voi motor roll
    c = Part(gY, 'IN3D_3_Tay_yaw')
    c.new('z', [circ(X0, Y, 28), rect(X0 - 9, X0 + 9, h0 - 9, Y), rect(xr - 17, 15, h0 - 9, h1)], a0, a1, 'mat_tren')
    c.join('y', [circ(xr, zr, 2 * rp + 5), rect(xr - 15, xr + 15, zr, a1)], h0, h1, 'tam_treo')
    for sx, x0, x1 in ((-1, xr - 17, xr - 14), (1, 12, 15)):
        c.join('x', [('p', [(h0 - 9, a0), (h0, a0), (h0, a0 - 14)])], x0, x1, 'gan_%d' % sx)
    ang = math.radians(p['g3_roll_max']) + arm
    c.join('y', [circ(xr - rp * math.cos(ang), zr + k * rp * math.sin(ang), 3.6) for k in (-1, 1)], h1, b0 + 2, 'chot_chan_roll')
    c.join('y', [circ(xr + x, zr + z, 5) for x, z in enc], h0 - 2, h0, 'tru_encoder')
    c.cut('y', [circ(xr + x, zr + z, 2.6) for x, z in enc], h0 - 2, h0 + 3, 'lo_encoder')
    c.cut('y', [circ(xr + x, zr + z, s) for x, z in mot], h0, h1, 'lo_motor')
    c.cut('y', [circ(xr + x, zr + z, 4.2) for x, z in mot], h0, h0 + 2, 'am_dau_vit')
    c.cut('y', [circ(xr, zr, 7)], h0, h1, 'lo_nam_cham')
    c.cut('y', [circ(xr + rp, zr, 2.2)], h0, h1, 'lo_khoa_roll')
    c.cut('z', [slotv(X0 + k * q, Y, q + 3, s) for k in (-1, 1)], a0, a1, 'ranh_can_bang_yaw')
    c.cut('z', [slotv(X0, Y, 3, 5)], a1 - 1.5, a1, 'hoc_truc')
    c.cut('z', [slotv(X0, Y - rp, 3, 2.2)], a0, a1, 'lo_khoa_yaw')

    # khe cho cap camera di qua, va kep cap ngay sau khe
    zk = a0 - 3.9
    c.join('y', [rect(xr - 17, 15, -52, a1)], h0, h1, 'noi_rong')
    c.cut('y', [rect(-9, 9, zk - 1.4, zk + 1.4)], h0, h1, 'khe_cap')
    c.join('z', [rect(-11.5, 11.5, h0 - 8, h0 - 2)], a0 - 6.5, a0, 'kep_cap')
    c.cut('y', [rect(-8.6, 8.6, zk - 0.8, zk + 0.8)], h0 - 8, h0 - 2, 'ranh_cap')

    # ---- 4. Tay roll chu L: giu motor pitch; truc roll dat trung trong tam nen khong can doi trong
    d = Part(gR, 'IN3D_4_Tay_roll')
    au = math.radians(p['g3_pitch_up'] + 2) + lug        # tai khoa o 0 do huong xuong
    ad = math.radians(p['g3_pitch_down'] + 2) + math.asin((5.8 + 1.8) / rp)   # tai lech ve sau de chot khong che vit roll
    stops = [(yc + rp * math.sin(au), zr - rp * math.cos(au)), (yc - rp * math.sin(ad), zr - rp * math.cos(ad))]
    d.new('y', [circ(xr, zr, 28), rect(min(xs - 4, xr - rp - 1.5), xr, zr - 9, zr + 9), rect(xr, xr + rp + 4.5, zr - 5, zr + 5)], b0, b1, 'mat_sau')
    d.join('x', [circ(yc, zr, 31), rect(b0, yc, zr - 9, zr + 9), circ(yc, zr - rp, 7)]
           + [circ(y, z, 7) for y, z in stops], xs - 4, xs, 'mat_ben')
    d.join('z', [('p', [(xs, b1), (xs + 3.5, b1), (xs, b1 + 3.5)])], zr - 9, zr + 9, 'gan_goc')
    d.cut('y', [slot(xr, zr + k * q, q + 3, s) for k in (-1, 1)], b0, b1, 'ranh_can_bang_roll')
    d.cut('y', [slot(xr, zr, 3, 5)], b0, b0 + 1.5, 'hoc_truc')
    d.cut('y', [slot(xr + rp, zr, 1.5, 2.2)], b0, b1, 'lo_khoa_roll')
    d.join('x', [circ(y, z, 3.6) for y, z in stops], xs, L['w1'], 'chot_chan_pitch')
    d.join('x', [circ(yc + y, zr + z, 5) for y, z in enc], xs - 6, xs - 4, 'tru_encoder')
    d.cut('x', [circ(yc + y, zr + z, 2.6) for y, z in enc], xs - 6, xs - 1, 'lo_encoder')
    d.cut('x', [circ(yc + y, zr + z, s) for y, z in mot], xs - 4, xs, 'lo_motor')
    d.cut('x', [circ(yc + y, zr + z, 4.2) for y, z in mot], xs - 4, xs - 2, 'am_dau_vit')
    d.cut('x', [circ(yc, zr, 7)], xs - 4, xs, 'lo_nam_cham')
    d.cut('x', [circ(yc, zr - rp, 2.2)], xs - 4, xs, 'lo_khoa_pitch')

    # ---- 5. Khay camera (dau noi CSI quay xuong)
    f = Part(gP, 'IN3D_5_Khay_camera')
    cb = yc + p['g3_cam_y']                              # mat sau bo camera
    zc = zr + p['g3_cam_z']                              # tam ong kinh
    w0, w1 = L['w0'], L['w1']
    f.new('x', [circ(yc, zr, 28), rect(yc - 5.8, yc + 4, zr - rp - 2.5, zr - 10)], w0, w1, 'vach')
    f.join('x', [rect(yc - 8, cb - 0.4, zr + 8.3, zc + 14.6)], w1, w1 + 4, 'cau_noi')
    f.join('y', [rect(w1 + 3.5, xc + 12.6, zc - 3, zc + 14.6)], cb - 4.5, cb - 2, 'tam_camera')
    cam = [(xc + i * 10.5, zc + z) for i in (-1, 1) for z in (-0.1, 12.4)]
    f.join('y', [circ(x, z, 4.2) for x, z in cam], cb - 2, cb, 'tru_camera')
    f.cut('y', [circ(x, z, 1.7) for x, z in cam], cb - 4.5, cb, 'lo_camera_M2')
    ih = p['g3_imu_hole'] / 2
    imu = [(xc + i * ih, zc + 11) for i in (-1, 1)]
    f.join('y', [circ(x, z, 4.4) for x, z in imu], cb - 6.5, cb - 4.5, 'tru_IMU')
    f.cut('y', [circ(x, z, 1.7) for x, z in imu], cb - 6.5, cb - 2, 'lo_IMU_M2')
    f.cut('x', [slot(yc + u, zr + v, 1.5, s) for u, v in mot], w0, w1, 'ranh_can_bang_pitch')
    f.cut('x', [slot(yc, zr, 1, 4.5)], w0, w1, 'lo_truc')
    f.cut('x', [slot(yc, zr - rp, 1.5, 2.2)], w0, w1, 'lo_khoa_pitch')

    # ---- 8. Kep cap tren khay camera: bat chung 2 vit IMU (M2x8), ep ngoai bo IMU
    kc = Part(gP, 'IN3D_8_Kep_cap_camera')
    yk, zi = yc - 11.2, zc + 11
    kc.new('y', [rect(xc - 11, xc + 11, zr - 0.5, zi + 3)], yk + 0.4, yk + 3, 'tam')
    kc.join('y', [circ(x, z, 4.4) for x, z in imu], yk + 3, cb - 8.1, 'tru_dem')
    kc.join('y', [rect(xc + min(i * 8.6, i * 11), xc + max(i * 8.6, i * 11), zr - 0.5, zr + 4.5) for i in (-1, 1)],
            yk - 0.4, yk + 0.4, 'chan_kep')
    kc.join('y', [rect(xc - 11, xc + 11, zr - 0.5, zr + 4.5)], yk - 1.6, yk - 0.4, 'thanh_kep')
    kc.cut('y', [circ(x, z, 2.2) for x, z in imu], yk + 0.4, cb - 8.1, 'lo_M2')
    kc.cut('y', [circ(x, z, 4.2) for x, z in imu], yk - 1.6, yk + 2.1, 'am_dau_vit')

    # ---- 6. Khay Raspberry Pi 4 duoi bung: 4 lo M3 (+-18, +-26), Pi up mat linh kien xuong
    class A:
        component = acc.component
    pf = PI_FRONT                                            # mep truoc bo Pi
    pi_h = [(i * 24.5, pf - k) for i in (-1, 1) for k in (3.5, 61.5)]
    fr = [(i * 18, j * 26) for i in (-1, 1) for j in (-1, 1)]
    t = Part(A, 'IN3D_6_Khay_Pi4')
    t.new('z', [rect(-28.5, 28.5, pf - 66, 30.4, 6)], -4.5, -2, 'tam')
    t.join('z', [circ(x, y, 8.8) for x, y in fr], -2, 0, 'tru_khung')
    t.join('z', [circ(x, y, 6) for x, y in pi_h], PI_Z, -4.5, 'tru_Pi')
    t.cut('z', [circ(x, y, 3.4) for x, y in fr], -4.5, 0, 'lo_M3')
    t.cut('z', [circ(x, y, 6.2) for x, y in fr], -4.5, -2, 'am_dau_vit')
    t.cut('z', [circ(x, y, 2.2) for x, y in pi_h], PI_Z, -2, 'lo_Pi_M2_5')
    t.cut('z', [rect(-12, 12, -48, 22, 4)], -4.5, -2, 'giam_nhe')

    # ---- 7. Khay duoi Pi: mach gimbal + MTF-01, bat chung 4 lo Pi bang vit M2.5x20 tu duoi len
    k1, k0 = -21.0, -24.0                                # tam khay
    by, ty = pf - 19, pf - 50                            # tam mach gimbal / tam MTF-01 theo y
    fx, fy, fz = p['g3_flow_x'] / 2 + 0.2, p['g3_flow_y'] / 2 + 0.2, p['g3_flow_z']
    mh = [(i * 15.25, by + j * 15.25) for i in (-1, 1) for j in (-1, 1)]
    v = Part(A, 'IN3D_7_Khay_mach_gimbal')
    # hai ben de ho de cam day GPIO va cac cong cua Pi
    v.new('z', [rect(-19, 19, pf - 64.5, pf - 0.5), rect(-27.5, 27.5, pf - 6.5, pf - 0.5),
                rect(-27.5, 27.5, pf - 64.5, pf - 58.5)], k0, k1, 'tam')
    v.join('z', [circ(x, y, 5.6) for x, y in pi_h], k1, PI_Z - 1.6, 'tru_Pi')
    v.join('z', [circ(x, y, 6) for x, y in mh], k0 - 4, k0, 'tru_mach')
    v.join('z', [rect(-fx - 1.8, fx + 1.8, ty - fy - 1.8, ty + fy + 1.8)], k0 - 6, k0, 'thanh_MTF01')
    v.join('z', [rect(-10.2, 13.2, 7.2, 12.8)], k1, -17.2, 'kep_cap')
    v.cut('y', [rect(-8.2, 11.2, -20.2, -18.8)], 7.2, 12.8, 'ranh_cap')
    v.cut('z', [circ(x, y, 2.7) for x, y in pi_h], k0, PI_Z - 1.6, 'lo_M2_5')
    v.cut('z', [circ(x, y, 5.2) for x, y in pi_h], k0, k0 + 1.5, 'am_dau_vit')
    v.cut('z', [circ(x, y, 2.6) for x, y in mh], k0 - 4, k1, 'lo_mach_M3')
    v.cut('z', [rect(-10, 10, by - 12, by + 12, 3)], k0, k1, 'thoang_khi')
    v.cut('z', [rect(-fx, fx, ty - fy, ty + fy)], k0 - 6, k1 - 1.5, 'long_cam_bien')
    v.cut('z', [rect(-6, 6, ty + fy, ty + fy + 1.8)], k0 - 6, k0, 'khe_day')

    # ---- Linh kien mua (mo phong)
    # motor that: mat stator (z = 3.6) ap vao chi tiet dung yen, mat rotor (z = -9.4) ap vao chi tiet xoay
    m0 = import_motor(gF, frame((1, 0, 0), (0, 1, 0), (0, 0, 1), (X0, Y, lo0 - 3.6)))
    for g, m in ((gY, frame((0, 0, 1), (-1, 0, 0), (0, -1, 0), (xr, h1 + 3.6, zr))),
                 (gR, frame((0, 1, 0), (0, 0, -1), (-1, 0, 0), (xs + 3.6, yc, zr)))):
        g.component.occurrences.addExistingComponent(m0.component, m).isGroundToParent = True
    # AS5600 that: chip huong vao motor, dung tam truc
    n0 = gF.component.occurrences.addNewComponent(frame((1, 0, 0), (0, -1, 0), (0, 0, -1), (X0, Y, lo1 + 2)))
    n0.component.name = 'MUA_AS5600'
    n0.isGroundToParent = True
    import_step(ENC_STEP, n0.component)
    for g, m in ((gY, frame((1, 0, 0), (0, 0, -1), (0, 1, 0), (xr, h0 - 2, zr))),
                 (gR, frame((0, 1, 0), (0, 0, 1), (1, 0, 0), (xs - 6, yc, zr)))):
        g.component.occurrences.addExistingComponent(n0.component, m).isGroundToParent = True
    bl = Part(gF, 'MUA_Bi_cao_su_x4')
    bl.new('z', [circ(x, y, 10) for x, y in dampers], lo1, L['up0'], 'bi')
    import_camera(gP, xc, zc, cb)
    import_imu(gP, xc, zc, cb)
    o = Part(A, 'MUA_MTF01')
    o.new('z', [rect(-fx + .2, fx - .2, ty - fy + .2, ty + fy - .2)], k1 - 1.5 - fz, k1 - 1.5, 'cam_bien')
    x = Part(A, 'MUA_Mach_gimbal_36x36')
    x.new('z', [rect(-18, 18, by - 18, by + 18)], k0 - 5.6, k0 - 4, 'bo')
    x.cut('z', [circ(u, w, 3.2) for u, w in mh], k0 - 5.6, k0 - 4, 'lo_M3')
    x.join('z', [rect(-11.5, 11.5, by - 14, by + 14)], k0 - 9.5, k0 - 5.6, 'linh_kien')

    # ---- Cap camera CSI 15 soi rong 16 mm: chi dung o tu the 0 do, khong xoay theo khop
    cab = assembly(CABLE_TOP)
    w = Part(cab, 'MUA_Cap_CSI')
    path, length = fillet_path(cable_path(L, p))
    w.new('x', [band(path, 0.3)], -8, 8, 'cap_gimbal')
    w.join('z', [('p', [(-8, 14), (8, 14), (24.5, -29), (8.5, -29)])], -19.65, -19.35, 'cap_duoi_Pi')
    end, more = fillet_path([(-29, -19.5, 0), (-32.4, -19.5, 3), (-32.4, -14.9, 0)])
    w.join('x', [band(end, 0.3)], 8.5, 24.5, 'cap_vao_Pi')
    print('Chieu dai cap ve: %.0f mm' % (length + more + math.hypot(16.5, 43)))

    # ---- Khop xoay (de keo thu trong Fusion)
    def revolute(moving, fixed, part, holder, org, axis, name, lo, hi):
        occ = part.occ.createForAssemblyContext(holder.occ)
        body = part.c.bRepBodies.item(0).createForAssemblyContext(occ)
        def on_axis(g):                                  # duong tron dong tam voi truc xoay
            if not g.objectType.endswith('Circle3D'):
                return False
            k, v = g.center, g.normal
            return (abs(abs(v.x * axis[0] + v.y * axis[1] + v.z * axis[2]) - 1) < 1e-6
                    and all(axis[i] or abs(w * 10 - org[i]) < 1e-3 for i, w in enumerate((k.x, k.y, k.z))))
        edge = [g for g in body.edges if on_axis(g.geometry)][0]
        geo = adsk.fusion.JointGeometry.createByCurve(edge, adsk.fusion.JointKeyPointTypes.CenterKeyPoint)
        js = top.component.asBuiltJoints
        ji = js.createInput(moving.occ, fixed.occ, geo)
        ji.setAsRevoluteJointMotion(adsk.fusion.JointDirections.ZAxisJointDirection)
        jt = js.add(ji)
        jt.name = name
        n = jt.jointMotion.rotationAxisVector
        if n.x * axis[0] + n.y * axis[1] + n.z * axis[2] < 0:
            lo, hi = -hi, -lo
        lim = jt.jointMotion.rotationLimits
        lim.isMinimumValueEnabled = lim.isMaximumValueEnabled = True
        lim.minimumValue, lim.maximumValue = math.radians(lo), math.radians(hi)
        jt.isLightBulbOn = False
    revolute(gY, gF, b, gF, (X0, Y, 0), (0, 0, 1), 'KHOP_YAW', -p['g3_yaw_max'], p['g3_yaw_max'])
    revolute(gR, gY, c, gY, (xr, 0, zr), (0, 1, 0), 'KHOP_ROLL', -p['g3_roll_max'], p['g3_roll_max'])
    revolute(gP, gR, d, gR, (0, yc, zr), (1, 0, 0), 'KHOP_PITCH', -p['g3_pitch_down'], p['g3_pitch_up'])
    paint(design, [top, acc])
    white = adsk.core.Application.get().materialLibraries.itemByName('Fusion Appearance Library').appearances.itemByName('Plastic - Matte (White)')
    w.c.bRepBodies.item(0).appearance = design.appearances.itemByName(white.name) or design.appearances.addByCopy(white, white.name)
    return dict(p=p, L=L, top=top, acc=acc)


def paint(design, tops):
    """Den = in 3D va bi cao su, xanh = linh kien mua mo phong; motor va Pi giu mau cua file STEP."""
    app = adsk.core.Application.get()
    lib = app.materialLibraries.itemByName('Fusion Appearance Library')
    for key, name in (('IN3D', 'Plastic - Matte (Black)'), ('MUA_', 'Plastic - Matte (Blue)'),
                      ('MUA_Bi', 'Plastic - Matte (Black)')):
        ap = design.appearances.itemByName(name)
        if not ap and lib and lib.appearances.itemByName(name):
            ap = design.appearances.addByCopy(lib.appearances.itemByName(name), name)
        if not ap:
            continue
        for t in tops:
            for o in design.rootComponent.allOccurrencesByComponent(t.component)[0].childOccurrences:
                for c in ([o] if o.component.bRepBodies.count else list(o.childOccurrences)):
                    if c.component.name.startswith(key):
                        for b in c.component.bRepBodies:
                            b.appearance = ap


def run(context):
    app = adsk.core.Application.get()
    design = adsk.fusion.Design.cast(app.activeProduct)
    build(design)
    app.activeViewport.fit()
