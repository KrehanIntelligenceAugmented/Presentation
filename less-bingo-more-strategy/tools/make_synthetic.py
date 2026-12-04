"""
Synthetic workshop photographs for KREHAN | INTELLIGENCE AUGMENTED.

Everything is rendered from scratch (no real photographs): room, moderation
boards with metal frames, flipcharts, crumpled paper, moderation cards,
sticky notes, pins, several handwritings, marker strokes, perspective,
light fall-off, depth blur and phone-camera grain.

Output (assets/):
  workshop/board-01..07.jpg (+ -thumb.jpg)   seven themed "management bingo" boards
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
    write(c, text, (padx, pady, w - 2 * padx, h - 2 * pady), key, size, ink, rng, lh=lh)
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

def compose(board, quad, size, rng, out, floor_y=None, kind="pinboard", window="left", wall=(214, 208, 198),
            dof=("y", .0), light=(.2, .25), warm=(1.035, 1.0, .95), expo=1.0):
    W, H = size
    img = room(W, H, rng, wall, floor_y, window=window)
    if floor_y: legs(img, quad, int(floor_y * H) + 40, kind, rng)
    bw, bh = board.size
    c = coeffs([(0, 0), (bw, 0), (bw, bh), (0, bh)], quad)
    warped = board.transform((W, H), Image.PERSPECTIVE, c, Image.BICUBIC)
    sm = Image.new("L", (W, H), 0); sm.paste(warped.split()[3], (26, 34))
    shadow(img, sm.filter(ImageFilter.GaussianBlur(34)).point(lambda v: int(v * .42)))
    img.alpha_composite(warped)
    rgb = img.convert("RGB")
    # depth of field
    axis, amt = dof
    if amt:
        bl = rgb.filter(ImageFilter.GaussianBlur(2.4))
        g = np.linspace(0, 1, W if axis == "x" else H); g = np.clip((g - (1 - amt)) / amt, 0, 1) ** 1.5
        m = (g[None, :] * np.ones((H, 1))) if axis == "x" else (g[:, None] * np.ones((1, W)))
        rgb = Image.composite(bl, rgb, Image.fromarray((m * 255).astype(np.uint8)))
    a = np.asarray(rgb).astype(np.float32)
    yy = np.linspace(0, 1, H)[:, None]; xx = np.linspace(0, 1, W)[None, :]
    lx, ly = light
    lamp = 1.06 - .16 * np.sqrt((xx - lx) ** 2 + (yy - ly) ** 2)
    vig = 1 - .22 * (((xx - .5) * 1.6) ** 2 + ((yy - .5) * 1.4) ** 2)
    a *= (lamp * vig * expo)[..., None]
    a *= np.array(warm, np.float32)
    lum = grain(W, H, 3.4, rng)
    a += lum[..., None] + grain(W, H, 1.3, rng)[..., None] * np.array([1, -.5, .6], np.float32)
    rgb = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.55))
    rgb = rgb.filter(ImageFilter.UnsharpMask(radius=1.4, percent=40, threshold=2))
    rgb.save(os.path.join(ASSETS, out), quality=82, optimize=True, progressive=True)
    return rgb, fwd([(0, 0), (bw, 0), (bw, bh), (0, bh)], quad)

def thumb(img, name):
    t = img.copy(); t.thumbnail((520, 700)); t.save(os.path.join(ASSETS, name), quality=78, optimize=True)

HANDS = ["kalam", "caveat", "patrick", "gochi", "indie", "shadows", "arch"]

# ============================================================ BOARD 01  Leadership & Accountability
def board01():
    rng = np.random.default_rng(101); random.seed(101)
    b = pinboard(1500, 1900, rng, felt=(146, 154, 162))
    put_card(b, "LEADERSHIP & ACCOUNTABILITY", 750, 170, 1060, 150, "white", rng, key="marker", size=64, rot=-.6)
    items = [("Verantwortung übernehmen", "pink"), ("Leadership stärken", "yellow"), ("Ownership fördern", "blue"),
             ("Commitment sicherstellen", "green"), ("Empowerment ermöglichen", "violet"), ("Führungskultur weiterentwickeln", "yellow"),
             ("Vorbildfunktion wahrnehmen", "orange"), ("Gemeinsam Verantwortung tragen", "pink")]
    for i, (t, c) in enumerate(items):
        col, row = i % 2, i // 2
        cx = 430 + col * 640 + rng.uniform(-40, 40) + (40 if row % 2 else 0)
        cy = 470 + row * 335 + rng.uniform(-30, 30)
        put_card(b, t, cx, cy, 520, 230, c, rng, key=HANDS[i % len(HANDS)], size=70, ink=random.choice(["black", "blue", "black"]))
    W, H = 1500, 2000
    quad = [(80, 150), (1430, 105), (1460, 1820), (60, 1850)]
    img, _ = compose(b, quad, (W, H), rng, "workshop/board-01.jpg", floor_y=.95, light=(.15, .2))
    thumb(img, "workshop/board-01-thumb.jpg")

# ============================================================ BOARD 02  Communication & Collaboration (flipchart)
def board02():
    rng = np.random.default_rng(202); random.seed(202)
    fc, (ox, oy) = flipchart(1300, 1820, rng, grid=True)
    write(fc, "Kommunikation & Zusammenarbeit", (ox + 80, oy + 70, 1080, 140), "kalamb", 84, "blue", rng, wobble=1)
    strokes(fc, rng, "blue", 7, lambda d, w: d.line(wobbly([(ox + 140, oy + 225), (ox + 1100, oy + 215)], rng, 2), fill=255, width=w))
    items = [("Silos aufbrechen", "yellow"), ("Schnittstellen optimieren", "blue"), ("Kommunikationsstrategie etablieren", "pink"),
             ("Abteilungsübergreifenden Austausch fördern", "green"), ("Stakeholder besser einbinden", "orange"),
             ("Transparenz schaffen", "yellow"), ("Synergien nutzen", "pink"), ("Gemeinsames Verständnis entwickeln", "blue")]
    pos = [(340, 430), (910, 450), (330, 740), (920, 730), (350, 1040), (900, 1050), (330, 1340), (910, 1350)]
    for (t, c), (x, y), k in zip(items, pos, ["gochi", "caveat", "kalam", "patrick", "indie", "caveat", "arch", "kalam"]):
        put_card(fc, t, ox + x + rng.uniform(-15, 15), oy + y + rng.uniform(-12, 12), 480, 250, c, rng,
                 key=k, size=64, kind="note", pinned=False, rot=rng.uniform(-5, 5))
    strokes(fc, rng, "red", 7, lambda d, w: (arrow(d, w, (ox + 560, oy + 1420), (ox + 650, oy + 1400), rng),
                                              ellipse_stroke(d, w, (ox + 630, oy + 1190, ox + 1190, oy + 1510), rng)))
    write(fc, "!!", (ox + 1120, oy + 1110, 120, 120), "marker", 90, "red", rng)
    write(fc, "wichtig!", (ox + 160, oy + 1560, 520, 110), "caveat", 76, "red", rng, align="left")
    W, H = 1500, 2000
    quad = [(200, 230), (1270, 190), (1330, 1780), (170, 1740)]
    img, _ = compose(fc, quad, (W, H), rng, "workshop/board-02.jpg", floor_y=.93, kind="flipchart", window="right",
                     wall=(206, 204, 198), dof=("x", .25), light=(.8, .2))
    thumb(img, "workshop/board-02-thumb.jpg")

# ============================================================ BOARD 03  Patient Experience & Quality (kraft paper, landscape)
def board03():
    rng = np.random.default_rng(303); random.seed(303)
    b = pinboard(2000, 1500, rng, felt=(140, 146, 150))
    kraft = paper(1880, 1380, (196, 166, 124), rng, crumple=1.3, folds=2, fiber=7).convert("RGBA")
    b.alpha_composite(kraft, (60, 60))
    for x in (120, 1880): pin(b, x, 100, rng)
    cx, cy = 1000, 720
    put_card(b, "Patient Experience & Qualität", cx, cy, 560, 300, "white", rng, key="marker", size=58, oval=True, pinned=False, rot=-2)
    pin(b, cx, cy - 120, rng)
    items = [("Patientenzentrierung stärken", "yellow"), ("Patient Journey optimieren", "green"), ("Versorgungsqualität verbessern", "blue"),
             ("Exzellenz leben", "pink"), ("Patientensicherheit nachhaltig fördern", "yellow"), ("Serviceorientierung ausbauen", "orange"),
             ("Qualität sichtbar machen", "green"), ("Versorgung ganzheitlich denken", "blue")]
    spots = []
    for i, (t, c) in enumerate(items):
        ang = -math.pi / 2 + i * 2 * math.pi / 8 + rng.uniform(-.12, .12)
        x = cx + 720 * math.cos(ang); y = cy + 470 * math.sin(ang)
        spots.append((x, y))
    strokes(b, rng, "black", 6, lambda d, w: [d.line(wobbly([(cx + 300 * math.cos(math.atan2(y - cy, x - cx)), cy + 170 * math.sin(math.atan2(y - cy, x - cx))), ((x + cx) / 2 + (x - cx) * .25, (y + cy) / 2 + (y - cy) * .25)], rng, 2), fill=255, width=w) for x, y in spots])
    for (t, c), (x, y), i in zip(items, spots, range(8)):
        put_card(b, t, x, y, 440, 200, c, rng, key=HANDS[(i + 2) % 7], size=60, ink="black" if i % 3 else "blue")
    # dot voting stickers
    d = ImageDraw.Draw(b)
    for (x, y), n in zip(spots, [3, 1, 4, 0, 2, 0, 5, 1]):
        for k in range(n):
            px, py = x + 120 + k * 34 - 60, y + 72
            d.ellipse((px - 14, py - 14, px + 14, py + 14), fill=(214, 46, 60, 255) if k % 2 else (36, 150, 84, 255))
    W, H = 2000, 1500
    quad = [(120, 140), (1900, 210), (1880, 1330), (100, 1400)]
    img, _ = compose(b, quad, (W, H), rng, "workshop/board-03.jpg", light=(.3, .15), dof=("x", .3), wall=(200, 198, 192))
    thumb(img, "workshop/board-03-thumb.jpg")

# ============================================================ BOARD 04  Operational Excellence (flipchart table, empty "Wer?")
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
             ("Doppelstrukturen vermeiden", "orange"), ("Schnittstellenverluste reduzieren", "blue"), ("Agilität erhöhen", "yellow"),
             ("Nachhaltige Strukturen schaffen", "pink"), ("Performance verbessern", "green")]
    for i, (t, c) in enumerate(items):
        put_card(fc, t, cols[0] + 330 + rng.uniform(-14, 14), rows[1] + 86 + i * 172 + rng.uniform(-6, 6), 590, 146, c, rng,
                 key=["patrick", "kalam", "gochi", "caveat"][i % 4], size=56, kind="note", pinned=False, rot=rng.uniform(-2.5, 2.5))
    write(fc, "?", (cols[1] + 50, rows[3] + 10, 140, 150), "kalam", 110, "black", rng)
    write(fc, "tbd", (cols[2] + 30, rows[5] + 25, 220, 120), "caveat", 80, "grey", rng)
    write(fc, "?", (cols[1] + 70, rows[7] + 10, 140, 150), "gochi", 100, "red", rng)
    write(fc, "alle", (cols[1] + 30, rows[8] + 25, 190, 120), "caveat", 74, "blue", rng)
    W, H = 1500, 2000
    quad = [(150, 170), (1350, 230), (1310, 1840), (190, 1800)]
    img, _ = compose(fc, quad, (W, H), rng, "workshop/board-04.jpg", floor_y=.95, kind="flipchart", light=(.25, .3), dof=("x", .2), expo=1.02)
    thumb(img, "workshop/board-04-thumb.jpg")

# ============================================================ BOARD 05  Digital Transformation & Innovation (mind map)
def board05():
    rng = np.random.default_rng(505); random.seed(505)
    b = pinboard(1500, 1900, rng, felt=(152, 158, 164))
    sheet = paper(1400, 1800, (240, 239, 233), rng, crumple=1.0, folds=1).convert("RGBA")
    b.alpha_composite(sheet, (50, 50))
    tape(b, 220, 60, 200, 56, 4, rng); tape(b, 1290, 60, 200, 56, -3, rng)
    cx, cy = 750, 950
    items = [("Digitalisierung vorantreiben", "blue"), ("Innovation ermöglichen", "green"), ("KI-Potenziale nutzen", "violet"),
             ("Digitale Kompetenzen stärken", "blue"), ("Zukunftsfähigkeit sicherstellen", "green"), ("Change aktiv gestalten", "yellow"),
             ("Datenbasierte Entscheidungen fördern", "blue"), ("Transformation beschleunigen", "pink")]
    spots = [(cx + 520 * math.cos(-math.pi / 2 + i * math.pi / 4 + rng.uniform(-.1, .1)), cy + 700 * math.sin(-math.pi / 2 + i * math.pi / 4 + rng.uniform(-.1, .1))) for i in range(8)]
    strokes(b, rng, "green", 7, lambda d, w: [d.line(wobbly([(cx, cy), (x, y)], rng, 3), fill=255, width=w) for x, y in spots])
    put_card(b, "DIGITAL TRANSFORMATION & INNOVATION", cx, cy, 520, 330, "white", rng, key="marker", size=56, oval=True, pinned=False, rot=1.5)
    pin(b, cx, cy - 140, rng)
    for (t, c), (x, y), i in zip(items, spots, range(8)):
        put_card(b, t, x, y, 400, 190, c, rng, key=HANDS[(i + 4) % 7], size=58)
    write(b, "2030?!", (1080, 1680, 340, 140), "caveat", 96, "red", rng)
    W, H = 1500, 2000
    quad = [(40, 60), (1480, 120), (1420, 1900), (90, 1960)]
    img, _ = compose(b, quad, (W, H), rng, "workshop/board-05.jpg", light=(.7, .15), window="right", dof=("y", .2))
    thumb(img, "workshop/board-05-thumb.jpg")

# ============================================================ BOARD 06  Strategic Alignment (strategy house)
def board06():
    rng = np.random.default_rng(606); random.seed(606)
    fc, (ox, oy) = flipchart(1300, 1820, rng, grid=True)
    write(fc, "Strategic Alignment", (ox + 100, oy + 40, 1050, 130), "kalamb", 80, "black", rng)
    L, R = ox + 60, ox + 1200; roof_y, base_y = oy + 520, oy + 1460
    def house(d, w):
        d.line(wobbly([(L - 30, roof_y), ((L + R) / 2, oy + 200), (R + 30, roof_y), (L - 30, roof_y)], rng, 3), fill=255, width=w)
        for k in range(5):
            x = L + k * (R - L) / 4
            if k in (0, 4): d.line(wobbly([(x, roof_y), (x, base_y)], rng, 2), fill=255, width=w)
        d.line(wobbly([(L - 30, base_y), (R + 30, base_y), (R + 30, base_y + 230), (L - 30, base_y + 230), (L - 30, base_y)], rng, 3), fill=255, width=w)
    strokes(fc, rng, "blue", 8, house)
    write(fc, "VISION", ((L + R) / 2 - 160, oy + 300, 320, 90), "marker", 62, "blue", rng)
    put_card(fc, "Gemeinsames Zielbild entwickeln", (L + R) / 2, roof_y - 60, 430, 150, "yellow", rng, key="kalam", size=52, kind="note", pinned=False, rot=-2)
    pil = [("Strategische Prioritäten schärfen", "pink"), ("Vision gemeinsam leben", "blue"), ("Nachhaltigen Mehrwert schaffen", "green"), ("Strategische Roadmap entwickeln", "orange")]
    for k, (t, c) in enumerate(pil):
        x = L + (k + .5) * (R - L) / 4
        put_card(fc, t, x + rng.uniform(-6, 6), (roof_y + base_y) / 2 + rng.uniform(-30, 30), 262, 540, c, rng,
                 key=["caveat", "patrick", "caveat", "kalam"][k], size=60, kind="note", pinned=False, rot=rng.uniform(-3, 3))
    fnd = [("Alle Stakeholder mitnehmen", "yellow"), ("Zukunft gemeinsam gestalten", "green"), ("Maßnahmen konsequent umsetzen", "pink")]
    for k, (t, c) in enumerate(fnd):
        put_card(fc, t, L + 195 + k * 375, base_y + 115, 350, 200, c, rng, key=["caveat", "kalam", "patrick"][k], size=56, kind="note", pinned=False, rot=rng.uniform(-4, 4))
    W, H = 1500, 2000
    quad = [(240, 260), (1250, 300), (1280, 1760), (210, 1730)]
    img, _ = compose(fc, quad, (W, H), rng, "workshop/board-06.jpg", floor_y=.9, kind="flipchart", light=(.3, .1), wall=(210, 206, 200), dof=("y", .18))
    thumb(img, "workshop/board-06-thumb.jpg")

# ============================================================ BOARD 07  Executive summary (+ Next steps note)
def board07():
    rng = np.random.default_rng(707); random.seed(707)
    b = pinboard(1500, 1950, rng, felt=(144, 150, 156))
    sheet = paper(1400, 1850, (241, 240, 234), rng, crumple=.9, folds=2).convert("RGBA")
    b.alpha_composite(sheet, (50, 50))
    tape(b, 240, 62, 210, 58, 3, rng); tape(b, 1270, 58, 210, 58, -4, rng)
    write(b, "Executive Summary", (180, 110, 1140, 150), "marker", 88, "black", rng)
    strokes(b, rng, "black", 7, lambda d, w: d.line(wobbly([(260, 265), (1250, 255)], rng, 2), fill=255, width=w))
    items = [("Das müssen wir gesamthaft denken.", "yellow"), ("Wir brauchen einen holistischen Ansatz.", "blue"),
             ("Wir müssen ins Doing kommen.", "green"), ("Das sollten wir strategisch aufsetzen.", "pink"),
             ("Wir brauchen ein gemeinsames Commitment.", "orange"), ("Das müssen wir noch einmal challengen.", "violet"),
             ("Wir sollten hier die Low-Hanging Fruits identifizieren.", "green"), ("Wir müssen alle Beteiligten abholen.", "yellow")]
    for i, (t, c) in enumerate(items):
        col, row = i % 2, i // 2
        put_card(b, t, 430 + col * 650 + rng.uniform(-30, 30), 440 + row * 285 + rng.uniform(-20, 20), 560, 220, c, rng,
                 key=HANDS[i % 7], size=58, ink="black" if i % 2 else "blue")
    put_card(b, "Das nehmen wir ins nächste Meeting mit.", 660, 1640, 840, 250, "pink", rng, key="kalamb", size=74, rot=-1.2)
    strokes(b, rng, "red", 8, lambda d, w: ellipse_stroke(d, w, (190, 1470, 1130, 1810), rng))
    put_card(b, "Next steps:\nDefine next steps.", 1300, 1700, 290, 280, "yellow", rng, key="caveat", size=66, kind="note", pinned=False, rot=7)
    W, H = 1500, 2000
    quad = [(70, 40), (1440, 90), (1470, 1950), (40, 1980)]
    img, _ = compose(b, quad, (W, H), rng, "workshop/board-07.jpg", light=(.2, .3), dof=("x", .15))
    thumb(img, "workshop/board-07-thumb.jpg")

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
    which = sys.argv[1:] or ["1", "2", "3", "4", "5", "6", "7"]  # "open"/"final": optional fully synthetic story scenes
    for w in which:
        {"1": board01, "2": board02, "3": board03, "4": board04, "5": board05, "6": board06, "7": board07,
         "open": lambda: story(False), "final": lambda: story(True)}[w]()
        print("done", w)
