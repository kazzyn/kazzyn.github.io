"""The whole desk.  usage: desk.py view out.png width height samples   (see VIEWS)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from objects import *
from materials import _nodes, _noise, _bump, _ramp, _lin
SCREEN = 0.68

def cloth(name="mat"):
    """Black desk mat: fine weave and a faint sheen."""
    m = pbr(name, "#0c0c0e", 0.9, Specular_IOR_Level=0.25); t, n, l, b = _nodes(m); tc = n.new("ShaderNodeTexCoord"); waves = []
    for ax in ("X", "Y"): w = n.new("ShaderNodeTexWave"); w.bands_direction = ax; w.inputs["Scale"].default_value = 1 / (0.9 * MM) / 3.18; l.new(tc.outputs["Object"], w.inputs["Vector"]); waves.append(w)
    x = n.new("ShaderNodeMath"); x.operation = "MULTIPLY"; l.new(waves[0].outputs[1], x.inputs[0]); l.new(waves[1].outputs[1], x.inputs[1]); c = _bump(t, x.outputs[0], b, 0.5, 0.12)
    g = _noise(t, 9, detail=6, rough=0.65); r = _ramp(t, g.outputs[0], [(0.3, _lin("#0c0c0e")), (0.75, _lin("#131316"))]); l.new(r.outputs[0], b.inputs["Base Color"]); return m

def paint(name, color):
    """Rolled wall paint: orange-peel texture and slightly uneven colour."""
    m = pbr(name, color, 0.78); t, n, l, b = _nodes(m); a = _noise(t, 420, detail=3); c = _bump(t, a.outputs[0], b, 0.28, 0.35); k = _noise(t, 5, detail=4); _bump(t, k.outputs[0], b, 0.12, 4, c)
    base = _lin(color); r = _ramp(t, k.outputs[0], [(0.3, tuple(v * 0.9 for v in base)), (0.7, tuple(v * 1.06 for v in base))]); l.new(r.outputs[0], b.inputs["Base Color"]); return m

def room():
    D = L.DESK; x0, x1 = D["x"]; w = x1 - x0; cx = (x0 + x1) / 2; wood = beech(); Z = -3.0; e = empty("room")
    slab("desk_top", w, D["y"][1], D["lip"], 2.5, 2.2, wood, place((cx, D["y"][1] / 2, Z - D["lip"])), e)
    slab("mat", w - 6, 362, 3, (6, 6, 26, 26), 0.8, cloth(), place((cx, 3 + 181, Z)), e, 12)
    stitch = pbr("mat_edge", "#0b0b0c", 0.7); q = outline(w - 8, 360, (5, 5, 25, 25), 12); tube("mat_edge", [(a + cx, b + 184, Z + 1.9) for a, b in q + q[:1]], 1.3, stitch, None, e, 3)
    d0, d1 = D["drawer"]; dz = Z - D["lip"]; fw = beech("beech_front"); legs = beech("beech_side", "z"); black = plastic("pull", "#141516", 0.42, 0.5); steel = pbr("lock", "#a49a86", 0.28, 1.0)
    slab("drawer", d1 - d0, 158, 18, 1.5, 0.9, fw, up((d0 + d1) / 2, dz - 5 - 79, 24), e); slab("carcass", w - 60, 560, 5, 1, 0.2, pbr("dark_gap", (0.006,) * 3, 0.9), place((cx, 330, dz - 6)), e)
    for x in (x0 + 24, x1 - 24): slab("side", 18, 590, 690, 1, 0.8, legs, place((x, 325, dz - 690)), e)
    P = up(2, -51, 6); lathe("lock", [(0, 0), (11.8, 0), (11.8, 1.6), (10.8, 2.6), (9.4, 2.6), (8.8, 1.2), (7.6, 1.0), (7.4, 2.6), (6.6, 3.0), (0, 3.0)], steel, P, e, 64); slab("keyhole", 1.7, 7, 0.2, 0.6, 0.05, pbr("keyhole", (0.004,) * 3, 0.8), P @ place((0, 0, 2.95)), e)
    slab("pull", 107, 34, 21, (12, 12, 12, 12), 8, black, up(2, -89, 6), e, 10, 8)
    # The stack of smaller drawers on the right. Its position is measured, its split into three is a guess: the photo stops at the first one.
    slab("side_mid", 18, 590, 690, 1, 0.8, legs, place((d1 + 14, 325, dz - 690)), e); a, b, top = d1 + 27, x1 - 37, dz - 5
    for h in (158, 250, 250):
        slab("drawer_small", b - a, h, 18, 1.5, 0.9, fw, up((a + b) / 2, top - h / 2, 24), e); slab("pull_small", 107, 34, 21, (12, 12, 12, 12), 8, black, up((a + b) / 2, top - 49, 6), e, 10, 8); top -= h + 4
    wall = paint("wall", "#7f868b"); slab("wall_back", 4600, 20, 2600, 0.1, 0.05, wall, place((L.CORNER_X + 2300, L.WALL_Y + 10, -750)), e); slab("wall_left", 20, 5000, 2600, 0.1, 0.05, wall, place((L.CORNER_X - 10, L.WALL_Y - 2500, -750)), e)
    slab("floor", 4600, 5000, 10, 0.1, 0.05, paint("floor", "#4a4642"), place((L.CORNER_X + 2300, L.WALL_Y - 2500, -760)), e); return e

def things(on=1.0, step=1.5):
    a, q, k, o, s, t, u, p, c, b = L.AOC, L.ASUS, L.KEYBOARD, L.MOUSE, L.SPEAKERS, L.TABLET, L.MUG, L.LAPTOP, L.COOLER, L.LIGHTBAR
    M = place(a["at"], a["yaw"], a["tilt"]); post = (205, 505); A_ = build(M, tex("aoc.jpg"), SCREEN, step); base = place((a["at"][0], a["at"][1] + 24, a["at"][2] - 7), a["yaw"]); z0 = -3 - a["at"][2] + 7
    arm(A_, (post[0] - a["at"][0], post[1] - a["at"][1] - 24), (120, 150), z0, 383 - a["at"][2] + 7, empty("arm1", base))
    N = place(q["at"], q["yaw"], q["tilt"]); B_ = asus(N, tex("asus.jpg"), SCREEN * 0.95); v = empty("asus_vesa", place((0, 12, -VESA_Z)), B_); w = place((q["at"][0], q["at"][1], q["at"][2] - VESA_Z), q["yaw"]) @ place((0, 14, 0)); inv = w.inverted() @ (Vector((*post, 0)) * MM) / MM
    arm(v, (inv.x, inv.y), (60, 150), 0, None, empty("arm2", w), 48)
    keyboard(place(k["at"], k["yaw"], 1.9)); mouse(place(o["at"], o["yaw"])); lightbar(place(b["at"]), on)
    for i, (x, y) in enumerate(s["at"]): speaker(place((x, y, -3), (4, -4)[i]))
    tablet(place(t["at"], t["yaw"])); mug(place(u["at"], -25)); phone(place(L.PHONE["at"], L.PHONE["yaw"]), tex("phone.jpg"), SCREEN)
    stand(place((c["at"][0], c["at"][1] + 4, -3))); laptop(place((p["at"][0], p["at"][1], 39)))

def lights(on=1.0):
    """Evening: the bar lights the keys, a cool glow washes the wall behind the monitors, the room itself is dim."""
    cool = (0.80, 0.81, 1.0)
    if on:
        area("bar", (-76, 414, 428), (-76, 60, 0), (310, 10), 0.85 * on, (1, 0.965, 0.91)).data.spread = radians(115)
        area("wash_left", (-330, 560, 250), (-470, 660, 280), (60, 420), 0.95 * on, cool); area("wash_top", (-40, 540, 440), (0, 660, 640), (420, 40), 1.1 * on, cool); area("wash_low", (-60, 600, 120), (-60, 660, 200), (420, 60), 0.35 * on, cool)
    area("room_fill", (-500, -1700, 500), (100, 0, 0), (900, 900), 9, (1.0, 0.93, 0.78)).visible_glossy = False; area("door", (1500, -500, 700), (300, 150, 60), (300, 1100), 3.6, (0.86, 0.92, 1.0)); world((0.45, 0.52, 0.7), 0.02)

VIEWS = dict(
    hero=((-30, -640, 420), (25, 260, 165), 27), left=((-520, -330, 330), (40, 250, 130), 28), right=((640, -360, 360), (40, 260, 120), 28),
    keys=((60, -220, 230), (30, 170, 15), 34), corner=((330, -190, 250), (320, 190, 30), 34), back=((120, 60, 620), (60, 520, 120), 26))

if __name__ == "__main__":
    view, out, w, h, n = sys.argv[-5:]; reset(); room(); things(); lights()
    if view == "photo": photo_camera()
    else: camera(view, *VIEWS[view][:2], lens=VIEWS[view][2])
    if view == "photo": bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)), "desk.blend"))
    render(out, int(w), int(h), int(n), exposure=0.7)
