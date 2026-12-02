"""Blender test sahnesi: parlak turuncu yildiz + cam kure, Cycles GPU ile render.
Calistir: blender.exe -b -P test_sahne.py -- <cikti.png>
"""
import bpy, sys, math, time

out = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "//test.png"

# Bos sahne
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

# GPU (OptiX > CUDA) ac
prefs = bpy.context.preferences.addons["cycles"].preferences
backend = None
for b in ("OPTIX", "CUDA"):
    try:
        prefs.compute_device_type = b
        prefs.refresh_devices()
        if any(d.type == b for d in prefs.devices):
            backend = b
            break
    except TypeError:
        pass
for d in prefs.devices:
    d.use = d.type == backend
sc.render.engine = "CYCLES"
sc.cycles.device = "GPU" if backend else "CPU"
sc.cycles.samples = 96
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
print("CIHAZ:", backend, [d.name for d in prefs.devices if d.use])

# Zemin
bpy.ops.mesh.primitive_plane_add(size=40)
zm = bpy.data.materials.new("zemin"); zm.use_nodes = True
bsdf = zm.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.02, 0.02, 0.03, 1)
bsdf.inputs["Roughness"].default_value = 0.25
bpy.context.object.data.materials.append(zm)

# Turuncu yildiz (5 kollu, kalinlastirilmis)
import bmesh
me = bpy.data.meshes.new("yildiz"); ob = bpy.data.objects.new("yildiz", me)
sc.collection.objects.link(ob)
bm = bmesh.new()
pts = []
for i in range(10):
    r = 1.0 if i % 2 == 0 else 0.42
    a = math.pi / 2 + i * math.pi / 5
    pts.append(bm.verts.new((r * math.cos(a), 0, r * math.sin(a))))
face = bm.faces.new(pts)
ext = bmesh.ops.extrude_face_region(bm, geom=[face])
for v in [e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)]:
    v.co.y += 0.25
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.to_mesh(me); bm.free()
ob.location = (-0.9, 0, 1.25); ob.rotation_euler = (0, 0, math.radians(-20))
bev = ob.modifiers.new("bevel", "BEVEL"); bev.width = 0.04; bev.segments = 3
ym = bpy.data.materials.new("yildiz"); ym.use_nodes = True
b = ym.node_tree.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = (1.0, 0.35, 0.05, 1)
b.inputs["Metallic"].default_value = 0.6
b.inputs["Roughness"].default_value = 0.2
b.inputs["Emission Color"].default_value = (1.0, 0.3, 0.02, 1)
b.inputs["Emission Strength"].default_value = 1.5
me.materials.append(ym)

# Cam kure
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.75, location=(1.2, 0.6, 0.75), segments=64, ring_count=32)
bpy.ops.object.shade_smooth()
cm = bpy.data.materials.new("cam"); cm.use_nodes = True
c = cm.node_tree.nodes["Principled BSDF"]
c.inputs["Transmission Weight"].default_value = 1.0
c.inputs["Roughness"].default_value = 0.0
c.inputs["IOR"].default_value = 1.45
bpy.context.object.data.materials.append(cm)

# Isiklar
bpy.ops.object.light_add(type="AREA", location=(3, -3, 5)); L = bpy.context.object
L.data.energy = 900; L.data.size = 4; L.data.color = (0.75, 0.85, 1.0)
L.rotation_euler = (math.radians(40), 0, math.radians(45))
bpy.ops.object.light_add(type="POINT", location=(-2.5, 2, 2)); P = bpy.context.object
P.data.energy = 400; P.data.color = (1.0, 0.5, 0.2)

# Dunya (koyu mavi)
w = bpy.data.worlds.new("dunya"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.01, 0.015, 0.04, 1)

# Kamera
bpy.ops.object.camera_add(location=(0, -6.5, 2.2), rotation=(math.radians(78), 0, 0))
sc.camera = bpy.context.object
sc.camera.data.lens = 40
sc.camera.data.dof.use_dof = True
sc.camera.data.dof.focus_object = ob
sc.camera.data.dof.aperture_fstop = 2.8

sc.render.filepath = out
t = time.time()
bpy.ops.render.render(write_still=True)
print(f"RENDER OK {out} {time.time() - t:.1f} sn")
