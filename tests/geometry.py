from pathlib import Path
from itertools import combinations
from zipfile import ZipFile
import numpy as np
import pymupdf
import trimesh
import manifold3d as mf

scene = trimesh.load("models/glb/C137.glb")
np.testing.assert_allclose(scene.extents * 1000, [205, 197, 88], atol=0.001)
solids = {}
for name in scene.graph.nodes_geometry:
    matrix, geom = scene.graph[name]
    if name.startswith("E") and name not in ["E1-StickS3", "E2-RGB"]:
        continue
    part = scene.geometry[geom].copy().apply_transform(matrix)
    part.vertices = np.round(part.vertices[:, [0, 2, 1]] * [1000, -1000, 1000], 4)
    if name[0].isdigit():
        mesh = trimesh.load("models/stl/" + name + ".stl")
        np.testing.assert_allclose(mesh.bounds, part.bounds, atol=0.001)
        assert mesh.is_volume and mesh.body_count == 1, name
        part = mesh
    else:
        np.testing.assert_allclose(
            part.extents, [24, 48, 15] if name.startswith("E1") else [32, 24, 8]
        )
        part = trimesh.creation.box(extents=part.extents).apply_translation(
            part.bounds.mean(axis=0)
        )
    solid = mf.Manifold(
        mf.Mesh(
            np.array(part.vertices, dtype="float32"),
            np.array(part.faces, dtype="uint32"),
        )
    )
    assert solid.status() == mf.Error.NoError, name
    solids[name] = solid
assert len(solids) == 17
for a, b in combinations(solids, 2):
    vol = (solids[a] ^ solids[b]).volume()
    assert vol < 0.001, (a, b, vol)
print("15 closed parts and 2 component envelopes. No volume overlaps above 0.001 mm³.")
prints = {}
for name in solids:
    if name.startswith("E"):
        continue
    mesh = trimesh.load("models/print/" + name + "-print.stl")
    assert mesh.is_volume and mesh.body_count == 1, name
    np.testing.assert_allclose(mesh.bounds[0], 0, atol=0.001)
    np.testing.assert_allclose(mesh.volume, solids[name].volume(), rtol=1e-4)
    # A flat face must rest on the bed, not an edge or a curve.
    low = (mesh.triangles[:, :, 2] < 0.001).all(axis=1)
    assert mesh.area_faces[low].sum() > 100, (name, mesh.area_faces[low].sum())
    prints[name] = mesh
plated = []
for file in sorted(Path("models/print").glob("*.3mf")):
    plate = trimesh.load(file)
    assert (plate.bounds[0] >= [4.999, 4.999, -0.001]).all(), file
    assert (plate.bounds[1][:2] <= 215.001).all(), file
    boxes = []
    for node in plate.graph.nodes_geometry:
        matrix, geom = plate.graph[node]
        part = plate.geometry[geom].copy().apply_transform(matrix)
        np.testing.assert_allclose(part.extents, prints[geom].extents, atol=0.001)
        for other in boxes:
            gap = np.maximum(part.bounds[0] - other[1], other[0] - part.bounds[1])
            assert gap[:2].max() >= 5.999, (file, geom)
        boxes.append(part.bounds)
        plated.append(geom)
assert sorted(plated) == sorted(prints), plated
print("15 print files lie flat. Every part is on one plate, 6 mm apart.")
for name, w, h in [("A4", 297, 210), ("Letter", 279.4, 215.9), ("C137", 297, 210)]:
    pdf = pymupdf.open("docs/downloads/" + name + ".pdf")
    assert len(pdf) == (11 if name == "C137" else 1)
    for page in pdf:
        unit = 25.4 / 72
        np.testing.assert_allclose(
            [page.rect.width * unit, page.rect.height * unit], [w, h], atol=0.001
        )
        boxes = [d["rect"] for d in page.get_drawings()]
        assert any(abs(b.width * unit - 50) < 0.001 and b.height == 0 for b in boxes)
        if "BP-11" in page.get_text():
            for x, y in [(147, 88), (82, 29)]:
                assert any(
                    abs(b.width * unit - x) < 0.01 and abs(b.height * unit - y) < 0.01
                    for b in boxes
                )
print("PDF sizes, rulers and 1:1 template outlines pass.")
with ZipFile("docs/downloads/C137.zip") as archive:
    assert archive.testzip() is None
    for name in archive.namelist():
        assert archive.read(name) == Path(name).read_bytes()
        if Path(name).suffix in [".blend", ".glb", ".stl", ".3mf", ".svg", ".pdf", ".ino"]:
            assert (
                archive.read(name)
                == (Path("docs/downloads") / Path(name).name).read_bytes()
            )
