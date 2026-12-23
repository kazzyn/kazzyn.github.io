"""Grey rough shapes at real size, seen from the photo's camera."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from common import *
reset(); g = pbr("grey", (0.45,) * 3, 0.8); dk = pbr("dark", (0.12,) * 3, 0.6); scr = pbr("screen", (0.75,) * 3, 0.9); lt = pbr("light", (0.8,) * 3, 0.7)
D = L.DESK; w = D["x"][1] - D["x"][0]; cx = sum(D["x"]) / 2
slab("top", w, 640, D["lip"], 3, 1, g, place((cx, 320, -D["lip"])))
slab("mat", 1180, 520, 2, 4, 0.5, dk, place((cx, 262, -1.5)))
dw = D["drawer"][1] - D["drawer"][0]; slab("drawer", dw, 18, 160, 1, 1, g, place((sum(D["drawer"]) / 2, 14, -192)))
slab("wall", 2600, 20, 1700, 0.1, 0.1, g, place((L.CORNER_X + 1300, L.WALL_Y + 10, -700)))
slab("wall_l", 20, 1500, 1700, 0.1, 0.1, g, place((L.CORNER_X - 10, L.WALL_Y - 740, -700)))
def screen(n, S, z0):
    e = empty(n, place(S["at"], S["yaw"], S["tilt"], S.get("roll", 0)))
    slab(n + "_b", S["w"], S["h"], 40, 3, 1, dk, Matrix.Translation((0, 0, z0 * MM)) @ Matrix.Rotation(pi / 2, 4, "X") @ Matrix.Translation((0, 0, -40 * MM)), e)
    slab(n + "_s", *S["screen"], 1, 0.5, 0.2, scr, Matrix.Translation((0, 0, (z0 + S.get("up", 0)) * MM)) @ Matrix.Rotation(pi / 2, 4, "X"), e)
A = dict(L.AOC, up=(322.1 - 296.46) / 2 - 6); screen("aoc", A, A["h"] / 2); screen("asus", L.ASUS, 0)
K = L.KEYBOARD; e = empty("kb", place(K["at"], K["yaw"], 1.9))
slab("kb_case", K["w"], K["d"], 17, 5, 1.5, lt, place((0, K["d"] / 2 - 5, 0)), e)
for r, row in enumerate(([1.25, 1.25, 1.25, 6.25, 1.25, 1.25, 1.25, 1.25], [2.25] + [1] * 10 + [2.75], [1.75] + [1] * 11 + [2.25], [1.5] + [1] * 12 + [1.5], [1] * 13 + [2])):
    x = -7.5 * 19.05
    for i, u in enumerate(row):
        kw = u * 19.05; loft(f"key{r}_{i}", [[(px, py, z) for px, py in outline(kw - 1 - s, 18 - s, 1.5, 3)] for z, s in ((0, 0), (9.5, 5))], lt, place((x + kw / 2, (r + .5) * 19.05, 17)), e); x += kw
M = L.MOUSE; slab("mouse", M["w"], M["d"], M["h"], 26, 14, lt, place(M["at"], M["yaw"]), bev=6)
S = L.SPEAKERS
for i, (x, y) in enumerate(S["at"]):
    slab(f"sp{i}", S["w"], S["d"], S["h"], 14, 6, dk, place((x, y + S["d"] / 2, 0)))
    lathe(f"cone{i}", [(0, 0), (19, 0), (19, 2), (0, 2)], lt, place((x, y + 1, 50)) @ Matrix.Rotation(pi / 2, 4, "X"))
T = L.TABLET; slab("tablet", T["w"] + 10, T["d"] + 12, T["h"] - 1, 9, 2, dk, place(T["at"], T["yaw"])); slab("tablet_s", T["w"], T["d"], 1, 5, .3, g, place((*T["at"][:2], T["h"] - 1), T["yaw"]))
U = L.MUG; lathe("mug", [(U["r"] - 4, 0), (U["r"], 4), (U["r"], U["h"]), (U["r"] - 3, U["h"]), (U["r"] - 4, 6), (0, 6)], lt, place(U["at"]))
tube("handle", [(35, 0, 76), (62, 0, 82), (74, 0, 62), (72, 0, 36), (56, 0, 20), (33, 0, 20)], 5.5, lt, place(U["at"], -25))
C = L.COOLER; slab("cooler", C["w"], C["d"], 20, 14, 4, dk, place((C["at"][0], C["at"][1] + C["d"] / 2, 0))); slab("cooler2", 358, 270, 22, 12, 3, dk, place((C["at"][0], C["at"][1] + 14 + 135, 19)))
P = L.LAPTOP; slab("laptop", P["w"], P["d"], P["h"], 8, 1.5, g, place((P["at"][0], P["at"][1] + P["d"] / 2, P["at"][2] - 7), 0, 0))
B = L.LIGHTBAR; slab("bar", B["w"], 24, B["h"], 3, 2, dk, place(B["at"])); slab("clip", 49, 40, 26, 3, 2, dk, place((B["at"][0], B["at"][1] + 14, 416)))
photo_camera(); world((1, 1, 1), 0.55); area("key", (-500, -300, 1200), (0, 300, 0), (600, 600), 14)
render(sys.argv[-1], 2016, 1512, 96)
