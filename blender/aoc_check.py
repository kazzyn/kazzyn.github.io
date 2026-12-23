"""Render the AOC from the same angles as three frames of the reference video.  usage: aoc_check.py cams.json outdir view..."""
import sys, os, json; sys.path.insert(0, os.path.dirname(__file__))
from aoc import *
cams, out, *views = sys.argv[sys.argv.index("--") + 1:]; cams = json.load(open(cams))
reset(); e = build(); arm(e, (300, 64), (150, 190), -1, 400)
top = slab("desk", 1500, 434, 25, 2, 1, beech(), place((342, 12, -27)))
# a rough copy of the room, only there to be reflected and to throw the window light
def box(n, at, size, c, yaw=0): return slab(n, *size, 1, 0.5, pbr(n, c, 0.85), place(at, yaw))
box("wall_back", (0, 700, -700), (4200, 20, 2600), "#7fa2bd"); box("door", (-760, 680, -700), (760, 20, 2300), "#3a1f1c"); box("wall_left", (-2000, -600, -700), (20, 2800, 2600), "#6f8494")
box("floor", (0, -600, -760), (5200, 3800, 20), "#a08a68"); box("bed", (620, -1080, -740), (1900, 1100, 640), "#93b0ba", 38)
box("curtain", (1560, -900, -700), (1200, 30, 2600), "#3f97a3", 52); box("wall_window", (1000, -1720, -700), (3400, 20, 2600), "#7d93a4", 32); box("ceiling", (0, -600, 1750), (5200, 3800, 20), "#aab6bd")
area("window", (800, -1240, 760), (0, -60, 60), (1000, 1350), 60, (0.78, 0.89, 1.0)); area("glare", (330, -760, 620), (-70, -170, 0), (260, 260), 9, (0.86, 0.93, 1.0)); area("room", (-900, -900, 1500), (0, 200, 0), (1800, 1800), 5, (0.80, 0.90, 1.0)); world((0.62, 0.74, 0.88), 0.13)
EXP = dict(front=0.35, left=0.35, back=1.0)
for v in views:
    c = cams[v]; cam = camera(v, c["C"], R=c["R"]); cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 36; cam.data.lens = 36 * c["f"] / 1920
    render(f"{out}/aoc_{v}.png", 720, 1280, 160, exposure=EXP[v])
bpy.ops.wm.save_as_mainfile(filepath=f"{out}/aoc.blend")
