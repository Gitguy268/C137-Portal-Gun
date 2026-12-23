from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import json
from shutil import copyfile

dest = Path("docs/downloads")
with ZipFile(dest / "C137.zip", "w", ZIP_DEFLATED) as z:
    for folder in ["models", "blueprints", "firmware", "instructions", "references"]:
        for f in sorted(Path(folder).rglob("*")):
            if f.name.startswith(".") or f.suffix not in [
                ".blend",
                ".glb",
                ".stl",
                ".3mf",
                ".svg",
                ".pdf",
                ".ino",
                ".md",
            ]:
                continue
            z.write(f)
            copyfile(f, dest / f.name)
    for name in ["README.md", "LICENSE"]:
        if Path(name).exists():
            z.write(name)
Path("docs/scripts/files.json").write_text(
    json.dumps(
        sorted(f.name for f in dest.iterdir() if f.suffix in [".stl", ".3mf"])
    )
)
