from lib import *
import os
from PIL import Image, ImageDraw, ImageFont

U = 0.01905
KW, KD = 0.462, 0.172
ZF, ZB = 0.021, 0.035          # case top height front/back
SLOPE = math.atan2(ZB - ZF, KD)

LEG = {
    'Escape': 'Esc', 'PrintScreen': 'Print\nScreen', 'ScrollLock': 'Scroll\nLock', 'Pause': 'Pause',
    'Backquote': '~\n`', 'Digit1': '!\n1', 'Digit2': '@\n2', 'Digit3': '#\n3', 'Digit4': '$\n4', 'Digit5': '%\n5',
    'Digit6': '^\n6', 'Digit7': '&\n7', 'Digit8': '*\n8', 'Digit9': '(\n9', 'Digit0': ')\n0', 'Minus': '_\n-',
    'Equal': '+\n=', 'Backspace': '← Backspace', 'Insert': 'Insert', 'Home': 'Home', 'PageUp': 'Page\nUp',
    'NumLock': 'Num\nLock', 'NumpadDivide': '/', 'NumpadMultiply': '*', 'NumpadSubtract': '−',
    'Tab': 'Tab ⇆', 'BracketLeft': '{\n[', 'BracketRight': '}\n]', 'Backslash': '|\n\\', 'Delete': 'Delete',
    'End': 'End', 'PageDown': 'Page\nDown', 'Numpad7': '7\nHome', 'Numpad8': '8\n↑', 'Numpad9': '9\nPgUp',
    'NumpadAdd': '+', 'CapsLock': 'Caps Lock', 'Semicolon': ':\n;', 'Quote': '"\n\'', 'Enter': 'Enter ↵',
    'Numpad4': '4\n←', 'Numpad5': '5', 'Numpad6': '6\n→', 'ShiftLeft': '⇧ Shift', 'Comma': '<\n,',
    'Period': '>\n.', 'Slash': '?\n/', 'ShiftRight': '⇧ Shift', 'ArrowUp': '↑', 'Numpad1': '1\nEnd',
    'Numpad2': '2\n↓', 'Numpad3': '3\nPgDn', 'NumpadEnter': 'Enter', 'ControlLeft': 'Ctrl', 'AltLeft': 'Alt',
    'Space': '', 'AltRight': 'Alt', 'ControlRight': 'Ctrl', 'ArrowLeft': '←', 'ArrowDown': '↓',
    'ArrowRight': '→', 'Numpad0': '0\nIns', 'NumpadDecimal': '.\nDel',
}


def layout():
    K = []

    def row(y, x, items):
        for it in items:
            code, w, h = (it + (1, 1))[:3] if isinstance(it, tuple) else (it, 1, 1)
            if code is not None:
                K.append((code, x, y, w, h))
            x += w

    row(0, 0, ['Escape', (None, 1)] + [f'F{i}' for i in range(1, 5)] + [(None, .5)] + [f'F{i}' for i in range(5, 9)]
        + [(None, .5)] + [f'F{i}' for i in range(9, 13)] + [(None, .25), 'PrintScreen', 'ScrollLock', 'Pause'])
    row(1.5, 0, ['Backquote'] + [f'Digit{i}' for i in '1234567890'] + ['Minus', 'Equal', ('Backspace', 2), (None, .25),
        'Insert', 'Home', 'PageUp', (None, .25), 'NumLock', 'NumpadDivide', 'NumpadMultiply', 'NumpadSubtract'])
    row(2.5, 0, [('Tab', 1.5)] + [f'Key{c}' for c in 'QWERTYUIOP'] + ['BracketLeft', 'BracketRight', ('Backslash', 1.5),
        (None, .25), 'Delete', 'End', 'PageDown', (None, .25), 'Numpad7', 'Numpad8', 'Numpad9', ('NumpadAdd', 1, 2)])
    row(3.5, 0, [('CapsLock', 1.75)] + [f'Key{c}' for c in 'ASDFGHJKL'] + ['Semicolon', 'Quote', ('Enter', 2.25),
        (None, 3.5), 'Numpad4', 'Numpad5', 'Numpad6'])
    row(4.5, 0, [('ShiftLeft', 2.25)] + [f'Key{c}' for c in 'ZXCVBNM'] + ['Comma', 'Period', 'Slash', ('ShiftRight', 2.75),
        (None, 1.25), 'ArrowUp', (None, 1.25), 'Numpad1', 'Numpad2', 'Numpad3', ('NumpadEnter', 1, 2)])
    row(5.5, 0, [('ControlLeft', 1.5), (None, 1), ('AltLeft', 1.5), ('Space', 7), ('AltRight', 1.5), (None, 1),
        ('ControlRight', 1.5), (None, .25), 'ArrowLeft', 'ArrowDown', 'ArrowRight', (None, .25), ('Numpad0', 2), 'NumpadDecimal'])
    return K


def legend(code):
    if code in LEG:
        return LEG[code]
    if code.startswith('Key'):
        return code[3:]
    return code


GAP = 0.0011
INS_X, INS_F, INS_B = 0.0023, 0.0030, 0.0016
KH = 0.0098
PPM = 7200  # atlas pixels per metre of key top


def top_dims(w, h):
    bw, bd = w * U - GAP, h * U - GAP
    return bw - 2 * INS_X, bd - INS_F - INS_B


def make_atlas(K, path):
    cells = {}
    pad = 6
    AW = 2048
    x = y = 0
    rowh = 0
    for code, _, _, w, h in sorted(K, key=lambda k: -k[4]):
        tw, td = top_dims(w, h)
        cw, ch = int(tw * PPM), int(td * PPM)
        if x + cw + pad > AW:
            x, y, rowh = 0, y + rowh + pad, 0
        cells[code] = (x + pad // 2, y + pad // 2, cw, ch)
        x += cw + pad
        rowh = max(rowh, ch)
    side = (AW - 64, y + rowh + pad, 48, 48)
    AH = 1
    while AH < side[1] + side[3] + 8:
        AH *= 2
    img = Image.new('RGB', (AW, AH), (206, 199, 180))
    d = ImageDraw.Draw(img)
    ink = (28, 26, 24)
    f_big = ImageFont.truetype(FONT_BOLD, 36)
    f_mid = ImageFont.truetype(FONT_BOLD, 28)
    f_sm = ImageFont.truetype(FONT_BOLD, 18)
    f_arrow = ImageFont.truetype(FONT_BOLD, 42)
    for code, (cx, cy, cw, ch) in cells.items():
        # key top: soft dish gradient
        for k in range(ch):
            t = k / max(1, ch - 1)
            c = 219 - int(8 * abs(t - 0.45) ** 1.5 * 2) - int(5 * t)
            d.line([(cx, cy + k), (cx + cw, cy + k)], fill=(c, c - 5, c - 18))
        lg = legend(code)
        m = 9
        if not lg:
            continue
        if lg in ('↑', '↓', '←', '→'):
            d.text((cx + cw / 2, cy + ch / 2), lg, font=f_arrow, fill=ink, anchor='mm')
        elif '\n' in lg:
            a, b = lg.split('\n')
            if len(a) == 1 and len(b) == 1:
                d.text((cx + m, cy + m - 2), a, font=f_mid, fill=ink)
                d.text((cx + m, cy + ch - m - 30), b, font=f_mid, fill=ink)
            elif len(a) == 1:
                d.text((cx + m, cy + m - 2), a, font=f_big, fill=ink)
                d.text((cx + m, cy + ch - m - 20), b, font=f_sm, fill=ink)
            else:
                d.text((cx + m, cy + m), a, font=f_sm, fill=ink)
                d.text((cx + m, cy + m + 22), b, font=f_sm, fill=ink)
        elif len(lg) == 1:
            d.text((cx + m, cy + m - 2), lg, font=f_big, fill=ink)
        else:
            d.text((cx + m, cy + m), lg, font=f_sm if len(lg) > 3 else f_mid, fill=ink)
    sx, sy, sw, sh = side
    d.rectangle([sx, sy, sx + sw, sy + sh], fill=(198, 190, 170))
    img.save(path)
    return cells, side, (AW, AH)


def keycap(name, w, h, cell, side, size, material):
    AW, AH = size
    bw, bd = w * U - GAP, h * U - GAP
    tw, td = top_dims(w, h)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new('UVMap')
    b = [(-bw / 2, -bd / 2, 0), (bw / 2, -bd / 2, 0), (bw / 2, bd / 2, 0), (-bw / 2, bd / 2, 0)]
    ty = (INS_F - INS_B) / 2
    t = [(-tw / 2, -td / 2 + ty, KH), (tw / 2, -td / 2 + ty, KH - 0.0002), (tw / 2, td / 2 + ty, KH + 0.0004), (-tw / 2, td / 2 + ty, KH + 0.0006)]
    t[1] = (t[1][0], t[1][1], KH)
    t[2] = (t[2][0], t[2][1], KH + 0.0005)
    t[3] = (t[3][0], t[3][1], KH + 0.0005)
    bv = [bm.verts.new(p) for p in b]
    tv = [bm.verts.new(p) for p in t]
    cx, cy, cw, ch = cell
    u0, u1 = cx / AW, (cx + cw) / AW
    v1, v0 = 1 - cy / AH, 1 - (cy + ch) / AH
    top = bm.faces.new(tv)
    for lp, (u, v) in zip(top.loops, ((u0, v0), (u1, v0), (u1, v1), (u0, v1))):
        lp[uv].uv = (u, v)
    su, sv = (side[0] + side[2] / 2) / AW, 1 - (side[1] + side[3] / 2) / AH
    for i in range(4):
        j = (i + 1) % 4
        f = bm.faces.new((bv[i], bv[j], tv[j], tv[i]))
        for lp in f.loops:
            lp[uv].uv = (su, sv)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = new_obj(name, bm, material)
    bevel(o, 0.0009, 2, 35)
    return o


def build_keyboard(animate=True, atlas_dir='/home/claude/work/build'):
    collection('Keyboard')
    os.makedirs(atlas_dir, exist_ok=True)
    beige = mat('Beige', '#cdc4aa', 0.55)
    groove = mat('BeigeShadow', '#9f977f', 0.7)
    dark = mat('Dark', '#151515', 0.7)
    smoke = mat('SmokeWindow', '#2a2622', 0.2, coat=0.6)
    ledg = mat('LED_Green', '#2c4a2e', 0.15, coat=0.8)
    txt = mat('PrintDark', '#5b554b', 0.6)
    brand = mat('BrandGrey', '#7a7366', 0.5)
    rubber = mat('Rubber', '#2a2a2a', 0.9)

    root = empty('Keyboard')
    parts = []
    hx, hy = KW / 2, KD / 2
    # case
    bot = [(-hx, -hy, 0.004), (hx, -hy, 0.004), (hx, hy, 0.004), (-hx, hy, 0.004)]
    top = [(-hx, -hy, ZF), (hx, -hy, ZF), (hx, hy, ZB), (-hx, hy, ZB)]
    parts.append(loft('KB_Case', [bot, top], beige, 0.0065, 4, 25))
    parts.append(loft('KB_Bottom', [[(-hx + .004, -hy + .004, 0.0045), (hx - .004, -hy + .004, 0.0045), (hx - .004, hy - .004, 0.0045), (-hx + .004, hy - .004, 0.0045)],
                                    [(-hx + .006, -hy + .006, 0.002), (hx - .006, -hy + .006, 0.002), (hx - .006, hy - .006, 0.002), (-hx + .006, hy - .006, 0.002)]], mat('BeigeDark', '#b9b097', 0.6), 0.002, 2))

    zmid = (ZF + ZB) / 2
    plate = empty('KeyPlate', (0, 0, zmid), (SLOPE, 0, 0))
    reparent(plate, root)
    # rim around key field (plate local coords)
    K = layout()
    fw, fd = 22.5 * U, 6.5 * U
    ox, oy = -fw / 2 - 0.001, fd / 2 - 0.006   # top-left of field in plate space
    rim = []
    m = 0.0035
    rim.append(box('KB_Well', (fw + 2 * m, fd + 2 * m, 0.003), (ox + fw / 2, oy - fd / 2, -0.0005), mat('BeigeWell', '#bdb398', 0.65), 0.0008, 1))
    for nm, sz, lc in (('N', (fw + 4 * m, 0.003, 0.004), (0, fd / 2 + m + 0.0015, 0)),
                       ('S', (fw + 4 * m, 0.003, 0.004), (0, -fd / 2 - m - 0.0015, 0)),
                       ('W', (0.003, fd + 2 * m, 0.004), (-fw / 2 - m - 0.0015, 0, 0)),
                       ('E', (0.003, fd + 2 * m, 0.004), (fw / 2 + m + 0.0015, 0, 0))):
        rim.append(box('KB_Rim_' + nm, sz, (ox + fw / 2 + lc[0], oy - fd / 2 + lc[1], 0.0012), beige, 0.0012, 2))
    for o in rim:
        o.parent = plate

    cells, side, size = make_atlas(K, os.path.join(atlas_dir, 'keycaps.png'))
    img = bpy.data.images.load(os.path.join(atlas_dir, 'keycaps.png'))
    img.pack()
    img.name = 'keycaps.png'
    kmat = image_mat('Keycaps', img, 0.5)
    keys = []
    for code, x, y, w, h in K:
        k = keycap('Key_' + code, w, h, cells[code], side, size, kmat)
        k.parent = plate
        k.location = (ox + (x + w / 2) * U, oy - (y + h / 2) * U, 0.0012)
        keys.append(k)

    # LED window above numpad (F-row gap) + brand
    lx = ox + 20.5 * U
    ly = oy - 0.5 * U
    w_ = box('KB_LEDPanel', (4 * U - 0.002, U - 0.003, 0.002), (lx, ly, 0.0005), mat('BeigeWell', '#bdb398', 0.65), 0.0005, 1)
    w_.parent = plate
    for i, (nm, lab) in enumerate((('LED_Num', 'Num'), ('LED_Caps', 'Caps'), ('LED_Scroll', 'Scroll'))):
        xx = lx - 1.2 * U + i * 1.2 * U
        led = cyl(nm, 0.0016, 0.002, (xx, ly + 0.003, 0.0016), ledg, rot=(0, 0, 0), segs=16)
        led.parent = plate
        t = text(nm + '_Label', lab, 0.0026, (xx, ly - 0.0035, 0.00155), txt, rot=(0, 0, 0), align='CENTER', bold=False)
        t.parent = plate
    t = text('Brand_Keyboard', 'KAIRO', 0.0085, (ox + 0.004, oy + 0.0105, 0.0012), brand, rot=(0, 0, 0), align='LEFT')
    t.parent = plate

    # cable boot at back
    parts.append(box('KB_CableBoot', (0.016, 0.014, 0.010), (0.06, hy + 0.004, 0.016), mat('Cable', '#c9c1a9', 0.6), 0.003, 3))
    # feet: front pads + flip-out rear feet (movable)
    def pads(bm):
        for sx in (-1, 1):
            bm_box(bm, (0.03, 0.008, 0.003), (sx * 0.19, -hy + 0.012, 0.0015))
    parts.append(merged('KB_Pads', rubber, pads, bev=0.001))
    feet = []
    for sx in (-1, 1):
        hinge = empty(f'KB_FootHinge_{"L" if sx < 0 else "R"}', (sx * 0.19, hy - 0.012, 0.0035))
        ft = box(f'KB_Foot_{"L" if sx < 0 else "R"}', (0.036, 0.028, 0.004), (sx * 0.19, hy - 0.026, 0.002), mat('BeigeDark', '#b9b097', 0.6), 0.0012, 2)
        reparent(ft, hinge)
        parts.append(hinge)
        feet.append(hinge)
    for o in parts:
        if o.parent is None:
            reparent(o, root)

    if animate:
        seq = ['KeyK', 'KeyA', 'KeyI', 'KeyR', 'KeyO', 'Space', 'Enter']
        for i, c in enumerate(seq):
            o = bpy.data.objects['Key_' + c]
            f0 = 10 + i * 10
            for f, d in ((f0, 0), (f0 + 3, -0.0035), (f0 + 7, 0)):
                key(o, f, 'location', 0.0012 + d, 2)
        for h in feet:
            for f, v in ((80, 0), (95, R(80)), (110, R(80)), (120, 0)):
                key(h, f, 'rotation_euler', v, 0)
    return root
