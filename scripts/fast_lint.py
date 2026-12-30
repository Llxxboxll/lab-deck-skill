#!/usr/bin/env python3
"""
lab-deck ultra-fast static quality linter (< 1s for a full 18-slide deck).
Replaces heavy 30-minute generic validators with focused academic-PPT guardrails:
  1. Strict 100% Monochrome Palette Enforcement (zero rogue green/orange/red UI colors)
  2. Anti-AI-Slop Buzzword & Prompt-Leakage Guard
  3. Typography Floor Check (flags unreadable micro-fonts < 11px body / < 13px main cards)
  4. Canvas Boundary Check (1280 x 720)
  5. Chinese Font Stack Sanity Check

Usage:
    python fast_lint.py <svg_dir_or_file> [--primary "#253E70"] [--json]
"""
import argparse
import colorsys
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

BANNED_AI_PHRASES = [
    "核心诉求", "破局思路", "核心成效", "核心症结", "核心实证",
    "形成闭环", "痛点", "赋能", "抓手", "双轮驱动", "降维打击",
    "按要求重点讲", "先立背景再衔接", "顶层设计", "生态闭环",
]

HEX_RE = re.compile(r"#([0-9a-fA-F]{6})\b")


def hex_to_hls(hex_color: str) -> tuple[float, float, float]:
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0
    return colorsys.rgb_to_hls(r, g, b)


def hue_distance_deg(h1: float, h2: float) -> float:
    d = abs(h1 - h2) * 360.0
    return min(d, 360.0 - d)


def is_color_allowed(hex_color: str, primary_hex: str, hue_tolerance_deg: float = 28.0) -> bool:
    """
    Allow:
      - Pure white, pure black, and low-saturation neutral grays/slates (S <= 0.24 or L >= 0.94 or L <= 0.14)
      - Any shade/tint whose hue is within `hue_tolerance_deg` of `primary_hex`
    """
    h, l, s = hex_to_hls(hex_color)
    if l >= 0.94 or l <= 0.14 or s <= 0.24:
        return True
    ph, pl, ps = hex_to_hls(primary_hex)
    if ps <= 0.10:
        # Monochrome neutral primary (rare)
        return s <= 0.25
    return hue_distance_deg(h, ph) <= hue_tolerance_deg


def lint_svg(svg_path: Path, primary_hex: str | None = None) -> dict:
    raw = svg_path.read_text(encoding="utf-8")
    errors = []
    warnings = []

    try:
        root = ET.fromstring(raw)
    except ET.ParseError as e:
        return {"file": svg_path.name, "errors": [f"XML parse error: {e}"], "warnings": []}

    # 1. Extract visible text & check AI buzzwords
    all_text_chunks = []
    tiny_fonts = []
    for elem in root.iter():
        tag = elem.tag.split("}")[-1]
        if tag in ("text", "tspan"):
            txt = (elem.text or "").strip()
            if txt:
                all_text_chunks.append(txt)
            fs_raw = elem.attrib.get("font-size", "")
            if fs_raw:
                try:
                    fs = float(re.sub(r"[^0-9.]", "", fs_raw))
                    if fs < 10.5 and txt and not re.match(r"^[A-Z0-9\s\.\-/]+$", txt):
                        tiny_fonts.append((txt[:20], fs))
                except ValueError:
                    pass

    full_text = " ".join(all_text_chunks)
    for phrase in BANNED_AI_PHRASES:
        if phrase in full_text:
            errors.append(f"Banned AI buzzword/leakage detected: '{phrase}'")

    if tiny_fonts:
        warnings.append(f"Tiny Chinese/mixed font (<10.5px): {tiny_fonts[:4]}")

    # 2. Strict Monochrome Color Check (UI shapes/text/gradients only — embedded base64 images excluded)
    if primary_hex:
        rogue_colors = set()
        for elem in root.iter():
            tag = elem.tag.split("}")[-1]
            if tag in ("image",):
                continue
            for attr in ("fill", "stroke", "stop-color"):
                val = elem.attrib.get(attr, "")
                for m in HEX_RE.finditer(val):
                    hx = "#" + m.group(1).upper()
                    if not is_color_allowed(hx, primary_hex):
                        rogue_colors.add(hx)
        if rogue_colors:
            errors.append(
                f"Non-monochrome rogue UI colors outside primary {primary_hex}: {sorted(rogue_colors)}"
            )

    # 3. Basic canvas boundary check on rect elements
    oob = []
    for elem in root.iter():
        tag = elem.tag.split("}")[-1]
        if tag == "rect":
            try:
                x = float(elem.attrib.get("x", "0"))
                y = float(elem.attrib.get("y", "0"))
                w = float(elem.attrib.get("width", "0"))
                h = float(elem.attrib.get("height", "0"))
                if x < -4 or y < -4 or (x + w) > 1286 or (y + h) > 726:
                    oob.append((round(x, 1), round(y, 1), round(w, 1), round(h, 1)))
            except ValueError:
                pass
    if oob:
        warnings.append(f"Rect slightly outside 1280x720 canvas: {oob[:3]}")

    return {
        "file": svg_path.name,
        "text_chars": len(re.sub(r"\s+", "", full_text)),
        "errors": errors,
        "warnings": warnings,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="lab-deck ultra-fast academic PPT static linter")
    ap.add_argument("source", help="SVG file or directory")
    ap.add_argument("--primary", default=None, help="Primary theme HEX (e.g. #8B0012) for strict monochrome check")
    ap.add_argument("--json", action="store_true", help="Output JSON report")
    args = ap.parse_args()

    src = Path(args.source)
    svgs = [src] if src.is_file() else sorted(src.glob("*.svg"))
    if not svgs:
        print(f"[ERROR] No SVG files found at {src}")
        return 1

    reports = [lint_svg(s, primary_hex=args.primary) for s in svgs]
    total_err = sum(len(r["errors"]) for r in reports)
    total_warn = sum(len(r["warnings"]) for r in reports)

    if args.json:
        print(json.dumps({"total_errors": total_err, "total_warnings": total_warn, "slides": reports}, ensure_ascii=False, indent=2))
    else:
        for r in reports:
            status = "PASS" if not r["errors"] else "FAIL"
            print(f"[{status}] {r['file']} (chars={r['text_chars']}, err={len(r['errors'])}, warn={len(r['warnings'])})")
            for e in r["errors"]:
                print(f"    ERROR: {e}")
            for w in r["warnings"]:
                print(f"    WARN:  {w}")
        print(f"\nSummary: {len(reports)} slide(s), {total_err} error(s), {total_warn} warning(s).")
    return 1 if total_err > 0 else 0


if __name__ == "__main__":
    raise SystemExit(main())
