"""Bundle the corridor model into one offline index.html."""
from pathlib import Path
import base64, json, re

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
(root / "index.html").write_bytes(html.encode())
print(f"index.html: {len(html) / 1e6:.1f} MB, {len(images)} images")
