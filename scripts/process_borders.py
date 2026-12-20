#!/usr/bin/env python3
"""Process seasonal watercolor side borders, generate ledges & particle FX.

For each season (winter-xmas, sakura-spring, autumn-maple, starlight-clean):
- Crops left (0..29%) and right (71%..100%) from <season>-dark.png and <season>-light.png
  and resizes cleanly to 640 x 1400 px RGBA with smooth inner-edge alpha feathering
  + background-difference matte extraction so zero hard seam appears.
- Generates 1920 x 70 px Dark and Light Composer Ledge strips (art strictly inside
  local y=6..62 so CSS percentage slicing has zero subpixel atlas bleed).
- Generates 4-frame Jump Burst FX (4 x 256 x 192) and 4-frame Working Sparkle/Heart FX
  (4 x 256 x 192) matched to the season palette.
- Writes assets/processed/qa/borders-qa.png for visual inspection.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
RAW_BORDERS = ROOT / "assets" / "raw" / "borders"
OUT_BORDERS = ROOT / "assets" / "processed" / "borders"
OUT_QA = ROOT / "assets" / "processed" / "qa"

SEASONS = ["winter-xmas", "sakura-spring", "autumn-maple", "starlight-clean"]
BORDER_W, BORDER_H = 640, 1400
LEDGE_W, LEDGE_H = 1920, 70
FX_W, FX_H = 256, 192


def extract_border_panel(img: Image.Image, side: str, mode: str) -> Image.Image:
    """Crop side panel and smoothly feather inner edge to alpha=0."""
    rgb = img.convert("RGB")
    iw, ih = rgb.size
    frac = 0.315
    crop_w = int(round(iw * frac))
    if side == "left":
        sub = rgb.crop((0, 0, crop_w, ih))
    else:
        sub = rgb.crop((iw - crop_w, 0, iw, ih))

    sub = sub.resize((BORDER_W, BORDER_H), Image.Resampling.LANCZOS)
    arr = np.array(sub, dtype=np.float32)

    # Sample the inner 20px strip to estimate the flat canvas color.
    inner_strip = arr[:, -20:, :] if side == "left" else arr[:, :20, :]
    bg_color = np.median(inner_strip.reshape(-1, 3), axis=0)

    # Compute distance from flat canvas background color.
    diff = np.sqrt(np.sum((arr - bg_color[None, None, :]) ** 2, axis=2))

    # Color-matte alpha: flat canvas pixels become transparent even before inner edge,
    # while lush branches/watercolor/lights stay rich & opaque.
    # For dark mode, gentle threshold preserves soft twilight watercolor clouds.
    low_t = 9.0 if mode == "dark" else 8.0
    high_t = 48.0 if mode == "dark" else 42.0
    matte_alpha = np.clip((diff - low_t) / (high_t - low_t), 0.0, 1.0)
    # Soft gamma so mid-opacity watercolor edges stay lush.
    matte_alpha = matte_alpha ** 0.72

    # Smooth cosine inner-edge fade ramp so there is ZERO rectangular cut line.
    x = np.linspace(0.0, 1.0, BORDER_W, dtype=np.float32)
    if side == "left":
        # 1.0 across outer 40%, smooth cosine falloff to 0.0 at 98%
        t = np.clip((x - 0.40) / 0.58, 0.0, 1.0)
    else:
        # 0.0 at 2%, smooth cosine rise to 1.0 at 60%
        t = np.clip((0.60 - x) / 0.58, 0.0, 1.0)
    edge_ramp = 0.5 * (1.0 + np.cos(math.pi * t))

    # Also enforce solid outer edge boost so pine/blossom silhouettes sit lush on window border.
    if side == "left":
        outer_boost = np.clip((0.28 - x) / 0.28, 0.0, 1.0) * 0.85
    else:
        outer_boost = np.clip((x - 0.72) / 0.28, 0.0, 1.0) * 0.85

    alpha = np.maximum(matte_alpha, outer_boost) * edge_ramp

    # Un-premultiply slight background tint only on semi-transparent edges for cleaner blend.
    out_rgb = np.clip(arr, 0, 255).astype(np.uint8)
    out_a = np.clip(alpha * 255.0, 0, 255).astype(np.uint8)
    return Image.fromarray(np.dstack([out_rgb, out_a]), mode="RGBA")


def draw_snow_ledge(mode: str, seed: int = 42) -> Image.Image:
    """Organic multi-octave bumpy snowdrift cap along top of composer (like X video)."""
    rng = np.random.default_rng(seed)
    img = Image.new("RGBA", (LEDGE_W, LEDGE_H), (0, 0, 0, 0))

    x = np.linspace(0, 1, LEDGE_W, dtype=np.float32)
    # Multi-octave gentle drift height (kept inside local y=10..62!)
    h_prof = (
        11.0
        + 4.2 * np.sin(x * math.pi * 6.0 + 0.4)
        + 2.6 * np.sin(x * math.pi * 15.0 + 1.8)
        + 1.6 * np.cos(x * math.pi * 29.0 + 0.9)
        + 0.9 * np.sin(x * math.pi * 57.0 + 2.3)
    )
    # Taper ends smoothly into composer rounded corners (left/right 36px)
    taper = np.clip(np.minimum(x / 0.025, (1.0 - x) / 0.025), 0.0, 1.0)
    taper = taper ** 0.55
    h_prof = h_prof * taper

    top_y = 54.0 - h_prof
    bot_y = 58.0 + 2.2 * np.sin(x * math.pi * 18.0 + 0.2) * taper
    bot_y = np.clip(bot_y, 55.0, 61.5)

    arr = np.zeros((LEDGE_H, LEDGE_W, 4), dtype=np.uint8)
    if mode == "dark":
        top_col = np.array([248, 252, 255], dtype=np.float32)
        mid_col = np.array([218, 232, 250], dtype=np.float32)
        bot_col = np.array([150, 180, 224], dtype=np.float32)
        glow_col = np.array([180, 212, 255], dtype=np.float32)
    else:
        top_col = np.array([255, 255, 255], dtype=np.float32)
        mid_col = np.array([224, 236, 252], dtype=np.float32)
        bot_col = np.array([166, 192, 232], dtype=np.float32)
        glow_col = np.array([188, 212, 248], dtype=np.float32)

    yy = np.arange(LEDGE_H, dtype=np.float32)[:, None]
    ty = top_y[None, :]
    by = bot_y[None, :]
    inside = (yy >= ty - 1.5) & (yy <= by + 2.0)

    frac = np.clip((yy - ty) / np.maximum(by - ty, 1.0), 0.0, 1.0)
    # Soft anti-aliased top & bottom edges
    a_top = np.clip((yy - (ty - 1.4)) / 2.2, 0.0, 1.0)
    a_bot = np.clip(((by + 1.4) - yy) / 2.2, 0.0, 1.0)
    alpha = a_top * a_bot * (taper[None, :] > 0.02)

    col = np.where(
        frac[:, :, None] < 0.55,
        top_col + (mid_col - top_col) * (frac[:, :, None] / 0.55),
        mid_col + (bot_col - mid_col) * ((frac[:, :, None] - 0.55) / 0.45),
    )
    arr[:, :, :3] = np.clip(col, 0, 255).astype(np.uint8)
    arr[:, :, 3] = np.clip(alpha * 255.0, 0, 255).astype(np.uint8)

    # Subtle frosty under-glow inside safety band
    glow = Image.new("RGBA", (LEDGE_W, LEDGE_H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for i in range(40):
        gx = int(rng.integers(32, LEDGE_W - 32))
        gy = int(top_y[gx] + rng.uniform(1, 5))
        gr = float(rng.uniform(1.0, 2.3))
        gd.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], fill=(255, 255, 255, 235))
    glow = glow.filter(ImageFilter.GaussianBlur(0.8))

    base = Image.fromarray(arr, mode="RGBA")
    base.alpha_composite(glow)

    # Sparkle glints along the ridge
    sd = ImageDraw.Draw(base)
    for i in range(28):
        sx = int(rng.integers(48, LEDGE_W - 48))
        sy = int(max(12, top_y[sx] + rng.uniform(-2, 4)))
        sz = float(rng.uniform(2.0, 4.0))
        c = (255, 255, 255, 240) if mode == "dark" else (190, 215, 255, 215)
        sd.line([(sx - sz, sy), (sx + sz, sy)], fill=c, width=1)
        sd.line([(sx, sy - sz), (sx, sy + sz)], fill=c, width=1)

    return base


def draw_petal_shape(draw: ImageDraw.ImageDraw, cx: float, cy: float, r: float, angle: float, color: Tuple[int, int, int, int]) -> None:
    pts = []
    for k in range(10):
        t = (k / 10.0) * 2.0 * math.pi
        px = r * 1.15 * math.cos(t)
        py = r * 0.62 * math.sin(t)
        # Rotate
        rx = cx + px * math.cos(angle) - py * math.sin(angle)
        ry = cy + px * math.sin(angle) + py * math.cos(angle)
        pts.append((rx, ry))
    draw.polygon(pts, fill=color)


def draw_sakura_ledge(mode: str, seed: int = 101) -> Image.Image:
    rng = np.random.default_rng(seed)
    img = Image.new("RGBA", (LEDGE_W, LEDGE_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Soft pink cushion ribbon along bottom edge (inside y=48..60)
    bar_c = (248, 178, 206, 150) if mode == "dark" else (244, 152, 188, 145)
    d.rounded_rectangle([24, 51, LEDGE_W - 24, 59], radius=4, fill=bar_c)
    img = img.filter(ImageFilter.GaussianBlur(1.8))

    d = ImageDraw.Draw(img)
    palette = (
        [(255, 224, 236, 240), (255, 188, 214, 235), (244, 154, 192, 225), (255, 240, 246, 245)]
        if mode == "dark"
        else [(255, 196, 218, 235), (244, 152, 188, 230), (232, 128, 170, 220), (255, 232, 242, 245)]
    )
    for _ in range(135):
        cx = float(rng.uniform(36, LEDGE_W - 36))
        cy = float(rng.uniform(41, 56))
        r = float(rng.uniform(4.5, 9.5))
        ang = float(rng.uniform(-0.8, 0.8))
        col = palette[int(rng.integers(0, len(palette)))]
        draw_petal_shape(d, cx, cy, r, ang, col)
    return img


def draw_maple_leaf(draw: ImageDraw.ImageDraw, cx: float, cy: float, r: float, angle: float, color: Tuple[int, int, int, int]) -> None:
    pts = []
    # Stylized 5-point maple silhouette
    radii = [1.0, 0.42, 0.88, 0.42, 0.68, 0.36, 0.32, 0.36, 0.68, 0.42, 0.88, 0.42]
    for k, rr in enumerate(radii):
        t = (k / len(radii)) * 2.0 * math.pi - math.pi / 2.0 + angle
        pts.append((cx + r * rr * math.cos(t), cy + r * rr * 0.72 * math.sin(t)))
    draw.polygon(pts, fill=color)


def draw_autumn_ledge(mode: str, seed: int = 202) -> Image.Image:
    rng = np.random.default_rng(seed)
    img = Image.new("RGBA", (LEDGE_W, LEDGE_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    bar_c = (218, 118, 52, 145) if mode == "dark" else (210, 108, 48, 140)
    d.rounded_rectangle([24, 51, LEDGE_W - 24, 59], radius=4, fill=bar_c)
    img = img.filter(ImageFilter.GaussianBlur(1.8))

    d = ImageDraw.Draw(img)
    palette = (
        [(238, 92, 48, 240), (248, 152, 44, 240), (196, 56, 46, 235), (255, 200, 76, 240)]
        if mode == "dark"
        else [(216, 74, 42, 235), (234, 134, 38, 235), (178, 48, 40, 230), (240, 178, 56, 235)]
    )
    for _ in range(110):
        cx = float(rng.uniform(36, LEDGE_W - 36))
        cy = float(rng.uniform(41, 56))
        r = float(rng.uniform(5.5, 11.5))
        ang = float(rng.uniform(-1.0, 1.0))
        col = palette[int(rng.integers(0, len(palette)))]
        draw_maple_leaf(d, cx, cy, r, ang, col)
    return img


def draw_starlight_ledge(mode: str, seed: int = 303) -> Image.Image:
    rng = np.random.default_rng(seed)
    img = Image.new("RGBA", (LEDGE_W, LEDGE_H), (0, 0, 0, 0))

    # Gradient aurora shimmer line along y=49..58
    arr = np.zeros((LEDGE_H, LEDGE_W, 4), dtype=np.uint8)
    x = np.linspace(0, 1, LEDGE_W, dtype=np.float32)
    taper = np.clip(np.minimum(x / 0.04, (1.0 - x) / 0.04), 0.0, 1.0)
    # Aurora hue wave: indigo -> cyan -> lavender -> blush
    c_r = 140 + 70 * np.sin(x * math.pi * 2.0 + 0.5)
    c_g = 175 + 55 * np.sin(x * math.pi * 2.0 + 2.2)
    c_b = 248 + 7 * np.cos(x * math.pi * 2.0)

    yy = np.arange(LEDGE_H, dtype=np.float32)[:, None]
    dist = np.abs(yy - 54.0)
    band = np.exp(-0.5 * (dist / 2.6) ** 2) * taper[None, :] * (0.78 if mode == "dark" else 0.72)

    arr[:, :, 0] = np.clip(c_r[None, :], 0, 255).astype(np.uint8)
    arr[:, :, 1] = np.clip(c_g[None, :], 0, 255).astype(np.uint8)
    arr[:, :, 2] = np.clip(c_b[None, :], 0, 255).astype(np.uint8)
    arr[:, :, 3] = np.clip(band * 255.0, 0, 255).astype(np.uint8)

    base = Image.fromarray(arr, mode="RGBA")
    sd = ImageDraw.Draw(base)
    for _ in range(44):
        sx = float(rng.uniform(42, LEDGE_W - 42))
        sy = float(rng.uniform(34, 57))
        sz = float(rng.uniform(2.5, 6.0))
        col = (240, 245, 255, 235) if mode == "dark" else (126, 118, 224, 210)
        # 4-point star
        pts = [
            (sx, sy - sz), (sx + sz * 0.25, sy - sz * 0.25),
            (sx + sz, sy), (sx + sz * 0.25, sy + sz * 0.25),
            (sx, sy + sz), (sx - sz * 0.25, sy + sz * 0.25),
            (sx - sz, sy), (sx - sz * 0.25, sy - sz * 0.25),
        ]
        sd.polygon(pts, fill=col)
    return base


def make_ledge(season: str, mode: str) -> Image.Image:
    if season == "winter-xmas":
        return draw_snow_ledge(mode)
    if season == "sakura-spring":
        return draw_sakura_ledge(mode)
    if season == "autumn-maple":
        return draw_autumn_ledge(mode)
    return draw_starlight_ledge(mode)


def draw_4star(d: ImageDraw.ImageDraw, cx: float, cy: float, r: float, color: Tuple[int, int, int, int]) -> None:
    pts = [
        (cx, cy - r), (cx + r * 0.26, cy - r * 0.26),
        (cx + r, cy), (cx + r * 0.26, cy + r * 0.26),
        (cx, cy + r), (cx - r * 0.26, cy + r * 0.26),
        (cx - r, cy), (cx - r * 0.26, cy - r * 0.26),
    ]
    d.polygon(pts, fill=color)


def draw_heart(d: ImageDraw.ImageDraw, cx: float, cy: float, r: float, color: Tuple[int, int, int, int]) -> None:
    pts = []
    for k in range(24):
        t = (k / 24.0) * 2.0 * math.pi
        hx = 16 * math.sin(t) ** 3
        hy = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + hx * r / 16.0, cy + hy * r / 16.0))
    d.polygon(pts, fill=color)


def generate_fx_strips(season: str) -> Tuple[Image.Image, Image.Image]:
    """Generate 4-frame Jump Burst FX (1024x192) and Working Sparkle/Heart FX (1024x192)."""
    palettes = {
        "winter-xmas": [(255, 255, 255), (195, 228, 255), (255, 232, 168)],
        "sakura-spring": [(255, 200, 222), (255, 238, 245), (246, 152, 192)],
        "autumn-maple": [(255, 192, 74), (244, 118, 52), (255, 232, 170)],
        "starlight-clean": [(208, 214, 255), (156, 234, 255), (248, 192, 255)],
    }
    pal = palettes[season]

    # Jump burst strip: rising sparkling dust/snow/petals from bottom center (exact homage to 00:01.5-00:02.0)
    jump = Image.new("RGBA", (FX_W * 4, FX_H), (0, 0, 0, 0))
    rng = np.random.default_rng(77)
    base_particles = [
        (float(rng.uniform(-90, 90)), float(rng.uniform(22, 108)), float(rng.uniform(2.5, 6.2)), int(rng.integers(0, 3)))
        for _ in range(28)
    ]
    for f in range(4):
        frame = Image.new("RGBA", (FX_W, FX_H), (0, 0, 0, 0))
        d = ImageDraw.Draw(frame)
        prog = (f + 0.5) / 4.0  # 0.125 .. 0.875
        fade = math.sin(prog * math.pi)
        for dx, rise, r, ci in base_particles:
            px = FX_W / 2.0 + dx * (0.45 + 0.72 * prog)
            py = FX_H - 12 - rise * prog
            a = int(np.clip(fade * 250, 0, 255))
            c = (*pal[ci], a)
            # Soft vertical motion streak matching X video jump particles
            d.line([(px, py), (px, py + 12 * prog + 3)], fill=(*pal[ci], int(a * 0.48)), width=2)
            if season == "sakura-spring" and ci != 1:
                draw_petal_shape(d, px, py, r * 1.1, prog * 2.0 + dx * 0.05, c)
            elif season == "autumn-maple" and ci != 2:
                draw_maple_leaf(d, px, py, r * 1.25, prog * 1.8 + dx * 0.04, c)
            elif ci == 2:
                draw_4star(d, px, py, r * 1.35, c)
            else:
                d.ellipse([px - r * 0.65, py - r * 0.65, px + r * 0.65, py + r * 0.65], fill=c)
        jump.paste(frame, (f * FX_W, 0), frame)

    # Working / streaming heart & sparkle FX
    work = Image.new("RGBA", (FX_W * 4, FX_H), (0, 0, 0, 0))
    specs = [
        (54, 118, 9, "heart", (255, 134, 186)),
        (198, 98, 10, "star", pal[2]),
        (82, 54, 8, "star", pal[0]),
        (178, 146, 7, "heart", (128, 200, 255)),
        (132, 34, 11, "star", pal[1]),
        (216, 138, 6, "star", pal[0]),
        (44, 72, 6, "star", pal[2]),
    ]
    for f in range(4):
        frame = Image.new("RGBA", (FX_W, FX_H), (0, 0, 0, 0))
        d = ImageDraw.Draw(frame)
        phase = f / 4.0 * 2.0 * math.pi
        for idx, (bx, by, r, kind, col) in enumerate(specs):
            px = bx + 4.0 * math.sin(phase + idx * 1.1)
            py = by - 9.0 * ((f + idx * 0.6) % 4) / 3.0
            sc = 0.68 + 0.42 * (0.5 + 0.5 * math.sin(phase + idx * 1.7))
            a = int(170 + 80 * (0.5 + 0.5 * math.cos(phase + idx * 1.3)))
            if kind == "heart":
                draw_heart(d, px, py, r * sc, (*col, a))
            else:
                draw_4star(d, px, py, r * sc * 1.15, (*col, a))
        work.paste(frame, (f * FX_W, 0), frame)

    return jump, work


def build_qa_sheet() -> None:
    """Visualize processed seasons' left/right borders and ledges on Dark & Light backdrops."""
    seasons_present = [
        s for s in SEASONS
        if ((OUT_BORDERS / s / "dark-left.png").exists() or (OUT_BORDERS / s / "light-left.png").exists())
    ]
    if not seasons_present:
        print("  [QA]     no borders present to visualize")
        return

    pw, ph = 240, 280
    lw, lh = 560, 70
    row_h = max(ph, lh + 120)
    sheet_w = pw * 4 + 40
    sheet_h = row_h * len(seasons_present) + 40
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (24, 26, 36, 255))
    d = ImageDraw.Draw(sheet)

    for i, season in enumerate(seasons_present):
        y = 20 + i * row_h
        sdir = OUT_BORDERS / season
        # Dark preview panel
        dark_panel = Image.new("RGBA", (pw * 2, ph), (15, 18, 26, 255))
        if (sdir / "dark-left.png").exists() and (sdir / "dark-right.png").exists():
            dl = Image.open(sdir / "dark-left.png").resize((150, ph), Image.Resampling.LANCZOS)
            dr = Image.open(sdir / "dark-right.png").resize((150, ph), Image.Resampling.LANCZOS)
            dark_panel.alpha_composite(dl, (0, 0))
            dark_panel.alpha_composite(dr, (pw * 2 - 150, 0))
            dark_label = f"{season} (DARK)"
        else:
            ImageDraw.Draw(dark_panel).text((pw - 70, ph // 2 - 10), "DARK BORDER MISSING", fill=(255, 160, 120))
            dark_label = f"{season} (DARK MISSING)"
        if (sdir / "ledge-dark.png").exists():
            dlg = Image.open(sdir / "ledge-dark.png").resize((300, 12), Image.Resampling.LANCZOS)
            ImageDraw.Draw(dark_panel).rounded_rectangle([90, ph - 62, 390, ph - 16], radius=10, fill=(28, 33, 46, 225), outline=(140, 165, 220, 120))
            dark_panel.alpha_composite(dlg, (90, ph - 72))
        sheet.paste(dark_panel, (12, y))

        # Light preview panel
        light_panel = Image.new("RGBA", (pw * 2, ph), (250, 252, 255, 255))
        if (sdir / "light-left.png").exists() and (sdir / "light-right.png").exists():
            ll = Image.open(sdir / "light-left.png").resize((150, ph), Image.Resampling.LANCZOS)
            lr = Image.open(sdir / "light-right.png").resize((150, ph), Image.Resampling.LANCZOS)
            light_panel.alpha_composite(ll, (0, 0))
            light_panel.alpha_composite(lr, (pw * 2 - 150, 0))
            light_label = f"{season} (LIGHT)"
        else:
            ImageDraw.Draw(light_panel).text((pw - 72, ph // 2 - 10), "LIGHT BORDER MISSING", fill=(180, 60, 60))
            light_label = f"{season} (LIGHT MISSING)"
        if (sdir / "ledge-light.png").exists():
            llg = Image.open(sdir / "ledge-light.png").resize((300, 12), Image.Resampling.LANCZOS)
            ImageDraw.Draw(light_panel).rounded_rectangle([90, ph - 62, 390, ph - 16], radius=10, fill=(255, 255, 255, 235), outline=(150, 175, 215, 160))
            light_panel.alpha_composite(llg, (90, ph - 72))
        sheet.paste(light_panel, (28 + pw * 2, y))

        d.text((22, y + 6), dark_label, fill=(255, 230, 160))
        d.text((38 + pw * 2, y + 6), light_label, fill=(40, 50, 80))

    OUT_QA.mkdir(parents=True, exist_ok=True)
    out_path = OUT_QA / "borders-qa.png"
    sheet.save(out_path)
    print(f"  [QA]     saved {out_path} ({sheet.size[0]}x{sheet.size[1]})")


def main() -> None:
    for season in SEASONS:
        sdir = OUT_BORDERS / season
        sdir.mkdir(parents=True, exist_ok=True)
        done_modes = []
        for mode in ["dark", "light"]:
            raw_path = RAW_BORDERS / f"{season}-{mode}.png"
            if not raw_path.exists():
                print(f"  [skip]   {season:16s} {mode:5s} (missing {raw_path.name})")
                continue
            img = Image.open(raw_path)
            left = extract_border_panel(img, "left", mode)
            right = extract_border_panel(img, "right", mode)
            left.save(sdir / f"{mode}-left.png", optimize=True)
            right.save(sdir / f"{mode}-right.png", optimize=True)
            ledge = make_ledge(season, mode)
            ledge.save(sdir / f"ledge-{mode}.png", optimize=True)
            done_modes.append(mode)
        if len(done_modes) == 2:
            jump_fx, work_fx = generate_fx_strips(season)
            jump_fx.save(sdir / "fx-jump.png", optimize=True)
            work_fx.save(sdir / "fx-work.png", optimize=True)
            print(f"  [season] {season:16s} -> processed BOTH borders, ledges & FX")
        elif len(done_modes) == 1:
            print(f"  [part]   {season:16s} -> processed {done_modes[0]} only (awaiting pair)")
        else:
            print(f"  [skip]   {season:16s} -> awaiting dark & light borders")
    build_qa_sheet()


if __name__ == "__main__":
    main()
