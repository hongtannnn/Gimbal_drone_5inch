"""Ve gimbal 2 truc (roll + pitch) cho khung GEPRC MK4 5in trong Fusion.

Cach dung: doi so trong Modify > Change Parameters (cac tham so g_*), roi chay lai
script nay. Script XOA cum GIMBAL_2TRUC cu va ve lai; khong dung toi khung drone.
Moi thay doi ve tay ben trong GIMBAL_2TRUC se mat khi chay lai.

He truc: X = phai, Y = truoc (mui), Z = len. z = 0 la mat duoi Bottom Plate.
Don vi trong script: mm.
"""
import math
import adsk.core
import adsk.fusion

NAME = 'GIMBAL_2TRUC'

# ten: (gia tri, don vi, ghi chu)
PARAMS = {
    'g_motor_d': (28.0, 'mm', 'Duong kinh motor 2204'),
    'g_motor_h': (13.1, 'mm', 'Chieu cao motor 2204'),
    'g_motor_pcd': (12.0, 'mm', 'CAN DO LAI: duong kinh vong lo bat motor'),
    'g_motor_screw': (2.2, 'mm', 'Lo vit motor (M2)'),
    'g_enc_hole': (18.0, 'mm', 'CAN DO LAI: khoang cach lo bo AS5600'),
    'g_imu_hole': (15.5, 'mm', 'CAN DO LAI: khoang cach 2 lo bo IMU'),
    'g_damper_hole': (6.0, 'mm', 'CAN DO LAI: lo gan bi cao su'),
    'g_damper_gap': (8.0, 'mm', 'Khe giua hai tam de bi cao su'),
    'g_roll_z': (-14.0, 'mm', 'Cao do truc roll'),
    'g_hanger_y': (97.0, 'mm', 'Vi tri tam treo motor roll'),
    'g_pitch_clear': (19.0, 'mm', 'Tu tay roll toi truc pitch'),
    'g_pitch_x': (-9.3, 'mm', 'Mat gan motor pitch (chinh can bang roll)'),
    'g_cam_y': (1.9, 'mm', 'Mat sau bo camera so voi truc pitch (can bang pitch)'),
    'g_cam_z': (-2.6, 'mm', 'Tam ong kinh so voi truc pitch (can bang pitch)'),
    'g_pitch_up': (30.0, 'deg', 'Goc ngang toi da'),
    'g_pitch_down': (90.0, 'deg', 'Goc cui toi da'),
    'g_roll_max': (45.0, 'deg', 'Goc roll toi da'),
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


def layout(p):
    """Toa do dan xuat, dung chung cho phan ve va phan kiem tra."""
    L = {}
    L['up1'], L['up0'] = -6.3, -9.3                      # tam tren
    L['lo1'] = L['up0'] - p['g_damper_gap']              # tam duoi
    L['lo0'] = L['lo1'] - 3
    L['zr'] = p['g_roll_z']
    L['h0'] = p['g_hanger_y']
    L['h1'] = L['h0'] + 4                                # mat gan motor roll
    L['b0'] = L['h1'] + p['g_motor_h']                   # tay roll
    L['b1'] = L['b0'] + 4
    L['yc'] = L['b1'] + p['g_pitch_clear']               # truc pitch
    L['xs'] = p['g_pitch_x']                             # mat gan motor pitch
    L['w0'] = L['xs'] + p['g_motor_h']                   # vach khay camera
    L['w1'] = L['w0'] + 3
    L['xc'] = L['w1'] + 3.5 + 12.6                       # tam ong kinh
    L['rp'] = p['g_motor_d'] / 2 + 3                     # ban kinh chot chan / khoa
    return L


def build(design):
    p = read_params(design)
    L = layout(p)
    root = design.rootComponent
    for i in reversed(range(root.occurrences.count)):
        if root.occurrences.item(i).component.name.startswith(NAME):
            root.occurrences.item(i).deleteMe()

    class G:
        pass
    top = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    top.component.name = NAME

    def group(name):
        g = G()
        g.occ = top.component.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        g.component = g.occ.component
        g.component.name = name
        return g
    gF, gR, gP = group('A_CO_DINH'), group('B_XOAY_ROLL'), group('C_XOAY_PITCH')
    zr, yc, xs, xc, rp = L['zr'], L['yc'], L['xs'], L['xc'], L['rp']
    r, s = p['g_motor_pcd'] / 2, p['g_motor_screw']
    q = r * math.sqrt(0.5)
    e = p['g_enc_hole'] / 2
    dh = p['g_damper_hole']
    dampers = [(sx * 15, y) for sx in (-1, 1) for y in (46, 82)]
    nose = [(-15.7, 69), (15.7, 69)]
    rear = [(-10, 35), (10, 35)]

    # ---- 1. Tam tren: bat cung vao khung bang 4 lo M3 co san
    a = Part(gF, 'IN3D_1_Tam_tren')
    a.new('z', [rect(-21, 21, 28, 88, 5)], L['up0'], L['up1'], 'tam')
    a.join('z', [circ(x, y, 9) for x, y in nose], L['up1'], -2.3, 'tru_mui')
    a.join('z', [circ(x, y, 9) for x, y in rear], L['up1'], 0, 'tru_sau')
    a.cut('z', [circ(x, y, 3.4) for x, y in nose + rear], L['up0'], 0, 'lo_M3')
    a.cut('z', [circ(x, y, dh) for x, y in dampers], L['up0'], L['up1'], 'lo_bi_cao_su')
    a.cut('z', [rect(-8, 8, 46, 82, 3)], L['up0'], L['up1'], 'giam_nhe')

    # ---- 2. Tam duoi + tam treo motor roll
    b = Part(gF, 'IN3D_2_De_treo')
    b.new('z', [rect(-21, 21, 40, L['h1'], 1)], L['lo0'], L['lo1'], 'tam')
    b.join('y', [circ(0, zr, 2 * rp + 5), rect(-20, 20, L['lo0'], L['lo1'] + 3)], L['h0'], L['h1'], 'tam_treo')
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 14, sx * 17))
        b.join('x', [('p', [(L['h0'] - 9, L['lo1']), (L['h0'], L['lo1']), (L['h0'], zr + 8)])], x0, x1, 'gan_%d' % sx)
    b.cut('z', [rect(-13, 13, L['h0'] - 9, L['h0'])], L['lo0'], L['lo1'], 'khoet_encoder')
    b.cut('z', [circ(x, y, 7.5) for x, y in nose], L['lo0'], L['lo1'], 'lo_dua_tua_vit')
    b.cut('z', [circ(x, y, dh) for x, y in dampers], L['lo0'], L['lo1'], 'lo_bi_cao_su')
    b.cut('z', [rect(-8, 8, 52, 80, 3)], L['lo0'], L['lo1'], 'giam_nhe')
    # cau dan cap CSI duoi tam
    b.join('y', [rect(-12, 12, L['lo0'] - 4.2, L['lo0'])], 43, 48, 'cau_cap')
    b.cut('y', [rect(-8.75, 8.75, L['lo0'] - 2.4, L['lo0'])], 43, 48, 'ranh_cap_CSI')
    # chot chan roll: tay roll nam huong -X, rong 18 mm
    ang = math.radians(p['g_roll_max']) + math.asin((9 + 1.8) / rp)
    posts = [(-rp * math.cos(ang), zr + k * rp * math.sin(ang)) for k in (-1, 1)]
    b.join('y', [circ(x, z, 3.6) for x, z in posts], L['h1'], L['b0'] + 3, 'chot_chan_roll')
    b.join('y', [circ(i * e, zr + j * e, 5) for i in (-1, 1) for j in (-1, 1)], L['h0'] - 2, L['h0'], 'tru_encoder')
    b.cut('y', [circ(i * e, zr + j * e, 2.6) for i in (-1, 1) for j in (-1, 1)], L['h0'] - 2, L['h0'] + 3, 'lo_encoder')
    mot = [(q, q), (q, -q), (-q, q), (-q, -q)]
    b.cut('y', [circ(u, zr + v, s) for u, v in mot], L['h0'], L['h1'], 'lo_motor')
    b.cut('y', [circ(u, zr + v, 4.2) for u, v in mot], L['h0'], L['h0'] + 2, 'am_dau_vit')
    b.cut('y', [circ(0, zr, 7)], L['h0'], L['h1'], 'lo_nam_cham')
    b.cut('y', [circ(-rp, zr, 2.2)], L['h0'], L['h1'], 'lo_khoa_roll')

    # ---- 3. Tay roll chu L
    c = Part(gR, 'IN3D_3_Tay_roll')
    c.new('y', [circ(0, zr, 28), rect(min(xs - 4, -rp - 5), 0, zr - 9, zr + 9)], L['b0'], L['b1'], 'mat_sau')
    c.join('x', [circ(yc, zr, 2 * rp + 5), rect(L['b0'], yc, zr - 9, zr + 9)], xs - 4, xs, 'mat_ben')
    c.join('z', [('p', [(xs, L['b1']), (xs + 3.5, L['b1']), (xs, L['b1'] + 3.5)])], zr - 9, zr + 9, 'gan_goc')
    c.cut('y', [slot(0, zr + k * q, q + 3, s) for k in (-1, 1)], L['b0'], L['b1'], 'ranh_can_bang_roll')
    c.cut('y', [slot(0, zr, 3, 5)], L['b0'], L['b0'] + 1.5, 'hoc_truc')
    c.cut('y', [slot(-rp, zr, 3, 2.2)], L['b0'], L['b1'], 'lo_khoa_roll')
    au = math.radians(p['g_pitch_up'] + 2) + math.asin((4 + 1.8) / rp)
    ad = math.radians(p['g_pitch_down'] + 2) + math.asin((4 + 1.8) / rp)
    c.join('x', [circ(yc - rp * math.sin(au), zr + rp * math.cos(au), 3.6),
                 circ(yc + rp * math.sin(ad), zr + rp * math.cos(ad), 3.6)], xs, L['w1'], 'chot_chan_pitch')
    c.join('x', [circ(yc + i * e, zr + j * e, 5) for i in (-1, 1) for j in (-1, 1)], xs - 6, xs - 4, 'tru_encoder')
    c.cut('x', [circ(yc + i * e, zr + j * e, 2.6) for i in (-1, 1) for j in (-1, 1)], xs - 6, xs - 1, 'lo_encoder')
    c.cut('x', [circ(yc + u, zr + v, s) for u, v in mot], xs - 4, xs, 'lo_motor')
    c.cut('x', [circ(yc + u, zr + v, 4.2) for u, v in mot], xs - 4, xs - 2, 'am_dau_vit')
    c.cut('x', [circ(yc, zr, 7)], xs - 4, xs, 'lo_nam_cham')
    c.cut('x', [circ(yc, zr + rp, 2.2)], xs - 4, xs, 'lo_khoa_pitch')

    # ---- 4. Khay camera (dau noi CSI quay xuong)
    d = Part(gP, 'IN3D_4_Khay_camera')
    cb = yc + p['g_cam_y']                               # mat sau bo camera
    w0, w1 = L['w0'], L['w1']
    zc = zr + p['g_cam_z']                               # cao do tam ong kinh
    d.new('x', [circ(yc, zr, 28), rect(yc - 4, yc + 4, zr + 10, zr + rp + 2.5)], w0, w1, 'vach')
    d.join('x', [rect(cb - 4.5, cb - 0.4, zr + 8.3, zc + 14.6)], w1, w1 + 4, 'cau_noi')
    d.join('y', [rect(w1 + 3.5, xc + 12.6, zc - 3, zc + 14.6)], cb - 4.5, cb - 2, 'tam_camera')
    cam = [(xc + i * 10.5, zc + z) for i in (-1, 1) for z in (-0.1, 12.4)]
    d.join('y', [circ(x, z, 4.2) for x, z in cam], cb - 2, cb, 'tru_camera')
    d.cut('y', [circ(x, z, 1.7) for x, z in cam], cb - 4.5, cb, 'lo_camera_M2')
    ih = p['g_imu_hole'] / 2
    imu = [(xc + i * ih, zc + 6) for i in (-1, 1)]
    d.join('y', [circ(x, z, 4.4) for x, z in imu], cb - 6.5, cb - 4.5, 'tru_IMU')
    d.cut('y', [circ(x, z, 1.7) for x, z in imu], cb - 6.5, cb - 2, 'lo_IMU_M2')
    d.cut('x', [slot(yc + u, zr + v, 1.5, s) for u, v in ((0, r), (0, -r), (r, 0), (-r, 0))], w0, w1, 'ranh_can_bang_pitch')
    d.cut('x', [slot(yc, zr, 1, 4.5)], w0, w1, 'lo_truc')
    d.cut('x', [slot(yc, zr + rp, 1.5, 2.2)], w0, w1, 'lo_khoa_pitch')

    # ---- Linh kien mua (mo phong de kiem tra va cham)
    m1 = Part(gF, 'MUA_Motor_roll_2204')
    m1.new('y', [circ(0, zr, p['g_motor_d'])], L['h1'], L['b0'], 'motor')
    m2 = Part(gR, 'MUA_Motor_pitch_2204')
    m2.new('x', [circ(yc, zr, p['g_motor_d'])], xs, w0, 'motor')
    n1 = Part(gF, 'MUA_AS5600_roll')
    n1.new('y', [rect(-11.5, 11.5, zr - 11.5, zr + 11.5)], L['h0'] - 3.6, L['h0'] - 2, 'bo')
    n1.join('y', [rect(-2.5, 2.5, zr - 2, zr + 2)], L['h0'] - 2, L['h0'] - 0.5, 'chip')
    n2 = Part(gR, 'MUA_AS5600_pitch')
    n2.new('x', [rect(yc - 11.5, yc + 11.5, zr - 11.5, zr + 11.5)], xs - 7.6, xs - 6, 'bo')
    n2.join('x', [rect(yc - 2.5, yc + 2.5, zr - 2, zr + 2)], xs - 6, xs - 4.5, 'chip')
    k = Part(gP, 'MUA_Camera_Module_3')
    k.new('y', [rect(xc - 12.5, xc + 12.5, zc - 9.462, zc + 14.4)], cb, cb + 1.12, 'bo')
    k.join('y', [rect(xc - 5.4, xc + 5.4, zc - 5.4, zc + 5.4)], cb + 1.12, cb + 5.4, 'cum_lens')
    k.join('y', [circ(xc, zc, 5.75)], cb + 5.4, cb + 8.55, 'ong_kinh')
    k.join('y', [rect(xc - 9.8, xc + 9.8, zc - 9.462, zc - 3.752)], cb - 2.75, cb, 'dau_CSI')
    u = Part(gP, 'MUA_IMU')
    u.new('y', [rect(xc - 10.5, xc + 10.5, zc - 2, zc + 12)], cb - 8.1, cb - 6.5, 'bo')
    bl = Part(gF, 'MUA_Bi_cao_su_x4')
    bl.new('z', [circ(x, y, 10) for x, y in dampers], L['lo1'], L['up0'], 'bi')

    # ---- Khop xoay (de keo thu trong Fusion)
    def revolute(moving, fixed, part, holder, axis, name, lo, hi):
        occ = part.occ.createForAssemblyContext(holder.occ)
        body = part.c.bRepBodies.item(0).createForAssemblyContext(occ)
        edge = [x for x in body.edges if x.geometry.objectType.endswith('Circle3D')][0]
        geo = adsk.fusion.JointGeometry.createByCurve(edge, adsk.fusion.JointKeyPointTypes.CenterKeyPoint)
        js = top.component.asBuiltJoints
        ji = js.createInput(moving.occ, fixed.occ, geo)
        ji.setAsRevoluteJointMotion(adsk.fusion.JointDirections.ZAxisJointDirection)
        jt = js.add(ji)
        jt.name = name
        v = jt.jointMotion.rotationAxisVector
        if v.x * axis[0] + v.y * axis[1] + v.z * axis[2] < 0:
            lo, hi = -hi, -lo
        lim = jt.jointMotion.rotationLimits
        lim.isMinimumValueEnabled = lim.isMaximumValueEnabled = True
        lim.minimumValue, lim.maximumValue = math.radians(lo), math.radians(hi)
        return jt
    gF.occ.isGroundToParent = True
    top.isGroundToParent = True
    revolute(gR, gF, m1, gF, (0, 1, 0), 'KHOP_ROLL', -p['g_roll_max'], p['g_roll_max'])
    revolute(gP, gR, m2, gR, (1, 0, 0), 'KHOP_PITCH', -p['g_pitch_down'], p['g_pitch_up'])
    return dict(p=p, L=L, top=top, gF=gF, gR=gR, gP=gP, m1=m1, m2=m2)


def run(context):
    app = adsk.core.Application.get()
    design = adsk.fusion.Design.cast(app.activeProduct)
    build(design)
    app.activeViewport.fit()
