"""Rebuild the editable prop and export it from Blender 5. All coordinates in mm."""

import bpy as b
from math import sin, cos, pi
from pathlib import Path
from mathutils import Vector

b.ops.wm.read_factory_settings(use_empty=True)
scene = b.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 0.001
scene.unit_settings.length_unit = "MILLIMETERS"
root = Path.cwd()
b.context.preferences.filepaths.save_version = 0


def material(name, color, alpha=1, glow=0):
    m = b.data.materials.new(name)
    m.use_nodes = True
    rgb = tuple((v / 255) ** 2.2 for v in bytes.fromhex(color))
    m.diffuse_color = (*rgb, alpha)
    inputs = m.node_tree.nodes.get("Principled BSDF").inputs
    inputs["Base Color"].default_value = (*rgb, 1)
    inputs["Roughness"].default_value = 0.38
    inputs["Alpha"].default_value = alpha
    inputs["Emission Color"].default_value = (*rgb, 1)
    inputs["Emission Strength"].default_value = glow
    if alpha < 1:
        m.surface_render_method = "BLENDED"
    return m


shell = material("Porcelain", "e4e9e3")
trim = material("Alloy", "97a7b0")
dark = material("Graphite", "374454")
black = material("Ink", "101524")
green = material("Phosphor", "72ff19", 1, 1.3)
glass = material("Glass", "60ff27", 0.37, 0.35)
lime = material("Flux", "daff53", 1, 1)
red = material("Signal", "ff3434", 1, 0.4)
blue = material("PCB", "17b6ad")


def finish(o, name, m, r=0):
    o.name = name
    o.data.name = name
    o.data.materials.append(m)
    if r:
        mod = o.modifiers.new("Soft edge", "BEVEL")
        mod.width, mod.segments = r, 5
        b.ops.object.modifier_apply(modifier=mod.name)
    return o


def box(name, m, center, size, r=0):
    b.ops.mesh.primitive_cube_add(size=1, location=center)
    o = b.context.object
    o.dimensions = size
    b.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(o, name, m, r)


def disk(name, m, center, r, h, front=False, edge=0):
    b.ops.mesh.primitive_cylinder_add(
        vertices=64,
        radius=r,
        depth=h,
        location=center,
        rotation=(0, pi / 2 if front else 0, 0),
    )
    return finish(b.context.object, name, m, edge)


def subtract(o, cutter):
    mod = o.modifiers.new("Pocket", "BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.object = cutter
    b.context.view_layer.objects.active = o
    b.ops.object.modifier_apply(modifier=mod.name)
    b.data.objects.remove(cutter, do_unlink=True)


def loft(name, m, rings, hollow=False):
    verts, faces = [], []
    n = 64
    for i, (x, z, r, ry) in enumerate(rings):
        for j in range(n):
            angle = 2 * pi * j / n
            verts.append((x + r * cos(angle), ry * sin(angle), z))
            a = i * n + j
            d = i * n + (j + 1) % n
            if hollow and i == len(rings) // 2:
                if j == 0:
                    faces.extend(
                        [tuple(range(a - n, a)), tuple(reversed(range(a, a + n)))]
                    )
            elif i:
                faces.append((a - n, d - n, d, a))
    if hollow:
        k = len(verts) - n
        for a in range(n):
            d = (a + 1) % n
            faces.append((k + a, k + d, d, a))
    else:
        faces.extend(
            [tuple(reversed(range(n))), tuple(range(len(verts) - n, len(verts)))]
        )
    mesh = b.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    o = b.data.objects.new(name, mesh)
    scene.collection.objects.link(o)
    for p in mesh.polygons:
        p.use_smooth = len(p.vertices) == 4
    return finish(o, name, m)


# Tray, bullnose rear and lift-off service cover
tray = box("01-Tray", shell, (-2.5, 0, 16.5), (161, 88, 33), 3)
# Round the back in profile while keeping square front corners.
notch = box("cut", black, (71.5, 0, 16.5), (20, 94, 42))
subtract(notch, disk("curve", black, (61.5, 0, 16.5), 16.5, 100))
subtract(tray, notch)
subtract(tray, box("cut", black, (-11, 0, 23), (136, 81, 40), 2))
cover = box("02-Cover", shell, (-9.5, 0, 34.5), (147, 88, 3), 1)
subtract(cover, disk("cut", black, (-26, 0, 34), 18, 10))
subtract(cover, box("cut", black, (36, -3, 34), (26, 50, 12), 2))
# Accessory face and three solid decorative lenses
box("03-Fascia", dark, (-85, 0, 17.5), (4, 82, 29), 1.6)
for i, y in enumerate((-26, 0, 26)):
    disk(f"04-Rim-{i + 1}", black, (-88, y, 17.5), 10.7, 2, True, 0.6)
    disk(f"05-Lens-{i + 1}", green, (-89.5, y, 17.5), 8.5, 1, True, 0.45)
loft(
    "06-Grip",
    trim,
    [
        (96, -87, 4, 4),
        (96, -86, 9, 10),
        (96, -83, 14, 15),
        (96, -78, 17, 18),
        (96, -71, 19, 19),
        (92, -53, 18, 18),
        (83, -31, 17, 17),
        (68, -10, 17, 18),
        (53, 0, 17, 19),
    ],
)
# Mounts allow foam adhesive between component and seat.
box("07-Controller-seat", dark, (36, -3, 10), (22, 45, 14), 1)
box("08-Light-seat", trim, (-26, 0, 12.5), (31, 23, 19), 1)
box("E1-StickS3", black, (36, -3, 25.5), (24, 48, 15), 1.8)
box("E1-LCD", black, (36, 2, 33.1), (14, 26, 0.2))
box("E1-Key", red, (36, -19, 33.6), (10, 3, 1.2), 0.5)
box("E2-RGB", blue, (-26, 0, 27), (32, 24, 8), 1)
for x in [-36, -26, -16]:
    box("E2-LED", green, (x, 0, 31.25), (5, 5, 0.5))
ring = disk("09-Collar", trim, (-26, 0, 40), 27, 8, edge=1)
subtract(ring, disk("cut", black, (-26, 0, 40), 24.5, 12))


def dome(r):
    return [
        (-26, 86 + r * sin(i * pi / 40), r * cos(i * pi / 40), r * cos(i * pi / 40))
        for i in range(20)
    ]


bulb = loft(
    "10-Dome",
    glass,
    [(-26, 36, 24, 24)]
    + dome(24)
    + [(-26, 110, 0.75, 0.75), (-26, 108, 0.65, 0.65)]
    + dome(22)[::-1]
    + [(-26, 36, 22, 22)],
    True,
)
loft(
    "11-Core",
    lime,
    [
        (-26, z, r, r)
        for z, r in [
            (36, 20.5),
            (38, 20.5),
            (39, 7),
            (48, 4),
            (54, 8),
            (57, 4),
            (60, 11),
            (65, 15),
            (72, 16),
            (79, 13),
            (83, 8),
            (85, 3),
            (90, 6),
            (93, 3),
            (99, 2),
        ]
    ],
)
# Presentation only, LCD segments in the master
for i, mask in enumerate([57, 64, 6, 79, 7]):
    for j, (u, v, w, h) in enumerate(
        [
            (0, 4, 3, 0.6),
            (1.6, 2, 0.6, 3.4),
            (1.6, -2, 0.6, 3.4),
            (0, -4, 3, 0.6),
            (-1.6, -2, 0.6, 3.4),
            (-1.6, 2, 0.6, 3.4),
            (0, 0, 3, 0.6),
        ]
    ):
        if mask & (1 << j):
            box("E1-Digit", red, (36 + v, 12 - 5 * i - u, 33.25), (h, w, 0.1))
b.ops.object.select_all(action="DESELECT")
for area in b.context.screen.areas:
    if area.type == "VIEW_3D":
        space = area.spaces.active
        space.clip_end = 5000
        space.region_3d.view_distance = 340
        space.region_3d.view_rotation = Vector((0.65, 1, -0.65)).to_track_quat(
            "-Z", "Y"
        )
        space.shading.color_type = "MATERIAL"
        space.overlay.show_overlays = False
b.ops.wm.save_as_mainfile(filepath=str(root / "models/blender/C137.blend"))
for o in scene.objects:
    if o.name[0].isdigit():
        o.select_set(True)
        b.ops.wm.stl_export(
            filepath=str(root / f"models/stl/{o.name}.stl"),
            export_selected_objects=True,
        )
        o.select_set(False)
# glTF units are metres. Blender's exporter ignores scene.unit_settings.scale_length.
for o in scene.objects:
    o.location *= 0.001
    o.scale *= 0.001
b.ops.export_scene.gltf(
    filepath=str(root / "models/glb/C137.glb"), export_format="GLB", export_apply=True
)
