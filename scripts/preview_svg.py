#!/usr/bin/env python3
"""
Fast offline SVG -> PNG preview renderer for lab-deck (via Playwright).
Supports inlined local images (images/ or relative paths) and optional SVG icons.
Usage:
    python preview_svg.py <svg_dir_or_file> <out_png_dir> [--images-dir <dir>] [--scale 1]
"""
import argparse
import base64
import re
import sys
from pathlib import Path

IMG_RE = re.compile(r'''(href=["'])([^"']+\.(?:png|jpg|jpeg|webp))(["'])''', re.I)


def inline_images(svg_text: str, svg_path: Path, images_dir: Path | None = None) -> str:
    """Embed local raster images as base64 data URIs so Playwright renders them offline."""
    search_dirs = []
    if images_dir and images_dir.exists():
        search_dirs.append(images_dir)
    if (svg_path.parent.parent / "images").exists():
        search_dirs.append(svg_path.parent.parent / "images")
    search_dirs.append(svg_path.parent)

    def repl(m):
        prefix, ref, suffix = m.group(1), m.group(2), m.group(3)
        if ref.startswith("data:") or ref.startswith("http://") or ref.startswith("https://"):
            return m.group(0)
        cand = Path(ref)
        fpath = None
        if cand.is_absolute() and cand.exists():
            fpath = cand
        else:
            for d in search_dirs:
                p1 = d / ref
                p2 = d / Path(ref).name
                if p1.exists():
                    fpath = p1
                    break
                if p2.exists():
                    fpath = p2
                    break
        if not fpath:
            return m.group(0)
        ext = fpath.suffix.lower().lstrip(".")
        mime = "image/jpeg" if ext in ("jpg", "jpeg") else f"image/{ext}"
        b64 = base64.b64encode(fpath.read_bytes()).decode("ascii")
        return f"{prefix}data:{mime};base64,{b64}{suffix}"

    return IMG_RE.sub(repl, svg_text)


def render_svgs(svg_paths: list[Path], out_dir: Path, images_dir: Path | None = None, scale: int = 1) -> list[Path]:
    """Render a list of 1280x720 SVGs to crisp PNGs using headless Chromium."""
    from playwright.sync_api import sync_playwright

    out_dir.mkdir(parents=True, exist_ok=True)
    rendered = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 720}, device_scale_factor=scale)
        for sp in svg_paths:
            raw = sp.read_text(encoding="utf-8")
            inlined = inline_images(raw, sp, images_dir=images_dir)
            html = (
                "<!doctype html><html><head><meta charset='utf-8'>"
                "<style>html,body{margin:0;padding:0;width:1280px;height:720px;overflow:hidden;background:#fff;}"
                "svg{display:block;width:1280px;height:720px;}</style></head>"
                f"<body>{inlined}</body></html>"
            )
            page.set_content(html, wait_until="load")
            out_png = out_dir / f"{sp.stem}.png"
            page.screenshot(path=str(out_png), clip={"x": 0, "y": 0, "width": 1280, "height": 720})
            rendered.append(out_png)
            print(f"[OK] {out_png.name}")
        browser.close()
    return rendered


def main() -> int:
    ap = argparse.ArgumentParser(description="lab-deck fast offline SVG -> PNG previewer")
    ap.add_argument("source", help="SVG file or directory containing .svg files")
    ap.add_argument("out_dir", help="Output PNG directory")
    ap.add_argument("--images-dir", default=None, help="Optional images directory")
    ap.add_argument("--scale", type=int, default=1, help="Device scale factor (1=1280x720, 2=2560x1440)")
    args = ap.parse_args()

    src = Path(args.source)
    if src.is_file():
        svgs = [src]
    else:
        svgs = sorted(src.glob("*.svg"))
    if not svgs:
        print(f"[WARN] No SVG files found in {src}")
        return 1
    img_dir = Path(args.images_dir) if args.images_dir else None
    render_svgs(svgs, Path(args.out_dir), images_dir=img_dir, scale=args.scale)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
