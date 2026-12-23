"""Everything on the desk except the AOC. Each function builds one object in mm, in its own space, under an empty placed at M."""
from aoc import *
from aoc import _nodes, _noise, _bump, _ramp, _lin

TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "textures")
tex = lambda n: os.path.join(TEX, n)
sup = lambda c, n: (1 if c >= 0 else -1) * abs(c) ** (2 / n)

def gloss(name, color, rough=0.1):
    """Shiny black plastic or glass: the roughness drifts a little, so reflections are not perfect."""
    m = pbr(name, color, rough); t, n, l, b = _nodes(m); g = _noise(t, 28, detail=5, rough=0.6); r = _ramp(t, g.outputs[0], [(0.35, (rough * 0.85,) * 3), (0.7, (rough * 1.25,) * 3)]); l.new(r.outputs[0], b.inputs["Roughness"]); return m

def glow(name, color, strength):
    return pbr(name, (0, 0, 0), 0.6, Emission_Color=(*color, 1), Emission_Strength=strength)

def skin(bm, rings, first=False, last=True):
    vs = [[bm.verts.new(Vector(p) * MM) for p in r] for r in rings]; n = len(rings[0])
    for a, b in zip(vs, vs[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    if first: bm.faces.new(vs[0][::-1])
    if last: bm.faces.new(vs[-1])

def face_uv(name, w, h, r, mat, M, e):
    """Flat rounded rectangle whose texture fills it."""
    bm = bmesh.new(); p = outline(w, h, r, 10); f = bm.faces.new([bm.verts.new((x * MM, y * MM, 0)) for x, y in p]); uv = bm.loops.layers.uv.new()
    for lp, (x, y) in zip(f.loops, p): lp[uv].uv = (x / w + 0.5, y / h + 0.5)
    return finish(name, bm, mat, M, e, 0)

def strokes(name, lines, t, mat, M, e):
    """Flat lettering made of thick line segments."""
    bm = bmesh.new()
    for ln in lines:
        for a, b in zip(ln, ln[1:]):
            a, b = Vector((*a, 0)), Vector((*b, 0)); u = (b - a).normalized() * t / 2; v = Vector((-u.y, u.x, 0)); bm.faces.new([bm.verts.new(q * MM) for q in (a - u - v, b + u - v, b + u + v, a - u + v)])
    return finish(name, bm, mat, M, e, 0)

def text(name, s, size, mat, M, e, font="/usr/local/share/fonts/google-noto/NotoSans-SemiBoldItalic.ttf"):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = s; cu.size = size * MM; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    if os.path.exists(font): cu.font = bpy.data.fonts.load(font, check_existing=True)
    ob = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(ob); cu.materials.append(mat); ob.parent = e; ob.matrix_basis = M; return ob

U = 19.05
ROWS = [([1.25] * 3 + [6.25] + [1.25] * 4, 8.8, -6), ([2.25] + [1] * 10 + [2.75], 8.8, -6), ([1.75] + [1] * 11 + [2.25], 8.6, 1), ([1.5] + [1] * 12 + [1.5], 9.6, 7), ([1] * 13 + [2], 11.6, 11)]  # near row first: widths, height, slope of the top

def keyboard(M):
    e = empty("keyboard", M); K = L.KEYBOARD; case = plastic("kb_case", "#d6d6cf", 0.42, 0.3); cap = plastic("kb_cap", "#d3d3cd", 0.5, 0.45, 0.3); cy = K["d"] / 2 - 5
    rim = [(1.6, 0), (0.4, 1.2), (0, 3), (0, 15.6), (0.35, 16.6), (1.2, 17), (3.3, 17), (3.8, 16.7), (4, 16.2), (4, 11)]
    loft("kb_rim", [[(x, y + cy, z) for x, y in outline(K["w"] - 2 * i, K["d"] - 2 * i, max(5 - i, 1))] for i, z in rim], case, None, e, caps=False)
    slab("kb_base", K["w"] - 6, K["d"] - 6, 10, 3, 0.4, case, place((0, cy, 0.6)), e); slab("kb_plate", K["w"] - 8, K["d"] - 8, 0.8, 1, 0.1, pbr("kb_plate", "#cfd6e2", 0.5, Emission_Color=(0.45, 0.62, 1, 1), Emission_Strength=2.6), place((0, cy, 10.8)), e)
    caps = bmesh.new(); leg = bmesh.new(); uv = leg.loops.layers.uv.new(); first = {4: 0, 3: 14, 2: 28, 1: 41, 0: 53}
    for r, (units, h, slope) in enumerate(ROWS):
        x = -7.5 * U
        for i, u in enumerate(units):
            kw = u * U; cx, ky = x + kw / 2, (r + 0.5) * U; x += kw; bar = u > 6; hw = (kw - 6.4) / 2; back = 0.9; k = tan(radians(slope))
            def rg(w, d, z, oy, rad, dish=0, f=0.0):
                out = []
                for a, b in outline(w, d, rad, 5):
                    q = (b / 6.8) if bar else (a / hw); out.append((cx + a, ky + b + oy, 13.6 + z + f * k * b + dish * ((1 - q * q) if bar else -(1 - min(q * q, 1)))))
                return out
            W1, D1 = kw - 0.95, 18.1; W2, D2 = kw - 5.6, 14.2; rings = [rg(W1 - 0.4, D1 - 0.4, 0, 0, 1), rg(W1, D1, 0.3, 0, 1.2)]
            rings += [rg(W1 + (W2 - W1) * s, D1 + (D2 - D1) * s, 0.3 + (h - 1.1) * s, back * s, 1.2 + 1.3 * s, 0, s) for s in (0.35, 0.7, 1)]
            rings += [rg(W2 - 0.35, D2 - 0.35, h - 0.45, back, 2.4, 0, 1), rg(W2 - 0.95, D2 - 0.95, h - 0.15, back, 2.2, 0.1, 1), rg(W2 - 1.8, D2 - 1.8, h, back, 1.9, 0.35 if bar else 0.75, 1)]
            rings += [rg((W2 - 1.8) * s, (D2 - 1.8) * s, h, back, 1.9 * s, 0.35 if bar else 0.75, 1) for s in (0.75, 0.5, 0.25, 0.03)]
            skin(caps, rings)
            n = first[r] + i; c, w0 = n % 16, n // 16
            if bar: continue
            f = lambda s, a: Vector((cx + a, ky - (D1 + (D2 - D1) * s) / 2 + back * s, 13.6 + 0.3 + (h - 1.1) * s - s * k * D2 / 2)) + Vector((0, -0.09, 0.03))
            q = leg.faces.new([leg.verts.new(p * MM) for p in (f(0.3, -7), f(0.3, 7), f(1.06, 7), f(1.06, -7))])
            for lp, (a, b) in zip(q.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uv].uv = ((c + a) / 16, 1 - (w0 + 1 - b) / 4)
    finish("kb_caps", caps, cap, None, e, 50); finish("kb_legends", leg, legend(), None, e, 0)
    return e

def legend():
    """See-through except where the letters are; the letters are lit from below."""
    m = pbr("kb_legend", (0, 0, 0)); t, n, l, b = _nodes(m); tx = n.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(tex("keys.png")); tx.image.colorspace_settings.name = "Non-Color"
    b.inputs["Emission Color"].default_value = (0.50, 0.70, 1, 1); b.inputs["Emission Strength"].default_value = 5; l.new(tx.outputs[0], b.inputs["Alpha"]); return m

def mouse(M):
    e = empty("mouse", M); white = plastic("mouse", "#dbdbd4", 0.46, 0.22, 0.3); dark = pbr("mouse_gap", "#4a4b4c", 0.6); n = 2.7
    def at(u, th, lift=0.0):
        t = max(-0.28 - u, 0) / 0.72; close = max(1 - t ** 2.5, 1e-6) ** 0.4; front = max(1 - max(u, 0) ** 9, 1e-6) ** (1 / 9)
        hw = (32 - 4.2 * max(u + 0.28, 0) / 1.28 - 1.6 * exp(-((u - 0.18) / 0.3) ** 2)) * close * front; top = (37.5 - 17 * (max(u + 0.18, 0) / 1.18) ** 1.8) * max(1 - (max(-0.18 - u, 0) / 0.82) ** 2.3, 1e-6) ** (1 / 2.3)
        return (hw * sup(cos(th), 2.5) + lift * cos(th), 52 * u, 0.7 + top * sup(sin(th), 2.5) + lift * sin(th))
    us = [-cos(pi * i / 90) * 0.9995 for i in range(91)]; bm = bmesh.new(); g = [[bm.verts.new(Vector(at(u, pi * j / 72)) * MM) for j in range(73)] for u in us]
    for a, b in zip(g, g[1:]):
        for j in range(72): bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
        bm.faces.new((a[0], b[0], b[72], a[72]))
    bm.faces.new(g[0]); bm.faces.new(g[-1][::-1])
    finish("mouse_body", bm, white, None, e, 80)
    def line(us, th, half, lift=0.03):  # a seam drawn on the surface
        bm = bmesh.new(); rows = []
        for u in us: c = Vector(at(u, th, lift)); rows.append([bm.verts.new((c + Vector((s * half, 0, 0))) * MM) for s in (-1, 1)])
        for a, b in zip(rows, rows[1:]): bm.faces.new((a[0], a[1], b[1], b[0]))
        finish("mouse_seam", bm, dark, None, e, 0)
    line([-0.02 + 0.03 * i for i in range(33)], pi / 2, 0.35)
    slot = [0.34 + 0.02 * i for i in range(24)]; line(slot, pi / 2, 4.6, 0.06)
    c = at(0.57, pi / 2); lathe("mouse_wheel", [(8, -3.4), (10.6, -3.4), (11, -2.9), (11, -2.2), (10.4, -1.9), (10.4, 1.9), (11, 2.2), (11, 2.9), (10.6, 3.4), (8, 3.4)], white, place((0, c[1], c[2] - 5.2)) @ Matrix.Rotation(pi / 2, 4, "Y"), e, 40)
    for u0 in (-0.12, 0.27):  # thumb buttons: two patches lifted off the side
        bm = bmesh.new(); q = [[bm.verts.new(Vector(at(u0 + 0.36 * a / 14, pi * (0.865 - 0.075 * b / 8), -0.3 + 1.1 * min(a, 14 - a, b, 8 - b, 2) / 2)) * MM) for b in range(9)] for a in range(15)]
        for a, b in zip(q, q[1:]):
            for k in range(8): bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
        finish("mouse_side", bm, white, None, e, 80)
    return e

def asus(M, image=None, strength=1.0):
    """21.5-inch monitor turned to portrait, so its glossy bottom bezel is now on the left. Origin: middle of the screen."""
    e = empty("asus", M); A_ = L.ASUS; w, h = A_["w"], A_["h"]; sw, sh = A_["screen"]; g = gloss("asus_gloss", "#0b0c0d", 0.07); mt = plastic("asus_matte", "#141517", 0.5, 0.5); mark = pbr("asus_mark", "#a9abad", 0.35, 0.4)
    q = (w - sw) / 2; ring("asus_side", w, h, [(14, 30), (4, 27), (0.6, 22), (0, 18), (0, 1), (0.5, -0.6)], 3, mt, up(), e)
    ring("asus_bezel", w - 1, h - 1, [(0, -0.6), (0.8, -1.9), (2.6, -3), (7, -3.9), (11.5, -3.9), (15.5, -3.2), (q - 1.8, -2.2), (q - 1.1, -1.2), (q - 0.7, 0.8)], 2.5, g, up(), e)
    slab("asus_border", w - 6, h - 6, 6, 1, 0.1, pbr("asus_dark", (0.004,) * 3, 0.4), up(0, 0, 6.8), e); finish("asus_screen", plane(sw, sh), panel("asus_panel", image, strength), up(0, 0, 0.5), e, 0)
    slab("asus_back", w - 24, h - 24, 14, 12, 5, mt, up(0, 0, 41), e); slab("asus_hump", 190, 250, 14, 14, 6, mt, up(0, 0, 52), e)
    side = up(-w / 2 + 10.2, 4, -4.05) @ Matrix.Rotation(-pi / 2, 4, "Z")
    strokes("asus_logo", [[(-12.6, -2.1), (-9.6, 2.1), (-7.4, 2.1), (-7.4, -2.1)], [(-10.9, -0.5), (-7.4, -0.5)], [(0, 2.1), (-5.2, 2.1), (-5.2, 0.1), (-0.4, 0.1), (-0.4, -2.1), (-5.4, -2.1)], [(1.8, 2.1), (1.8, -2.1), (6, -2.1), (6, 2.1)], [(13, 2.1), (8.2, 2.1), (8.2, 0.1), (12.8, 0.1), (12.8, -2.1), (8, -2.1)]], 0.95, mark, side, e)
    for i, z in enumerate((-128, -146, -164, -182)): strokes("asus_btn", [[(-1.6, 0), (1.6, 0)]] + ([[(0, -1.6), (0, 1.6)]] if i % 2 else [[(-1.6, 1.2), (1.6, 1.2)]]), 0.45, mark, up(-w / 2 + 10.2, z, -4.0) @ Matrix.Rotation(-pi / 2, 4, "Z"), e)
    lathe("asus_led", [(0, 0), (1.5, 0), (1.3, 0.5), (0, 0.6)], glow("asus_led", (0.03, 0.12, 1), 7), up(-w / 2 + 10.2, -205, -3.7), e, 20)
    return e

def speaker(M):
    """Genius SP-U115: glossy front shell with a small hood, satin body, silver cone. Origin: bottom middle of the front."""
    S = L.SPEAKERS; w, h = S["w"], S["h"]; e = empty("speaker", M); g = gloss("sp_gloss", "#0d0e10", 0.13); st = plastic("sp_satin", "#121315", 0.42, 0.4); lip = lambda z: 5.5 * smooth(74, 106, z)
    rr = lambda i: (max(9 - i, 1),) * 2 + (max(32 - i, 2),) * 2
    rg = lambda i, y, hood=1: [(a, y - hood * lip(b + h / 2) + 0.045 * (b + h / 2 - 50), b + h / 2) for a, b in outline(w - 2 * i, h - 2 * i, rr(i), 14)]
    C = (0, 50 - h / 2); o = outline(w - 12, h - 12, rr(6), 14); vec = [Vector((a - C[0], b - C[1])).normalized() for a, b in o]
    hole = lambda y, r=21.8: [(v.x * r, y + 0.045 * v.y * r, 50 + v.y * r) for v in vec]; mixr = lambda A_, B_, t: [tuple(Vector(p).lerp(Vector(q), t)) for p, q in zip(A_, B_)]; c0, c1 = hole(-3.4, 22.4), rg(6, -1.8)
    loft("sp_front", [hole(8), hole(-2.9)] + [[(a, b - 0.9 * sin(pi * t * 0.5) * (1 - t) * 1.6, c) for a, b, c in mixr(c0, c1, t)] for t in (0, 0.25, 0.5, 0.75, 1)] + [rg(3, -0.6), rg(1.2, 0.8), rg(0.3, 2.6), rg(0, 5), rg(0, 18, 0.6), rg(0.2, 24, 0), rg(1.4, 24.6, 0)], g, None, e, caps=False, smooth=60)
    loft("sp_body", [rg(2.6, 20, 0), rg(2.0, 25.6, 0), rg(1.4, 27, 0), rg(1.8, 52, 0), rg(3.4, 63, 0), rg(8, w, 0)], st, None, e)
    F = place((0, -3.4, 50)) @ Matrix.Rotation(pi / 2, 4, "X")
    rub = pbr("sp_rubber", "#0a0a0b", 0.55); lathe("sp_trim", [(21.5, -8), (24.6, -1.5), (24.6, 0.9), (24, 1.5), (22.9, 1.6), (21.9, 1), (21.2, -0.4), (20.9, -6)], g, F @ place((0, 0, 0.5)), e, 72, caps=False)
    lathe("sp_surround", [(21.2, -4), (20.6, -2.4), (19.6, -1.5), (18.6, -1.5), (17.6, -2.4), (17, -4), (17, -9), (21.2, -9)], rub, F, e, 72, caps=False)
    lathe("sp_cone", [(17.1, -9), (17.1, -3.7), (16.6, -3.5), (15.6, -4), (12, -5.6), (8, -6.8), (4, -7.5), (0, -7.7)], pbr("sp_cone", "#c9cac8", 0.24, 1.0), F, e, 72, caps=False)
    W_ = pbr("sp_mark", "#c9cbcd", 0.4); T = place((-3, -5.1, 14), 0, -2.6) @ Matrix.Rotation(pi / 2, 4, "X"); text("sp_name", "Genius", 6.6, W_, T, e)
    strokes("sp_man", [[(10, -2.6), (13.2, 1.9), (16.4, 2.7)], [(11.4, 1.1), (13.2, 1.9)]], 1.3, W_, T, e); lathe("sp_dot", [(0, 0), (0.9, 0), (0, 0.05)], W_, T @ place((13.4, 4, 0)), e, 16)
    return e

def lightbar(M, on=1.0):
    """Screen bar with touch icons and its clip. Origin: middle of the bar; it lights the desk from its underside."""
    B = L.LIGHTBAR; e = empty("lightbar", M); al = plastic("bar_body", "#26282b", 0.38, 0.35, 0.3); al.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.5; ink = pbr("bar_ink", "#5d6166", 0.5)
    prof = [(a, b + B["h"] / 2) for a, b in outline(24, B["h"], (4, 4, 6.5, 6.5), 8)]; bar_x("bar_body", prof, -B["w"] / 2, B["w"] / 2, al, e, 0.8)
    for s in (-1, 1): bar_x("bar_cap", [(a * 0.93, B["h"] / 2 + (b - B["h"] / 2) * 0.93) for a, b in prof], *sorted((s * B["w"] / 2, s * (B["w"] / 2 + 1.6))), pbr("bar_end", "#141517", 0.45), e, 0.5)
    slab("bar_lamp", B["w"] - 26, 9, 0.8, 2, 0.2, glow("bar_lamp", (1, 0.97, 0.92), 2.5 * on), place((0, -3.5, -0.4)), e)
    for x in (14, 31, 47): ring("bar_icon", 5.6, 5.6, [(0, 0), (0.5, 0)], 1.4, ink, up(x, 7.6, -12.06), e)
    slab("bar_clip", 49, 40, 25, 3.5, 1.4, al, place((0, 14, -16)), e); strokes("bar_hinge", [[(-8, 2.5), (-8, -1.5), (9, -1.5)]], 0.9, pbr("bar_gap", (0.004,) * 3, 0.6), up(0, -4, -6.2), e)
    return e

def laptop(M, lid=104):
    """Open laptop, mostly hidden behind the AOC. Origin: middle of the front edge, underside."""
    P = L.LAPTOP; w, d, h = P["w"], P["d"], P["h"]; e = empty("laptop", M); al = plastic("lap_metal", "#3a3c40", 0.34, 0.25, 0.25); al.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.7; bk = plastic("lap_key", "#121315", 0.55, 0.3); well = pbr("lap_well", "#0b0c0d", 0.6)
    slab("lap_base", w, d, h, 8, 1.6, al, place((0, d / 2, 0)), e); slab("lap_well", w - 30, 104, 0.5, 3, 0.1, well, place((0, d - 78, h - 0.35)), e); slab("lap_pad", 104, 66, 0.4, 4, 0.1, plastic("lap_pad", "#2f3134", 0.3, 0.1), place((0, 42, h - 0.25)), e)
    keys = bmesh.new()
    for r, us in enumerate(([1.3, 1, 1, 1, 5.4, 1, 1, 1, 1, 1], [2.3] + [1] * 10 + [2.4], [1.8] + [1] * 11 + [1.9], [1.5] + [1] * 12 + [1.2], [1] * 13 + [1.7], [0.98] * 15)):
        k = (w - 34) / sum(us); x = -(w - 34) / 2; y = d - 78 - 50 + 17 * r + 7
        for u in us:
            dp = 8 if r == 5 else 14.4; oy = -3 if r == 5 else 0
            skin(keys, [[(x + u * k / 2 + a, y + b + oy, z) for a, b in outline(u * k - 2.6 - i, dp - i, 1.5, 3)] for i, z in ((0, h), (0, h + 1), (0.5, h + 1.3))]); x += u * k
    finish("lap_keys", keys, bk, None, e)
    s = empty("lap_lid", place((0, d - 6, h - 1), 0, 90 - lid), e); slab("lap_screen", w, d - 4, 6, 8, 1.4, al, up(0, d / 2, 6), s); face_uv("lap_glass", w - 8, d - 14, 5, panel("lap_glass"), up(0, d / 2, -0.1), s)
    return e

def stand(M):
    """Two-step cooling stand under the laptop. Origin: middle of the front edge, on the desk."""
    C = L.COOLER; e = empty("stand", M); b = plastic("stand", "#141517", 0.55, 0.6, 0.7); b2 = plastic("stand_top", "#0f1011", 0.62, 0.5); chrome = pbr("stand_badge", "#b9bcbf", 0.28, 0.9)
    slab("stand_low", C["w"], C["d"], 19, 14, 3.5, b, place((0, C["d"] / 2, 0)), e); slab("stand_gap", 350, 262, 3, 11, 0.4, pbr("stand_gap", (0.004,) * 3, 0.8), place((0, 149, 18.5)), e); slab("stand_high", 358, 270, 20, 13, 3, b, place((0, 149, 21)), e)
    slab("stand_mesh", 318, 226, 0.7, 6, 0.2, b2, place((0, 151, 40.7)), e)
    ribs = bmesh.new()
    for i in range(24): skin(ribs, [[(-138 + 12 * i + a, 151 + c, z) for a, c in outline(5, 208, 2.4, 3)] for z in (41.3, 42.2)])
    finish("stand_ribs", ribs, b2, None, e); slab("stand_badge", 32, 6, 0.8, 1, 0.3, chrome, up(33, 31, 13.4), e)
    lathe("stand_wheel", [(0, 0), (6, 0), (6, 2.5), (5.4, 3), (0, 3)], b, up(118, 31, 14.2), e, 40); return e

def tablet(M):
    """Tablet face-up in a black case. Origin: its middle."""
    T = L.TABLET; w, d, h = T["w"], T["d"], T["h"]; e = empty("tablet", M); c = plastic("tab_case", "#0e0f10", 0.62, 0.6, 0.5)
    loft("tab_case", [[(a, b, z) for a, b in outline(w + 11 - 2 * i, d + 13 - 2 * i, max(11 - i, 1), 10)] for i, z in ((1.6, 0), (0.4, 0.9), (0, 2.4), (0, h - 1.4), (0.5, h - 0.4), (1.4, h), (2.3, h - 0.1), (2.8, h - 0.7), (2.9, h - 1.6))], c, None, e, smooth=60)
    slab("tab_glass", w + 5, d + 7, 0.6, 8.5, 0.3, gloss("tab_glass", "#040506", 0.06), place((0, 0, h - 1.7)), e, 10); face_uv("tab_screen", w - 9, d - 9, 3, pbr("tab_screen", "#07080b", 0.05), place((0, 0, h - 0.7)), e)
    lathe("tab_cam", [(0, 0), (1.5, 0), (0, 0.02)], pbr("tab_cam", "#15203a", 0.1), place((0, d / 2 - 1.2, h - 1.05)), e, 20); return e

def mug(M):
    """Plain white mug. Origin: middle of its foot; the handle points along +x."""
    r, h = L.MUG["r"], L.MUG["h"]; e = empty("mug", M); c = pbr("ceramic", "#e6e4de", 0.12, Coat_Weight=0.4, Coat_Roughness=0.05, Subsurface_Weight=0.05); q = [(cos(pi * k / 8), sin(pi * k / 8)) for k in range(9)]
    lathe("mug_body", [(0, 3), (r - 9, 3), (r - 8, 0.4), (r - 5.5, 0), (r - 3, 1), (r - 0.8, 4), (r, 9), (r, h - 5)] + [(r - 1.9 + 1.9 * a, h - 1.9 + 1.9 * b) for a, b in q] + [(r - 3.8, h - 8), (r - 4, 14), (r - 7, 8), (r - 14, 6), (0, 5.6)], c, None, e, 128)
    path = [Vector((r - 1.5 + 33 * sup(max(sin(pi * t / 28), 0), 2.7), 0, h * 0.5 + 27 * sup(cos(pi * t / 28), 2.4) + 3)) for t in range(29)]; rings = []
    for i, p in enumerate(path):
        v = (path[min(i + 1, 28)] - path[max(i - 1, 0)]).normalized(); n = Vector((-v.z, 0, v.x)); f = 1 + 0.5 * (abs(i - 14) / 14) ** 6; rings.append([tuple(p + n * 3.9 * cos(a) + Vector((0, 6.6 * f * sin(a), 0))) for a in (2 * pi * k / 20 for k in range(20))])
    loft("mug_handle", rings, c, None, e, smooth=80); return e

def phone(M, image=None, strength=1.0):
    """iPhone XR, face up. Origin: its middle, underside. The picture floats 0.3 mm over the glass, or browsers mix the two up."""
    w, d, h = 75.7, 150.9, 8.3; e = empty("phone", M); al = pbr("ph_frame", "#1c1d20", 0.32, 0.85); k = [(3.4 * (1 - cos(pi / 2 * i / 5)), 3.4 * (1 - sin(pi / 2 * i / 5))) for i in range(6)]
    loft("ph_frame", [[(a, b, z) for a, b in outline(w - 2 * i, d - 2 * i, 11.6 - i, 14)] for i, z in [(j, z) for z, j in k] + [(j, h - z) for z, j in reversed(k)]], al, None, e, smooth=60)
    slab("ph_glass", w - 3.6, d - 3.6, 0.7, 10, 0.5, gloss("ph_glass", "#050506", 0.05), place((0, 0, h - 0.4)), e, 14)
    m = pbr("ph_screen", (0.01,) * 3, 0.06); t, n, l, b = _nodes(m)
    if image: tx = n.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(image); l.new(tx.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = strength
    face_uv("ph_screen", 64.6, 139.8, 7.6, m, place((0, 0, h + 0.6)), e); slab("ph_notch", 34.5, 7.4, 0.05, (3.2, 3.2, 0.3, 0.3), 0.01, pbr("ph_notch", (0.004,) * 3, 0.1), place((0, 139.8 / 2 - 3.6, h + 0.61)), e)
    for y in (30, 45): slab("ph_button", 10.5, 3, 0.7, 1.4, 0.3, al, place((-w / 2 + 0.2, y, h / 2)) @ Matrix.Rotation(-pi / 2, 4, "Y") @ Matrix.Rotation(pi / 2, 4, "Z"), e)
    return e
