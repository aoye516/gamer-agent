"""Render original pixel-art scenes from deterministic traces with Pillow."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
import json, math, random, subprocess, reportlab

D = Path(__file__).resolve().parent
out = D / "assets"
runs = json.loads(subprocess.check_output(["node", str(D / "traces.mjs")]))


def events(name, kind):
    return [e for e in runs[name]["trace"] if e["type"] == kind]


loads = [e["result"] for e in events("receipt", "receipt")]
amber = "#ffbc68"
fg = "#f0f7ff"
soft = "#98acc5"
mint = "#68ebbe"
violet = "#b7a1ff"
bg = "#090f1d"
panel = "#121d31"
dim = "#253450"
muted = "#637a99"
blue = "#71bcff"


@lru_cache(None)
def font(sz, b):
    p = Path(reportlab.__file__).parent / "fonts" / ("VeraBd.ttf" if b else "Vera.ttf")
    return ImageFont.truetype(str(p), sz)


def label(d, x, y, text, size=16, c=fg, b=False, align="la"):
    d.text((x, y), str(text), font=font(size, b), fill=c, anchor=align)


def box(d, rect, c=panel, r=10, edge=None):
    d.rounded_rectangle(rect, r, c, outline=edge)


def segment(d, x, y, w, n, j, c):
    for q in range(n):
        box(d, (x + q * w, y, x + (q + 1) * w - 5, y + 7), c if q < j else dim, 3)


def logo(d, x, y):
    for i, c in enumerate([violet, blue, mint]):
        u = x + 6 * (2 - i)
        v = y + 8 * i
        d.polygon([(u, v), (u + 22, v), (u + 18, v + 5), (u - 4, v + 5)], fill=c)


def header(d, title, idx, sub):
    logo(d, 29, 24)
    label(d, 77, 23, "GAMER AGENT", 18, fg, True)
    label(d, 249, 24, "/    " + title, 16, soft)
    label(d, 1010, 24, idx + "    " + sub, 15, mint, True, "ra")
    d.line((25, 66, 1015, 66), dim)


def ease(t):
    v = max(0, min(1, t))
    return v * v * (3 - 2 * v)


def col(c):
    return [int(c[i : i + 2], 16) for i in (1, 3, 5)]


def grad(a, b, t):
    return tuple(round(v + (w - v) * t) for v, w in zip(col(a), col(b)))


def crate(d, x, y, c="#ffba54"):
    d.rectangle((x, y, x + 7, y + 7), "#623f39")
    d.rectangle((x + 1, y + 1, x + 6, y + 6), c)
    d.line((x + 1, y + 1, x + 6, y + 6), "#be6a46")
    d.line((x + 1, y + 6, x + 6, y + 1), "#f09a4f")
    d.line((x + 1, y + 1, x + 6, y + 1), "#ffdf83")


def ship(d, x, y, n, c):
    d.polygon(
        [(x - 25, y - 5), (x + 25, y - 5), (x + 20, y + 2), (x + 11, y + 5), (x - 18, y + 5)],
        "#101a34",
    )
    d.line((x - 23, y - 3, x + 22, y - 3), c, 2)
    d.rectangle((x - 21, y - 16, x - 8, y - 6), "#eae4cc")
    d.rectangle((x - 23, y - 18, x - 6, y - 16), c)
    d.rectangle((x - 18, y - 23, x - 15, y - 19), "#1a263e")
    d.line((x - 11, y - 25, x - 11, y - 18), "#1b2547")
    d.rectangle((x - 10, y - 25, x - 5, y - 23), c)
    for j in [-19, -14]:
        d.rectangle((x + j, y - 14, x + j + 2, y - 11), "#34456a")
    for j in range(n):
        crate(d, x - 6 + 8 * (j % 3), y - 13 - 8 * (j // 3))
    for j in range(4):
        d.line((x - 29 - 3 * j, y + 2 * j, x - 21 - 4 * j, y + 2 * j), "#70cbd0")


def pine(d, x, y, h, c):
    d.line((x, y - h, x, y), c, 2)
    for j in range(3):
        k = int(h * (0.24 + 0.22 * j))
        a = y - h + int(j * h * 0.18)
        d.polygon([(x, a), (x - k // 2, a + h // 2), (x + k // 2, a + h // 2)], c)


def scenery(t, a, b, delivered):
    rng = random.Random(82)
    im = Image.new("RGB", (300, 177))
    d = ImageDraw.Draw(im)
    for y in range(177):
        if y < 76:
            c = grad("#1d2b64", "#976592", y / 76)
        elif y < 106:
            c = grad("#976592", "#ffa36a", (y - 76) / 30)
        else:
            c = grad("#326293", "#0d233f", (y - 106) / 71)
        d.line((0, y, 300, y), c)
    for _ in range(68):
        x, y = rng.randrange(1, 299), rng.randrange(4, 73)
        d.point((x, y), "#efe0bf" if math.sin(x + y + t * 3) > 0.42 else "#8a82b8")
    for r, c in [(29, "#b77788"), (25, "#f29479"), (22, "#ffd585"), (19, "#ffe69b")]:
        d.ellipse((111 - r, 87 - r, 111 + r, 87 + r), c)
    for y in [76, 82, 89, 94, 96]:
        d.line((87, y, 135, y), "#f6ac72")
    for _ in range(11):
        x, y = rng.randrange(-20, 289), rng.randrange(38, 85)
        d.line((x, y, x + rng.randrange(11, 36), y), "#c8849b")
        d.line((x + 8, y - 2, x + 14, y - 2), "#b57894")
    for k, (poly, c) in enumerate(
        [
            (
                [
                    (0, 65),
                    (16, 74),
                    (27, 67),
                    (62, 92),
                    (77, 85),
                    (103, 105),
                    (141, 103),
                    (182, 69),
                    (210, 87),
                    (247, 62),
                    (300, 80),
                ],
                "#5c5087",
            ),
            (
                [
                    (0, 82),
                    (18, 74),
                    (54, 97),
                    (60, 94),
                    (83, 105),
                    (136, 106),
                    (173, 95),
                    (191, 87),
                    (217, 98),
                    (259, 77),
                    (300, 90),
                ],
                "#383d70",
            ),
            (
                [
                    (0, 91),
                    (35, 92),
                    (69, 107),
                    (165, 108),
                    (190, 99),
                    (207, 102),
                    (240, 94),
                    (300, 105),
                ],
                "#24365a",
            ),
        ]
    ):
        d.polygon(poly + [(300, 107), (0, 107)], c)
    for _ in range(164):
        x, y = rng.randrange(299), rng.randrange(108, 176)
        l = rng.randrange(1, 14)
        x += round(3 * math.sin(y * 5 + t * 2))
        c = rng.choice(["#386594", "#416f99", "#33618b", "#17375d"])
        if abs(x - 111) < (y - 94) * 0.4:
            c = rng.choice(["#db8b83", "#feb174", "#9b718b"])
        d.line((x, y, min(x + l, 300), y), c)
    for x in range(0, 41, 4):
        pine(d, x, 107, rng.randrange(13, 47), "#15283e")
    for x in range(263, 304, 5):
        pine(d, x, 111, rng.randrange(14, 45), "#172840")
    d.polygon([(0, 103), (31, 104), (63, 127), (0, 130)], "#102137")
    d.polygon(
        [(200, 122), (223, 105), (252, 103), (276, 99), (300, 102), (300, 136), (232, 134)],
        "#132039",
    )
    d.polygon([(211, 116), (226, 104), (279, 100), (300, 101), (300, 109), (252, 111)], "#28756e")
    for x in [213, 220, 277, 287]:
        pine(d, x, 113, rng.randrange(12, 34), "#14374a")
    d.polygon([(238, 58), (251, 58), (257, 109), (231, 109)], "#f6e4c7")
    d.polygon([(247, 58), (251, 58), (257, 109), (250, 109)], "#b5a5aa")
    for y in [68, 86]:
        dx = (y - 60) // 8
        d.rectangle((237 - dx, y, 251 + dx, y + 7), "#e16552")
    d.rectangle((232, 57, 257, 60), "#18263d")
    # Lighthouse beam, composited at the same depth as its source.
    light = Image.new("RGBA", im.size)
    l = ImageDraw.Draw(light)
    l.polygon(
        [
            (244, 51),
            (53, round(26 + 9 * math.sin(t * 0.65))),
            (55, round(56 + 9 * math.sin(t * 0.65))),
        ],
        (255, 237, 163, 55),
    )
    im.paste(light, mask=light)
    d = ImageDraw.Draw(im)
    d.rectangle((237, 45, 252, 56), "#23334f")
    d.rectangle((239, 46, 250, 55), "#ffce65")
    d.rectangle((241, 47, 247, 54), "#fff8c2")
    d.polygon([(233, 44), (244, 35), (256, 44)], "#162a42")
    d.line((244, 30, 244, 38), "#141e30")
    d.rectangle((245, 30, 252, 33), "#ef6950")
    d.rectangle((241, 99, 246, 108), "#22283f")
    for x in [187, 202, 217, 232, 247, 262, 277, 292]:
        d.rectangle((x, 121, x + 2, 137), "#191e33")
    d.rectangle((185, 118, 299, 123), "#56354b")
    d.line((185, 118, 299, 118), "#e79463")
    for j in range(delivered):
        crate(d, 197 + 9 * j, 110)
    for x, y in [(135, 42), (151, 49), (163, 37)]:
        x += round(t * 2)
        v = round(2 * math.sin(x + t * 5))
        d.line([(x - 4, y - v), (x, y + 1), (x + 4, y - v)], "#15253a")
    ship(
        d,
        round(37 + 137 * a),
        133 + round(math.sin(t * 4)),
        0 if delivered else (loads[0]["loaded"] if t > 3.0 else 0),
        "#62e9bb",
    )
    ship(
        d,
        round(17 + 186 * b),
        157 + round(math.cos(t * 3)),
        0 if delivered else (loads[1]["loaded"] if t > 6.1 else 0),
        "#b9a2ff",
    )
    for x in [0, 9, 19, 28, 279, 290, 299]:
        pine(d, x, 179, rng.randrange(14, 45), "#0a192e")
    return im.resize((600, 354), Image.Resampling.NEAREST)


def hero(t):
    im = Image.new("RGB", (1040, 510), bg)
    d = ImageDraw.Draw(im)
    header(d, "01    TIDAL CARGO", "TRACE", "01 / 03")
    idx = sum(t >= v for v in [1.55, 3.0, 4.65, 6.1, 9.5])
    done = idx == 5
    target = runs["receipt"]["result"]["target"]
    scene = scenery(t, ease((t - 3) / 5.4), ease((t - 6.1) / 3.3), target if done else 0)
    im.paste(scene, (24, 89))
    label(d, 47, 106, "LIGHTHOUSE", 13, fg, True)
    label(d, 47, 128, "Deliver exactly five.", 27, fg, True)
    box(d, (645, 89, 1015, 442), panel, 12)
    label(d, 670, 108, "SHARED STATE", 13, soft, True)
    label(d, 990, 106, "SETTLED" if done else "TURN  01", 14, mint if done else fg, True, "ra")
    q = 0 if done else sum(r["loaded"] for r, s in zip(loads, [2, 4]) if idx >= s)
    label(d, 668, 137, f"{target if done else 0} / {target}", 35, fg, True)
    label(d, 989, 153, str(q) + " in transit", 16, mint, True, "ra")
    segment(d, 670, 191, 65, 5, target if done else q, mint if done else violet)
    d.line((670, 219, 989, 219), dim)
    steps = [
        ("S2", "Set the delivery goal", violet),
        ("S1", "Request 4 on Gull", mint),
        ("ENV", "Shoal limit · 2 loaded", amber),
        ("S1", "Recalculate 5 − 2 = 3", mint),
        ("S1", "Send 3 on Sail", mint),
        ("ENV", "5 delivered · exact", amber),
    ]
    for j, (tag, txt, c) in enumerate(steps):
        y = 236 + 32 * j
        if j == idx:
            box(d, (660, y - 3, 999, y + 23), "#233451", 5)
        label(d, 670, y + 3, tag, 13, c if j <= idx else muted, True)
        label(d, 725, y, txt, 16, fg if j <= idx else muted, j == idx)
    label(d, 25, 466, "RECEIPT-BASED DELIVERY", 14, soft, True)
    label(
        d,
        1012,
        464,
        [
            "One plan",
            "First sailing",
            "Partial load",
            "Local correction",
            "Two ships at sea",
            "Contract complete",
        ][idx],
        16,
        mint,
        True,
        "ra",
    )
    d.rectangle((0, 505, round(1040 * t / 12), 509), mint)
    return im


def compare(t):
    im = Image.new("RGB", (1040, 376), bg)
    d = ImageDraw.Draw(im)
    header(d, "02    SAME REQUEST, DIFFERENT EVIDENCE", "TRACE", "02 / 03")
    for j, key in enumerate(["request", "receipt"]):
        x = 25 + j * 503
        c = amber if j == 0 else mint
        box(d, (x, 88, x + 486, 349), panel)
        label(d, x + 23, 107, ["Request only", "Actual receipt"][j], 23, fg, True)
        receipts = [e["result"] for e in events(key, "receipt")]
        q = receipts[1]["requested"]
        n = runs[key]["result"]["delivered"]
        for k, (tag, v) in enumerate(
            [
                ("First request", str(receipts[0]["requested"]) + " boxes"),
                ("Actual load visible", "No" if j == 0 else str(receipts[0]["loaded"]) + " boxes"),
                ("Second request", str(q) + " boxes" if q > 1 else "1 box"),
            ]
        ):
            y = 155 + 32 * k
            label(d, x + 24, y, tag, 16, soft)
            label(d, x + 450, y, v if t > k * 1.35 else "…", 16, c if k == 1 else fg, True, "ra")
        d.line((x + 22, 257, x + 460, 257), dim)
        for k in range(5):
            box(
                d,
                (x + 25 + k * 47, 281, x + 65 + k * 47, 320),
                c if t > 4 + k * 0.24 and k < n else dim,
                6,
            )
        label(d, x + 452, 281, (str(n) + " / 5") if t > 5.24 else "…", 30, c, True, "ra")
    return im


def relay(t):
    im = Image.new("RGB", (1040, 366), bg)
    d = ImageDraw.Draw(im)
    header(d, "03    INTERRUPT AND RESUME", "TRACE", "03 / 03")
    routes = [e["result"]["to"] for e in events("relay", "receipt")]
    tick = min(
        24,
        1 + int(t * 2.5)
        if t < 2.4
        else 7 + int((t - 2.4) * 1.05)
        if t < 5.25
        else 10 + int((t - 5.25) * 3.5),
    )
    p = [
        e["plan"]
        for e in events("relay", "plan")
        if (e["review"].get("evidence") or {}).get("slot", 1) <= tick
    ][-1]
    c = amber if p["revision"] == 2 else mint
    label(d, 29, 92, f"SLOT   {tick:02} / 24", 16, c, True)
    label(d, 1010, 87, "PLAN   0" + str(p["revision"]), 18, violet, True, "ra")
    label(d, 26, 128, p["rationale"], 29, fg, True)
    for i, r in enumerate(routes):
        x = 28 + i * 41.2
        col = amber if r == "E" else mint
        box(d, (x, 197, x + 35, 247), col if i < tick else dim, 6)
        if i < tick:
            label(d, x + 17, 209, r, 20, bg, True, "ma")
        if i in [0, 6, 9]:
            d.polygon([(x + 11, 182), (x + 23, 182), (x + 17, 191)], violet)
    d.line((26, 270, 1011, 270), dim)
    label(
        d,
        27,
        294,
        "REGULAR    /    " + p["objectives"][0]["status"].upper(),
        16,
        mint if c == mint else soft,
        True,
    )
    label(
        d,
        400,
        294,
        "RESCUE    /    " + p["objectives"][1]["status"].upper(),
        16,
        amber if c == amber else soft,
        True,
    )
    label(d, 1010, 294, "24 / 24 correct" if tick == 24 else "Routing…", 18, c, True, "ra")
    return im


def save(name, fn, n, fps):
    first = fn(0)
    w, h = first.size
    sampler = Image.new("RGB", (w * 3, h * 3))
    for i in range(9):
        sampler.paste(fn((n - 1) * i / 8 / fps), (i % 3 * w, i // 3 * h))
    palette = sampler.quantize(colors=255, dither=Image.Dither.NONE)
    frames = [fn(i / fps).quantize(palette=palette, dither=Image.Dither.NONE) for i in range(n)]
    frames[0].save(
        out / (name + ".gif"),
        save_all=True,
        append_images=frames[1:],
        optimize=True,
        loop=0,
        duration=1000 // fps,
        disposal=1,
    )
    print(name, (out / (name + ".gif")).stat().st_size)


if __name__ == "__main__":
    save("tidal-cargo", hero, 120, 10)
    save("compare", compare, 64, 8)
    save("relay", relay, 112, 10)
