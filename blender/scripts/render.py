import sys, bpy
sys.path.insert(0,'/home/claude/work')
from lib import *
import importlib
which = sys.argv[1]; out = sys.argv[2]
reset()
if which=='tower':
    from tower import build_tower; build_tower(False); studio((0,0,0.22),1.5,0.35)
if which=='monitor':
    from monitor import build_monitor; build_monitor(False); studio((0,0,0.22),1.5,0.35)
if which=='keyboard':
    from keyboard import build_keyboard; build_keyboard(False); studio((0,0,0.22),1.5,0.35)
if which=='mouse':
    from mouse import build_mouse; build_mouse(False); studio((0,0,0.02),1.5,0.35)
cam = bpy.context.scene.camera
if len(sys.argv)>3:
    import math
    a=float(sys.argv[3]); from mathutils import Vector
    import os; t=Vector((0,0,float(os.environ.get('TZ_','0.24')))); r=float(sys.argv[4]) if len(sys.argv)>4 else 1.5
    cam.location=t+Vector((math.sin(a)*r,-math.cos(a)*r,(0.35 if len(sys.argv)<6 else float(sys.argv[5]))))
    cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler()
sc=bpy.context.scene
sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.device='CPU'
sc.render.resolution_x=640; sc.render.resolution_y=640
sc.cycles.use_denoising=True
sc.render.filepath=out
bpy.ops.render.render(write_still=True)
