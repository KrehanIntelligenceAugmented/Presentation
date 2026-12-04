"""Finish the two story montages (opening/final) that are based on the author's own workshop
flipchart (agenda "AI landscape", kept on purpose): adds the yellow sticky note
"Next steps: Define next steps." to the opening scene and a discreet copyright mark to both,
then writes the small versions and the sentence crop used in chapter 03.

Input:  tools/montage-src/opening-scene.jpg, final-scene.jpg (montages, 1800x2400)
Output: assets/scenes/opening.jpg, opening-small.jpg, opening-sentence.jpg, final.jpg, final-small.jpg
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import make_synthetic as ms
SRC = os.path.join(HERE, "montage-src"); OUT = os.path.join(ms.ASSETS, "scenes")
CROP = (36, 1360, 1792, 2060)          # sentence crop, matches BOXES in index.html
MARK = "© KREHAN | INTELLIGENCE AUGMENTED"

def mark(img):
    f = ImageFont.truetype(os.path.join(ms.FD, "Kalam-Regular.ttf"), 30)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    w = d.textlength(MARK, font=f); x, y = img.width - w - 46, img.height - 52
    d.text((x + 1, y + 1), MARK, font=f, fill=(0, 0, 0, 70)); d.text((x, y), MARK, font=f, fill=(255, 255, 255, 120))
    img.alpha_composite(layer)

def finish(name, out, note):
    rng = np.random.default_rng(4242)
    img = Image.open(os.path.join(SRC, name)).convert("RGBA")
    if note:
        ms.put_card(img, "Next steps:\nDefine next steps.", 1565, 2175, 290, 280, "yellow", rng, key="caveat", size=64,
                    kind="note", pinned=False, rot=6)
    mark(img)
    rgb = img.convert("RGB")
    rgb.save(os.path.join(OUT, out + ".jpg"), quality=84, optimize=True, progressive=True)
    sm = rgb.copy(); sm.thumbnail((800, 1100)); sm.save(os.path.join(OUT, out + "-small.jpg"), quality=80, optimize=True)
    if note: rgb.crop(CROP).save(os.path.join(OUT, "opening-sentence.jpg"), quality=84, optimize=True)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    finish("opening-scene.jpg", "opening", True)
    finish("final-scene.jpg", "final", False)
    print("ok")
