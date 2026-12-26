"""Xep thu linh kien mach gimbal 36x36 bang footprint that cua KiCad 10, kiem tra chong lan.
Chay: "C:/Program Files/KiCad/10.0/bin/python.exe" bo_tri.py
Toa do mm, goc = goc tren trai bo khi nhin mat F (mat huong xuong dat), y xuong duoi, canh y=0 la mui drone.
Toa do mat B cung he truc (nhin xuyen bo). Ket qua: bo_tri_tham_khao.kicad_pcb, bo_tri_F.svg, bo_tri_B.svg"""
import os, itertools, math
import pcbnew
from pcbnew import VECTOR2I, FromMM as mm

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = 'C:/Program Files/KiCad/10.0/share/kicad/footprints/'
W = 36.0
R4, C4, C6, C8, C12 = ('Resistor_SMD:R_0402_1005Metric', 'Capacitor_SMD:C_0402_1005Metric', 'Capacitor_SMD:C_0603_1608Metric',
                       'Capacitor_SMD:C_0805_2012Metric', 'Capacitor_SMD:C_1206_3216Metric')
S5 = 'Package_TO_SOT_SMD:SOT-23-5'
SH = 'Connector_JST:JST_SH_SM0%dB-SRSS-TB_1x0%d-1MP_P1.00mm_Horizontal'
TP = 'TestPoint:TestPoint_Pad_1.0x1.0mm'
P = []                                                       # (ref, gia tri, footprint, x, y, goc | canh, mat, vung)
def add(z, side, ref, val, fp, x, y, rot=0): P.append((ref, val, fp, x, y, rot, side, z))

# ---------------- MAT F (huong xuong dat): cong suat
for k, (name, x) in enumerate((('ROLL', 7.65), ('PITCH', 18.0), ('YAW', 28.35))):
    n = k + 1
    for m in range(3):                                       # pad han day motor, 1.5 x 3 mm
        add('F1', 'F', 'J%d%s' % (n + 1, 'ABC'[m]), '%s %d' % (name, m + 1), 'Connector_Wire:SolderWirePad_1x01_SMD_1.5x3mm', 11.0 + 7 * k + 2.2 * (1 - m), 2.3)
    add('F2', 'F', 'U%d' % (n + 1), 'DRV8313PWPR', 'Package_SO:HTSSOP-28-1EP_4.4x9.7mm_P0.65mm_EP2.85x5.4mm_ThermalVias', x, 13.45, 'drv')
    add('F2', 'F', 'C%d01' % n, '100n 50V', C6, x - 3.64, 7.6)
    add('F2', 'F', 'RS%d' % n, '0R1 1%', 'Resistor_SMD:R_0805_2012Metric', x - 0.36, 7.95)
    add('F2', 'F', 'C%d02' % n, '100n 50V', C6, x + 3.2, 7.6)
    add('F2', 'F', 'C%d03' % n, '100n 25V', C4, x + 2.31, 8.9)
    add('F2', 'F', 'C%d04' % n, '10n 50V', C4, x + 4.2, 8.9)
    add('F3', 'F', 'U%d' % (n + 4), 'INA180A1', S5, x - 2.9, 19.45)
    add('F3', 'F', 'C%d05' % n, '10u 50V', C12, x + 1.7, 18.95)
    add('F3', 'F', 'C%d06' % n, '470n 16V', C4, x + 0.4, 20.7)
    add('F3', 'F', 'C%d07' % n, '100n 16V', C4, x + 2.5, 20.7)
add('F4', 'F', 'C1', '100u 35V', 'Capacitor_SMD:CP_Elec_6.3x7.7', 5.05, 25.05)
add('F4', 'F', 'F1', '3A 63V', 'Fuse:Fuse_1206_3216Metric', 9.4, 29.85)
PAD = 'Connector_Wire:SolderWirePad_1x01_SMD_2x4mm'
add('F4', 'F', 'J1A', 'VBAT+', PAD, 8.1, 33.4)
add('F4', 'F', 'J1B', 'GND', PAD, 10.9, 33.4)
add('F4', 'F', 'Q1', 'AO4485', 'Package_SO:SOIC-8_3.9x4.9mm_P1.27mm', 16.5, 32.7)
add('F4', 'F', 'D1', 'SMAJ18A', 'Diode_SMD:D_SMA', 15.3, 27.9)
add('F4', 'F', 'D3', 'Zener 12V', 'Diode_SMD:D_SOD-323', 11.8, 24.9)
add('F4', 'F', 'R1', '100k', R4, 11.8, 23.2)
add('F5', 'F', 'SW1', 'BOOT0', 'Button_Switch_SMD:SW_Push_1P1T_NO_CK_KMR2', 22.3, 27.5)
for i, c in enumerate(('3V3', 'RUN', 'ERR')):
    add('F5', 'F', 'LD%d' % (i + 1), c, 'LED_SMD:LED_0603_1608Metric', 27.2, 22.0 + 1.56 * i)
    add('F5', 'F', 'R%d' % (i + 2), '1k', R4, 24.6, 22.0 + 1.56 * i)
add('F5', 'F', 'RT1', 'NTC 10k', R4, 18.0, 22.2)
add('F6', 'F', 'J9', 'UART FC', SH % (4, 4), 32.67, 25.4, 'right')
add('F6', 'F', 'J10', 'UART PI', SH % (4, 4), 25.5, 32.67, 'bottom')

# ---------------- MAT B (huong len khay): dieu khien
add('B1', 'B', 'J6', 'ENC PITCH', SH % (4, 4), 12.55, 3.33, 'top')
add('B1', 'B', 'J8', 'IMU', SH % (7, 7), 22.0, 3.33, 'top')
add('B1', 'B', 'J5', 'ENC ROLL', SH % (4, 4), 3.33, 19.25, 'left')
add('B1', 'B', 'J7', 'ENC YAW', SH % (4, 4), 32.67, 19.25, 'right')
# buck 5V
add('B2', 'B', 'C2', '4u7 50V', C12, 34.5, 9.3, 90)
add('B2', 'B', 'U8', 'LMR16006X', 'Package_TO_SOT_SMD:TSOT-23-6', 31.1, 8.7)
add('B2', 'B', 'D2', 'B5819W', 'Diode_SMD:D_SOD-123', 27.6, 9.3, 90)
add('B2', 'B', 'L1', '22uH', 'Inductor_SMD:L_Sunlord_SWPA4020S', 23.9, 9.25)
add('B2', 'B', 'C3', '22u 10V', C8, 20.35, 8.75, 90)
add('B2', 'B', 'C4', '22u 10V', C8, 18.2, 8.75, 90)
add('B2', 'B', 'C5', '100n 50V', C4, 30.1, 11.05)
add('B2', 'B', 'R5', '56k 1%', R4, 32.15, 11.05)
add('B2', 'B', 'R6', '10k 1%', R4, 32.6, 12.3)
# LDO
add('B3', 'B', 'U9', 'AP2112K-3.3', S5, 14.8, 8.7)
add('B3', 'B', 'C6', '10u 10V', C6, 11.8, 8.5, 90)
add('B3', 'B', 'C7', '10u 10V', C6, 10.1, 8.5, 90)
add('B3', 'B', 'JP1', 'IMU 3V3/5V', 'Jumper:SolderJumper-3_P1.3mm_Bridged12_RoundedPad1.0x1.5mm_NumberLabels', 6.8, 8.0)
# MCU
add('B4', 'B', 'U1', 'STM32F405RGT6', 'Package_QFP:LQFP-64_10x10mm_P0.5mm', 18, 28.7, 'mcu')
add('B4', 'B', 'Y1', '8MHz', 'Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm', 8.9, 30.4, 90)
add('B4', 'B', 'C8', '12p', C4, 8.9, 27.5)
add('B4', 'B', 'C9', '12p', C4, 8.9, 33.4)
add('B4', 'B', 'C10', '100n VBAT', C4, 8.9, 34.42)
add('B4', 'B', 'C11', '100n VDD64', C4, 10.2, 35.44)
add('B4', 'B', 'C12', '100n VDD19', C4, 13.6, 21.4)
add('B4', 'B', 'C13', '100n VDD32', C4, 22.9, 21.4)
add('B4', 'B', 'C14', '2u2 VCAP1', C6, 22.6, 20.0)
add('B4', 'B', 'C15', '2u2 VCAP2', C6, 26.4, 31.6)
add('B4', 'B', 'C16', '100n VDD48', C4, 25.9, 33.0)
add('B4', 'B', 'C17', '10u 3V3', C6, 26.4, 34.4)
add('B4', 'B', 'FB1', '600R', 'Inductor_SMD:L_0603_1608Metric', 9.1, 24.0)
add('B4', 'B', 'C18', '1u VDDA', C4, 9.6, 25.35)
add('B4', 'B', 'C19', '100n VDDA', C4, 9.6, 26.45)
add('B4', 'B', 'C20', '100n NRST', C4, 6.6, 26.45)
add('B4', 'B', 'R7', '10k BOOT0', R4, 5.6, 28.1)
# do dien ap pin, dong
add('B5', 'B', 'R8', '100k', R4, 1.5, 24.2); add('B5', 'B', 'R9', '18k', R4, 3.6, 24.2); add('B5', 'B', 'C21', '100n', C4, 5.7, 24.2)
for i in range(3):
    add('B5', 'B', 'R%d' % (10 + i), '100R', R4, 1.5, 25.4 + 1.15 * i)
    add('B5', 'B', 'C%d' % (22 + i), '10n', C4, 3.6, 25.4 + 1.15 * i)
add('B5', 'B', 'R13', '10k NTC', R4, 1.5, 28.85)
# dien tro keo / noi tiep, dat giua day DRV va MCU
vals = ['10k EN_R', '10k EN_P', '10k EN_Y', '10k nSLP', '10k nFLT_R', '10k nFLT_P', '10k nFLT_Y', '33R SCK', '33R MOSI', '10k CS',
        '4k7 SDA1', '4k7 SCL1', '4k7 SDA2', '4k7 SCL2', '4k7 SDA3', '4k7 SCL3']
for i, v in enumerate(vals):
    add('B6', 'B', 'R%d' % (14 + i), v, R4, 8.6 + 2.35 * (i % 8), 16.3 + 1.2 * (i // 8))
for i, v in enumerate(('100R TX_FC', '100R RX_FC', '100R TX_PI', '100R RX_PI')):
    add('B6', 'B', 'R%d' % (30 + i), v, R4, 26.6 + 2.15 * (i % 2), 28.6 + 1.15 * (i // 2))
for i, v in enumerate(('3V3', 'SWDIO', 'SWCLK', 'NRST', 'GND')):
    add('B7', 'B', 'TP%d' % (i + 1), v, TP, 26.0 + 2.12 * i, 24.5)
for i, v in enumerate(('USB_DM', 'USB_DP')):
    add('B7', 'B', 'TP%d' % (i + 6), v, TP, 26.0 + 2.12 * i, 26.65)

HOLES = [(a, b) for a in (2.75, 33.25) for b in (2.75, 33.25)]
COL = dict(F1='#4e79a7', F2='#e15759', F3='#f28e2b', F4='#b07aa1', F5='#59a14f', F6='#76b7b2',
           B1='#4e79a7', B2='#e15759', B3='#f28e2b', B4='#59a14f', B5='#b07aa1', B6='#9c755f', B7='#76b7b2')
NAME = dict(F1='Pad hàn dây motor', F2='Driver DRV8313', F3='Đo dòng + tụ VM', F4='Nguồn vào, bảo vệ', F5='LED, nút BOOT, NTC', F6='UART FC / Pi',
            B1='Cổng encoder, IMU', B2='Buck 5 V', B3='LDO 3,3 V, jumper', B4='STM32F405 + thạch anh', B5='Lọc ADC', B6='Trở kéo / nối tiếp', B7='Pad SWD, USB')

def main():
    bd = pcbnew.NewBoard(os.path.join(HERE, 'bo_tri_tham_khao.kicad_pcb'))
    bd.SetCopperLayerCount(4)
    e = pcbnew.PCB_SHAPE(bd, pcbnew.SHAPE_T_RECT); e.SetStart(VECTOR2I(0, 0)); e.SetEnd(VECTOR2I(mm(W), mm(W)))
    e.SetLayer(pcbnew.Edge_Cuts); e.SetWidth(mm(.1)); bd.Add(e)
    err = []; box = {}; fps = {}
    def load(n):
        a, b = n.split(':'); f = pcbnew.FootprintLoad(LIB + a + '.pretty', b)
        if not f: raise SystemExit('khong co footprint ' + n)
        return f
    for i, (x, y) in enumerate(HOLES):
        f = load('MountingHole:MountingHole_3.2mm_M3'); f.SetReference('H%d' % (i + 1)); f.SetPosition(VECTOR2I(mm(x), mm(y))); bd.Add(f)
    def pads(f, names): return [(p.GetPosition().x / 1e6, p.GetPosition().y / 1e6) for p in f.Pads() if p.GetNumber() in names]
    mean = lambda q: (sum(a for a, _ in q) / len(q), sum(b for _, b in q) / len(q))
    for ref, val, fpn, x, y, rot, side, z in P:
        f = load(fpn); f.SetReference(ref); f.SetValue(val); pos = VECTOR2I(mm(x), mm(y)); f.SetPosition(pos); bd.Add(f)
        if side == 'B': f.Flip(pos, pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        if isinstance(rot, str):                             # tu tim goc xoay dung theo vi tri chan
            for a in (0, 90, 180, 270):
                f.SetOrientationDegrees(a)
                if rot == 'drv':
                    ok = mean(pads(f, [str(i) for i in range(1, 15)]))[1] < y - 2
                elif rot == 'mcu':
                    ok = mean(pads(f, [str(i) for i in range(17, 33)]))[1] < y - 4
                else:
                    m = mean(pads(f, ['MP'])); s = mean(pads(f, ['1', '2', '3']))
                    ok = dict(top=m[1] < s[1] - 2, bottom=m[1] > s[1] + 2, left=m[0] < s[0] - 2, right=m[0] > s[0] + 2)[rot]
                if ok: break
            else: err.append('khong tim duoc goc ' + ref)
        else: f.SetOrientationDegrees(rot)
        L = pcbnew.F_CrtYd if side == 'F' else pcbnew.B_CrtYd
        f.BuildCourtyardCaches(); c = f.GetCourtyard(L).BBox()
        box[ref] = [v / 1e6 for v in (c.GetLeft(), c.GetTop(), c.GetRight(), c.GetBottom())]; fps[ref] = f
    info = {p[0]: p for p in P}
    if len(info) != len(P): err.append('trung ref')
    ov = lambda a, b, t=.02: min(a[2], b[2]) - max(a[0], b[0]) > t and min(a[3], b[3]) - max(a[1], b[1]) > t
    for a, b in itertools.combinations(box, 2):
        if info[a][6] == info[b][6] and ov(box[a], box[b]): err.append('chong %s-%s' % (a, b))
    for r, b in box.items():
        if min(b[0], b[1]) < -.05 or max(b[2], b[3]) > W + .05: err.append('ra ngoai bo ' + r)
        for hx, hy in HOLES:
            dx = max(b[0] - hx, hx - b[2], 0); dy = max(b[1] - hy, hy - b[3], 0)
            if math.hypot(dx, dy) < 3.3: err.append('sat lo M3 ' + r)
    ep = {r: fps[r] for r in ('U2', 'U3', 'U4')}             # via tan nhiet xuyen sang mat B
    for r, f in ep.items():
        q = [p.GetBoundingBox() for p in f.Pads() if p.GetNumber() == '29']
        z = [min(k.GetLeft() for k in q) / 1e6 - .2, min(k.GetTop() for k in q) / 1e6 - .2, max(k.GetRight() for k in q) / 1e6 + .2, max(k.GetBottom() for k in q) / 1e6 + .2]
        for s, g in fps.items():
            if info[s][6] == 'B' and ov(z, box[s]): err.append('mat B: %s nam tren via tan nhiet %s' % (s, r))
        box['EP_' + r] = z
    area = lambda b: (b[2] - b[0]) * (b[3] - b[1])
    for s in 'FB':
        u = sum(area(box[r]) for r in info if info[r][6] == s)
        print('mat', s, 'linh kien', sum(1 for r in info if info[r][6] == s), 'chiem %.0f mm2 / %.0f = %.0f%%' % (u, W * W - 4 * 34, 100 * u / (W * W - 4 * 34)))
        sc = 22; o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1130 900" font-family="Arial" >', '<rect width="1130" height="900" fill="#fff"/>',
             '<g transform="translate(50,60)"><rect width="%d" height="%d" fill="#f4f6f4" stroke="#222" stroke-width="2"/>' % (W * sc, W * sc)]
        for hx, hy in HOLES: o.append('<circle cx="%f" cy="%f" r="%f" fill="#fff" stroke="#222"/><circle cx="%f" cy="%f" r="%f" fill="none" stroke="#aaa" stroke-dasharray="4"/>' % (hx * sc, hy * sc, 1.6 * sc, hx * sc, hy * sc, 3.2 * sc))
        if s == 'B':
            for r in ep:
                b = box['EP_' + r]; o.append('<rect x="%f" y="%f" width="%f" height="%f" fill="#fbd3d3" stroke="#e15759" stroke-dasharray="5"/><text x="%f" y="%f" font-size="13" text-anchor="middle" fill="#a33">via nhiệt %s</text>' % (b[0] * sc, b[1] * sc, (b[2] - b[0]) * sc, (b[3] - b[1]) * sc, (b[0] + b[2]) / 2 * sc, (b[1] + b[3]) / 2 * sc + 4, r))
        for r, q in info.items():
            if q[6] != s: continue
            b = box[r]; w, h = b[2] - b[0], b[3] - b[1]; big = w * h > 14
            fs = 15 if big else 10.5; cx, cy = (b[0] + b[2]) / 2 * sc, (b[1] + b[3]) / 2 * sc
            vert = h > w * 1.3
            o.append('<rect x="%f" y="%f" width="%f" height="%f" rx="2" fill="%s" fill-opacity=".8" stroke="#333" stroke-width=".7"/>' % (b[0] * sc, b[1] * sc, w * sc, h * sc, COL[q[7]]))
            o.append('<g transform="translate(%f,%f)%s"><text font-size="%s" text-anchor="middle" y="%f" fill="#fff" font-weight="bold">%s</text>%s</g>' % (cx, cy, ' rotate(-90)' if vert else '', fs, -2 if big else 4, r, '<text font-size="11.5" text-anchor="middle" y="13" fill="#fff">%s</text>' % q[1] if big else ''))
        o.append('</g><text x="446" y="28" font-size="17" text-anchor="middle" font-weight="bold">%s</text><text x="446" y="50" font-size="14" text-anchor="middle">▲ cạnh trước = mũi drone (y = 0)</text>' % ('MẶT F – hướng xuống đất (nhìn từ dưới lên)' if s == 'F' else 'MẶT B – hướng lên khay (vẽ kiểu nhìn xuyên bo, cùng tọa độ với mặt F)'))
        o.append('<text x="446" y="880" font-size="14" text-anchor="middle">bo 36 × 36 mm, lỗ M3 cách 30,5 mm; mỗi ô là courtyard của footprint</text>')
        for i, z in enumerate(k for k in COL if k[0] == s):
            o.append('<rect x="870" y="%d" width="22" height="22" fill="%s"/><text x="900" y="%d" font-size="15">%s. %s</text>' % (80 + 36 * i, COL[z], 97 + 36 * i, z, NAME[z]))
        o.append('</svg>'); open(os.path.join(HERE, 'bo_tri_%s.svg' % s), 'w', encoding='utf-8').write('\n'.join(o))
    m = {p.GetNumber(): (round(p.GetPosition().x / 1e6, 1), round(p.GetPosition().y / 1e6, 1)) for p in fps['U1'].Pads()}
    print('U1 chan', {k: m[k] for k in ('1', '5', '14', '16', '17', '27', '33', '37', '48', '49', '64')})
    m = {p.GetNumber(): (round(p.GetPosition().x / 1e6, 1), round(p.GetPosition().y / 1e6, 1)) for p in fps['U3'].Pads()}
    print('U3 chan', {k: m[k] for k in ('1', '14', '15', '28')})
    pcbnew.SaveBoard(os.path.join(HERE, 'bo_tri_tham_khao.kicad_pcb'), bd)
    print('LOI:', len(err)); print('\n'.join(err))
main()
