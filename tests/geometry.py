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
        if Path(name).suffix in [".blend", ".glb", ".stl", ".svg", ".pdf", ".ino"]:
            assert (
                archive.read(name)
                == (Path("docs/downloads") / Path(name).name).read_bytes()
            )
