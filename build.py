"""Bundle the corridor model into one offline corridor-coded.html.

If blender/out holds the baked corridor, index.html is built as well.
"""
from pathlib import Path
import base64, gzip, json, re

root = Path(__file__).resolve().parent
src = root / "src"
mime = {".jpg": "jpeg", ".png": "png"}
images = {p.stem: f"data:image/{mime[p.suffix]};base64," + base64.b64encode(p.read_bytes()).decode()
          for p in sorted((root / "assets").iterdir()) if p.suffix in mime}
# In the published repository three.js lies next to this script, in the project one level up.
library = next(p for p in (root / "three.js", root.parent / "three.js") if p.exists())
parts = {
    "LIBRARY": library.read_text(encoding="utf-8"),
    "IMAGE_DATA": json.dumps(images),
    **{name.upper(): (src / f"{name}.js").read_text(encoding="utf-8")
       for name in ("engine", "building", "furnishing", "app")},
}
html = (src / "template.html").read_text(encoding="utf-8")
# One pass, so that placeholders inside the inserted sources are never touched.
html = re.sub(r"\b(" + "|".join(parts) + r")\b", lambda m: parts[m[1]], html)
(root / "corridor-coded.html").write_bytes(html.encode())
print(f"corridor-coded.html: {len(html) / 1e6:.1f} MB, {len(images)} images")

baked = root / "blender" / "out"
if (baked / "panorama-corridor.jpg").exists():
    data = lambda raw: base64.b64encode(raw).decode()
    embed = lambda p: f"data:image/{mime[p.suffix]};base64," + data(p.read_bytes())
    content = json.loads((baked / "corridor.json").read_text(encoding="utf-8"))
    used = {m["image"] for m in content["meshes"] if m["kind"] == "picture"}
    folders = [root / "assets", root / "blender" / "assets"]
    pictures = {p.stem: embed(p) for folder in folders for p in sorted(folder.iterdir()) if p.stem in used}
    names = {m["name"] for m in content["meshes"]} | {"pictures", "panorama-kitchen", "panorama-corridor"}
    textures = {name: embed(p) for p in sorted(baked.glob("*.jpg")) if (name := p.stem.removeprefix("bake-")) in names}
    bundle = {"scene": content, "geometry": data(gzip.compress((baked / "corridor.bin").read_bytes(), 9)), "textures": textures}
    parts |= {
        "IMAGE_DATA": json.dumps(pictures) + ";const BAKED=" + json.dumps(bundle),
        "ENGINE": (src / "baked.js").read_text(encoding="utf-8"), "BUILDING": "", "FURNISHING": "",
    }
    html = (src / "template.html").read_text(encoding="utf-8").replace("Licht wird berechnet", "Modell wird geladen")
    html = re.sub(r"\b(" + "|".join(parts) + r")\b", lambda m: parts[m[1]], html)
    (root / "index.html").write_bytes(html.encode())
    print(f"index.html: {len(html) / 1e6:.1f} MB")
