"""The AOC 24-inch monitor. Origin: middle of the bottom edge, front face at y=0, y into the wall."""
from materials import *
from materials import _nodes, _noise, _bump, _ramp, _lin
W, H, D = L.AOC["w"], L.AOC["h"], 13.0
SW, SH = L.AOC["screen"]; BAR = 18.5; VESA_Z = 157
A = W / 2

def up(x=0, z=0, y=0): return place((x, y, z)) @ Matrix.Rotation(pi / 2, 4, "X")  # slab y -> z, slab thickness -> towards the viewer
def smooth(a, b, x): t = min(max((x - a) / (b - a), 0), 1); return t * t * (3 - 2 * t)
def lerp(xs, ys, x):
    for (a, b), (c, d) in zip(zip(xs, xs[1:]), zip(ys, ys[1:])):
        if x <= b: return c + (d - c) * max(x - a, 0) / (b - a)
    return ys[-1]

# measured from the video: groove half-width by height, body bottom edge by half-width
groove = lambda z: lerp((0, 27, 47, 66, 144, 203, 256, 290), (181, 181, 158, 133, 140, 152, 167, 180), z)
vee = lambda x: 225 + 70 * abs(x) / 190
band = lambda x: 6.2 * (1 - 0.8 * min(abs(x) / 190, 1))

def depth(x, z):
    """Back surface depth in mm, and which material the spot gets (0 body, 1 hatch, 2 red)."""
    ax = abs(x); r = lambda d, n: 1 - (1 - min(max(d / n, 0), 1)) ** 2
    base = D - 0.4 + 17 * min(r(A - ax, 120), r(H - z, 95), 0.35 * r(z, 12) + 0.65 * r(z - 6, 60))
    body = base + 1.6 + 9.5 * smooth(0, 75, groove(z) - ax) * smooth(-4, 62, vee(x) - z) * smooth(12, 74, z)
    inside = smooth(-0.2, 2.6, groove(z) - ax) * smooth(-0.1, band(x), vee(x) + band(x) - z)
    line = max(0, 1 - abs(groove(z) + 0.6 - ax) / 1.0) * smooth(8, 30, z) * smooth(-2, 6, vee(x) - z)
    return base + (body - base) * inside - 1.1 * line, 1 if ax > groove(z) + 0.6 or z > vee(x) + band(x) else 0

def warp(x0, z0):
    """Slide grid points sideways so one column runs down each groove and two rows run along the V."""
    x, z = x0, z0; seg = lambda v, a, b: next(q0 + (q1 - q0) * (v - p0) / (p1 - p0) for p0, p1, q0, q1 in zip(a, a[1:], b, b[1:]) if v <= p1 + 1e-6)
    for _ in range(4):
        g = groove(z); x = seg(abs(x0), (0, 150, 153, A), (0, g - 1, g + 1.6, A)) * (1 if x0 >= 0 else -1)
        q = vee(min(abs(x), 190) ); z = seg(z0, (0, 249, 255, H), (0, q, q + max(band(x), 0.8), H))
    return x, z

def shell(e, mats, step):
    nx, nz = int((W - 1) / step), int((H - 1) / step); V = []; Mx = []
    for j in range(nz + 1):
        for i in range(nx + 1):
            x, z = warp(-A + 0.5 + (W - 1) * i / nx, 0.5 + (H - 1) * j / nz); y, k = depth(x, z); V.append((x * MM, y * MM, z * MM)); Mx.append(k)
    F = [(j * (nx + 1) + i, (j + 1) * (nx + 1) + i, (j + 1) * (nx + 1) + i + 1, j * (nx + 1) + i + 1) for j in range(nz) for i in range(nx)]
    me = bpy.data.meshes.new("aoc_back"); me.from_pydata(V, [], F); ob = bpy.data.objects.new("aoc_back", me); bpy.context.scene.collection.objects.link(ob); ob.parent = e
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set("material_index", [max(set(k := [Mx[v] for v in f]), key=k.count) for f in F]); me.shade_smooth(); return ob

def stripe(e, mat):
    """The red V, lying on the step that runs along it."""
    bm = bmesh.new(); rows = [[bm.verts.new(Vector((x, depth(x, z)[0] + 0.35, z)) * MM) for z in (vee(x) + 0.1 + (band(x) - 0.2) * k / 4 for k in range(5))] for x in [-190 + 2 * i for i in range(191)]]
    for a, b in zip(rows, rows[1:]):
        for k in range(4): bm.faces.new((a[k], b[k], b[k + 1], a[k + 1]))
    return finish("aoc_red", bm, mat, None, e, 60)

def ring(name, w, h, prof, r, mat, M, e):
    """Sweep an (inset, depth) profile round a rounded rectangle; open strip, no caps."""
    return loft(name, [[(x, y, -d) for x, y in outline(w - 2 * i, h - 2 * i, max(r - i, 0.05), 5)] for i, d in prof], mat, M, e, caps=False)

def bar_x(name, prof, x0, x1, mat, e, bev=0.4):
    cy, cz = (sum(p[k] for p in prof) / len(prof) for k in (0, 1)); sc = lambda p, s: (cy + (p[0] - cy) * s, cz + (p[1] - cz) * s)
    return loft(name, [[(x, *sc(p, s)) for p in prof] for x, s in ((x0, 0.965), (x0 + bev, 1), (x1 - bev, 1), (x1, 0.965))], mat, None, e, smooth=25)

def logo(e, mat, x, z, y, s=1.0, back=False):
    """The maker's mark as on the real bezel: open A, square O, open C. About 21 x 5.8 mm at s=1."""
    M = place((x, y, z)) @ Matrix.Rotation(pi if back else 0, 4, "Z") @ Matrix.Rotation(pi / 2, 4, "X"); bm = bmesh.new()
    def poly(p): bm.faces.new([bm.verts.new(Vector((a * s, b * s, 0)) * MM) for a, b in p])
    for p in ([(-10.5, -2.9), (-8.4, -2.9), (-6.7, 1.2), (-7.9, 2.9)], [(-7.9, 2.9), (-6.7, 1.2), (-6.1, 1.2), (-4.2, 2.9)], [(-4.2, 2.9), (-6.1, 1.2), (-5.9, -2.9), (-3.9, -2.9)]): poly(p)
    for cx, cut in ((0, False), (7.2, True)):
        o, i = outline(6.4, 5.8, 1.9, 6), outline(2.9, 2.5, 0.7, 6); n = len(o)
        for k in range(n):
            q = [o[k], o[(k + 1) % n], i[(k + 1) % n], i[k]]; mx = sum(p[0] for p in q) / 4; my = sum(p[1] for p in q) / 4
            if cut and mx > 1.6 and abs(my) < 1.5: continue
            poly([(a + cx, b) for a, b in q])
    return finish("aoc_logo", bm, mat, M, e, smooth=0)

def screw(e, x, z, y, zinc, dark, r=4.2):
    M = place((x, y, z)) @ Matrix.Rotation(-pi / 2, 4, "X")
    lathe("screw", [(0, 0), (r, 0), (r, 0.9), (r * 0.86, 1.9), (r * 0.5, 2.5), (0, 2.6)], zinc, M, e, 32)
    for a in (20, 110): slab("slot", r * 1.05, 0.9, 0.5, 0.2, 0.1, dark, M @ Matrix.Translation((0, 0, 2.25 * MM)) @ Matrix.Rotation(radians(a), 4, "Z"), e, 2, 1)

def link(name, a, b, w, h, mat, e):
    a, b = Vector(a), Vector(b); v = b - a; M = Matrix.Translation((a + b) / 2 * MM) @ Matrix.Rotation(math_atan2(v.y, v.x), 4, "Z") @ Matrix.Translation((0, 0, -h / 2 * MM))
    return slab(name, v.length + w, w, h, w / 2 - 0.1, 1.2, mat, M, e)

from math import atan2 as math_atan2
def arm(e, post, elbow, z0, top, base=None, lift=0):
    """Bolt-together steel arm. Points are in the monitor's own space; z0 is the desk."""
    st = plastic("powdercoat", "#17181a", 0.42, 0.5, 0.7); zn = pbr("zinc", (0.62, 0.62, 0.6), 0.3, 1.0); dk = pbr("slot", (0.01,) * 3, 0.8); z = VESA_Z; b = base or e
    y = 41.2; slab("vesa", 118, 118, 2.6, (6, 6, 6, 6), 0.4, st, up(0, z, y + 2.6), e)
    for sx in (-1, 1):
        for sz in (-1, 1): screw(e, 50 * sx, z + 50 * sz, y + 2.6, zn, dk)
    slab("bracket", 46, 74, 3, 3, 0.5, st, up(0, z, y + 6), e); slab("cheek1", 26, 34, 3, 6, 0.5, st, place((-13, y + 20, z)) @ Matrix.Rotation(pi / 2, 4, "Y"), e); slab("cheek2", 26, 34, 3, 6, 0.5, st, place((11, y + 20, z)) @ Matrix.Rotation(pi / 2, 4, "Y"), e)
    slab("knuckle", 21, 40, 26, 5, 1.2, st, place((0, y + 32, z - 13)), e); hexbolt = lambda M: (lathe("washer", [(0, 0), (8, 0), (8, 1.4), (0, 1.4)], zn, M, e, 32), lathe("bolt", [(0, 1.4), (6.2, 1.4), (6.2, 5.6), (5.4, 6.4), (0, 6.4)], zn, M, e, 6, 20))
    hexbolt(place((-16, y + 26, z)) @ Matrix.Rotation(-pi / 2, 4, "Y")); hexbolt(place((0, y + 44, z + 13)))
    head = (0, y + 46, z); e = b; z += lift; link("link1", (*head[:2], z), (*elbow, z), 32, 22, st, e); hexbolt = lambda M: lathe("bolt", [(0, 0), (6.2, 0), (6.2, 5.6), (5.4, 6.4), (0, 6.4)], zn, M, e, 6, 20); hexbolt(place((*elbow, z + 35)))
    link("link2", (*elbow, z + 24), (*post, z + 24), 32, 22, st, e)
    if top is None: return
    lathe("post", [(0, z0 + 6), (17.5, z0 + 6), (17.5, top - 8), (18.6, top - 8), (18.6, top - 1.5), (17, top), (0, top)], st, place((*post, 0)), e)
    lathe("collar", [(17.5, z - 10), (24, z - 10), (24, z + 40), (17.5, z + 40)], st, place((*post, 0)), e); slab("clamp", 20, 16, 40, 3, 1, st, place((post[0] + 28, post[1], z - 5)), e)
    slab("foot", 90, 76, 6, 34, 1.5, st, place((*post, z0)), e)

def build(M=None, image=None, strength=1.0, step=1.5, led=True):
    e = empty("aoc", M); shellm = plastic("aoc_shell", "#1b1c1e", 0.46, 0.95, 0.6); body = plastic("aoc_body", "#17181a", 0.52, 0.3); hat = hatch("aoc_hatch", "#17181a")
    red = pbr("aoc_red", "#8a1f2f", 0.38, 0.35); bezel = plastic("aoc_bezel", "#2b2d30", 0.42, 0.4, 0.35); black = pbr("aoc_gap", (0.004,) * 3, 0.5); mark = pbr("aoc_mark", "#8d8f92", 0.4, 0.3)
    ring("aoc_side", W, H, [(0.5, D), (0, D - 0.5), (0, 2.6), (0.18, 2.45), (0.18, 2.2), (0, 2.05), (0, 0.45), (0.13, 0.13), (0.45, 0), (1.0, 0), (1.25, 0.2), (1.3, 1.4)], 1.6, shellm, up(0, H / 2), e)
    slab("aoc_border", W - 2.4, H - 2.4, 6, 0.6, 0.1, panel("aoc_border"), up(0, H / 2, 7.2), e)  # 0.3 mm behind the picture: any closer and browsers mix the two up
    z = H - 6 - SH / 2; p = finish("aoc_screen", bm := plane(SW, SH), panel("aoc_panel", image, strength), up(0, z, 0.88), e, 0)
    bar_x("aoc_bar", [(D - 0.5, 0), (-1.9, 0), (-2.5, 0.6), (-2.5, 16.5), (-2.2, 17.1), (-0.9, 18.3), (-0.4, BAR), (D - 0.5, BAR)], -A - 0.05, A + 0.05, bezel, e)
    bar_x("aoc_slot", [(5, BAR), (0.55, BAR), (0.55, BAR + 1.0), (5, BAR + 1.0)], -A + 1.2, A - 1.2, black, e, 0.1)
    logo(e, mark, 0, 9.4, -2.7); shell(e, (body, hat), step); stripe(e, red)
    tone = pbr("aoc_mark_back", "#1f2123", 0.3); lb = logo(e, tone, 0, 281, 0, 3.5, True)
    for v in lb.data.vertices: q = lb.matrix_basis @ v.co; q.y = (depth(q.x / MM, q.z / MM)[0] + 0.45) * MM; v.co = lb.matrix_basis.inverted() @ q
    slab("aoc_led", 3.4, 1.3, 0.3, 0.6, 0.1, pbr("aoc_led", (1, 1, 1), 0.4, Emission_Color=(0.9, 0.95, 1, 1), Emission_Strength=6 if led else 0), up(A - 25, 6.2, -2.4), e)
    for i in range(5): slab(f"aoc_btn{i}", 11, 3.4, 1.4, 1.2, 0.4, bezel, place((A - 40 - 17 * i, 4, -1.2)), e)
    for x in (-38, 0, 38): slab("aoc_port", 15, 8, 12, 1, 0.5, black, place((x, 21, 6)), e)
    return e

def plane(w, h):
    bm = bmesh.new(); vs = [bm.verts.new((x * w / 2 * MM, y * h / 2 * MM, 0)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; f = bm.faces.new(vs); uv = bm.loops.layers.uv.new()
    for lp, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uv].uv = c
    return bm
