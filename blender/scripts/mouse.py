from lib import *

# Two-button ball mouse on a pad. Buttons/cable face +Y (away from the user).
A, B, N = 0.0305, 0.056, 3.0
ZR, ZC = 0.0185, 0.0355
Y0 = 0.014           # button split line (y)
PAD = (0.24, 0.20, 0.003)


def kfac(y):
    return 1 - 0.10 * max(0.0, y / B)


def outline(th):
    c, s = math.cos(th), math.sin(th)
    y = B * math.copysign(abs(s) ** (2 / N), s)
    x = A * math.copysign(abs(c) ** (2 / N), c) * kfac(y)
    return x, y


def snorm(x, y):
    return (abs(x / (A * kfac(y))) ** N + abs(y / B) ** N) ** (1 / N)


def ztop(x, y):
    s = min(1.0, snorm(x, y))
    return ZR + (ZC - ZR) * math.sqrt(max(0.0, 1 - s ** 2.4)) * (1 - 0.18 * (y / B))


def build_mouse(animate=True):
    collection('Mouse')
    beige = mat('Beige', '#cdc4aa', 0.55)
    btnm = mat('BeigeBezel', '#d3cbb3', 0.48)
    groove = mat('BeigeShadow', '#9f977f', 0.7)
    dark = mat('Dark', '#151515', 0.7)
    ball = mat('MouseBall', '#3a3a3c', 0.35)
    rubber = mat('Rubber', '#2a2a2a', 0.9)
    padm = mat('MousePad', '#3c4860', 0.95)
    padp = mat('PadPrint', '#9fb1cf', 0.9)
    brand = mat('BrandGrey', '#7a7366', 0.5)

    root = empty('MouseSet')
    # pad
    bm = bmesh.new()
    bm_box(bm, PAD, (0, 0, PAD[2] / 2))
    pad = new_obj('MousePad', bm, padm)
    bevel(pad, 0.0014, 3, 30)
    pt = text('Pad_Logo', 'KAIRO', 0.014, (0.085, -0.082, PAD[2] + 0.0001), padp, rot=(0, 0, 0), align='RIGHT', extrude=0.00005)
    for o in (pad, pt):
        reparent(o, root)

    mouse = empty('Mouse', (0, 0, PAD[2]))
    reparent(mouse, root)
    parts = []
    # body: rings of the superellipse outline
    T = 96
    ths = [i / T * 2 * math.pi for i in range(T)]
    top_s = [0.12, 0.25, 0.38, 0.5, 0.61, 0.71, 0.8, 0.87, 0.925, 0.96, 0.985, 1.0]
    rings = []
    for s in top_s:
        ring = []
        for th in ths:
            ox, oy = outline(th)
            x, y = ox * s, oy * s
            ring.append((x, y, ztop(x, y) if s < 1 else ZR))
        rings.append(ring)
    for s, z in ((1.0, 0.012), (0.995, 0.0055), (0.975, 0.0025), (0.94, 0.0015)):
        rings.append([(outline(th)[0] * s, outline(th)[1] * s, z) for th in ths])
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in r] for r in rings]
    ctop = bm.verts.new((0, 0, ztop(0, 0)))
    cbot = bm.verts.new((0, 0, 0.0015))
    for i in range(T):
        j = (i + 1) % T
        bm.faces.new((ctop, vs[0][i], vs[0][j]))
        bm.faces.new((cbot, vs[-1][j], vs[-1][i]))
    for a, b in zip(vs, vs[1:]):
        for i in range(T):
            j = (i + 1) % T
            bm.faces.new((a[i], b[i], b[j], a[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    body = new_obj('Mouse_Body', bm, beige)
    parts.append(body)

    # buttons: fan from inner corner Q to the outline arc
    th_a = math.pi - math.asin((Y0 / B) ** (N / 2))
    for side, nm in ((-1, 'Mouse_BtnL'), (1, 'Mouse_BtnR')):
        bm = bmesh.new()
        nu, nt = 14, 22
        Q = (side * 0.0009, Y0 + 0.0009)
        grid = []
        for k in range(nt + 1):
            t = k / nt
            th = th_a + (math.pi / 2 - th_a) * t
            cx, cy = outline(th)
            cx = cx if side < 0 else -cx
            row = []
            for i in range(nu + 1):
                u = i / nu
                f = u * 0.975
                x = Q[0] + f * (cx - Q[0])
                y = Q[1] + f * (cy - Q[1])
                row.append(bm.verts.new((x, y, ztop(x, y) + 0.0007)))
            grid.append(row)
        for k in range(nt):
            for i in range(nu):
                if i == 0:
                    bm.faces.new((grid[k][0], grid[k][1], grid[k + 1][1]))
                else:
                    bm.faces.new((grid[k][i], grid[k][i + 1], grid[k + 1][i + 1], grid[k + 1][i]))
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        for f in bm.faces:
            f.normal_update()
            if f.normal.z < 0:
                f.normal_flip()
        b = new_obj(nm, bm, btnm)
        sm = b.modifiers.new('Solidify', 'SOLIDIFY')
        sm.thickness = 0.0024
        sm.offset = -1
        sm.use_even_offset = True
        parts.append(b)
    # grooves along the split lines
    line1 = [(0, Y0 + 0.0002 + (B * 0.985 - Y0) * k / 10, 0) for k in range(11)]
    line1 = [(x, y, ztop(x, y) + 0.0001) for x, y, _ in line1]
    parts.append(tube('Mouse_GrooveMid', line1, 0.0006, dark, n=4))
    xe = A * kfac(Y0) * (1 - (Y0 / B) ** N) ** (1 / N) * 0.99
    line2 = [(-xe + 2 * xe * k / 16, Y0, 0) for k in range(17)]
    line2 = [(x, y, ztop(x, y) + 0.0001) for x, y, _ in line2]
    parts.append(tube('Mouse_GrooveBtn', line2, 0.0006, dark, n=4))
    # brand on the palm
    by = -0.03
    slope = math.atan2(ztop(0, by + 0.002) - ztop(0, by - 0.002), 0.004)
    parts.append(text('Mouse_Brand', 'KAIRO', 0.0058, (0, by, ztop(0, by) + 0.0002), brand, rot=(slope, 0, 0), align='CENTER', extrude=0.0001))
    # underside: ball + retainer + feet
    parts.append(cyl('Mouse_Retainer', 0.0145, 0.0012, (0, -0.006, 0.0012), dark, rot=(0, 0, 0), segs=48))
    parts.append(merged('Mouse_Ball', ball, lambda bm: bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=0.0108, matrix=M((0, -0.006, 0.0108)))))
    parts.append(merged('Mouse_Feet', rubber, lambda bm: [bm_box(bm, (0.008, 0.012, 0.0008), (sx * 0.018, sy * 0.035, 0.0011)) for sx in (-1, 1) for sy in (-1, 1)]))
    # cable strain relief at the nose
    parts.append(merged('Mouse_CableBoot', beige, lambda bm: bm_cyl(bm, 0.0035, 0.012, (0, B + 0.003, 0.012), (R(90), 0, 0), segs=20, r2=0.0028)))
    for o in parts:
        reparent(o, mouse)

    if animate:
        for f, x, y in ((1, 0, 0), (30, 0.05, 0.03), (60, -0.04, 0.04), (90, -0.03, -0.04), (120, 0, 0)):
            key(mouse, f, 'location', x, 0)
            key(mouse, f, 'location', y, 1)
        bl = bpy.data.objects['Mouse_BtnL']
        for f, d in ((40, 0), (43, -0.0012), (47, 0)):
            key(bl, f, 'location', d, 2)
    return root


NOSE = (0, B + 0.009, 0.012 + PAD[2])
