import bpy, bmesh, math
from mathutils import Vector, Matrix

R = math.radians
FONT_BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FONT_REG = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'

STATE = {'coll': None}


def s2l(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _fonts.clear()
    STATE['coll'] = bpy.context.scene.collection


def collection(name):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    STATE['coll'] = c
    return c


def mat(name, hexcol, rough=0.5, metal=0.0, coat=0.0, emis=None, emis_str=0.0, spec=0.5):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*s2l(hexcol), 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Specular IOR Level'].default_value = spec
    if coat:
        b.inputs['Coat Weight'].default_value = coat
        b.inputs['Coat Roughness'].default_value = 0.05
    if emis:
        b.inputs['Emission Color'].default_value = (*s2l(emis), 1)
        b.inputs['Emission Strength'].default_value = emis_str
    m.diffuse_color = (*s2l(hexcol), 1)
    return m


def image_mat(name, img, rough=0.45):
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    b = nt.nodes.get('Principled BSDF')
    t = nt.nodes.new('ShaderNodeTexImage')
    t.image = img
    nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = 0.5
    return m


def new_obj(name, bm, material=None, smooth=True, loc=(0, 0, 0), rot=None):
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    if smooth:
        me.shade_smooth()
    if material is not None:
        mats = material if isinstance(material, (list, tuple)) else [material]
        for mm in mats:
            me.materials.append(mm)
    o = bpy.data.objects.new(name, me)
    STATE['coll'].objects.link(o)
    o.location = loc
    if rot:
        o.rotation_euler = rot
    return o


def bevel(o, w, segs=3, angle=30):
    m = o.modifiers.new('Bevel', 'BEVEL')
    m.width = w
    m.segments = segs
    m.limit_method = 'ANGLE'
    m.angle_limit = R(angle)
    m.harden_normals = True
    m.use_clamp_overlap = True
    return m


def M(loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    return (Matrix.Translation(Vector(loc)) @ Matrix.Rotation(rot[2], 4, 'Z') @ Matrix.Rotation(rot[1], 4, 'Y')
            @ Matrix.Rotation(rot[0], 4, 'X') @ Matrix.Diagonal((*scale, 1)))


def bm_box(bm, size, loc=(0, 0, 0), rot=(0, 0, 0)):
    bmesh.ops.create_cube(bm, size=1, matrix=M(loc, rot, size))


def bm_cyl(bm, r, depth, loc=(0, 0, 0), rot=(0, 0, 0), segs=24, r2=None):
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r,
                          radius2=r if r2 is None else r2, depth=depth, matrix=M(loc, rot))


FRONT = (R(90), 0, 0)      # cylinder axis along Y (faces -Y / front)
BACK = (R(90), 0, R(180))


def box(name, size, loc, material, bev=0.002, segs=3, rot=None, angle=30):
    bm = bmesh.new()
    bm_box(bm, size)
    o = new_obj(name, bm, material, loc=loc, rot=rot)
    if bev:
        bevel(o, bev, segs, angle)
    return o


def cyl(name, r, depth, loc, material, rot=FRONT, segs=32, bev=0.0, bsegs=2, r2=None):
    bm = bmesh.new()
    bm_cyl(bm, r, depth, segs=segs, r2=r2)
    o = new_obj(name, bm, material, loc=loc, rot=rot)
    if bev:
        bevel(o, bev, bsegs, 40)
    return o


def loft(name, loops, material, bev=0.0, segs=3, angle=30, loc=(0, 0, 0), caps=(True, True)):
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in L] for L in loops]
    n = len(loops[0])
    for a, b in zip(vs, vs[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    if caps[0]:
        bm.faces.new(vs[0][::-1])
    if caps[1]:
        bm.faces.new(vs[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = new_obj(name, bm, material, loc=loc)
    if bev:
        bevel(o, bev, segs, angle)
    return o


def merged(name, material, fn, loc=(0, 0, 0), smooth=True, bev=0.0, segs=2):
    bm = bmesh.new()
    fn(bm)
    o = new_obj(name, bm, material, loc=loc, smooth=smooth)
    if bev:
        bevel(o, bev, segs, 40)
    return o


_fonts = {}


def text(name, body, size, loc, material, rot=(R(90), 0, 0), extrude=0.0003, align='LEFT', bold=True, valign='CENTER'):
    fp = FONT_BOLD if bold else FONT_REG
    if fp not in _fonts:
        _fonts[fp] = bpy.data.fonts.load(fp)
    cu = bpy.data.curves.new(name + '_c', 'FONT')
    cu.body = body
    cu.font = _fonts[fp]
    cu.size = size
    cu.extrude = extrude
    cu.align_x = align
    cu.align_y = valign
    tmp = bpy.data.objects.new(name + '_tmp', cu)
    STATE['coll'].objects.link(tmp)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp)
    bpy.data.curves.remove(cu)
    me.materials.clear()
    me.materials.append(material)
    o = bpy.data.objects.new(name, me)
    STATE['coll'].objects.link(o)
    o.location = loc
    o.rotation_euler = rot
    return o


def empty(name, loc=(0, 0, 0), rot=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = 0.05
    STATE['coll'].objects.link(e)
    e.location = loc
    e.rotation_euler = rot
    return e


def reparent(child, parent):
    bpy.context.view_layer.update()
    mw = child.matrix_world.copy()
    child.parent = parent
    child.matrix_parent_inverse = Matrix.Identity(4)
    child.matrix_world = mw


def catmull(points, n=12):
    P = [Vector(p) for p in points]
    P = [P[0]] + P + [P[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(P[-2])
    return out


def tube(name, points, radius, material, n=10):
    cu = bpy.data.curves.new(name + '_c', 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = radius
    cu.bevel_resolution = 3
    pts = catmull(points, n)
    sp = cu.splines.new('POLY')
    sp.points.add(len(pts) - 1)
    for p, v in zip(sp.points, pts):
        p.co = (v.x, v.y, v.z, 1)
    cu.use_fill_caps = True
    tmp = bpy.data.objects.new(name + '_tmp', cu)
    STATE['coll'].objects.link(tmp)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp)
    bpy.data.curves.remove(cu)
    me.shade_smooth()
    me.materials.append(material)
    o = bpy.data.objects.new(name, me)
    STATE['coll'].objects.link(o)
    return o


def key(obj, frame, path, value, idx=None):
    if idx is None:
        setattr(obj, path, value)
        obj.keyframe_insert(path, frame=frame)
    else:
        getattr(obj, path)[idx] = value
        obj.keyframe_insert(path, index=idx, frame=frame)


def studio(target=(0, 0, 0.2), dist=1.4, height=0.45, lens=50, set_scene=True):
    sc = bpy.context.scene
    c = STATE['coll']
    STATE['coll'] = sc.collection
    t = Vector(target)
    cam_d = bpy.data.cameras.new('Camera')
    cam_d.lens = lens
    cam = bpy.data.objects.new('Camera', cam_d)
    sc.collection.objects.link(cam)
    cam.location = t + Vector((dist * 0.55, -dist * 0.84, height))
    d = t - cam.location
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.camera = cam
    for nm, loc, energy, size, col in (
            ('Key', (1.2, -1.4, 1.6), 120, 1.2, (1, 0.97, 0.92)),
            ('Fill', (-1.6, -0.8, 0.8), 40, 1.5, (0.9, 0.95, 1.0)),
            ('Rim', (-0.6, 1.6, 1.4), 80, 1.0, (1, 1, 1))):
        ld = bpy.data.lights.new(nm, 'AREA')
        ld.energy = energy
        ld.size = size
        ld.color = col
        lo = bpy.data.objects.new(nm, ld)
        sc.collection.objects.link(lo)
        lo.location = Vector(loc) + t
        lo.rotation_euler = (t - lo.location).to_track_quat('-Z', 'Y').to_euler()
    world = bpy.data.worlds.new('World')
    sc.world = world
    try:
        world.use_nodes = True
    except Exception:
        pass
    bg = world.node_tree.nodes.get('Background')
    if bg:
        bg.inputs[0].default_value = (*s2l('#e8e3d8'), 1)
        bg.inputs[1].default_value = 0.35
    # floor
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=3)
    fl = new_obj('Floor', bm, mat('Floor', '#d9d2c4', 0.8), smooth=False)
    STATE['coll'] = c
    sc.render.resolution_x = 1280
    sc.render.resolution_y = 960
    sc.frame_start, sc.frame_end = 1, 120
    sc.unit_settings.system = 'METRIC'
    try:
        sc.view_settings.view_transform = 'AgX'
    except Exception:
        pass
    return cam
