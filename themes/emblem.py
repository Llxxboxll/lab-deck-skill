"""
University Emblem Processor for lab-deck:
  1. Removes flat white / near-white backgrounds into clean RGBA transparency.
  2. Extracts the institutional dominant primary color HEX (filtering out white/black/gray).
  3. Generates a crisp monochrome-tinted emblem matching the derived theme primary.
  4. Can synthesize a clean academic seal fallback when offline & no emblem file is supplied.
"""
from __future__ import annotations

import colorsys
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .palette import hex_to_rgb, rgb_to_hex


def remove_white_bg(img: Image.Image, threshold: int = 242) -> Image.Image:
    """Convert flat white background pixels to transparent while preserving anti-aliased edges."""
    rgba = img.convert("RGBA")
    px = rgba.load()
    w, h = rgba.size
    # Only strip white if corners look like a flat white/light background
    corners = [px[0, 0], px[w - 1, 0], px[0, h - 1], px[w - 1, h - 1]]
    if all(c[3] < 20 for c in corners):
        return rgba  # Already transparent
    if not all(c[0] >= threshold - 8 and c[1] >= threshold - 8 and c[2] >= threshold - 8 for c in corners):
        return rgba  # Non-white full-bleed artwork, leave intact

    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            lum = 0.299 * r + 0.587 * g + 0.114 * b
            sat = max(r, g, b) - min(r, g, b)
            if lum >= threshold and sat < 18:
                px[x, y] = (r, g, b, 0)
            elif lum >= threshold - 26 and sat < 22:
                # Soft edge feathering
                alpha = int(round(a * max(0.0, (threshold - lum) / 26.0)))
                px[x, y] = (r, g, b, alpha)
    return rgba


def extract_primary_color(image_path: str | Path, fallback: str = "#253E70") -> str:
    """
    Extract the dominant institutional color HEX from a university emblem image.
    Ignores transparent, white, black, and near-gray background pixels.
    """
    p = Path(image_path)
    if not p.exists():
        return fallback

    with Image.open(p) as raw:
        im = remove_white_bg(raw)
        im.thumbnail((160, 160))
        pixels = list(im.getdata())

    # 36 hue bins (10 degrees each), weighted by saturation and alpha
    bins: dict[int, list[tuple[float, int, int, int]]] = {}
    for r, g, b, a in pixels:
        if a < 80:
            continue
        h, l, s = colorsys.rgb_to_hls(r / 255.0, g / 255.0, b / 255.0)
        if s < 0.18 or l > 0.90 or l < 0.08:
            continue
        b_idx = int((h * 36.0) % 36)
        weight = (s ** 1.3) * (a / 255.0)
        bins.setdefault(b_idx, []).append((weight, r, g, b))

    if not bins:
        return fallback

    # Pick hue bin with largest total saturation-weighted presence (including immediate neighbor bins)
    best_bin = max(
        bins.keys(),
        key=lambda k: sum(x[0] for x in bins.get(k, []))
        + 0.4 * sum(x[0] for x in bins.get((k - 1) % 36, []))
        + 0.4 * sum(x[0] for x in bins.get((k + 1) % 36, [])),
    )
    chosen = bins[best_bin]
    total_w = sum(x[0] for x in chosen)
    mr = sum(x[0] * x[1] for x in chosen) / total_w / 255.0
    mg = sum(x[0] * x[2] for x in chosen) / total_w / 255.0
    mb = sum(x[0] * x[3] for x in chosen) / total_w / 255.0
    return rgb_to_hex(mr, mg, mb)


def recolor_emblem_monochrome(
    image_path: str | Path,
    target_hex: str,
    out_path: str | Path,
    size: int = 256,
) -> Path:
    """
    Create a crisp monochrome version of an emblem in `target_hex` while preserving
    internal negative space and anti-aliased alpha detail.
    """
    tr, tg, tb = hex_to_rgb(target_hex)
    with Image.open(image_path) as raw:
        im = remove_white_bg(raw)
        im.thumbnail((size, size), Image.LANCZOS)
        # Center inside a clean square canvas
        sq = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        ox = (size - im.width) // 2
        oy = (size - im.height) // 2
        sq.paste(im, (ox, oy), im)

    px = sq.load()
    for y in range(size):
        for x in range(size):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
            # Keep white internal highlights white/transparent, map colored/dark strokes to target_hex
            if lum > 0.88:
                # Subtle bright line inside seal -> soft fade
                new_a = int(round(a * max(0.0, (1.0 - lum) / 0.12)))
                px[x, y] = (tr, tg, tb, new_a)
            else:
                # Blend lightness smoothly into target_hex
                px[x, y] = (tr, tg, tb, a)

    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    sq.save(out, "PNG")
    return out


def generate_fallback_seal(
    uni_name_zh: str,
    uni_name_en: str,
    primary_hex: str,
    out_path: str | Path,
    size: int = 256,
) -> Path:
    """
    Render a clean, dignified circular university monogram seal when running offline
    without a downloaded official emblem PNG.
    """
    tr, tg, tb = hex_to_rgb(primary_hex)
    col = (tr, tg, tb, 255)
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)

    pad = 10
    # Concentric academic seal rings
    draw.ellipse([pad, pad, size - pad, size - pad], outline=col, width=7)
    draw.ellipse([pad + 14, pad + 14, size - pad - 14, size - pad - 14], outline=col, width=3)
    draw.ellipse([pad + 34, pad + 34, size - pad - 34, size - pad - 34], outline=col, width=2)

    # Monogram initials from English name or first 2 chars of Chinese name
    words = [w for w in uni_name_en.replace("-", " ").split() if w.upper() not in ("OF", "THE", "AND", "IN")]
    initials = "".join(w[0].upper() for w in words[:4]) if words else uni_name_zh[:2]

    font = None
    for fpath in (
        r"C:\Windows\Fonts\timesbd.ttf",
        r"C:\Windows\Fonts\cambriab.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
    ):
        if Path(fpath).exists():
            font = ImageFont.truetype(fpath, int(size * 0.23))
            break
    if font is None:
        font = ImageFont.load_default()

    bbox = draw.textbbox((0, 0), initials, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(((size - tw) / 2, (size - th) / 2 - bbox[1] * 0.5), initials, fill=col, font=font)

    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out, "PNG")
    return out
