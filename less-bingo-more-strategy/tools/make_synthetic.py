"""
Synthetic workshop photographs for KREHAN | INTELLIGENCE AUGMENTED.

Everything is rendered from scratch (no real photographs): room, moderation
boards with metal frames, flipcharts, crumpled paper, moderation cards,
sticky notes, pins, several handwritings, marker strokes, perspective,
light fall-off, depth blur, foreground table, lens distortion,
chromatic aberration, sensor noise and a discreet "synthetic" mark.

Output (assets/):
  workshop-board-01..06.jpg (+ -thumb.jpg)   six boards of ONE fictitious hospital leadership retreat
                                             (same seminar room, same materials, phone-camera look)
  optional ("open"/"final"): scenes/synthetic-*.jpg, a fully synthetic variant of the story scenes
  (the app uses the photo montages built by tools/finish_montages.py instead)

Usage: python3 tools/make_synthetic.py
"""
import json, math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ASSETS = os.path.join(ROOT, "assets")
FD = os.path.join(HERE, "fonts")
os.makedirs(os.path.join(ASSETS, "workshop"), exist_ok=True); os.makedirs(os.path.join(ASSETS, "scenes"), exist_ok=True)

FONTS = {
    "kalam": "Kalam-Regular.ttf", "kalamb": "Kalam-Bold.ttf", "caveat": "Caveat.ttf",
    "patrick": "PatrickHand-Regular.ttf", "gochi": "GochiHand-Regular.ttf", "indie": "IndieFlower-Regular.ttf",
    "shadows": "ShadowsIntoLight.ttf", "arch": "ArchitectsDaughter-Regular.ttf", "marker": "PermanentMarker-Regular.ttf",
}
_fc = {}
def F(key, size):
    k = (key, int(size))
    if k not in _fc:
        _fc[k] = ImageFont.truetype(os.path.join(FD, FONTS[key]), int(size))
    return _fc[k]

INK = {"black": (32, 33, 40), "blue": (28, 58, 140), "green": (26, 102, 62), "red": (178, 40, 44), "grey": (70, 70, 78)}
CARD = {"yellow": (240, 214, 112), "pink": (236, 154, 172), "blue": (152, 192, 226), "green": (172, 210, 142),
        "orange": (242, 172, 98), "white": (246, 244, 236), "violet": (192, 168, 216)}
NOTE = {"yellow": (248, 228, 104), "pink": (246, 156, 184), "blue": (146, 204, 236), "green": (184, 226, 134), "orange": (250, 184, 96)}

# ------------------------------------------------------------------ noise & paper
def fnoise(w, h, cells, rng):
    cw = max(2, int(cells * w / max(w, h)) + 2); ch = max(2, int(cells * h / max(w, h)) + 2)
    a = (rng.random((ch, cw)) * 255).astype(np.uint8)
    return np.asarray(Image.fromarray(a).resize((w, h), Image.BICUBIC)).astype(np.float32) / 255 - .5

def grain(w, h, amp, rng, blur=0):
    n = rng.normal(0, amp, (h, w)).astype(np.float32)
    if blur:
        n = np.asarray(Image.fromarray(np.clip(n + 128, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur))).astype(np.float32) - 128
    return n

def paper(w, h, base, rng, crumple=1.0, grid=None, folds=2, fiber=6):
    arr = np.ones((h, w, 3), np.float32) * np.array(base, np.float32)
    if grid:
        g, col = grid
        im = Image.fromarray(arr.astype(np.uint8)); d = ImageDraw.Draw(im)
        for x in range(int(g * .6), w, g): d.line([(x, 0), (x, h)], fill=col, width=2)
        for y in range(int(g * .6), h, g): d.line([(0, y), (w, y)], fill=col, width=2)
        arr = np.asarray(im.filter(ImageFilter.GaussianBlur(.6))).astype(np.float32)
    arr += (grain(w, h, fiber, rng, 1.0) + grain(w, h, fiber * .4, rng))[..., None]
    if crumple:
        hm = fnoise(w, h, 5, rng) * 1.0 + fnoise(w, h, 11, rng) * .5 + fnoise(w, h, 26, rng) * .22
        gy, gx = np.gradient(hm)
        s = (-gx * .8 - gy * .6); s = s / (np.std(s) + 1e-6)
        arr *= (1 + .028 * crumple * s)[..., None]
        if folds:
            fl = Image.new("L", (w, h), 128); d = ImageDraw.Draw(fl)
            for _ in range(folds):
                if rng.random() < .5:
                    y = rng.uniform(.25, .8) * h; y2 = y + rng.uniform(-.05, .05) * h
                    d.line([(0, y), (w, y2)], fill=105, width=3); d.line([(0, y + 3), (w, y2 + 3)], fill=150, width=3)
                else:
                    x = rng.uniform(.2, .8) * w; x2 = x + rng.uniform(-.05, .05) * w
                    d.line([(x, 0), (x2, h)], fill=105, width=3); d.line([(x + 3, 0), (x2 + 3, h)], fill=150, width=3)
            fa = np.asarray(fl.filter(ImageFilter.GaussianBlur(2.2))).astype(np.float32) - 128
            arr *= (1 + fa / 128 * .12 * crumple)[..., None]
    yy = np.linspace(0, 1, h)[:, None]; xx = np.linspace(0, 1, w)[None, :]
    arr *= (1.02 - .06 * yy - .03 * (xx - .4) ** 2)[..., None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")

# ------------------------------------------------------------------ handwriting
def wrap(text, font, maxw):
    out = []
    for para in text.split("\n"):
        line = ""
        for w in para.split(" "):
            t = (line + " " + w).strip()
            if font.getlength(t) <= maxw or not line: line = t
            else: out.append(line); line = w
        out.append(line)
    return out

def fit(text, key, maxw, maxh, size, lh=1.08, minsize=18):
    while size > minsize:
        f = F(key, size); lines = wrap(text, f, maxw)
        if max(f.getlength(l) for l in lines) <= maxw and len(lines) * size * lh <= maxh: return lines, size
        size -= 2
    f = F(key, minsize); return wrap(text, f, maxw), minsize

def hand_mask(lines, key, size, rng, align="center", lh=1.08, wobble=1.6, slant=0.0):
    f = F(key, size)
    lw = [f.getlength(l) for l in lines]
    W = int(max(lw) + size * .8); H = int(len(lines) * size * lh + size * .7)
    m = Image.new("L", (W, H), 0)
    for i, line in enumerate(lines):
        x = (W - lw[i]) / 2 if align == "center" else size * .3
        y = size * .15 + i * size * lh + rng.uniform(-1, 1) * size * .03
        for word in line.split(" "):
            ww = int(f.getlength(word) + size * .5); wh = int(size * 1.5)
            wi = Image.new("L", (max(ww, 4), wh), 0); d = ImageDraw.Draw(wi); cx = size * .2
            for ch in word:
                d.text((cx, size * .1 + rng.uniform(-1, 1) * size * .035), ch, font=f, fill=int(rng.uniform(215, 255)))
                cx += f.getlength(ch) * rng.uniform(.99, 1.03)
            wi = wi.rotate(rng.uniform(-wobble, wobble) + slant, resample=Image.BICUBIC, expand=False)
            m.paste(wi, (int(x - size * .2), int(y)), wi)
            x += f.getlength(word + " ")
    a = np.asarray(m.filter(ImageFilter.GaussianBlur(.7))).astype(np.float32)
    a *= .82 + .18 * (fnoise(W, H, 40, rng) + .5)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def ink_on(img, mask, xy, color):
    layer = Image.new("RGBA", mask.size, color + (0,)); layer.putalpha(mask)
    img.alpha_composite(layer, (int(xy[0]), int(xy[1])))

def write(img, text, box, key, size, color, rng, align="center", lh=1.08, wobble=1.6, slant=0):
    x, y, w, h = box
    lines, s = fit(text, key, w, h, size, lh)
    m = hand_mask(lines, key, s, rng, align, lh, wobble, slant)
    px = x + (w - m.width) / 2 if align == "center" else x - s * .3
    ink_on(img, m, (px, y + (h - m.height) / 2), INK[color] if isinstance(color, str) else color)

def strokes(img, rng, color, width, fn):
    """fn(draw) draws marker strokes on a mask; adds texture + blur, composited with ink colour."""
    m = Image.new("L", img.size, 0); fn(ImageDraw.Draw(m), width)
    a = np.asarray(m.filter(ImageFilter.GaussianBlur(.9))).astype(np.float32)
    a *= .8 + .2 * (fnoise(img.width, img.height, 90, rng) + .5)
    layer = Image.new("RGBA", img.size, INK[color] + (0,)); layer.putalpha(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
    img.alpha_composite(layer)

def wobbly(pts, rng, amp=3, n=12):
    out = []
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        for i in range(n):
            t = i / n; out.append((x1 + (x2 - x1) * t + rng.uniform(-amp, amp), y1 + (y2 - y1) * t + rng.uniform(-amp, amp)))
    out.append(pts[-1]); return out

def arrow(d, w, a, b, rng):
    pts = wobbly([a, b], rng, 2, 10); d.line(pts, fill=255, width=w, joint="curve")
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    for s in (-1, 1):
        d.line([b, (b[0] - 34 * math.cos(ang + s * .45), b[1] - 34 * math.sin(ang + s * .45))], fill=255, width=w)

def ellipse_stroke(d, w, box, rng, turns=1.12):
    x0, y0, x1, y1 = box; cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    pts = []; st = rng.uniform(0, 6.28)
    for i in range(90):
        t = st + turns * 6.283 * i / 89; r = 1 + .03 * math.sin(i * .3)
        pts.append((cx + rx * r * math.cos(t), cy + ry * r * math.sin(t)))
    d.line(pts, fill=255, width=w, joint="curve")

# ------------------------------------------------------------------ cards / notes / pins
def card(w, h, color, rng, kind="card", oval=False):
    base = np.array((CARD if kind == "card" else NOTE)[color], np.float32) * .95
    yy = np.linspace(0, 1, h)[:, None]; xx = np.linspace(0, 1, w)[None, :]
    body = base[None, None, :] * (1.03 - .06 * yy - .03 * xx)[..., None]
    body += (grain(w, h, 4, rng, 1.0) + grain(w, h, 2, rng))[..., None]
    if kind == "note":
        body[: int(h * .16)] *= .975                       # adhesive strip
        curl = np.clip((yy - .72) / .28, 0, 1) ** 2         # lifted lower part
        body *= (1 - .10 * curl * (0.6 + .4 * xx))[..., None]
    else:
        body[-12:] *= np.linspace(1, .9, 12)[:, None, None]
    im = Image.fromarray(np.clip(body, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    if oval:
        m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).ellipse((2, 2, w - 3, h - 3), fill=255)
        im.putalpha(m.filter(ImageFilter.GaussianBlur(1)))
    elif kind == "note":
        m = Image.new("L", (w, h), 255); d = ImageDraw.Draw(m)
        c = int(w * rng.uniform(.04, .09)); d.polygon([(w, h - c), (w, h), (w - c, h)], fill=0)
        im.putalpha(m)
    return im

def pin(img, x, y, rng, color=None):
    color = color or random.choice([(196, 38, 40), (34, 80, 168), (28, 28, 30), (232, 230, 222), (40, 140, 70), (230, 180, 30)])
    r = 15
    sh = Image.new("L", img.size, 0); ImageDraw.Draw(sh).ellipse((x - r + 8, y - r + 11, x + r + 8, y + r + 11), fill=150)
    shadow(img, sh.filter(ImageFilter.GaussianBlur(6)))
    d = ImageDraw.Draw(img)
    d.ellipse((x - r, y - r, x + r, y + r), fill=color + (255,))
    hl = tuple(min(255, c + 80) for c in color)
    d.ellipse((x - r * .5, y - r * .62, x + r * .02, y - r * .12), fill=hl + (255,))

def shadow(img, mask, color=(22, 20, 18)):
    layer = Image.new("RGBA", img.size, color + (0,)); layer.putalpha(mask); img.alpha_composite(layer)

def place(img, item, cx, cy, rot, sh=(7, 12, 10, .5)):
    it = item.rotate(rot, resample=Image.BICUBIC, expand=True)
    x, y = int(cx - it.width / 2), int(cy - it.height / 2)
    dx, dy, bl, op = sh
    m = Image.new("L", img.size, 0); m.paste(it.split()[3], (x + dx, y + dy))
    shadow(img, m.filter(ImageFilter.GaussianBlur(bl)).point(lambda v: int(v * op)))
    img.alpha_composite(it, (x, y))

def put_card(img, text, cx, cy, w, h, color, rng, key="kalam", size=56, ink="black", rot=None, kind="card",
             pinned=True, oval=False, lh=1.06, bold=False):
    rot = rng.uniform(-2.4, 2.4) if rot is None else rot
    c = card(w, h, color, rng, kind, oval)
    padx = w * (.15 if oval else .08); pady = h * (.18 if oval else .12)
    if kind == "note": pady = min(h * .16, w * .11); padx = w * .07
    top = max(pady, 46) if (pinned and kind == "card" and not oval) else pady   # keep the pin head clear of the writing
    write(c, text, (padx, top, w - 2 * padx, h - top - pady), key, size, ink, rng, lh=lh)
    place(img, c, cx, cy, rot, (7, 13, 11, .5) if kind == "card" else (6, 16, 14, .45))
    if pinned:
        a = math.radians(-rot); px = cx + (-(h / 2 - 24)) * -math.sin(a); py = cy - (h / 2 - 24) * math.cos(a)
        pin(img, int(px + rng.uniform(-8, 8)), int(py), rng)
    return (cx - w / 2, cy - h / 2, w, h)

def tape(img, x, y, w, h, rot, rng):
    t = np.ones((h, w, 4), np.float32) * np.array([228, 216, 182, 150], np.float32)
    t[..., :3] += grain(w, h, 6, rng, 1)[..., None]
    ti = Image.fromarray(np.clip(t, 0, 255).astype(np.uint8), "RGBA").rotate(rot, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(ti, (int(x - ti.width / 2), int(y - ti.height / 2)))

# ------------------------------------------------------------------ boards
def pinboard(w, h, rng, felt=(150, 156, 160), frame=30):
    a = np.ones((h, w, 3), np.float32) * np.array(felt, np.float32)
    a += grain(w, h, 7, rng, .8)[..., None]
    a += (fnoise(w, h, 7, rng) * 12)[..., None]
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    d = ImageDraw.Draw(img)
    for i in range(frame):                       # aluminium frame with bevel
        t = i / frame; c = int(212 - 60 * abs(t - .35))
        d.rectangle((i, i, w - 1 - i, h - 1 - i), outline=(c, c + 2, c + 6, 255))
    d.rectangle((frame, frame, w - frame, h - frame), outline=(110, 112, 116, 255), width=2)
    return img

def flipchart(w, h, rng, grid=True, base=(242, 241, 236)):
    bar = 70
    img = Image.new("RGBA", (w, h + bar), (0, 0, 0, 0))
    sheet = paper(w - 40, h - 10, base, rng, crumple=1.1, grid=(46, (178, 198, 222)) if grid else None, folds=1, fiber=5)
    for k in range(3, 0, -1):                   # pages underneath
        under = Image.new("RGBA", (w - 40, h - 10), tuple(int(c * (.96 - k * .02)) for c in base) + (255,))
        img.alpha_composite(under, (20 + k * 2, bar - 6 + k * 3))
    img.alpha_composite(sheet.convert("RGBA"), (20, bar - 6))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, w, bar), radius=12, fill=(58, 60, 66, 255))
    d.rectangle((0, bar - 16, w, bar), fill=(44, 46, 50, 255))
    for x in (w * .22, w * .78): d.rounded_rectangle((x - 26, bar - 30, x + 26, bar + 26), radius=6, fill=(30, 31, 34, 255))
    d.line((14, 10, w - 14, 10), fill=(110, 112, 120, 255), width=3)
    return img, (20, bar - 6)

# ------------------------------------------------------------------ perspective & scene
def coeffs(src, dst):
    """PIL PERSPECTIVE coefficients mapping output (dst) -> input (src)."""
    A, B = [], []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); B.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); B.append(v)
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()

def fwd(src, dst):
    c = coeffs(dst, src)  # maps src -> dst
    def f(x, y):
        a, b, cc, d, e, ff, g, h = c; den = g * x + h * y + 1
        return ((a * x + b * y + cc) / den, (d * x + e * y + ff) / den)
    return f

def room(W, H, rng, wall=(214, 208, 198), floor_y=None, floor=(96, 94, 100), window="left"):
    yy = np.linspace(0, 1, H)[:, None]; xx = np.linspace(0, 1, W)[None, :]
    a = np.ones((H, W, 3), np.float32) * np.array(wall, np.float32)
    wx = .05 if window == "left" else .95
    glow = np.exp(-(((xx - wx) / .55) ** 2 + ((yy - .3) / .7) ** 2))
    a *= (.86 + .2 * glow)[..., None]
    a += (fnoise(W, H, 4, rng) * 10 + grain(W, H, 3, rng, 1))[..., None]
    if floor_y:
        fy = int(floor_y * H)
        fl = np.ones((H - fy, W, 3), np.float32) * np.array(floor, np.float32)
        fl += grain(W, H - fy, 9, rng, .7)[..., None]
        fl *= np.linspace(.92, 1.05, H - fy)[:, None, None]
        a[fy:] = fl
        a[fy - 6:fy + 4] *= .8                      # skirting shadow
        a[fy - 26:fy - 6] = a[fy - 26:fy - 6] * .2 + np.array((236, 234, 228), np.float32) * .8  # skirting board
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB").convert("RGBA")

def legs(img, quad, floor_px, kind, rng):
    d = ImageDraw.Draw(img)
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = quad
    col = (64, 66, 72, 255)
    if kind == "pinboard":
        for t in (.12, .88):
            bx = x3 + (x2 - x3) * t; by = y3 + (y2 - y3) * t
            d.line([(bx, by - 30), (bx, floor_px)], fill=col, width=22)
            d.ellipse((bx - 70, floor_px - 12, bx + 70, floor_px + 12), fill=(48, 50, 54, 255))
    else:
        cx = (x2 + x3) / 2; by = (y2 + y3) / 2
        d.line([(cx - 60, by - 40), (x3 - 60, floor_px)], fill=col, width=18)
        d.line([(cx + 60, by - 40), (x2 + 60, floor_px)], fill=col, width=18)
        d.line([(cx, by - 40), (cx + 20, floor_px - 40)], fill=(50, 52, 56, 255), width=14)

ROOM_WALL = (212, 206, 196)          # one seminar room for the whole (fictitious) session
ROOM_FLOOR = (92, 90, 96)

def window_strip(img, rng, side="left", frac=.11):
    """Bright, slightly overexposed window edge with a mullion - same room on every board."""
    W, H = img.size
    w = int(W * frac); x0 = 0 if side == "left" else W - w
    a = np.ones((H, w, 3), np.float32) * np.array((246, 247, 244), np.float32)
    a += grain(w, H, 2, rng, 1)[..., None]
    t = np.linspace(0, 1, w)[None, :] if side == "left" else np.linspace(1, 0, w)[None, :]
    a *= (1.0 - .05 * t)[..., None]
    win = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(win)
    fx = w - 26 if side == "left" else 4
    d.rectangle((fx, 0, fx + 22, H), fill=(198, 196, 190, 255))          # frame
    d.rectangle((0, int(H * .46), w, int(H * .46) + 18), fill=(206, 204, 198, 255))  # transom
    win = win.filter(ImageFilter.GaussianBlur(3.5))
    img.alpha_composite(win, (x0, 0))

def table_fg(img, rng, top, cup_x=.2, marker_x=.62, sheet_x=.42):
    """Out-of-focus table edge in the foreground: laminate, paper cup, marker, handout."""
    W, H = img.size
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    h = H - top
    a = np.ones((h, W, 3), np.float32) * np.array((224, 222, 216), np.float32)
    a *= np.linspace(1.02, .82, h)[:, None, None]
    a += grain(W, h, 3, rng, 1)[..., None]
    lay.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA"), (0, top))
    d = ImageDraw.Draw(lay)
    d.rectangle((0, top - 10, W, top + 4), fill=(170, 168, 162, 255))     # table edge
    d.line((0, top - 10, W, top - 10), fill=(240, 240, 236, 255), width=3)
    # handout sheet
    sh = Image.new("RGBA", (int(W * .32), int(h * 1.3)), (246, 246, 242, 255)); sd = ImageDraw.Draw(sh)
    for k in range(9): sd.line((40, 60 + k * 34, sh.width - 60 - (k % 3) * 70, 60 + k * 34), fill=(150, 150, 156, 255), width=6)
    sh = sh.rotate(rng.uniform(-14, -6), expand=True, resample=Image.BICUBIC)
    lay.alpha_composite(sh, (int(W * sheet_x), top + 26))
    # marker pen
    mk = Image.new("RGBA", (360, 46), (0, 0, 0, 0)); md = ImageDraw.Draw(mk)
    md.rounded_rectangle((0, 4, 270, 42), radius=14, fill=(34, 34, 38, 255))
    md.rounded_rectangle((262, 0, 360, 46), radius=16, fill=(40, 70, 160, 255))
    mk = mk.rotate(rng.uniform(8, 22), expand=True, resample=Image.BICUBIC)
    lay.alpha_composite(mk, (int(W * marker_x), top + int(h * .25)))
    # paper cup
    cx = int(W * cup_x); cw, ch = 190, 250; cy = H - ch + 40
    d.polygon([(cx, cy), (cx + cw, cy), (cx + cw - 28, cy + ch), (cx + 28, cy + ch)], fill=(244, 242, 236, 255))
    d.polygon([(cx + 8, cy + 70), (cx + cw - 8, cy + 70), (cx + cw - 20, cy + 150), (cx + 20, cy + 150)], fill=(150, 108, 70, 255))
    d.ellipse((cx - 4, cy - 26, cx + cw + 4, cy + 26), fill=(232, 230, 224, 255))
    d.ellipse((cx + 10, cy - 16, cx + cw - 10, cy + 16), fill=(70, 46, 30, 255))
    sm = Image.new("L", (W, H), 0); sm.paste(lay.split()[3], (0, -18))
    shadow(img, sm.filter(ImageFilter.GaussianBlur(30)).point(lambda v: int(v * .35)))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(10)))

def camera(rgb, rng, tilt=0.0, k1=.045, ca=.0009):
    """Phone-camera look: slight tilt, barrel distortion, lateral chromatic aberration,
    luminance-dependent sensor noise, mild processing (denoise + sharpen), tone curve."""
    from scipy.ndimage import map_coordinates
    a = np.asarray(rgb).astype(np.float32) / 255
    H, W = a.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    cx, cy = (W - 1) / 2, (H - 1) / 2; r0 = math.hypot(cx, cy)
    th = math.radians(tilt); ct, st = math.cos(th), math.sin(th)
    xn, yn = (xx - cx) / r0, (yy - cy) / r0
    xr, yr = xn * ct - yn * st, xn * st + yn * ct
    r2 = xr * xr + yr * yr
    zoom = 1 + k1 * .55 + abs(math.sin(th)) * .9
    out = np.empty_like(a)
    for c, s in zip(range(3), (1 + ca, 1.0, 1 - ca)):
        f = (1 + k1 * r2) * s / zoom
        out[..., c] = map_coordinates(a[..., c], [cy + yr * f * r0, cx + xr * f * r0], order=1, mode="reflect")
    lum = out.mean(axis=2, keepdims=True)
    sig = .010 + .022 * (1 - lum)
    n = rng.normal(0, 1, (H, W, 1)).astype(np.float32) * sig
    chroma = np.stack([np.asarray(Image.fromarray(np.clip(rng.normal(128, 40, (H // 2, W // 2)), 0, 255).astype(np.uint8))
                       .resize((W, H), Image.BILINEAR).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32) / 255 - .5
                       for _ in range(2)], -1)
    out = out + n
    out[..., 0] += chroma[..., 0] * .018; out[..., 2] += chroma[..., 1] * .018
    out = .022 + out * .968                          # lifted blacks (phone HDR)
    out = .5 + (out - .5) * 1.05                     # gentle contrast
    img = Image.fromarray(np.clip(out * 255, 0, 255).astype(np.uint8))
    img = img.filter(ImageFilter.GaussianBlur(.6)).filter(ImageFilter.UnsharpMask(radius=1.6, percent=55, threshold=2))
    return img

_WM = None
def watermark(img, text="Synthetisches Beispiel · Synthetic example"):
    global _WM
    if _WM is None:
        for p in ("/System/Library/Fonts/Helvetica.ttc", "/System/Library/Fonts/Supplemental/Arial.ttf"):
            if os.path.exists(p): _WM = ImageFont.truetype(p, 22); break
        else: _WM = ImageFont.load_default()
    im = img.convert("RGBA"); lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    tw = d.textlength(text, font=_WM); x, y = im.width - tw - 26, im.height - 44
    d.rounded_rectangle((x - 12, y - 6, x + tw + 12, y + 30), radius=6, fill=(0, 0, 0, 70))
    d.text((x, y), text, font=_WM, fill=(255, 255, 255, 190))
    im.alpha_composite(lay); return im.convert("RGB")

def compose(board, quad, size, rng, out, floor_y=None, kind="pinboard", window="left", wall=ROOM_WALL,
            dof=("y", .0), light=(.2, .25), warm=(1.04, 1.0, .94), expo=1.0, table=None, win_strip=None,
            tilt=0.0, mark=True):
    W, H = size
    img = room(W, H, rng, wall, floor_y, floor=ROOM_FLOOR, window=window)
    if win_strip: window_strip(img, rng, win_strip)
    if floor_y: legs(img, quad, int(floor_y * H) + 40, kind, rng)
    bw, bh = board.size
    c = coeffs([(0, 0), (bw, 0), (bw, bh), (0, bh)], quad)
    warped = board.transform((W, H), Image.PERSPECTIVE, c, Image.BICUBIC)
    sm = Image.new("L", (W, H), 0); sm.paste(warped.split()[3], (26, 34))
    shadow(img, sm.filter(ImageFilter.GaussianBlur(34)).point(lambda v: int(v * .42)))
    img.alpha_composite(warped)
    rgb = img.convert("RGB")
    axis, amt = dof
    if amt:
        bl = rgb.filter(ImageFilter.GaussianBlur(2.4))
        g = np.linspace(0, 1, W if axis == "x" else H); g = np.clip((g - (1 - amt)) / amt, 0, 1) ** 1.5
        m = (g[None, :] * np.ones((H, 1))) if axis == "x" else (g[:, None] * np.ones((1, W)))
        rgb = Image.composite(bl, rgb, Image.fromarray((m * 255).astype(np.uint8)))
    if table:
        t = rgb.convert("RGBA"); table_fg(t, rng, int(table * H)); rgb = t.convert("RGB")
    a = np.asarray(rgb).astype(np.float32)
    yy = np.linspace(0, 1, H)[:, None]; xx = np.linspace(0, 1, W)[None, :]
    lx, ly = light
    lamp = 1.07 - .17 * np.sqrt((xx - lx) ** 2 + (yy - ly) ** 2)
    glare = .05 * np.exp(-(((xx - lx) / .18) ** 2 + ((yy - ly) / .12) ** 2))      # soft reflection of the ceiling light
    vig = 1 - .26 * (((xx - .5) * 1.6) ** 2 + ((yy - .5) * 1.4) ** 2)
    a = a * (lamp * vig * expo)[..., None] + (glare * 255)[..., None]
    a *= np.array(warm, np.float32)
    rgb = camera(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), rng, tilt=tilt)
    if mark: rgb = watermark(rgb)
    rgb.save(os.path.join(ASSETS, out), quality=84, optimize=True, progressive=True)
    return rgb, fwd([(0, 0), (bw, 0), (bw, bh), (0, bh)], quad)

def thumb(img, name):
    t = img.copy(); t.thumbnail((520, 700)); t.save(os.path.join(ASSETS, name), quality=80, optimize=True)

HANDS = ["kalam", "caveat", "patrick", "gochi", "indie", "shadows", "arch"]
OUT = "workshop-board-{:02d}.jpg"
def save_pair(n, img): thumb(img, OUT.format(n).replace(".jpg", "-thumb.jpg"))

# ============================================================ BOARD 01  Leadership & Accountability (moderation board, cards in two columns)
def board01():
    rng = np.random.default_rng(101); random.seed(101)
    b = pinboard(1500, 1900, rng, felt=(146, 154, 162))
    put_card(b, "LEADERSHIP & ACCOUNTABILITY", 750, 170, 1060, 150, "white", rng, key="marker", size=64, rot=-.6)
    items = [("Verantwortung übernehmen", "pink"), ("Leadership stärken", "yellow"), ("Ownership fördern", "blue"),
             ("Commitment sicherstellen", "green"), ("Vorbildfunktion wahrnehmen", "orange"), ("Empowerment ermöglichen", "violet"),
             ("Führungskultur weiterentwickeln", "yellow"), ("Verantwortung gemeinsam tragen", "pink")]
    for i, (t, c) in enumerate(items):
        col, row = i % 2, i // 2
        cx = 430 + col * 640 + rng.uniform(-40, 40) + (40 if row % 2 else 0)
        cy = 470 + row * 335 + rng.uniform(-30, 30)
        put_card(b, t, cx, cy, 520, 230, c, rng, key=HANDS[i % len(HANDS)], size=70, ink=random.choice(["black", "blue", "black"]))
    W, H = 1500, 2000
    quad = [(230, 210), (1400, 150), (1430, 1720), (250, 1770)]
    img, _ = compose(b, quad, (W, H), rng, OUT.format(1), floor_y=.9, light=(.18, .2), win_strip="left", tilt=-.8, dof=("x", .12))
    save_pair(1, img)

# ============================================================ BOARD 02  Communication & Collaboration (flipchart, sticky notes)
def board02():
    rng = np.random.default_rng(202); random.seed(202)
    fc, (ox, oy) = flipchart(1300, 1820, rng, grid=True)
    write(fc, "Communication & Collaboration", (ox + 80, oy + 70, 1080, 140), "kalamb", 84, "blue", rng, wobble=1)
    strokes(fc, rng, "blue", 7, lambda d, w: d.line(wobbly([(ox + 140, oy + 225), (ox + 1100, oy + 215)], rng, 2), fill=255, width=w))
    items = [("Silos aufbrechen", "yellow"), ("Kommunikationsstrategie etablieren", "pink"),
             ("Abteilungsübergreifende Zusammenarbeit stärken", "green"), ("Schnittstellen optimieren", "blue"),
             ("Synergien nutzen", "pink"), ("Stakeholder besser einbinden", "orange"),
             ("Transparenz schaffen", "yellow"), ("Alle Beteiligten abholen", "blue")]
    pos = [(340, 430), (910, 450), (330, 740), (920, 730), (350, 1040), (900, 1050), (330, 1340), (910, 1350)]
    for (t, c), (x, y), k in zip(items, pos, ["gochi", "caveat", "kalam", "patrick", "indie", "caveat", "arch", "kalam"]):
        put_card(fc, t, ox + x + rng.uniform(-15, 15), oy + y + rng.uniform(-12, 12), 480, 250, c, rng,
                 key=k, size=64, kind="note", pinned=False, rot=rng.uniform(-5, 5))
    strokes(fc, rng, "red", 7, lambda d, w: ellipse_stroke(d, w, (ox + 630, oy + 1190, ox + 1190, oy + 1510), rng))
    write(fc, "!!", (ox + 1120, oy + 1110, 120, 120), "marker", 90, "red", rng)
    W, H = 1500, 2000
    quad = [(260, 200), (1250, 170), (1300, 1640), (230, 1610)]
    img, _ = compose(fc, quad, (W, H), rng, OUT.format(2), floor_y=.86, kind="flipchart", window="left",
                     dof=("x", .25), light=(.22, .2), table=.88, tilt=.9)
    save_pair(2, img)

# ============================================================ BOARD 03  Patient Experience & Quality (kraft paper, cluster, dot voting)
def board03():
    rng = np.random.default_rng(303); random.seed(303)
    b = pinboard(2000, 1500, rng, felt=(140, 146, 150))
    kraft = paper(1880, 1380, (196, 166, 124), rng, crumple=1.3, folds=2, fiber=7).convert("RGBA")
    b.alpha_composite(kraft, (60, 60))
    for x in (120, 1880): pin(b, x, 100, rng)
    cx, cy = 1000, 720
    put_card(b, "Patient Experience & Quality", cx, cy, 560, 300, "white", rng, key="marker", size=58, oval=True, pinned=False, rot=-2)
    pin(b, cx, cy - 120, rng)
    items = [("Patientenzentrierung stärken", "yellow"), ("Patient Journey optimieren", "green"), ("Versorgungsqualität verbessern", "blue"),
             ("Exzellenz leben", "pink"), ("Patientensicherheit fördern", "yellow"), ("Qualität sichtbar machen", "orange"),
             ("Serviceorientierung ausbauen", "green"), ("Versorgung ganzheitlich denken", "blue")]
    spots = []
    for i, (t, c) in enumerate(items):
        ang = -math.pi / 2 + i * 2 * math.pi / 8 + rng.uniform(-.12, .12)
        spots.append((cx + 720 * math.cos(ang), cy + 470 * math.sin(ang)))
    strokes(b, rng, "black", 6, lambda d, w: [d.line(wobbly([(cx + 300 * math.cos(math.atan2(y - cy, x - cx)), cy + 170 * math.sin(math.atan2(y - cy, x - cx))), ((x + cx) / 2 + (x - cx) * .25, (y + cy) / 2 + (y - cy) * .25)], rng, 2), fill=255, width=w) for x, y in spots])
    for (t, c), (x, y), i in zip(items, spots, range(8)):
        put_card(b, t, x, y, 440, 200, c, rng, key=HANDS[(i + 2) % 7], size=60, ink="black" if i % 3 else "blue")
    d = ImageDraw.Draw(b)
    for (x, y), n in zip(spots, [3, 1, 4, 0, 2, 0, 5, 1]):          # dot-voting stickers
        for k in range(n):
            px, py = x + 120 + k * 34 - 60, y + 72
            d.ellipse((px - 14, py - 14, px + 14, py + 14), fill=(214, 46, 60, 255) if k % 2 else (36, 150, 84, 255))
    W, H = 2000, 1500
    quad = [(150, 150), (1860, 230), (1840, 1270), (130, 1330)]
    img, _ = compose(b, quad, (W, H), rng, OUT.format(3), light=(.25, .15), dof=("x", .3), tilt=-.5)
    save_pair(3, img)

# ============================================================ BOARD 04  Operational Excellence (flipchart table, empty "Wer?" column)
def board04():
    rng = np.random.default_rng(404); random.seed(404)
    fc, (ox, oy) = flipchart(1300, 1820, rng, grid=False, base=(244, 243, 239))
    write(fc, "Operational Excellence", (ox + 80, oy + 60, 1100, 150), "marker", 86, "black", rng, wobble=.8)
    L, R, T = ox + 70, ox + 1190, oy + 250
    cols = [L, L + 660, L + 900, R]; rows = [T, T + 110] + [T + 110 + k * 172 for k in range(1, 9)]
    def tbl(d, w):
        for x in cols: d.line(wobbly([(x, T), (x, rows[-1])], rng, 2), fill=255, width=w)
        for y in rows: d.line(wobbly([(L, y), (R, y)], rng, 2), fill=255, width=w)
    strokes(fc, rng, "black", 6, tbl)
    for txt, x0, x1 in [("Thema", cols[0], cols[1]), ("Wer?", cols[1], cols[2]), ("Bis wann?", cols[2], cols[3])]:
        write(fc, txt, (x0 + 10, T + 10, x1 - x0 - 20, 90), "kalamb", 58, "blue", rng)
    items = [("Prozesse verschlanken", "yellow"), ("Effizienzpotenziale heben", "pink"), ("Ressourcen optimal einsetzen", "green"),
             ("Doppelstrukturen vermeiden", "orange"), ("Agilität erhöhen", "blue"), ("Performance verbessern", "yellow"),
             ("Nachhaltige Strukturen schaffen", "pink"), ("Low-Hanging Fruits identifizieren", "green")]
    for i, (t, c) in enumerate(items):
        put_card(fc, t, cols[0] + 330 + rng.uniform(-14, 14), rows[1] + 86 + i * 172 + rng.uniform(-6, 6), 590, 146, c, rng,
                 key=["patrick", "kalam", "gochi", "caveat", "patrick", "kalam", "gochi", "kalam"][i], size=56, kind="note", pinned=False, rot=rng.uniform(-2.5, 2.5))
    write(fc, "?", (cols[1] + 50, rows[3] + 10, 140, 150), "kalam", 110, "black", rng)
    write(fc, "?", (cols[1] + 70, rows[7] + 10, 140, 150), "gochi", 100, "red", rng)
    W, H = 1500, 2000
    quad = [(170, 150), (1330, 210), (1300, 1700), (200, 1670)]
    img, _ = compose(fc, quad, (W, H), rng, OUT.format(4), floor_y=.9, kind="flipchart", light=(.25, .3), dof=("x", .2),
                     expo=1.02, table=.9, win_strip="right", tilt=-.6)
    save_pair(4, img)

# ============================================================ BOARD 05  Digital Transformation & Innovation (mind map)
def board05():
    rng = np.random.default_rng(505); random.seed(505)
    b = pinboard(1500, 1900, rng, felt=(152, 158, 164))
    sheet = paper(1400, 1800, (240, 239, 233), rng, crumple=1.0, folds=1).convert("RGBA")
    b.alpha_composite(sheet, (50, 50))
    tape(b, 220, 60, 200, 56, 4, rng); tape(b, 1290, 60, 200, 56, -3, rng)
    cx, cy = 750, 950
    items = [("Digitalisierung vorantreiben", "blue"), ("KI-Potenziale nutzen", "violet"), ("Innovation ermöglichen", "green"),
             ("Change aktiv gestalten", "yellow"), ("Digitale Kompetenzen stärken", "blue"), ("Zukunftsfähigkeit sicherstellen", "green"),
             ("Datenbasierte Entscheidungen fördern", "blue"), ("Transformation beschleunigen", "pink")]
    spots = [(cx + 520 * math.cos(-math.pi / 2 + i * math.pi / 4 + rng.uniform(-.1, .1)), cy + 700 * math.sin(-math.pi / 2 + i * math.pi / 4 + rng.uniform(-.1, .1))) for i in range(8)]
    strokes(b, rng, "green", 7, lambda d, w: [d.line(wobbly([(cx, cy), (x, y)], rng, 3), fill=255, width=w) for x, y in spots])
    put_card(b, "DIGITAL TRANSFORMATION & INNOVATION", cx, cy, 520, 330, "white", rng, key="marker", size=56, oval=True, pinned=False, rot=1.5)
    pin(b, cx, cy - 140, rng)
    for (t, c), (x, y), i in zip(items, spots, range(8)):
        put_card(b, t, x, y, 410, 215, c, rng, key=HANDS[(i + 4) % 7], size=58)
    W, H = 1500, 2000
    quad = [(110, 120), (1400, 170), (1360, 1830), (150, 1880)]
    img, _ = compose(b, quad, (W, H), rng, OUT.format(5), light=(.3, .15), dof=("y", .2), tilt=.7)
    save_pair(5, img)

# ============================================================ BOARD 06  Strategic Alignment & Next Steps (+ "Next steps: Define next steps.")
def board06():
    rng = np.random.default_rng(707); random.seed(707)
    b = pinboard(1500, 1950, rng, felt=(144, 150, 156))
    sheet = paper(1400, 1850, (241, 240, 234), rng, crumple=.9, folds=2).convert("RGBA")
    b.alpha_composite(sheet, (50, 50))
    tape(b, 240, 62, 210, 58, 3, rng); tape(b, 1270, 58, 210, 58, -4, rng)
    write(b, "Strategic Alignment & Next Steps", (150, 110, 1200, 150), "marker", 80, "black", rng)
    strokes(b, rng, "black", 7, lambda d, w: d.line(wobbly([(220, 265), (1290, 255)], rng, 2), fill=255, width=w))
    items = [("Gemeinsames Zielbild entwickeln", "yellow"), ("Strategische Prioritäten schärfen", "blue"),
             ("Vision gemeinsam leben", "green"), ("Nachhaltigen Mehrwert schaffen", "pink"),
             ("Einen holistischen Ansatz verfolgen", "orange"), ("Alle Stakeholder mitnehmen", "violet")]
    for i, (t, c) in enumerate(items):
        col, row = i % 2, i // 2
        put_card(b, t, 430 + col * 650 + rng.uniform(-30, 30), 430 + row * 270 + rng.uniform(-18, 18), 560, 210, c, rng,
                 key=HANDS[i % 7], size=58, ink="black" if i % 2 else "blue")
    put_card(b, "Ins Doing kommen", 760 + rng.uniform(-20, 20), 1235, 520, 210, "green", rng, key="gochi", size=66, ink="blue", rot=2.6)
    put_card(b, "Das nehmen wir ins nächste Meeting mit", 640, 1600, 820, 240, "pink", rng, key="kalamb", size=72, rot=-1.2)
    strokes(b, rng, "red", 8, lambda d, w: ellipse_stroke(d, w, (170, 1440, 1110, 1770), rng))
    put_card(b, "Next steps:\nDefine next steps.", 1290, 1700, 290, 280, "yellow", rng, key="caveat", size=66, kind="note", pinned=False, rot=7)
    W, H = 1500, 2000
    quad = [(120, 110), (1390, 160), (1410, 1740), (90, 1780)]
    img, _ = compose(b, quad, (W, H), rng, OUT.format(6), floor_y=.93, light=(.2, .3), dof=("x", .15), table=.9, tilt=-.7)
    save_pair(6, img)

# ============================================================ OPENING / FINAL scene
AGENDA = ["09:00 – Welcome & Strategic Alignment", "09:30 – Leadership & Transformation", "10:00 – Breakout Session",
          "11:00 – Defining Our Future", "11:45 – Next Steps"]

def story_board(final, seed):
    rng = np.random.default_rng(seed); random.seed(seed)
    b = pinboard(1560, 2080, rng, felt=(150, 154, 156), frame=26)
    # top flipchart sheet (grid) with fictitious agenda
    top = paper(1500, 1000, (238, 239, 236), np.random.default_rng(42), crumple=1.0, grid=(44, (176, 196, 222)), folds=1).convert("RGBA")
    b.alpha_composite(top, (30, 26))
    r2 = np.random.default_rng(43)
    strokes(top, r2, "blue", 9, lambda d, w: (d.line(wobbly([(60, 40), (60, 990)], r2, 2), fill=255, width=w),
                                              d.line(wobbly([(30, 52), (1480, 44)], r2, 2), fill=255, width=w)))
    write(top, "Leadership Retreat – Hospital Strategy", (110, 80, 1300, 150), "kalam", 86, "blue", r2, wobble=1)
    strokes(top, r2, "blue", 6, lambda d, w: d.line(wobbly([(130, 240), (1220, 232)], r2, 2), fill=255, width=w))
    for i, line in enumerate(AGENDA):
        write(top, line, (120, 300 + i * 128, 1260, 112), "kalam", 66, "blue" if i != 4 else "black", r2, align="left", wobble=.9)
    tick = lambda d, w: d.line(wobbly([(1330, 340), (1355, 370), (1405, 310)], r2, 1), fill=255, width=w)
    strokes(top, r2, "green", 7, tick)
    b.alpha_composite(top, (30, 26))
    # lower white sheet with cards
    low = paper(1480, 1060, (236, 234, 228), np.random.default_rng(44), crumple=.8, folds=0).convert("RGBA")
    sm = Image.new("L", b.size, 0); sm.paste(low.split()[3], (40 + 6, 990 + 14))
    shadow(b, sm.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * .5)))
    b.alpha_composite(low, (40, 990))
    tape(b, 220, 996, 220, 60, 3, rng); tape(b, 1340, 994, 210, 58, -4, rng)
    boxes = {}
    if not final:
        q = [("?", "pink", 140), ("!", "yellow", 125), ("??", "blue", 160), ("!?", "green", 150), ("???", "violet", 190), ("…", "orange", 140)]
        xs = [150, 380, 600, 840, 1080, 1340]
        for (t, c, w), x, dy in zip(q, xs, [0, -26, 34, -18, 26, -8]):
            put_card(b, t, x + 40, 1170 + dy, w, 150, c, rng, key="kalam", size=96, rot=rng.uniform(-6, 6))
        def row(items, y, h, gap, size):
            tot = sum(i[2] for i in items) + gap * (len(items) - 1); x = 780 - tot / 2
            for t, c, w, cid in items:
                bx = put_card(b, t, x + w / 2, y + rng.uniform(-10, 10), w, h, c, rng, key="kalam", size=size, rot=rng.uniform(-2, 2))
                boxes[cid] = bx; x += w + gap
        row([("I", "pink", 130, "c0"), ("think", "yellow", 330, "c1")], 1430, 175, 40, 112)
        row([("I", "pink", 120, "c2"), ("have", "blue", 270, "c3"), ("made", "yellow", 280, "c4"), ("a", "green", 120, "c5"), ("strategy.", "pink", 420, "c6")], 1690, 175, 30, 108)
        put_card(b, "Next steps:\nDefine next steps.", 1330, 1915, 270, 230, "yellow", rng, key="caveat", size=58, kind="note", pinned=False, rot=6)
    else:
        res = [("Validated assumptions", "green"), ("Shared understanding", "blue"), ("Strategic choices", "yellow"), ("Clear priorities", "pink"),
               ("Accountable owners", "violet"), ("Measurable outcomes", "orange"), ("Next review", "white")]
        for i, (t, c) in enumerate(res[:4]): put_card(b, t, 250 + i * 355, 1150 + rng.uniform(-12, 12), 320, 160, c, rng, key="kalam", size=56)
        for i, (t, c) in enumerate(res[4:]): put_card(b, t, 420 + i * 360, 1350 + rng.uniform(-12, 12), 330, 160, c, rng, key="kalam", size=56)
        tot = 210 + 280 + 290 + 120 + 430 + 4 * 24; x = 780 - tot / 2
        for t, c, w in [("WE", "pink", 210), ("HAVE", "blue", 280), ("MADE", "yellow", 290), ("A", "green", 120), ("STRATEGY.", "pink", 430)]:
            put_card(b, t, x + w / 2, 1620 + rng.uniform(-10, 10), w, 180, c, rng, key="kalam", size=100); x += w + 24
        put_card(b, "TOGETHER.", 780, 1880, 520, 190, "yellow", rng, key="kalam", size=110, rot=-1.5)
    return b, boxes

def story(final):
    b, boxes = story_board(final, 808)
    rng = np.random.default_rng(909 if final else 808)
    W, H = 1500, 2000
    quad = [(-30, -40), (1530, -10), (1545, 2030), (-45, 2050)]
    img, f = compose(b, quad, (W, H), rng, "scenes/synthetic-final.jpg" if final else "scenes/synthetic-opening.jpg", light=(.25, .25), dof=("y", .0))
    sm = img.copy(); sm.thumbnail((800, 1100))
    sm.save(os.path.join(ASSETS, "scenes/synthetic-final-small.jpg" if final else "scenes/synthetic-opening-small.jpg"), quality=80, optimize=True)
    if not final:
        tb = {}
        for k, (x, y, w, h) in boxes.items():
            pts = [f(x, y), f(x + w, y), f(x + w, y + h), f(x, y + h)]
            xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
            tb[k] = (min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys))
        x0 = 20; x1 = W - 20
        y0 = min(v[1] for v in tb.values()) - 60; y1 = max(v[1] + v[3] for v in tb.values()) + 60
        crop = img.crop((x0, int(y0), x1, int(y1))); crop.save(os.path.join(ASSETS, "scenes/synthetic-opening-sentence.jpg"), quality=82, optimize=True)
        cw, ch = x1 - x0, y1 - y0
        meta = {k: {"x": round((x - x0) / cw * 100, 2), "y": round((y - y0) / ch * 100, 2), "w": round(w / cw * 100, 2), "h": round(h / ch * 100, 2)} for k, (x, y, w, h) in tb.items()}
        meta["_aspect"] = round(cw / ch, 4)
        json.dump(meta, open(os.path.join(ASSETS, "scenes/synthetic-opening-sentence.json"), "w"), indent=1)
        print(json.dumps({k: v for k, v in meta.items()}))

if __name__ == "__main__":
    import sys
    which = sys.argv[1:] or ["1", "2", "3", "4", "5", "6"]  # "open"/"final": optional fully synthetic story scenes
    for w in which:
        {"1": board01, "2": board02, "3": board03, "4": board04, "5": board05, "6": board06,
         "open": lambda: story(False), "final": lambda: story(True)}[w]()
        print("done", w)
