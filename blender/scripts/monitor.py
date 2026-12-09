from lib import *

# CRT monitor: front faces -Y. Bezel 0.40 x 0.36, head on swivel/tilt base.
YF = -0.20


def rect(x, z0, z1, y):
    return [(-x, y, z0), (x, y, z0), (x, y, z1), (-x, y, z1)]


def build_monitor(animate=True):
    collection('Monitor')
    beige = mat('Beige', '#cdc4aa', 0.55)
    bez = mat('BeigeBezel', '#d3cbb3', 0.48)
    groove = mat('BeigeShadow', '#9f977f', 0.7)
    dark = mat('Dark', '#151515', 0.7)
    glass = mat('ScreenGlass', '#202624', 0.08, coat=1.0, spec=0.8)
    ledg = mat('LED_Green', '#2c4a2e', 0.15, coat=0.8)
    txt = mat('PrintDark', '#5b554b', 0.6)
    brand = mat('BrandGrey', '#7a7366', 0.5)
    black = mat('BlackPlastic', '#262626', 0.45)
    rubber = mat('Rubber', '#2a2a2a', 0.9)

    root = empty('Monitor')
    # ---------- base (static)
    base = []
    base.append(merged('Mon_BaseFoot', beige, lambda bm: bm_cyl(bm, 0.118, 0.016, (0, 0, 0.008), segs=72, r2=0.112), bev=0.006, segs=4))
    base[-1].scale = (1.0, 0.92, 1.0)
    base.append(merged('Mon_BaseSwivel', beige, lambda bm: bm_cyl(bm, 0.082, 0.026, (0, 0, 0.029), segs=64, r2=0.070), bev=0.005, segs=4))
    base.append(merged('Mon_BaseRing', groove, lambda bm: bm_cyl(bm, 0.0835, 0.0012, (0, 0, 0.0165), segs=64)))
    base.append(merged('Mon_BaseFeet', rubber, lambda bm: [bm_cyl(bm, 0.008, 0.002, (math.cos(a) * 0.09, math.sin(a) * 0.08, 0.001), segs=16) for a in (R(45), R(135), R(225), R(315))]))
    for o in base:
        reparent(o, root)

    # ---------- head (swivel + tilt about pivot)
    head = empty('MonitorHead', (0, 0.0, 0.048))
    reparent(head, root)
    H = []
    # neck / cradle
    H.append(box('Mon_Neck', (0.15, 0.15, 0.034), (0, 0.01, 0.062), beige, 0.010, 4))
    # bezel frame (hand built)
    zc = 0.282
    oF = rect(0.200, 0.078, 0.436, YF)
    oB = rect(0.200, 0.078, 0.436, YF + 0.05)
    iF = rect(0.164, zc - 0.131, zc + 0.131, YF)
    iB = rect(0.150, zc - 0.1125, zc + 0.1125, YF + 0.022)
    bm = bmesh.new()
    V = lambda L: [bm.verts.new(p) for p in L]
    of, ob, inf, ib = V(oF), V(oB), V(iF), V(iB)
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((of[i], of[j], inf[j], inf[i]))
        bm.faces.new((of[i], ob[i], ob[j], of[j]))
        bm.faces.new((inf[i], inf[j], ib[j], ib[i]))
    bm.faces.new(ob[::-1])
    bm.faces.new(ib)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bz = new_obj('Mon_Bezel', bm, bez)
    bevel(bz, 0.007, 4, 30)
    H.append(bz)
    # thin dark gasket around the glass
    H.append(loft('Mon_Gasket', [rect(0.1515, zc - 0.114, zc + 0.114, YF + 0.0235), rect(0.1515, zc - 0.114, zc + 0.114, YF + 0.026)], dark))
    # curved CRT glass (UV mapped 0..1 for the screen texture)
    nx, nz = 40, 30
    gw, gh = 0.150, 0.1125
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new('UVMap')
    grid = []
    for j in range(nz + 1):
        row = []
        for i in range(nx + 1):
            u, v = i / nx, j / nz
            x, z = (u * 2 - 1) * gw, (v * 2 - 1) * gh
            bulge = 0.011 * (1 - (u * 2 - 1) ** 2 * 0.85) * (1 - (v * 2 - 1) ** 2 * 0.85) - 0.0016
            row.append((bm.verts.new((x, YF + 0.0215 - bulge, zc + z)), (u, v)))
        grid.append(row)
    for j in range(nz):
        for i in range(nx):
            q = [grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]]
            f = bm.faces.new([a[0] for a in q])
            for lp, a in zip(f.loops, q):
                lp[uv].uv = a[1]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        if f.normal.y > 0:
            f.normal_flip()
    scr = new_obj('Screen', bm, glass)
    H.append(scr)
    # housing / bell
    loops = [rect(0.196, 0.080, 0.434, YF + 0.049), rect(0.196, 0.082, 0.432, -0.095),
             rect(0.128, 0.140, 0.372, 0.215), rect(0.112, 0.158, 0.352, 0.236)]
    hs = loft('Mon_Housing', loops, beige, 0.012, 4, 20)
    H.append(hs)
    # parting line between bezel and housing
    H.append(loft('Mon_Parting', [rect(0.1975, 0.0795, 0.4345, YF + 0.050), rect(0.1975, 0.0795, 0.4345, YF + 0.052)], groove, caps=(False, False)))
    # top vents on sloped surface
    ang = math.atan2(0.372 - 0.432, 0.215 + 0.095)

    def vents(bm):
        for side in (-1, 1):
            for k in range(11):
                y = -0.03 + k * 0.0115
                z = 0.432 + (0.372 - 0.432) * (y + 0.095) / 0.31
                xw = 0.065
                bm_box(bm, (xw, 0.0042, 0.004), (side * 0.072, y, z - 0.0006), (ang, 0, 0))
    H.append(merged('Mon_TopVents', dark, vents, bev=0.0012))

    def side_vents(bm):
        for side in (-1, 1):
            for k in range(8):
                y = 0.02 + k * 0.014
                t = (y + 0.095) / 0.31
                x = 0.196 + (0.128 - 0.196) * t
                ay = math.atan2(0.128 - 0.196, 0.31)
                bm_box(bm, (0.003, 0.0045, 0.07), (side * x, y, 0.27), (0, 0, side * -ay))
    H.append(merged('Mon_SideVents', dark, side_vents, bev=0.001))
    # rear: label plate + cable socket
    H.append(box('Mon_RearLabel', (0.09, 0.001, 0.05), (0.03, 0.2365, 0.27), mat('Label', '#e8e6df', 0.7), 0))
    H.append(text('Mon_RearText', 'KAIRO  KM-1500\nINPUT 100-240V~\nMADE FOR DESK USE', 0.005, (0.03, 0.2372, 0.27), txt, rot=(R(90), 0, R(180)), align='CENTER', bold=False))
    H.append(box('Mon_CableBoot', (0.03, 0.03, 0.022), (-0.04, 0.236, 0.175), black, 0.005, 3))

    # chin controls
    cz = 0.112
    btns = []

    def chin_btn(name, x, r=0.0042):
        H.append(cyl(name + '_ring', r + 0.0012, 0.002, (x, YF - 0.0002, cz), groove, segs=24))
        b = cyl(name, r, 0.004, (x, YF - 0.0016, cz), bez, segs=24, bev=0.0008)
        H.append(b)
        btns.append(b)
        return b
    for i in range(8):
        chin_btn(f'Mon_Btn_{i + 1}', -0.049 + i * 0.014)
    H.append(text('Mon_BtnIcons', '◄   ►   ▲   ▼   ◐   ◑   ▣   ◆', 0.0032, (0.0, YF - 0.0002, cz - 0.0105), txt, align='CENTER', bold=False))
    H.append(box('Mon_PowerWell', (0.022, 0.003, 0.012), (0.152, YF - 0.0002, cz), groove, 0.002, 2))
    pw = box('Mon_Power', (0.019, 0.006, 0.0095), (0.152, YF - 0.0022, cz), bez, 0.0018, 3)
    H.append(pw)
    H.append(text('Mon_PowerIcon', 'I/O', 0.0042, (0.152, YF - 0.0053, cz), txt, align='CENTER', bold=False))
    H.append(cyl('LED_Monitor', 0.0021, 0.003, (0.172, YF - 0.0008, cz), ledg, segs=20))
    H.append(text('Brand_Monitor', 'KAIRO', 0.012, (-0.150, YF - 0.0002, cz + 0.001), brand, align='CENTER'))
    H.append(text('Model_Monitor', '15" SVGA', 0.0045, (-0.150, YF - 0.0002, cz - 0.011), txt, align='CENTER', bold=False))

    for o in H:
        reparent(o, head)

    if animate:
        for f, v in ((1, 0), (30, R(25)), (60, R(-25)), (90, 0)):
            key(head, f, 'rotation_euler', v, 2)
        for f, v in ((90, 0), (105, R(-8)), (120, 0)):
            key(head, f, 'rotation_euler', v, 0)
        for f, d in ((1, 0), (5, 0.003), (10, 0)):
            key(pw, f, 'location', pw.location.y + d, 1)
    return root
