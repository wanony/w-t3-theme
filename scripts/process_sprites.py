#!/usr/bin/env python3
"""Process raw 4x4 chibi mascot sprite sheets and 4x5 pet sheets.

Features:
- Border flood-fill chroma-green (#00FF00) removal (never global color-key,
  preserving small greens such as Kimi's rainbow prism).
- Strict enclosed pure-chroma-green pocket removal (between arms/legs/hair).
- Edge anti-aliasing + green spill suppression for clean dark/light rendering.
- Alpha-density valley segmentation around grid quarters (prevents clipping).
- Per-cell connected-component speckle removal keeping nearby floating props.
- Baseline & scale normalization:
  - Idle / Run rows: max 158px tall (width <= 176px), feet at y = 182.
  - Jump row: Col 0 y=182, Col 1 y=166, Col 2 y=158, Col 3 y=182.
  - Laptop row: max 136px tall (width <= 178px), bottom at y = 184.
- Generates mirrored Run Right (Cols 8-11) from Run Left (Cols 4-7).
- Emits split dark/light visual QA contact sheet at assets/processed/qa/mascots-qa.png.
"""

from __future__ import annotations

import argparse
import collections
from pathlib import Path
from typing import List, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
RAW_MASCOTS = ROOT / "assets" / "raw" / "mascots"
RAW_MASCOTS_WINTER = ROOT / "assets" / "raw" / "mascots-winter"
RAW_PETS = ROOT / "assets" / "raw" / "pets"
OUT_MASCOTS = ROOT / "assets" / "processed" / "mascots"
OUT_MASCOTS_WINTER = ROOT / "assets" / "processed" / "mascots-winter"
OUT_PETS = ROOT / "assets" / "processed" / "pets"
OUT_QA = ROOT / "assets" / "processed" / "qa"

MASCOTS = [
    "gemini",
    "claude",
    "openai",
    "grok",
    "deepseek",
    "mistral",
    "qwen",
    "kimi",
    "glm",
    "minimax",
]

CELL = 192
PET_CELL = 96

# Optional horizontal flips per (mascot_name, raw_row, raw_col) to keep laptop side consistent.
CELL_HFLIPS = {
    ("gemini", 3, 3),
    ("grok", 3, 0),
    ("mistral", 3, 3),
    ("qwen", 3, 0),
    ("qwen", 3, 1),
}

WINTER_CELL_HFLIPS: set[tuple[str, int, int]] = set()


def sample_border_bg(rgb: np.ndarray) -> np.ndarray:
    """Estimate exact background green RGB from the outermost 4px ring."""
    h, w, _ = rgb.shape
    ring = np.concatenate(
        [
            rgb[:4, :, :].reshape(-1, 3),
            rgb[h - 4 :, :, :].reshape(-1, 3),
            rgb[:, :4, :].reshape(-1, 3),
            rgb[:, w - 4 :, :].reshape(-1, 3),
        ],
        axis=0,
    ).astype(np.float32)
    # Keep pixels that are distinctly green-ish in case a sprite touches edge.
    greenish = (ring[:, 1] > ring[:, 0] + 40) & (ring[:, 1] > ring[:, 2] + 40)
    if greenish.sum() > 20:
        ring = ring[greenish]
    return np.median(ring, axis=0)


def chroma_key_floodfill(img: Image.Image) -> Image.Image:
    """Remove chroma-green background via edge flood-fill + strict pocket cleanup + despill."""
    rgba = np.array(img.convert("RGBA"), dtype=np.uint8)
    rgb = rgba[:, :, :3].astype(np.int16)
    h, w, _ = rgb.shape

    bg_med = sample_border_bg(rgba[:, :, :3])
    bg_r, bg_g, bg_b = float(bg_med[0]), float(bg_med[1]), float(bg_med[2])

    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    max_rb = np.maximum(r, b)
    green_excess = g - max_rb
    dist_bg = np.sqrt(
        (r - bg_r) ** 2 + (g - bg_g) ** 2 + (b - bg_b) ** 2
    )

    # Candidate mask for flood-fill from image exterior.
    flood_cand = (
        ((green_excess > 34) & (g > 105))
        | ((dist_bg < 72) & (green_excess > 20))
    )

    # Fast iterative BFS from border pixels on candidate mask.
    visited = np.zeros((h, w), dtype=bool)
    q: collections.deque[Tuple[int, int]] = collections.deque()

    for x in range(w):
        if flood_cand[0, x] and not visited[0, x]:
            visited[0, x] = True
            q.append((0, x))
        if flood_cand[h - 1, x] and not visited[h - 1, x]:
            visited[h - 1, x] = True
            q.append((h - 1, x))
    for y in range(h):
        if flood_cand[y, 0] and not visited[y, 0]:
            visited[y, 0] = True
            q.append((y, 0))
        if flood_cand[y, w - 1] and not visited[y, w - 1]:
            visited[y, w - 1] = True
            q.append((y, w - 1))

    while q:
        cy, cx = q.popleft()
        if cy > 0 and flood_cand[cy - 1, cx] and not visited[cy - 1, cx]:
            visited[cy - 1, cx] = True
            q.append((cy - 1, cx))
        if cy + 1 < h and flood_cand[cy + 1, cx] and not visited[cy + 1, cx]:
            visited[cy + 1, cx] = True
            q.append((cy + 1, cx))
        if cx > 0 and flood_cand[cy, cx - 1] and not visited[cy, cx - 1]:
            visited[cy, cx - 1] = True
            q.append((cy, cx - 1))
        if cx + 1 < w and flood_cand[cy, cx + 1] and not visited[cy, cx + 1]:
            visited[cy, cx + 1] = True
            q.append((cy, cx + 1))

    # Strict enclosed chroma-green pockets (e.g., gaps between legs/arms/hair loops).
    # Catches JPEG-bleed neon green next to blonde hair/dark outlines (low blue!)
    # while keeping pastel cyan/mint and soft rainbow prism hues solid.
    strict_pocket = (
        (
            (g > 140)
            & (green_excess > 55)
            & (r < 130)
            & (b < 110)
            & (dist_bg < 110)
        )
        | (
            (g > 115)
            & (green_excess > 38)
            & (b < 95)
            & ((g - b) > 78)
        )
    )
    bg_mask = visited | strict_pocket

    # Expand soft matte 1px outward from background for anti-aliased fringe cleanup.
    alpha = np.where(bg_mask, 0, 255).astype(np.float32)

    def dilate1(mask: np.ndarray) -> np.ndarray:
        out = mask.copy()
        out[:-1, :] |= mask[1:, :]
        out[1:, :] |= mask[:-1, :]
        out[:, :-1] |= mask[:, 1:]
        out[:, 1:] |= mask[:, :-1]
        return out

    ring1 = dilate1(bg_mask) & (~bg_mask)
    ring2 = dilate1(bg_mask | ring1) & (~bg_mask) & (~ring1)

    # Soften fringe pixels that carry noticeable green excess (anti-alias edge).
    fringe_soft = ring1 & (green_excess > 18)
    # Linear fade: excess 18 -> alpha 220, excess 85+ -> alpha 0
    soft_val = np.clip(1.0 - (green_excess.astype(np.float32) - 12.0) / 72.0, 0.0, 1.0)
    alpha[fringe_soft] = np.minimum(alpha[fringe_soft], soft_val[fringe_soft] * 255.0)

    # Catch residual 1px faint green halo on ring2 as well.
    ring2_green = ring2 & (green_excess > 28)
    soft_val2 = np.clip(1.0 - (green_excess.astype(np.float32) - 22.0) / 75.0, 0.0, 1.0)
    alpha[ring2_green] = np.minimum(alpha[ring2_green], soft_val2[ring2_green] * 255.0)

    # Green despill on all semi-transparent pixels and 2px boundary ring.
    despill_zone = ring1 | ring2 | ((alpha > 0) & (alpha < 255))
    out_rgb = rgba[:, :, :3].copy()
    max_rb_u8 = np.maximum(out_rgb[:, :, 0], out_rgb[:, :, 2])
    spill = despill_zone & (out_rgb[:, :, 1] > max_rb_u8)
    # Slightly darken despilled pixels near dark outlines so no bright gray/yellow edge shows.
    out_rgb[:, :, 1] = np.where(spill, max_rb_u8, out_rgb[:, :, 1])

    # Remove tiny leftover pure-green spill on edge pixels where G was dominant.
    very_transparent = alpha < 24
    alpha[very_transparent] = 0

    out = np.dstack([out_rgb, np.clip(alpha, 0, 255).astype(np.uint8)])
    return Image.fromarray(out, mode="RGBA")


def find_grid_cuts(alpha: np.ndarray, n_parts: int, axis: int) -> List[int]:
    """Find optimal cut positions near equal subdivisions using alpha-density valleys.

    axis=0 splits rows (Y), axis=1 splits columns (X).
    """
    length = alpha.shape[axis]
    # Density of non-transparent pixels along the orthogonal axis.
    other = 1 - axis
    density = (alpha > 16).sum(axis=other).astype(np.float32)

    cuts = [0]
    step = length / n_parts
    window = max(12, int(step * 0.14))
    for i in range(1, n_parts):
        center = int(round(i * step))
        lo = max(cuts[-1] + 10, center - window)
        hi = min(length - 10, center + window)
        if lo >= hi:
            cuts.append(center)
            continue
        seg = density[lo : hi + 1]
        min_val = seg.min()
        # Pick the center of the widest flat minimum band (usually pure 0s).
        low_idxs = np.where(seg <= min_val + max(1.0, seg.max() * 0.005))[0]
        # Prefer index closest to exact center among minimum points.
        rel = low_idxs[np.argmin(np.abs((lo + low_idxs) - center))]
        cuts.append(int(lo + rel))
    cuts.append(length)
    return cuts


def clean_cell_components(cell_rgba: np.ndarray, min_area: int = 12, max_gap: int = 34) -> np.ndarray:
    """Keep largest connected component + nearby accessory components; drop stray speckles."""
    h, w, _ = cell_rgba.shape
    mask = cell_rgba[:, :, 3] > 20
    if not mask.any():
        return cell_rgba

    labels = np.zeros((h, w), dtype=np.int32)
    comps = []  # (label_id, area, y0, y1, x0, x1)
    cur = 0
    for y in range(h):
        row = mask[y]
        lrow = labels[y]
        for x in range(w):
            if row[x] and lrow[x] == 0:
                cur += 1
                q = collections.deque([(y, x)])
                labels[y, x] = cur
                area = 0
                y0 = y1 = y
                x0 = x1 = x
                while q:
                    cy, cx = q.popleft()
                    area += 1
                    if cy < y0:
                        y0 = cy
                    elif cy > y1:
                        y1 = cy
                    if cx < x0:
                        x0 = cx
                    elif cx > x1:
                        x1 = cx
                    if cy > 0 and mask[cy - 1, cx] and labels[cy - 1, cx] == 0:
                        labels[cy - 1, cx] = cur
                        q.append((cy - 1, cx))
                    if cy + 1 < h and mask[cy + 1, cx] and labels[cy + 1, cx] == 0:
                        labels[cy + 1, cx] = cur
                        q.append((cy + 1, cx))
                    if cx > 0 and mask[cy, cx - 1] and labels[cy, cx - 1] == 0:
                        labels[cy, cx - 1] = cur
                        q.append((cy, cx - 1))
                    if cx + 1 < w and mask[cy, cx + 1] and labels[cy, cx + 1] == 0:
                        labels[cy, cx + 1] = cur
                        q.append((cy, cx + 1))
                comps.append((cur, area, y0, y1, x0, x1))

    if not comps:
        return cell_rgba

    comps.sort(key=lambda c: c[1], reverse=True)
    main_id, main_area, my0, my1, mx0, mx1 = comps[0]
    keep = {main_id}

    # Include accessories (stars, hearts, floating ribbons, pet bubbles) near main bbox.
    for cid, area, y0, y1, x0, x1 in comps[1:]:
        if area < min_area:
            continue
        dx = max(0, mx0 - x1, x0 - mx1)
        dy = max(0, my0 - y1, y0 - my1)
        # Do not pull in fragments clinging tightly to the cell borders (likely neighbor leak).
        touches_edge = (x0 <= 1 or x1 >= w - 2 or y0 <= 1 or y1 >= h - 2)
        if touches_edge and area < main_area * 0.08:
            continue
        if dx <= max_gap and dy <= max_gap:
            keep.add(cid)

    out = cell_rgba.copy()
    keep_mask = np.isin(labels, list(keep))
    out[:, :, 3] = np.where(keep_mask, out[:, :, 3], 0)
    return out


def align_sprite_to_cell(
    cell_rgba: np.ndarray,
    canvas_size: int,
    target_h: int,
    max_w: int,
    bottom_y: int,
    center_mode: str = "median",
) -> Image.Image:
    """Crop tightly, resize preserving aspect ratio, and align to exact baseline."""
    arr = cell_rgba
    ys, xs = np.where(arr[:, :, 3] > 24)
    if len(ys) == 0:
        return Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))

    y0, y1 = int(ys.min()), int(ys.max()) + 1
    x0, x1 = int(xs.min()), int(xs.max()) + 1
    crop = arr[y0:y1, x0:x1]
    ch, cw = crop.shape[:2]

    scale = min(target_h / max(ch, 1), max_w / max(cw, 1))
    nw = max(1, int(round(cw * scale)))
    nh = max(1, int(round(ch * scale)))

    resized = Image.fromarray(crop, mode="RGBA").resize((nw, nh), Image.Resampling.LANCZOS)
    rarr = np.array(resized)

    if center_mode == "median":
        # Weight horizontal center by lower/middle body pixels so long tails don't push torso off-center.
        ry, rx = np.where(rarr[:, :, 3] > 32)
        if len(rx) > 0:
            body_x = float(np.median(rx))
            px = int(round(canvas_size / 2.0 - body_x))
        else:
            px = (canvas_size - nw) // 2
    else:
        px = (canvas_size - nw) // 2

    # Clamp horizontally inside cell with >= 2px padding.
    px = max(2, min(canvas_size - nw - 2, px))
    py = max(2, min(canvas_size - nh - 2, bottom_y - nh))

    canvas = Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))
    canvas.paste(resized, (px, py), resized)
    return canvas


def process_mascot(
    name: str,
    raw_dir: Path = RAW_MASCOTS,
    out_dir: Path = OUT_MASCOTS,
    cell_flips: set[tuple[str, int, int]] = CELL_HFLIPS,
) -> Image.Image:
    src_path = raw_dir / f"{name}.png"
    if not src_path.exists():
        raise FileNotFoundError(f"Missing raw mascot sheet: {src_path}")

    raw = Image.open(src_path)
    keyed = chroma_key_floodfill(raw)
    arr = np.array(keyed)
    alpha = arr[:, :, 3]

    y_cuts = find_grid_cuts(alpha, 4, axis=0)
    x_cuts = find_grid_cuts(alpha, 4, axis=1)

    strip = Image.new("RGBA", (CELL * 20, CELL), (0, 0, 0, 0))

    # Row-by-row processing
    jump_baselines = [182, 166, 158, 182]
    run_left_frames: List[Image.Image] = []

    for r in range(4):
        for c in range(4):
            cell_raw = arr[y_cuts[r] : y_cuts[r + 1], x_cuts[c] : x_cuts[c + 1]]
            cell_clean = clean_cell_components(cell_raw, min_area=14, max_gap=max(24, int(arr.shape[0] * 0.03)))

            if r == 0:  # Idle & Emote -> Cols 0..3
                frame = align_sprite_to_cell(cell_clean, CELL, target_h=158, max_w=176, bottom_y=182, center_mode="median")
                strip.paste(frame, (c * CELL, 0), frame)
            elif r == 1:  # Run Left -> Cols 4..7 (and mirrored Run Right -> Cols 8..11)
                frame = align_sprite_to_cell(cell_clean, CELL, target_h=156, max_w=176, bottom_y=182, center_mode="median")
                strip.paste(frame, ((4 + c) * CELL, 0), frame)
                run_left_frames.append(frame)
            elif r == 2:  # Jump -> Cols 12..15
                by = jump_baselines[c]
                th = 154 if c in (1, 2) else 150 if c == 0 else 156
                frame = align_sprite_to_cell(cell_clean, CELL, target_h=th, max_w=176, bottom_y=by, center_mode="median")
                strip.paste(frame, ((12 + c) * CELL, 0), frame)
            elif r == 3:  # Sit & Type on Laptop -> Cols 16..19
                frame = align_sprite_to_cell(cell_clean, CELL, target_h=136, max_w=178, bottom_y=184, center_mode="median")
                if (name, r, c) in cell_flips:
                    frame = frame.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
                strip.paste(frame, ((16 + c) * CELL, 0), frame)

    # Generate Run Right (Cols 8..11) by mirroring Run Left
    for c, frame in enumerate(run_left_frames):
        mirrored = frame.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        strip.paste(mirrored, ((8 + c) * CELL, 0), mirrored)

    out_path = out_dir / f"{name}.png"
    strip.save(out_path, optimize=True)
    print(f"  [mascot] {name:10s} -> {out_path.name} ({strip.size[0]}x{strip.size[1]}) cuts y={y_cuts} x={x_cuts}")
    return strip


def process_pets() -> Image.Image:
    all_pets = Image.new("RGBA", (PET_CELL * 40, PET_CELL), (0, 0, 0, 0))
    pet_idx = 0
    for sheet_name in ["pets-1.png", "pets-2.png"]:
        src_path = RAW_PETS / sheet_name
        if not src_path.exists():
            raise FileNotFoundError(f"Missing raw pet sheet: {src_path}")
        raw = Image.open(src_path)
        keyed = chroma_key_floodfill(raw)
        arr = np.array(keyed)
        alpha = arr[:, :, 3]

        y_cuts = find_grid_cuts(alpha, 5, axis=0)
        x_cuts = find_grid_cuts(alpha, 4, axis=1)
        print(f"  [pets]   {sheet_name:10s} cuts y={y_cuts} x={x_cuts}")

        for r in range(5):
            for c in range(4):
                cell_raw = arr[y_cuts[r] : y_cuts[r + 1], x_cuts[c] : x_cuts[c + 1]]
                cell_clean = clean_cell_components(cell_raw, min_area=10, max_gap=max(52, int(arr.shape[0] * 0.055)))
                # Center vertically around y=80 inside 96x96
                ys, xs = np.where(cell_clean[:, :, 3] > 24)
                if len(ys) == 0:
                    frame = Image.new("RGBA", (PET_CELL, PET_CELL), (0, 0, 0, 0))
                else:
                    y0, y1 = int(ys.min()), int(ys.max()) + 1
                    x0, x1 = int(xs.min()), int(xs.max()) + 1
                    crop = cell_clean[y0:y1, x0:x1]
                    ch, cw = crop.shape[:2]
                    scale = min(74.0 / max(ch, 1), 82.0 / max(cw, 1))
                    nw, nh = max(1, int(round(cw * scale))), max(1, int(round(ch * scale)))
                    resized = Image.fromarray(crop, mode="RGBA").resize((nw, nh), Image.Resampling.LANCZOS)
                    frame = Image.new("RGBA", (PET_CELL, PET_CELL), (0, 0, 0, 0))
                    px = (PET_CELL - nw) // 2
                    py = (PET_CELL - nh) // 2
                    frame.paste(resized, (px, py), resized)
                col_offset = pet_idx * 4 + c
                all_pets.paste(frame, (col_offset * PET_CELL, 0), frame)
            pet_idx += 1

    out_path = OUT_PETS / "all-pets.png"
    all_pets.save(out_path, optimize=True)
    print(f"  [pets]   saved {out_path} ({all_pets.size[0]}x{all_pets.size[1]})")
    return all_pets


def draw_checker_bg(width: int, height: int, dark: bool) -> Image.Image:
    tile = 16
    c1 = (24, 28, 38, 255) if dark else (238, 241, 248, 255)
    c2 = (34, 40, 54, 255) if dark else (252, 253, 255, 255)
    yy, xx = np.indices((height, width))
    pat = ((xx // tile) + (yy // tile)) % 2 == 0
    arr = np.empty((height, width, 4), dtype=np.uint8)
    arr[pat] = c1
    arr[~pat] = c2
    return Image.fromarray(arr, mode="RGBA")


def build_qa_sheet(
    strips: List[Tuple[str, Image.Image]],
    pets: Image.Image | None,
    qa_name: str = "mascots-qa.png",
) -> None:
    """Render processed mascot rows (sample 8 key frames each + optional pets) on split dark/light checkerboard."""
    thumb = 96
    label_w = 110
    cols_show = [0, 1, 4, 6, 8, 14, 16, 18]  # 8 mascot frames
    col_names = ["idle0", "wink", "runL0", "runL2", "runR0", "jump2", "type0", "type2"]
    if pets is not None:
        col_names.extend(["pet0", "pet2"])
    total_w = label_w + len(col_names) * thumb
    header_h = 34
    total_h = header_h + len(strips) * thumb

    dark_bg = draw_checker_bg(total_w // 2, total_h, dark=True)
    light_bg = draw_checker_bg(total_w - total_w // 2, total_h, dark=False)
    sheet = Image.new("RGBA", (total_w, total_h), (0, 0, 0, 255))
    sheet.paste(dark_bg, (0, 0))
    sheet.paste(light_bg, (total_w // 2, 0))

    draw = ImageDraw.Draw(sheet)
    for i, cname in enumerate(col_names):
        draw.text((label_w + i * thumb + 8, 10), cname, fill=(255, 220, 120) if (label_w + i * thumb) < total_w // 2 else (40, 48, 70))

    for r, (name, strip) in enumerate(strips):
        y = header_h + r * thumb
        draw.text((10, y + 40), name.upper(), fill=(240, 245, 255))
        # Baseline guide at local y=91 (182/2)
        draw.line([(label_w, y + 91), (total_w, y + 91)], fill=(255, 80, 140, 180), width=1)
        for i, col in enumerate(cols_show):
            crop = strip.crop((col * CELL, 0, (col + 1) * CELL, CELL)).resize((thumb, thumb), Image.Resampling.LANCZOS)
            sheet.paste(crop, (label_w + i * thumb, y), crop)
        if pets is not None:
            mascot_idx = MASCOTS.index(name)
            for j, pc in enumerate([mascot_idx * 4 + 0, mascot_idx * 4 + 2]):
                crop = pets.crop((pc * PET_CELL, 0, (pc + 1) * PET_CELL, PET_CELL))
                sheet.paste(crop, (label_w + (len(cols_show) + j) * thumb, y), crop)

    out_path = OUT_QA / qa_name
    sheet.save(out_path)
    print(f"  [QA]     saved {out_path} ({sheet.size[0]}x{sheet.size[1]})")


def main() -> None:
    parser = argparse.ArgumentParser(description="Process chibi mascot & pet sprite sheets.")
    parser.add_argument("--set", dest="outfit_set", choices=["standard", "winter"], default="standard")
    parser.add_argument("mascots", nargs="*", help="Optional subset of mascot names to reprocess.")
    args = parser.parse_args()

    if args.outfit_set == "winter":
        raw_dir = RAW_MASCOTS_WINTER
        out_dir = OUT_MASCOTS_WINTER
        cell_flips = WINTER_CELL_HFLIPS
        qa_name = "mascots-winter-qa.png"
    else:
        raw_dir = RAW_MASCOTS
        out_dir = OUT_MASCOTS
        cell_flips = CELL_HFLIPS
        qa_name = "mascots-qa.png"

    out_dir.mkdir(parents=True, exist_ok=True)
    OUT_PETS.mkdir(parents=True, exist_ok=True)
    OUT_QA.mkdir(parents=True, exist_ok=True)

    targets = args.mascots if args.mascots else MASCOTS
    strips: List[Tuple[str, Image.Image]] = []
    for name in MASCOTS:
        raw_p = raw_dir / f"{name}.png"
        out_p = out_dir / f"{name}.png"
        if name in targets and raw_p.exists():
            strips.append((name, process_mascot(name, raw_dir=raw_dir, out_dir=out_dir, cell_flips=cell_flips)))
        elif out_p.exists():
            strips.append((name, Image.open(out_p).convert("RGBA")))
        else:
            print(f"  [skip]   {name:10s} (missing {raw_p.name})")

    pets: Image.Image | None = None
    if args.outfit_set == "winter":
        all_pets_path = OUT_PETS / "all-pets.png"
        if all_pets_path.exists():
            pets = Image.open(all_pets_path).convert("RGBA")
        else:
            print("  [skip]   pets       (missing processed all-pets.png)")
    elif (RAW_PETS / "pets-1.png").exists() and (RAW_PETS / "pets-2.png").exists():
        pets = process_pets()
    else:
        print("  [skip]   pets       (missing pets-1.png and/or pets-2.png)")

    if strips:
        build_qa_sheet(strips, pets, qa_name=qa_name)


if __name__ == "__main__":
    main()
