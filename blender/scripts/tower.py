from lib import *

# Tower: front faces -Y. Width X 0.19, height Z 0.43, depth Y 0.44
W, H, D = 0.19, 0.43, 0.44
YF = -0.226  # bezel front face
PORTS = {}


def build_tower(animate=True):
    collection('Tower')
    beige = mat('Beige', '#cdc4aa', 0.55)
    bez = mat('BeigeBezel', '#d3cbb3', 0.48)
    drv = mat('BeigeDrive', '#c7bea5', 0.5)
    groove = mat('BeigeShadow', '#9f977f', 0.7)
    dark = mat('Dark', '#151515', 0.7)
    black = mat('BlackPlastic', '#262626', 0.45)
    metal = mat('Metal', '#b4b6b8', 0.38, metal=0.85)
    zinc = mat('MetalDark', '#7d8084', 0.45, metal=0.8)
    purple = mat('PowerPurple', '#77749f', 0.32, coat=0.4)
    ledg = mat('LED_Green', '#2c4a2e', 0.15, coat=0.8)
    leda = mat('LED_Amber', '#5a4422', 0.15, coat=0.8)
    txt = mat('PrintDark', '#5b554b', 0.6)
    rubber = mat('Rubber', '#2a2a2a', 0.9)
    disc = mat('Disc', '#d7dbe0', 0.12, metal=1.0)
    vga = mat('PortBlue', '#2f4a8a', 0.4)
    kbp = mat('PortPurple', '#6b4c8a', 0.4)

    root = empty('Tower')
    parts = []
    P = parts.append

    # ---- shell + bezel
    P(box('Case_Shell', (W - 0.004, D - 0.02, H - 0.012), (0, 0.012, H / 2 + 0.004), beige, 0.004, 3))
    P(box('Case_Bezel', (W, 0.028, H - 0.004), (0, YF + 0.014, H / 2 + 0.006), bez, 0.009, 4))
    # side panel seam lines (top edge of removable cover)
    for sx in (-1, 1):
        P(box(f'Case_Seam_{sx}', (0.0006, D - 0.06, 0.0012), (sx * (W / 2 - 0.0016), 0.02, H - 0.015), groove, 0))

    yf = YF - 0.0002
    bx = -0.012  # bay column centre
    # ---- 5.25" bays
    def bay(z0, h, w=0.148, x=bx):
        P(box(f'Bay_Recess_{z0:.3f}', (w + 0.003, 0.004, h + 0.003), (x, yf + 0.0015, z0 + h / 2), dark, 0.0005, 1))

    def cover(nm, z0, h, w=0.148, x=bx):
        bay(z0, h, w, x)
        o = box(nm, (w, 0.006, h), (x, yf - 0.0005, z0 + h / 2), bez, 0.0015, 2)
        P(o)
        for k in (0.33, 0.66):
            P(box(nm + f'_rib{k}', (w * 0.9, 0.0008, 0.0009), (x, yf - 0.0036, z0 + h * k), groove, 0))
        return o

    cover('Cover_525_A', 0.368, 0.040)
    cover('Cover_525_B', 0.323, 0.040)

    # ---- CD-ROM drive
    z0, h = 0.276, 0.041
    bay(z0, h)
    P(box('CD_Face', (0.148, 0.006, h), (bx, yf - 0.0005, z0 + h / 2), drv, 0.0012, 2))
    # dark opening behind tray
    P(box('CD_Slot', (0.132, 0.002, 0.0145), (bx, yf - 0.0038, z0 + 0.026), dark, 0.0003, 1))
    tray = box('CD_Tray', (0.130, 0.004, 0.0128), (bx, yf - 0.0058, z0 + 0.026), drv, 0.0008, 2)
    P(tray)
    # tray body (hidden inside when closed)
    tb = box('CD_TrayBody', (0.126, 0.135, 0.004), (bx, yf + 0.064, z0 + 0.0215), black, 0.001, 1)
    tr = cyl('CD_TrayWell', 0.061, 0.0012, (bx, yf + 0.068, z0 + 0.0237), mat('TrayWell', '#333333', 0.6), rot=(0, 0, 0), segs=64)
    dk = merged('CD_Disc', disc, lambda bm: (bm_cyl(bm, 0.06, 0.0012, segs=96),), loc=(bx, yf + 0.068, z0 + 0.0248))
    hub = cyl('CD_DiscHub', 0.0075, 0.0014, (bx, yf + 0.068, z0 + 0.0248), mat('DiscHub', '#e9ecef', 0.5), rot=(0, 0, 0), segs=32)
    for o in (tb, tr, dk, hub):
        P(o)
        reparent(o, tray)
    P(box('CD_Eject', (0.011, 0.004, 0.0045), (bx + 0.056, yf - 0.0068, z0 + 0.010), drv, 0.0008, 2))
    P(cyl('LED_CD', 0.0016, 0.002, (bx + 0.040, yf - 0.0052, z0 + 0.010), leda, segs=16))
    P(cyl('CD_Jack', 0.0022, 0.002, (bx - 0.060, yf - 0.0052, z0 + 0.010), black, segs=16))
    P(cyl('CD_Volume', 0.0035, 0.004, (bx - 0.047, yf - 0.0060, z0 + 0.010), drv, segs=24, bev=0.0006))
    P(text('CD_Label', '24X  CD-ROM', 0.0042, (bx - 0.003, yf - 0.0036, z0 + 0.0088), txt, align='CENTER'))

    # ---- 3.5" floppy
    fx, fw = -0.033, 0.104
    z0, h = 0.236, 0.027
    bay(z0, h, fw, fx)
    P(box('FDD_Face', (fw, 0.006, h), (fx, yf - 0.0005, z0 + h / 2), drv, 0.0012, 2))
    P(box('FDD_Slot', (0.088, 0.003, 0.0038), (fx, yf - 0.0032, z0 + 0.0175), dark, 0.0006, 1))
    P(box('FDD_Shutter', (0.084, 0.002, 0.0026), (fx, yf - 0.0030, z0 + 0.0175), mat('Shutter', '#3a3a3a', 0.5), 0.0003, 1))
    P(box('FDD_Eject', (0.013, 0.004, 0.0048), (fx + 0.036, yf - 0.0065, z0 + 0.0072), drv, 0.0008, 2))
    P(cyl('LED_FDD', 0.0014, 0.002, (fx - 0.040, yf - 0.0052, z0 + 0.0072), ledg, segs=16))
    P(text('FDD_Label', '1.44MB', 0.0034, (fx - 0.004, yf - 0.0036, z0 + 0.0072), txt, align='CENTER'))
    cover('Cover_35', 0.205, 0.026, fw, fx)

    # ---- power / reset / LEDs (right column)
    px = 0.058
    P(cyl('Power_Ring', 0.0145, 0.004, (px, yf + 0.0005, 0.247), groove, segs=48, bev=0.001))
    pb = cyl('PowerButton', 0.0112, 0.007, (px, yf - 0.002, 0.247), purple, segs=48, bev=0.0018, bsegs=3)
    P(pb)
    P(text('Power_Label', 'POWER', 0.0032, (px, yf - 0.0002, 0.229), txt, align='CENTER'))
    P(cyl('LED_Power', 0.0022, 0.003, (px - 0.008, yf - 0.0008, 0.217), ledg, segs=20))
    P(cyl('LED_HDD', 0.0022, 0.003, (px + 0.008, yf - 0.0008, 0.217), leda, segs=20))
    P(cyl('Reset_Ring', 0.0055, 0.003, (px, yf + 0.0005, 0.200), groove, segs=32))
    rb = cyl('ResetButton', 0.0040, 0.005, (px, yf - 0.0012, 0.200), bez, segs=32, bev=0.0008)
    P(rb)
    P(text('Reset_Label', 'RESET', 0.0028, (px, yf - 0.0002, 0.189), txt, align='CENTER'))

    # ---- swoosh groove across lower bezel
    pts = []
    for i in range(13):
        t = i / 12
        x = -W / 2 + 0.006 + t * (W - 0.012)
        z = 0.168 - 0.05 * t + 0.022 * math.sin(t * math.pi)
        pts.append((x, yf + 0.0002, z))
    P(tube('Bezel_Swoosh', pts, 0.0011, groove, n=6))

    # ---- grille holes
    def grille(bm):
        for i in range(14):
            for j in range(6):
                bm_cyl(bm, 0.00165, 0.003, (-0.068 + i * 0.0075 + (j % 2) * 0.00375, yf + 0.0008, 0.030 + j * 0.0068), FRONT, segs=10)
    P(merged('Bezel_Grille', dark, grille))
    P(text('Brand_Tower', 'KAIRO', 0.0095, (0.046, yf - 0.0002, 0.086), mat('BrandGrey', '#7a7366', 0.5), align='CENTER'))
    P(text('Model_Tower', 'PRO 233', 0.0042, (0.046, yf - 0.0002, 0.074), txt, align='CENTER', bold=False))

    # ---- side vents (both panels)
    def side_vents(bm):
        for sx in (-1, 1):
            for i in range(-5, 6):
                for j in range(-5, 6):
                    yy, zz = i * 0.0072 + (j % 2) * 0.0036, j * 0.0064
                    if yy * yy + zz * zz < 0.036 ** 2:
                        bm_cyl(bm, 0.0018, 0.003, (sx * (W / 2 - 0.0008), -0.07 + yy, 0.17 + zz), (0, R(90), 0), segs=8)
    P(merged('Side_Vents', dark, side_vents))

    # ---- feet
    def feet(bm):
        for sx in (-1, 1):
            for sy in (-1, 1):
                bm_box(bm, (0.028, 0.04, 0.008), (sx * 0.068, sy * 0.17 + 0.01, 0.004))
    P(merged('Feet', rubber, feet, bev=0.002))

    # ---- back panel
    yb = 0.222
    P(box('Back_Plate', (W - 0.012, 0.002, H - 0.03), (0, yb, H / 2 + 0.006), zinc, 0.001, 1))
    # PSU
    P(box('PSU_Plate', (0.15, 0.003, 0.088), (0.0, yb + 0.0015, 0.368), metal, 0.001, 1))
    P(cyl('PSU_FanHole', 0.036, 0.002, (0.03, yb + 0.002, 0.368), dark, rot=BACK, segs=48))

    # torus-like grill with tubes
    def grill(bm):
        for r in (0.012, 0.020, 0.028, 0.035):
            res = bmesh.ops.create_cone(bm, cap_ends=False, segments=48, radius1=r, radius2=r, depth=0.0016,
                                        matrix=M((0.03, yb + 0.0045, 0.368), BACK))
        for a in (0, 90):
            bm_box(bm, (0.072, 0.0014, 0.0014), (0.03, yb + 0.0045, 0.368), (0, R(a), 0))
    P(merged('PSU_Grill', metal, grill, smooth=False))
    P(box('PSU_Socket', (0.026, 0.006, 0.020), (-0.045, yb + 0.003, 0.385), black, 0.0015, 2))
    P(box('PSU_SocketPins', (0.018, 0.002, 0.012), (-0.045, yb + 0.0062, 0.385), dark, 0.001, 1))
    P(box('PSU_Switch', (0.010, 0.004, 0.006), (-0.045, yb + 0.002, 0.355), mat('Red', '#a33a2c', 0.4), 0.0008, 1))
    # IO panel
    P(box('IO_Plate', (0.12, 0.002, 0.040), (-0.010, yb + 0.0015, 0.272), metal, 0.0006, 1))
    kb_port = (-0.055, yb + 0.003, 0.276)
    PORTS['kbd'] = kb_port
    P(cyl('Port_KB', 0.0055, 0.004, kb_port, kbp, rot=BACK, segs=24))
    P(cyl('Port_KB_hole', 0.0032, 0.0045, kb_port, dark, rot=BACK, segs=20))
    for i, (x, w) in enumerate(((-0.030, 0.020), (0.000, 0.020), (0.035, 0.042))):
        P(box(f'Port_DB_{i}', (w, 0.004, 0.0095), (x, yb + 0.0025, 0.276), mat('PortShell', '#8e9196', 0.35, metal=0.9), 0.0012, 2))
        P(box(f'Port_DB_{i}_in', (w - 0.004, 0.0045, 0.006), (x, yb + 0.0026, 0.276), black, 0.001, 1))
    # expansion slots
    for i in range(7):
        x = -0.058 + i * 0.0165
        P(box(f'Slot_{i}', (0.0125, 0.002, 0.105), (x, yb + 0.0018, 0.150), metal, 0.0005, 1))
    vga_port = (-0.058 + 2 * 0.0165, yb + 0.0035, 0.175)
    PORTS['vga'] = vga_port
    P(box('Port_VGA', (0.0085, 0.005, 0.026), vga_port, vga, 0.0012, 2))
    for k, c in enumerate(('#3d8a4a', '#d06a8a', '#4a7ac8')):
        P(cyl(f'Port_Audio_{k}', 0.0026, 0.004, (-0.058 + 4 * 0.0165, yb + 0.003, 0.120 + k * 0.012), mat('Jack' + c, c, 0.4), rot=BACK, segs=16))
    # rear vents
    def rear_vents(bm):
        for i in range(10):
            bm_box(bm, (0.0045, 0.003, 0.024), (0.064 + (i % 2) * 0.012, yb + 0.001, 0.06 + (i // 2) * 0.03))
    P(merged('Rear_Vents', dark, rear_vents, bev=0.0008))
    # screws
    def screws(bm):
        for x in (-0.085, 0.085):
            for z in (0.03, 0.22, 0.415):
                bm_cyl(bm, 0.003, 0.003, (x, yb + 0.003, z), BACK, segs=16)
    P(merged('Screws', metal, screws, bev=0.0006))

    for o in parts:
        if o.parent is None:
            reparent(o, root)

    if animate:
        rest_pb = pb.location.y
        for f, d in ((1, 0), (6, 0.003), (12, 0)):
            key(pb, f, 'location', rest_pb + d, 1)
        rest_t = tray.location.y
        for f, d in ((20, 0), (50, -0.118), (90, -0.118), (120, 0)):
            key(tray, f, 'location', rest_t + d, 1)
    return root


if __name__ == '__main__':
    reset()
    build_tower()
