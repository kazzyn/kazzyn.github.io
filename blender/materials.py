"""Materials made from noise, so nothing is downloaded. Object coordinates are metres."""
from common import *

def _nodes(m):
    t = m.node_tree; return t, t.nodes, t.links, t.nodes["Principled BSDF"]

def _noise(t, scale, stretch=(1, 1, 1), detail=4, rough=0.5, distort=0.0):
    tc = t.nodes.new("ShaderNodeTexCoord"); mp = t.nodes.new("ShaderNodeMapping"); n = t.nodes.new("ShaderNodeTexNoise")
    mp.inputs["Scale"].default_value = stretch; n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail; n.inputs["Roughness"].default_value = rough; n.inputs["Distortion"].default_value = distort
    t.links.new(tc.outputs["Object"], mp.inputs[0]); t.links.new(mp.outputs[0], n.inputs["Vector"]); return n

def _bump(t, height, b, strength, dist, chain=None):
    k = t.nodes.new("ShaderNodeBump"); k.inputs["Strength"].default_value = strength; k.inputs["Distance"].default_value = dist * MM
    t.links.new(height, k.inputs["Height"])
    if chain: t.links.new(chain, k.inputs["Normal"])
    t.links.new(k.outputs[0], b.inputs["Normal"]); return k.outputs[0]

def _ramp(t, src, stops):
    r = t.nodes.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
    while len(e) < len(stops): e.new(0.5)
    for q, (p, c) in zip(e, stops): q.position = p; q.color = (*c, 1) if len(c) == 3 else c
    t.links.new(src, r.inputs[0]); return r

def _lin(h): return tuple(((int(h[i:i + 2], 16) / 255 + 0.055) / 1.055) ** 2.4 for i in (1, 3, 5))

def plastic(name, color, rough=0.5, grain=0.35, size=0.45):
    """Moulded plastic with the fine spark-eroded grain monitors have."""
    m = pbr(name, color, rough); t, n, l, b = _nodes(m); g = _noise(t, 1 / (size * MM), detail=2); _bump(t, g.outputs[0], b, grain, 0.06); return m

def hatch(name, color, rough=0.46, pitch=1.9):
    """The woven diagonal relief on the outer panels of the AOC's back."""
    m = plastic(name, color, rough, 0.25); t, n, l, b = _nodes(m); chain = b.inputs["Normal"].links[0].from_socket
    tc = n.new("ShaderNodeTexCoord"); waves = []
    for ang in (52, -38):
        mp = n.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, radians(ang), 0); w = n.new("ShaderNodeTexWave"); w.bands_direction = "X"
        w.inputs["Scale"].default_value = 1 / (pitch * MM) / 3.18 * (1 if ang > 0 else 0.6); l.new(tc.outputs["Object"], mp.inputs[0]); l.new(mp.outputs[0], w.inputs["Vector"]); waves.append(w)
    x = n.new("ShaderNodeMath"); x.operation = "MULTIPLY"; l.new(waves[0].outputs[1], x.inputs[0]); l.new(waves[1].outputs[1], x.inputs[1])
    _bump(t, x.outputs[0], b, 0.55, 0.22, chain); return m

def beech(name="beech", along="x"):
    """The desk's laminate: pale pinkish beech, long soft bands and short dark flecks."""
    m = pbr(name, (0.7, 0.5, 0.35), 0.36); t, n, l, b = _nodes(m); s = lambda a, c: {"x": (a, c, c), "y": (c, a, c), "z": (c, c, a)}[along]
    band = _noise(t, 1, s(1.4, 26), 4, 0.5, 0.9); fine = _noise(t, 1, s(4, 330), 6, 0.6, 0.25); fleck = _noise(t, 1, s(190, 1700), 1, 0.5); patch = _noise(t, 1, s(6, 45), 3)
    a = n.new("ShaderNodeMath"); a.operation = "MULTIPLY_ADD"; a.inputs[1].default_value = 0.55; l.new(fine.outputs[0], a.inputs[0])
    a2 = n.new("ShaderNodeMath"); a2.operation = "MULTIPLY"; a2.inputs[1].default_value = 0.5; l.new(band.outputs[0], a2.inputs[0]); l.new(a2.outputs[0], a.inputs[2])
    col = _ramp(t, a.outputs[0], [(0.33, _lin("#b58b5e")), (0.45, _lin("#cda273")), (0.56, _lin("#d9b283")), (0.72, _lin("#e5c498"))])
    f = _ramp(t, fleck.outputs[0], [(0.60, (0, 0, 0)), (0.66, (1, 1, 1))]); pm = _ramp(t, patch.outputs[0], [(0.45, (0, 0, 0)), (0.62, (1, 1, 1))])
    k = n.new("ShaderNodeMath"); k.operation = "MULTIPLY"; l.new(f.outputs[0], k.inputs[0]); l.new(pm.outputs[0], k.inputs[1])
    k2 = n.new("ShaderNodeMath"); k2.operation = "MULTIPLY"; k2.inputs[1].default_value = 0.5; l.new(k.outputs[0], k2.inputs[0])
    mix = n.new("ShaderNodeMix"); mix.data_type = "RGBA"; l.new(k2.outputs[0], mix.inputs[0]); l.new(col.outputs[0], mix.inputs[6]); mix.inputs[7].default_value = (*_lin("#9a6f50"), 1); l.new(mix.outputs[2], b.inputs["Base Color"])
    _bump(t, fine.outputs[0], b, 0.12, 0.08); return m

def panel(name, image=None, strength=1.0):
    """Anti-glare LCD. Switched off it is a dark, softly blurred mirror; `image` lights it up."""
    m = pbr(name, (0.006, 0.0065, 0.008), 0.3); t, n, l, b = _nodes(m); b.inputs["IOR"].default_value = 1.52
    g = _noise(t, 1 / (0.16 * MM), detail=1); _bump(t, g.outputs[0], b, 0.10, 0.02)
    if image:
        tx = n.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(image); tx.extension = "EXTEND"; l.new(tx.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = strength
    return m
