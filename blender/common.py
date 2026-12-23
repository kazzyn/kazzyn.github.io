"""Small helpers shared by the desk scripts. All sizes go in as mm and come out as metres."""
import bpy, bmesh, os, sys
from math import radians, sin, cos, tan, exp, pi
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.dirname(__file__))
import layout as L

MM = 0.001

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def place(at=(0, 0, 0), yaw=0, tilt=0, roll=0):
    return Matrix.Translation(Vector(at) * MM) @ Matrix.Rotation(radians(yaw), 4, "Z") @ Matrix.Rotation(radians(tilt), 4, "X") @ Matrix.Rotation(radians(roll), 4, "Y")

def finish(name, bm, mat=None, M=None, parent=None, smooth=35):
    me = bpy.data.meshes.new(name); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    if mat: me.materials.append(mat)
    if parent: ob.parent = parent
    if M: ob.matrix_basis = M
    if smooth:
        me.shade_smooth(); me.set_sharp_from_angle(angle=radians(smooth))
        wn = ob.modifiers.new("flat faces stay flat", "WEIGHTED_NORMAL"); wn.keep_sharp = True; wn.weight = 100
    return ob

def empty(name, M=None, parent=None):
    ob = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(ob)
    if parent: ob.parent = parent
    if M: ob.matrix_basis = M
    return ob

def outline(w, h, r, seg=8):
    """Rounded rectangle, counter-clockwise, centred. r is one radius or four (bl, br, tr, tl)."""
    r = (r,) * 4 if isinstance(r, (int, float)) else r; pts = []
    for (sx, sy, a), q in zip(((-1, -1, 180), (1, -1, 270), (1, 1, 0), (-1, 1, 90)), r):
        cx, cy = sx * (w / 2 - q), sy * (h / 2 - q)
        n = seg if q > 0.01 else 0
        pts += [(cx + q * cos(radians(a + 90 * i / max(n, 1))), cy + q * sin(radians(a + 90 * i / max(n, 1)))) for i in range(n + 1)]
    return pts

def loft(name, rings, mat=None, M=None, parent=None, caps=True, smooth=35):
    """Skin between rings of equal length; each ring is a list of 3D points in mm."""
    bm = bmesh.new(); vs = [[bm.verts.new(Vector(p) * MM) for p in ring] for ring in rings]; n = len(rings[0])
    for a, b in zip(vs, vs[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    if caps: bm.faces.new(vs[0][::-1]); bm.faces.new(vs[-1])
    return finish(name, bm, mat, M, parent, smooth)

def slab(name, w, d, h, r=2, edge=0.6, mat=None, M=None, parent=None, seg=8, bev=3):
    """Rounded-corner slab standing on z=0 with softened top and bottom edges."""
    e = min(edge, h / 2 - 0.01); steps = [(e * (1 - cos(pi / 2 * i / bev)), e * (1 - sin(pi / 2 * i / bev))) for i in range(bev + 1)]
    prof = [(ins, z) for z, ins in steps] + [(ins, h - z) for z, ins in reversed(steps)]
    q = r if isinstance(r, (int, float)) else None
    rings = [[(x, y, z) for x, y in outline(w - 2 * i, d - 2 * i, max(q - i, 0.05) if q is not None else [max(k - i, 0.05) for k in r], seg)] for i, z in prof]
    return loft(name, rings, mat, M, parent)

def lathe(name, prof, mat=None, M=None, parent=None, seg=64, smooth=35, caps=True):
    """Spin (radius, z) points round z."""
    rings = [[(max(r, 0.001) * cos(2 * pi * i / seg), max(r, 0.001) * sin(2 * pi * i / seg), z) for i in range(seg)] for r, z in prof]
    return loft(name, rings, mat, M, parent, caps, smooth)

def tube(name, pts, r, mat=None, M=None, parent=None, res=6):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r * MM; cu.bevel_resolution = res; cu.use_fill_caps = True
    sp = cu.splines.new("NURBS"); sp.points.add(len(pts) - 1); sp.use_endpoint_u = True; sp.order_u = 4
    for p, q in zip(sp.points, pts): p.co = (*(Vector(q) * MM), 1)
    ob = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(ob)
    if mat: cu.materials.append(mat)
    if parent: ob.parent = parent
    if M: ob.matrix_basis = M
    return ob

def pbr(name, color, rough=0.5, metal=0.0, **inputs):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    c = color if not isinstance(color, str) else [((int(color[i:i + 2], 16) / 255 + 0.055) / 1.055) ** 2.4 if int(color[i:i + 2], 16) > 10 else int(color[i:i + 2], 16) / 255 / 12.92 for i in (1, 3, 5)]
    b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    for k, v in inputs.items(): b.inputs[k.replace("_", " ")].default_value = v
    return m

def camera(name, at, target=None, lens=None, R=None):
    cd = bpy.data.cameras.new(name); ob = bpy.data.objects.new(name, cd); bpy.context.scene.collection.objects.link(ob); cd.sensor_width = 36; cd.clip_start = 0.01
    if lens: cd.lens = lens
    if R: ob.matrix_world = Matrix.Translation(Vector(at) * MM) @ Matrix(R).to_4x4() @ Matrix.Rotation(pi / 2, 4, "X")
    else: ob.location = Vector(at) * MM; ob.rotation_euler = (Vector(target) * MM - ob.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = ob
    return ob

def photo_camera():
    return camera("photo", L.CAMERA["at"], R=L.CAMERA["R"], lens=36 * L.FOCAL_PX / L.PHOTO[0])

def area(name, at, target, size, power, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, "AREA"); ld.shape = "RECTANGLE"; ld.size, ld.size_y = size[0] * MM, size[1] * MM; ld.energy = power; ld.color = color
    ob = bpy.data.objects.new(name, ld); bpy.context.scene.collection.objects.link(ob); ob.location = Vector(at) * MM
    ob.rotation_euler = (Vector(target) * MM - ob.location).to_track_quat("-Z", "Y").to_euler()
    return ob

def world(color, strength):
    w = bpy.data.worlds.new("world"); bpy.context.scene.world = w; w.use_nodes = True
    b = w.node_tree.nodes["Background"]; b.inputs[0].default_value = (*color, 1); b.inputs[1].default_value = strength

def render(path, w, h, samples=128, look="AgX - Medium High Contrast", exposure=0):
    s = bpy.context.scene; s.render.engine = "CYCLES"; p = bpy.context.preferences
    if "cycles" not in p.addons: bpy.ops.preferences.addon_enable(module="cycles")
    c = p.addons["cycles"].preferences; c.compute_device_type = "OPTIX"; c.refresh_devices(); gpu = False
    for dev in c.devices: dev.use = dev.type == "OPTIX"; gpu |= dev.use
    s.cycles.device = "GPU" if gpu else "CPU"; s.cycles.samples = samples; s.cycles.use_denoising = True; s.cycles.denoiser = "OPENIMAGEDENOISE"; s.cycles.max_bounces = 8
    s.view_settings.view_transform = "AgX"; s.view_settings.look = look; s.view_settings.exposure = exposure
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100
    s.render.image_settings.file_format = "PNG"; s.render.filepath = path; bpy.ops.render.render(write_still=True)
    print("RENDERED", path, "gpu" if gpu else "cpu")
