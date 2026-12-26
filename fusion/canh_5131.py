"""Canh HQProp 5131 (R31): 3 la, 5.1 x 3.1 inch, moay-o 13.3 x 6.3 mm, lo truc 5 mm. Ve 2 ban CCW / CW, gan len 4 motor nang.
Bien dang la do tu anh san pham (da bu phoi canh); goc xoan theo buoc 3.1 inch, do day la uoc luong.
Chay lai se xoa cum CANH_QUAT_5131 cu va ve lai. Don vi trong bang la mm."""
import adsk.core, adsk.fusion, math
P = adsk.core.Point3D.create
VI = adsk.core.ValueInput.createByReal
TOP = 'CANH_QUAT_5131'
OPACITY = .72
R, PITCH = 5.1 * 25.4 / 2, 3.1 * 25.4
HUB_R, HUB_H, SEAT = 6.65, 6.3, 24.7                       # ban kinh, cao moay-o; z mat ti cua motor
MX, MY = 86.01, 70.74
CAP = 28                                                    # goc dat lon nhat o goc la, do
# r, mep truoc, mep sau (nhin tu tren xuong), do day
ST = [(3.5, 4.6, -4.4, 2.6),
      (11.8, 6.8, -6.43, 2.3),
      (19.3, 7.77, -7.64, 1.9),
      (27.0, 8.0, -7.49, 1.6),
      (36.0, 7.36, -6.59, 1.35),
      (46.3, 6.05, -5.27, 1.1),
      (56.0, 4.56, -4.15, 0.9),
      (61.6, 3.52, -3.52, 0.75),
      (63.3, 2.86, -3.54, 0.65),
      (64.68, 1.3, -2.6, 0.5)]
# ArduPilot Quad X nhin tu tren: truoc-phai va sau-trai quay CCW
MOTORS = [('TRUOC_PHAI', MX, MY, 1), ('SAU_TRAI', -MX, -MY, 1), ('TRUOC_TRAI', -MX, MY, -1), ('SAU_PHAI', MX, -MY, -1)]


def blade(c, s):
    prof = c.features.loftFeatures.createInput(adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    for r, le, te, t in ST:
        pi = c.constructionPlanes.createInput(); pi.setByOffset(c.yZConstructionPlane, VI(r / 10))
        pl = c.constructionPlanes.add(pi); pl.isLightBulbOn = False
        k = c.sketches.add(pl); k.isVisible = False
        b = min(math.atan(PITCH / (2 * math.pi * r)), math.radians(CAP)); le, te = le / math.cos(b), te / math.cos(b); ch = le - te
        def pt(u, up):                                       # u: 0 = mep truoc, 1 = mep sau
            v = 0.05 * ch * 4 * u * (1 - u)                  # do vong
            h = 0 if u in (0, 1) else t / 2 * (2.6 * math.sqrt(u) * (1 - u)) * (1 if up else -1)
            a, w = le - u * ch, v + h
            y, z = a * math.cos(b) - w * math.sin(b), a * math.sin(b) + w * math.cos(b)
            return k.modelToSketchSpace(P(r / 10, s * y / 10, z / 10))
        us = (0, .12, .35, .65, 1)
        f = k.sketchCurves.sketchFittedSplines; e = []
        for up in (True, False):
            q = adsk.core.ObjectCollection.create()
            if up: [q.add(pt(u, True)) for u in us]
            else:
                q.add(e[0].startSketchPoint); [q.add(pt(u, False)) for u in us[1:-1]]; q.add(e[0].endSketchPoint)
            e.append(f.add(q))
        prof.loftSections.add(k.profiles.item(0))
    prof.isSolid = True
    ft = c.features.loftFeatures.add(prof); ft.name = 'la_canh'
    return ft.bodies.item(0)


def ext(c, circles, z0, z1, op, bodies=None, hexa=None):
    k = c.sketches.add(c.xYConstructionPlane); k.isVisible = False
    for d in circles: k.sketchCurves.sketchCircles.addByCenterRadius(P(0, 0, 0), d / 20)
    if hexa:
        k.sketchCurves.sketchLines.addScribedPolygon(P(0, 0, 0), 6, 0, hexa / 20, False)
    pr = max((k.profiles.item(i) for i in range(k.profiles.count)), key=lambda q: q.areaProperties().area)
    i = c.features.extrudeFeatures.createInput(pr, op)
    i.startExtent = adsk.fusion.OffsetStartDefinition.create(VI(z0 / 10))
    i.setDistanceExtent(False, VI((z1 - z0) / 10))
    if bodies: i.participantBodies = bodies
    return c.features.extrudeFeatures.add(i)


def prop(c, s):
    O = adsk.fusion.FeatureOperations
    b = blade(c, s)
    oc = adsk.core.ObjectCollection.create(); oc.add(b)
    pi = c.features.circularPatternFeatures.createInput(oc, c.zConstructionAxis); pi.quantity = VI(3)
    pi.totalAngle = adsk.core.ValueInput.createByString('360 deg')
    c.features.circularPatternFeatures.add(pi)
    hub = ext(c, [2 * HUB_R], -HUB_H / 2, HUB_H / 2, O.NewBodyFeatureOperation).bodies.item(0)
    tl = adsk.core.ObjectCollection.create()
    for x in c.bRepBodies:
        if x != hub: tl.add(x)
    ci = c.features.combineFeatures.createInput(hub, tl); ci.operation = O.JoinFeatureOperation
    c.features.combineFeatures.add(ci)
    ext(c, [5.1], -HUB_H, HUB_H, O.CutFeatureOperation, [c.bRepBodies.item(0)])
    c.bRepBodies.item(0).name = 'canh_5131_' + ('CCW' if s > 0 else 'CW')
    def round_edge(kind, rad, z, size):                      # bo / vat canh tron cua moay-o
        es = adsk.core.ObjectCollection.create()
        for e in c.bRepBodies.item(0).edges:
            g = e.geometry
            if hasattr(g, 'radius') and abs(g.radius - rad / 10) < 1e-3 and abs(g.center.z - z / 10) < 1e-3: es.add(e)
        if not es.count: print('khong thay canh', rad, z); return
        F = c.features
        if kind == 'fillet':
            q = F.filletFeatures.createInput(); q.addConstantRadiusEdgeSet(es, VI(size / 10), False); F.filletFeatures.add(q)
        else:
            q = F.chamferFeatures.createInput2(); q.chamferEdgeSets.addEqualDistanceChamferEdgeSet(es, VI(size / 10), False); F.chamferFeatures.add(q)
    round_edge('chamfer', 2.55, HUB_H / 2, 1.4)
    round_edge('fillet', HUB_R, HUB_H / 2, .6)
    n = ext(c, [5.1, 10.4], HUB_H / 2, HUB_H / 2 + 1, O.NewBodyFeatureOperation).bodies.item(0)
    ext(c, [5.1], HUB_H / 2 + 1, HUB_H / 2 + 5, O.JoinFeatureOperation, [n], 8)
    n.name = 'dai_oc_M5'


def appearance(d, names):
    """Tim mau theo ten; itemByName bao loi (khong tra None) khi khong co ten do."""
    def get(col, n):
        try: return col.itemByName(n)
        except RuntimeError: return None
    libs = adsk.core.Application.get().materialLibraries
    for n in names:
        a = get(d.appearances, n)
        if a: return a
        for i in range(libs.count):
            x = get(libs.item(i).appearances, n)
            if x: return d.appearances.addByCopy(x, n)


def tint(d, name, rgb):
    """Nhua trong xam, mau lay tu anh."""
    a = appearance(d, [name])
    if not a: a = d.appearances.addByCopy(appearance(d, ['Plastic - Translucent Glossy (Gray)']), name)
    a.appearanceProperties.itemById('opaque_albedo').value = adsk.core.Color.create(*rgb, 255)
    return a


def build(d):
    root = d.rootComponent
    for o in [o for o in root.occurrences if o.component.name.startswith(TOP)]: o.deleteMe()
    top = root.occurrences.addNewComponent(adsk.core.Matrix3D.create()); top.component.name = TOP; top.isGroundToParent = True
    comp = {}; occ = {}
    try:
        for name, x, y, s in MOTORS:
            m = adsk.core.Matrix3D.create(); m.translation = adsk.core.Vector3D.create(x / 10, y / 10, (SEAT + HUB_H / 2) / 10)
            if s not in comp:
                o = top.component.occurrences.addNewComponent(m); comp[s] = o.component
                o.component.name = 'MUA_Canh_5131_' + ('CCW' if s > 0 else 'CW'); prop(o.component, s)
            else: o = top.component.occurrences.addExistingComponent(comp[s], m)
            o.isGroundToParent = False; occ[name] = o
    except Exception:
        top.deleteMe(); raise
    steel = appearance(d, ['Steel - Satin', 'Stainless Steel - Satin'])
    la = tint(d, 'CANH_5131_xam_trong', (196, 197, 199)); moay = tint(d, 'CANH_5131_moay_o', (104, 107, 111))
    for c in comp.values():
        for b in c.bRepBodies:
            if b.name.startswith('dai_oc'): b.appearance = steel; continue
            b.appearance = la; b.opacity = OPACITY
            for f in b.faces:
                if f.geometry.objectType != adsk.core.NurbsSurface.classType(): f.appearance = moay
    for name, x, y, s in MOTORS:
        o = occ[name].createForAssemblyContext(top)
        hole = [e for e in o.bRepBodies.item(0).edges if e.geometry.objectType.endswith('Circle3D') and abs(e.geometry.radius - .255) < 1e-4][0]
        g = adsk.fusion.JointGeometry.createByCurve(hole, adsk.fusion.JointKeyPointTypes.CenterKeyPoint)
        ji = root.asBuiltJoints.createInput(o, top, g)
        ji.setAsRevoluteJointMotion(adsk.fusion.JointDirections.ZAxisJointDirection)
        j = root.asBuiltJoints.add(ji); j.name = 'QUAY_CANH_' + name; j.isLightBulbOn = False
    return top


def run(context):
    build(adsk.fusion.Design.cast(adsk.core.Application.get().activeProduct))
