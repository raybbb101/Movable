import sys, os, json
sys.path.insert(0, '/home/claude/work')
from lib import *
from tower import build_tower, PORTS
from monitor import build_monitor
from keyboard import build_keyboard
from mouse import build_mouse, NOSE

OUT = '/mnt/project-files/retro-pc/blender'
WEB = '/home/claude/work/web'
os.makedirs(OUT, exist_ok=True)
os.makedirs(WEB, exist_ok=True)

POS = {'Tower': (-0.34, 0.03, 0), 'Monitor': (0.07, 0.03, 0), 'Keyboard': (0.07, -0.39, 0), 'Mouse': (0.45, -0.36, 0)}


def finish_scene(target, dist, h):
    studio(target, dist, h)
    sc = bpy.context.scene
    sc.view_settings.exposure = -0.8
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = 64


def save(name):
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, name), compress=True)


# individual files
for nm, fn, tgt, dist, h in (('tower', build_tower, (0, 0, 0.22), 1.5, 0.35),
                             ('monitor', build_monitor, (0, 0, 0.22), 1.6, 0.35),
                             ('keyboard', build_keyboard, (0, 0, 0.02), 0.9, 0.45),
                             ('mouse', build_mouse, (0, 0, 0.015), 0.45, 0.25)):
    reset()
    fn(True)
    finish_scene(tgt, dist, h)
    save(f'retro_pc_{nm}.blend')
    print('saved', nm)

# full set
reset()
roots = {'Tower': build_tower(True), 'Monitor': build_monitor(True), 'Keyboard': build_keyboard(True), 'Mouse': build_mouse(True)}
for k, r in roots.items():
    r.location = POS[k]
bpy.context.view_layer.update()

collection('Cables')
cable = mat('Cable', '#c9c1a9', 0.6)
black = mat('BlackPlastic', '#262626', 0.45)
T, Mo, Kb = Vector(POS['Tower']), Vector(POS['Monitor']), Vector(POS['Keyboard'])
kport = T + Vector(PORTS['kbd'])
vport = T + Vector(PORTS['vga'])
kb_exit = Kb + Vector((0.06, 0.086 + 0.011, 0.016))
pts = [kb_exit, kb_exit + Vector((0, 0.02, -0.01)), kb_exit + Vector((-0.01, 0.06, -0.0125)),
       Vector((-0.08, -0.22, 0.003)), Vector((-0.19, -0.12, 0.003)), Vector((-0.20, 0.12, 0.003)),
       Vector((-0.22, 0.30, 0.003)), Vector((kport.x + 0.02, kport.y + 0.10, 0.04)),
       Vector((kport.x, kport.y + 0.05, kport.z - 0.02)), kport + Vector((0, 0.022, 0))]
tube('Cable_Keyboard', pts, 0.0024, cable)
b = box('Plug_Keyboard', (0.014, 0.022, 0.014), kport + Vector((0, 0.013, 0)), black, 0.003, 2)
mon_exit = Mo + Vector((-0.04, 0.236 + 0.03 + 0.015, 0.175 + 0.048))
pts = [mon_exit - Vector((0, 0.012, 0)), mon_exit + Vector((0, 0.03, -0.02)), mon_exit + Vector((-0.02, 0.07, -0.12)),
       Vector((Mo.x - 0.12, 0.33, 0.004)), Vector((-0.20, 0.36, 0.004)), Vector((vport.x + 0.03, vport.y + 0.12, 0.03)),
       Vector((vport.x, vport.y + 0.05, vport.z - 0.01)), vport + Vector((0, 0.03, 0))]
tube('Cable_Monitor', pts, 0.0034, black)
box('Plug_VGA', (0.018, 0.03, 0.040), vport + Vector((0, 0.017, 0)), black, 0.004, 3)
pw_cable = [T + Vector((-0.045, 0.228, 0.385)), T + Vector((-0.045, 0.30, 0.36)), T + Vector((-0.05, 0.40, 0.05)), T + Vector((-0.06, 0.55, 0.004))]
box('Plug_Power', (0.024, 0.03, 0.018), T + Vector((-0.045, 0.235, 0.385)), black, 0.003, 2)
tube('Cable_Power', pw_cable, 0.0038, black)
Ms = Vector(POS['Mouse'])
sport = T + Vector((-0.030, 0.2245, 0.276))
MOUSE_ANCHORS = [Ms + Vector((0, 0.16, 0.003)), Vector((0.36, 0.0, 0.003)), Vector((0.33, 0.30, 0.003)),
                 Vector((0.0, 0.40, 0.003)), Vector((-0.28, 0.37, 0.02)), sport + Vector((0, 0.08, -0.04)), sport + Vector((0, 0.03, 0))]
nose = Ms + Vector(NOSE)
tube('Cable_Mouse', [nose, nose + Vector((0, 0.03, -0.008)), nose + Vector((0, 0.06, -0.012))] + MOUSE_ANCHORS, 0.0022, cable)
box('Plug_Mouse', (0.034, 0.018, 0.012), sport + Vector((0, 0.011, 0)), mat('PortShell', '#8e9196', 0.35, metal=0.9), 0.002, 2)
cab_root = empty('Cables')
for o in list(bpy.data.collections['Cables'].objects):
    if o is not cab_root and o.parent is None:
        reparent(o, cab_root)

finish_scene((-0.08, -0.05, 0.18), 2.0, 0.55)
save('retro_pc_set.blend')
print('saved set')

# GLB exports (each model at origin)
def export(root, path):
    bpy.ops.object.select_all(action='DESELECT')
    saved = root.location.copy()
    root.location = (0, 0, 0)
    bpy.context.view_layer.update()
    for o in [root] + list(root.children_recursive):
        o.select_set(True)
    bpy.context.scene.frame_set(1)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_apply=True,
                              export_animations=False, export_yup=True, export_cameras=False, export_lights=False,
                              export_extras=False, export_image_format='AUTO')
    root.location = saved
    bpy.context.view_layer.update()


# rest pose for export
bpy.context.scene.frame_set(1)
for o in bpy.data.objects:
    o.animation_data_clear()
bpy.data.objects['CD_Tray'].location.y = bpy.data.objects['CD_Tray'].location.y  # no-op
for k, r in roots.items():
    export(r, os.path.join(WEB, k.lower() + '.glb'))
# cables exported in world coords
bpy.ops.object.select_all(action='DESELECT')
for o in [cab_root] + list(cab_root.children_recursive):
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(WEB, 'cables.glb'), export_format='GLB', use_selection=True,
                          export_apply=True, export_animations=False, export_yup=True, export_cameras=False, export_lights=False)
json.dump({'pos': {k: list(v) for k, v in POS.items()}, 'mouseAnchors': [list(v) for v in MOUSE_ANCHORS], 'nose': list(NOSE)}, open(os.path.join(WEB, 'positions.json'), 'w'))
print('exported')
