"""Build krehan-intelligence-augmented-standalone.html: every local asset (images in markup and
in JS strings, the font) is replaced statically by a base64 data: URI. No external files, no
runtime path swapping, so no broken image can flash up when the file is opened via file://."""
import base64, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
MIME = {".jpg": "image/jpeg", ".ttf": "font/ttf"}

def data_uri(rel):
    with open(os.path.join(ROOT, rel), "rb") as fh:
        return f"data:{MIME[os.path.splitext(rel)[1]]};base64," + base64.b64encode(fh.read()).decode()

paths = sorted(set(re.findall(r'assets/[A-Za-z0-9_./-]+\.(?:jpg|ttf)', src)), key=len, reverse=True)
out = src
for p in paths:
    out = out.replace(p, data_uri(p))
left = re.findall(r'assets/[A-Za-z0-9_./-]+\.(?:jpg|png|ttf)', out)
assert not left, left
dst = os.path.join(ROOT, "krehan-intelligence-augmented-standalone.html")
open(dst, "w", encoding="utf-8").write(out)
print(dst, len(paths), "assets inlined,", round(os.path.getsize(dst) / 1e6, 1), "MB")
