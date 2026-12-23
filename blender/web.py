"""Turn the desk into files for the site: light painted onto the models, hidden faces dropped.
usage: web.py prep DIR | bake DIR room|things|phone|tablet on|off SIZE SAMPLES | export DIR out.glb
DIR holds the working files (web.blend and raw full-size pictures). See web.sh for the whole run."""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from desk import *
import numpy as np
from mathutils.bvhtree import BVHTree
EXPOSURE, LOOK = 0.7, "AgX - Medium High Contrast"
# Where the site's camera can be, in its own metres (y up, floor at 0.013); keep in step with CameraRig.ts.
SEAT = (0.03, 1.26, 0.84)
EYES = [SEAT] + [(SEAT[0] + a, SEAT[1] + b, SEAT[2]) for a, b in ((-.05, .03), (.05, .03), (-.05, -.03), (.05, -.03))] + [(0.72, 1.62, 2.35), (0.55, 1.6, 1.9), (0.3, 1.5, 1.4), (0.12, 1.36, 1.05), (0.12, 1.72, 2.2), (0.08, 1.5, 1.5), (-0.12, 1.24, 0.62), (-0.17, 1.24, 0.6), (-0.05, 1.2, 0.72), (-0.07, 1.14, 0.35), (-0.03, 1.2, 0.5), (0, 1.116, 0.526)]  # the last one took the desk photo
to_blender = lambda p: Vector((p[0], -p[2], p[1] - 0.763))
WEIGHT = dict(wall_back=0.12, wall_left=0.12, floor=0.06, side=0.5, carcass=0.2, drawer=1.35, desk_top=1.2, pull=1.6, lock=1.6, aoc_mark=2.5, lap_=0.6, stand=0.7, kb_caps=1.35, sp_=1.15)  # texture detail per object, 1 = normal
LIVE = ("aoc_screen", "asus_screen", "ph_screen", "tab_screen", "kb_legends")  # drawn by the site itself
LIFT = ("phone", "tablet")  # picked up by the site, so each is a piece of its own

def select(obs, active=None):
    for o in bpy.context.view_layer.objects: o.select_set(False)
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = active or obs[0]

TILE = dict(wall_=0.12, floor=0.15, desk_top=0.04, mat=0.04, side=0.06, carcass=0.06, aoc_border=0.02, asus_border=0.02, kb_plate=0.004, stand=0.03, lap_=0.03)  # cut big flat panels up so the hidden parts drop out
def tile(o):
    """Slice a panel into squares, before its modifiers are applied."""
    step = next((v for k, v in TILE.items() if o.name.startswith(k)), 0)
    if not step or o.type != "MESH": return
    bm = bmesh.new(); bm.from_mesh(o.data); size = [(min(v.co[i] for v in bm.verts), max(v.co[i] for v in bm.verts)) for i in range(3)]
    for i, (lo, hi) in enumerate(size):
        n = int((hi - lo) / step)
        for j in range(1, n + 1 if n > 1 else 0): c = Vector((0, 0, 0)); c[i] = lo + (hi - lo) * j / (n + 1); d = Vector((0, 0, 0)); d[i] = 1; bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=c, plane_no=d, dist=1e-6)
    bm.to_mesh(o.data); bm.free()

def under(o, name):
    while o:
        if o.name == name: return True
        o = o.parent
    return False

def join(name, obs, parent=None):
    """One mesh at the origin (or in `parent`'s space); keeps materials."""
    hub = obs[0]; hub.name = hub.data.name = name
    m = parent.matrix_world if parent else Matrix(); w = hub.matrix_world.copy(); hub.parent = parent; hub.matrix_parent_inverse = Matrix(); hub.matrix_basis = Matrix(); hub.data.transform(m.inverted() @ w)
    bpy.context.view_layer.update(); select(obs, hub); bpy.ops.object.join(); return hub

def seen(obs, eyes):
    """Mark each face the eyes can see (attribute `seen`); turn over flat pieces that face away."""
    V, F, n = [], [], 0
    for o in obs: m = o.matrix_world; V += [m @ v.co for v in o.data.vertices]; F += [[i + n for i in p.vertices] for p in o.data.polygons]; n = len(V)
    tree = BVHTree.FromPolygons(V, F); total = kept = 0
    for o in obs:
        m = o.matrix_world; me = o.data; flags = np.zeros(len(me.polygons), bool); back = 0; R = m.to_3x3()
        for p in me.polygons:
            c = m @ p.center; co = [m @ me.vertices[i].co for i in p.vertices]; co = co[::max(1, len(co) // 6)]; co += [a.lerp(b, 0.5) for a, b in zip(co, co[1:] + co[:1])]; pts = [c] + [c.lerp(v, k) for k in (0.93, 0.5) for v in co]; nrm = R @ p.normal
            for e in eyes:
                for q in pts:
                    d = q - e; L_ = d.length; hit = tree.ray_cast(e, d / L_, L_ + 0.01)
                    if hit[3] is None or hit[3] > L_ - 0.0001: flags[p.index] = True; back += p.area if nrm.dot(d) > 0 else -p.area; break
                if flags[p.index]: break
        if back > 0: me.flip_normals()
        a = me.attributes.new("seen", "BOOLEAN", "FACE"); a.data.foreach_set("value", flags); w = me.attributes.new("weight", "FLOAT", "FACE"); k = next((v for n_, v in WEIGHT.items() if o.name.startswith(n_)), 1.0); w.data.foreach_set("value", np.full(len(me.polygons), k, np.float32)); total += len(flags); kept += int(flags.sum())
    print("INFO: faces", total, "seen", kept)

def unwrap(ob, margin):
    """Lay the seen faces out on one square; the rest collapse to a point."""
    me = ob.data; me.uv_layers.new(name="atlas"); me.uv_layers.active = me.uv_layers["atlas"]; select([ob]); f = np.zeros(len(me.polygons), bool); me.attributes["seen"].data.foreach_get("value", f)
    me.polygons.foreach_set("select", f); me.update(); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_mode(type="FACE"); bpy.ops.object.mode_set(mode="OBJECT"); me.polygons.foreach_set("select", f); bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.smart_project(angle_limit=radians(60), island_margin=0, correct_aspect=False, scale_to_bounds=False); bpy.ops.object.mode_set(mode="OBJECT")
    w = np.zeros(len(me.polygons), np.float32); me.attributes["weight"].data.foreach_get("value", w); cnt = np.zeros(len(me.polygons), np.int32); me.polygons.foreach_get("loop_total", cnt)
    uv = np.zeros(len(me.loops) * 2, np.float32); lay = me.uv_layers["atlas"].uv; lay.foreach_get("vector", uv); k = np.repeat(np.where(f, w, 0), cnt); uv = uv.reshape(-1, 2) * k[:, None]; lay.foreach_set("vector", uv.ravel())
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.pack_islands(margin_method="FRACTION", margin=margin, rotate=True, scale=True, shape_method="CONCAVE"); bpy.ops.object.mode_set(mode="OBJECT")
    lay = me.uv_layers["atlas"].uv; lay.foreach_get("vector", uv := np.zeros(len(me.loops) * 2, np.float32)); q = uv.reshape(-1, 2); starts = np.cumsum(cnt) - cnt; x, y = q[:, 0], q[:, 1]; nxt = np.arange(len(q)) + 1; nxt[starts + cnt - 1] = starts; used = 0.5 * np.abs(np.add.reduceat(x * y[nxt] - x[nxt] * y, starts))[f].sum(); print(f"INFO: {ob.name} faces {f.sum()} fill {used:.2f} range {q.min():.3f} {q.max():.3f}")

def prep(d):
    t = time.time(); reset(); room(); things(step=6); bpy.context.view_layer.update(); obs = [o for o in bpy.context.scene.objects if o.type != "EMPTY"]
    for o in obs:
        if o.type == "MESH" and o.data.uv_layers: o.data.uv_layers[0].name = "UVMap"
    for o in obs: tile(o)
    select(obs); bpy.ops.object.convert(target="MESH"); obs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    live = [o for o in obs if o.name in LIVE]; lift = {g: [o for o in obs if under(o, g) and o not in live] for g in LIFT}; rm = [o for o in obs if under(o, "room")]; th = [o for o in obs if o not in live + sum(lift.values(), []) + rm]; print("INFO: built", len(obs), f"{time.time() - t:.0f}s")
    eyes = [to_blender(p) for p in EYES]; seen(rm + th + [o for o in live if o.name in ("aoc_screen", "asus_screen")], eyes)
    for g in LIFT: P = bpy.data.objects[g]; seen(lift[g], [P.matrix_world @ (Vector(v) * 0.5) for v in ((0, 0, 1), (0.6, 0, 0.8), (-0.6, 0, 0.8), (0, 0.6, 0.8), (0, -0.6, 0.8), (0, -0.95, 0.3), (0.95, 0, 0.3), (-0.95, 0, 0.3), (0, 0.95, 0.3))])
    R = join("room_mesh", rm); T = join("things_mesh", th); print(f"INFO: joined {time.time() - t:.0f}s")
    unwrap(R, 0.0022); unwrap(T, 0.0014)
    for g in LIFT: unwrap(join(g + "_mesh", lift[g], bpy.data.objects[g]), 0.006)
    bpy.ops.wm.save_as_mainfile(filepath=f"{d}/web.blend"); print(f"INFO: prep done {time.time() - t:.0f}s")

def develop(img, w, h, out, denoise=True):
    """Photograph a linear picture flat-on: this denoises it and applies the same colour treatment as the renders."""
    s = bpy.data.scenes.new("flat"); old = bpy.context.scene; bpy.context.window.scene = s; bm = bmesh.new(); f = bm.faces.new([bm.verts.new(v) for v in ((-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0))]); uv = bm.loops.layers.uv.new()
    for lp, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uv].uv = c
    m = bpy.data.materials.new("flat"); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new("ShaderNodeOutputMaterial"); e = t.nodes.new("ShaderNodeEmission"); x = t.nodes.new("ShaderNodeTexImage"); x.image = img; x.interpolation = "Closest"; t.links.new(x.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], o.inputs[0])
    me = bpy.data.meshes.new("flat"); bm.to_mesh(me); ob = bpy.data.objects.new("flat", me); me.materials.append(m); s.collection.objects.link(ob); cd = bpy.data.cameras.new("flat"); cd.type = "ORTHO"; cd.ortho_scale = max(w, h); c = bpy.data.objects.new("flat_cam", cd); c.location = (0, 0, 1); s.collection.objects.link(c); s.camera = c
    s.cycles.pixel_filter_type = "BOX"; s.cycles.filter_width = 0.01; s.cycles.use_adaptive_sampling = False; render(out, w, h, 1, LOOK, EXPOSURE) if denoise else plain(s, out, w, h); bpy.context.window.scene = old; bpy.data.scenes.remove(s); bpy.data.meshes.remove(me); bpy.data.cameras.remove(cd); bpy.data.materials.remove(m)

def plain(s, out, w, h):
    s.render.engine = "CYCLES"; s.cycles.samples = 1; s.cycles.use_denoising = False; s.view_settings.view_transform = "AgX"; s.view_settings.look = LOOK; s.view_settings.exposure = EXPOSURE; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100; s.render.image_settings.file_format = "PNG"; s.render.filepath = out; bpy.ops.render.render(write_still=True)

def gpu(samples):
    s = bpy.context.scene; s.render.engine = "CYCLES"; p = bpy.context.preferences
    if "cycles" not in p.addons: bpy.ops.preferences.addon_enable(module="cycles")
    c = p.addons["cycles"].preferences; c.compute_device_type = "OPTIX"; c.refresh_devices()
    for dev in c.devices: dev.use = dev.type == "OPTIX"
    s.cycles.device = "GPU"; s.cycles.samples = samples; s.cycles.max_bounces = 6; s.cycles.sample_clamp_indirect = 4; return s

def bake(d, group, state, size, samples):
    t = time.time(); bpy.ops.wm.open_mainfile(filepath=f"{d}/web.blend"); ob = bpy.data.objects[group + "_mesh"]
    lights(1.0 if state == "on" else 0)
    if state == "off": bpy.data.materials["bar_lamp"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0
    for o in bpy.context.scene.objects:
        if o.name == "kb_legends" or any(g != group and under(o, g) for g in LIFT): o.hide_render = True
    camera("seat", (0, 0, 0), (0, 1, 0)); c = bpy.context.scene.camera; c.location = to_blender(SEAT); c.rotation_euler = (to_blender((0.09, 0.925, -0.25)) - c.location).to_track_quat("-Z", "Y").to_euler(); s = gpu(samples)
    # In overlapping squares: one 3072 bake needs about 10 GB of memory, a 1024 square under 2.
    T = min(1024, size); P = 32; F = T + 2 * P; img = bpy.data.images.new("bake", F, F, float_buffer=True); whole = np.zeros((size, size, 3), np.uint8)
    for m in filter(None, ob.data.materials): n = m.node_tree.nodes; x = n.new("ShaderNodeTexImage"); x.image = img; n.active = x; x.select = True
    old = next((l for l in ob.data.uv_layers if l.name != "atlas"), None)
    if old: old.active_render = True
    ob.data.uv_layers.active = ob.data.uv_layers["atlas"]; b = s.render.bake; b.view_from = "ACTIVE_CAMERA"; b.margin = 6; b.margin_type = "EXTEND"
    lay = ob.data.uv_layers["atlas"].uv; uv = np.zeros(len(ob.data.loops) * 2, np.float32); lay.foreach_get("vector", uv); uv = uv.reshape(-1, 2)
    for ty in range(size // T):
        for tx in range(size // T):
            lay.foreach_set("vector", ((uv * size - (tx * T - P, ty * T - P)) / F).astype(np.float32).ravel()); ob.data.update(); select([ob]); bpy.ops.object.bake(type="COMBINED", use_clear=True); out = f"{d}/tile_{group}.png"; develop(img, F, F, out)
            q = bpy.data.images.load(out); q.colorspace_settings.name = "Non-Color"; a = np.zeros(F * F * q.channels, np.float32); q.pixels.foreach_get(a); a = a.reshape(F, F, -1)[P:P + T, P:P + T, :3]; whole[ty * T:ty * T + T, tx * T:tx * T + T] = np.round(a * 255); bpy.data.images.remove(q)
    os.remove(out); whole[::-1].tofile(f"{d}/{group}_{state}.rgb"); print(f"INFO: baked {group} {state} {size} in {time.time() - t:.0f}s")

def export(d, out):
    """Seen faces only, one picture per group, screens turned so that forward is their own forward."""
    bpy.ops.wm.open_mainfile(filepath=f"{d}/web.blend"); keep = [bpy.data.objects[g] for g in LIFT]
    for g in ("room", "things") + LIFT:
        o = bpy.data.objects[g + "_mesh"]; bm = bmesh.new(); bm.from_mesh(o.data); k = bm.faces.layers.bool["seen"]; bmesh.ops.delete(bm, geom=[f for f in bm.faces if not f[k]], context="FACES"); bm.to_mesh(o.data); bm.free(); keep.append(o)
        for l in [l.name for l in o.data.uv_layers if l.name != "atlas"]: o.data.uv_layers.remove(o.data.uv_layers[l])
        o.data.materials.clear()
    for n in LIVE:
        o = bpy.data.objects[n]; o.data.materials.clear(); keep.append(o)
        if n in ("aoc_screen", "asus_screen"): m = o.matrix_basis.copy(); o.data.transform(m.to_3x3().to_4x4()); o.matrix_basis = Matrix.Translation(m.to_translation())
    bpy.context.view_layer.update()
    for n in ("aoc_screen", "asus_screen", "kb_legends"): o = bpy.data.objects[n]; w = o.matrix_world.copy(); o.parent = None; o.matrix_world = w
    for o in keep: o.hide_render = False
    select(keep); bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True, export_materials="NONE", export_normals=False, export_yup=True, export_apply=False, export_animations=False, export_meshopt_compression_enable=True)
    print("INFO: exported", os.path.getsize(out) // 1024, "KB")

if __name__ == "__main__":
    mode, d, *rest = sys.argv[sys.argv.index("--") + 1:]
    if mode == "prep": prep(d)
    if mode == "export": export(d, rest[0])
    if mode == "bake": bake(d, rest[0], rest[1], int(rest[2]), int(rest[3]))
