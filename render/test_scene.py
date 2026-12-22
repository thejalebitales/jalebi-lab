"""Render-speed test for Jalebi Tales lab. Placeholder figures only, no real art.
Usage: python render/test_scene.py ENGINE SAMPLES WIDTH HEIGHT FRAMES
ENGINE: WORKBENCH | EEVEE | CYCLES
"""
import bpy, math, sys, time, os

engine = sys.argv[1].upper()
samples = int(sys.argv[2])
W, H = int(sys.argv[3]), int(sys.argv[4])
NFRAMES = int(sys.argv[5])

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.resolution_percentage = 100


def mat(c):
    m = bpy.data.materials.new("m")
    m.diffuse_color = c
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs[0].default_value = c
    return m


def prim(kind, loc, scale, color, parent=None):
    if kind == "sphere":
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, location=loc)
    elif kind == "cyl":
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, location=loc)
    else:
        bpy.ops.mesh.primitive_plane_add(location=loc, size=1)
    o = bpy.context.object
    o.scale = scale
    bpy.ops.object.shade_smooth()
    o.data.materials.append(mat(color))
    if parent:
        o.parent = parent
    return o


def pivot(parent, loc):
    p = bpy.data.objects.new("p", None)
    bpy.context.collection.objects.link(p)
    p.parent = parent
    p.location = loc
    return p


def person(x, col):
    root = bpy.data.objects.new("root", None)
    bpy.context.collection.objects.link(root)
    root.location = (x, 0, 0)
    skin = (0.8, 0.6, 0.45, 1)
    prim("cyl", (0, 0, 1.3), (0.35, 0.25, 0.5), col, root)
    prim("sphere", (0, 0, 2.1), (0.3, 0.3, 0.32), skin, root)
    prim("sphere", (0, 0, 2.3), (0.33, 0.3, 0.2), (0.1, 0.05, 0.05, 1), root)
    arms, legs = [], []
    for s in (-1, 1):
        a = pivot(root, (s * 0.42, 0, 1.7))
        prim("cyl", (0, 0, -0.35), (0.08, 0.08, 0.35), skin, a)
        arms.append(a)
        l = pivot(root, (s * 0.15, 0, 0.85))
        prim("cyl", (0, 0, -0.4), (0.1, 0.1, 0.42), col, l)
        legs.append(l)
    return root, arms, legs


cols = [(0.8, 0.1, 0.3, 1), (0.1, 0.5, 0.7, 1)]
for i, x in enumerate((-0.8, 0.8)):
    r, a, l = person(x, cols[i])
    for f in range(1, 25):
        t = f / 24 * 2 * math.pi * 2
        for o, v in ((a[0], 0.6), (a[1], -0.6), (l[0], -0.5), (l[1], 0.5)):
            o.rotation_euler.x = math.sin(t) * v
            o.keyframe_insert("rotation_euler", frame=f)
        r.location.z = abs(math.sin(t)) * 0.05
        r.keyframe_insert("location", frame=f)

prim("plane", (0, 0, 0), (12, 12, 1), (0.9, 0.8, 0.5, 1))
bpy.ops.object.camera_add(location=(0, -9, 1.6), rotation=(math.radians(88), 0, 0))
sc.camera = bpy.context.object
bpy.ops.object.light_add(type="SUN", location=(3, -3, 6))
bpy.context.object.data.energy = 3
bpy.context.object.rotation_euler = (0.8, 0.2, 0.5)
sc.world = bpy.data.worlds.new("w")
sc.world.color = (0.6, 0.7, 0.9)
sc.render.image_settings.file_format = "PNG"

if engine == "WORKBENCH":
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light = "STUDIO"
    sc.display.shading.color_type = "MATERIAL"
elif engine == "CYCLES":
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
else:
    for name in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):  # name differs by Blender version
        try:
            sc.render.engine = name
            break
        except TypeError:
            continue
    sc.eevee.taa_render_samples = samples

out = os.path.join(os.getcwd(), "out")
os.makedirs(out, exist_ok=True)
times = []
for n in range(NFRAMES):
    sc.frame_set(1 + n % 24)
    sc.render.filepath = os.path.join(out, f"{engine}_{n:03d}.png")
    t = time.time()
    bpy.ops.render.render(write_still=True)
    times.append(time.time() - t)

steady = times[1:] if len(times) > 1 else times
print(f"RESULT engine={engine} samples={samples} size={W}x{H} blender={bpy.app.version_string} "
      f"first={times[0]:.1f}s steady_avg={sum(steady)/len(steady):.1f}s per frame")
