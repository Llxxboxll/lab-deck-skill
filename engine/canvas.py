"""
lab-deck Dual-Output Vector Canvas Engine (100% Original, Zero External Skill Dependencies).

Maps a clean 1280 x 720 px academic slide coordinate system simultaneously to:
  1. Standard 1280 x 720 SVG (for <0.3s Playwright PNG preview & <1s static lint)
  2. 100% Native Editable PowerPoint (.pptx) via python-pptx + OOXML:
     - Multi-stop linear gradients (<a:gradFill>)
     - Dashed / solid rounded rectangles (<a:prstGeom prst="roundRect"> + <a:prstDash>)
     - Custom Bezier/Polygon vector shapes (<a:custGeom> supporting M/L/Q/C/Z)
     - Multi-span rich text with East Asian font binding (<a:ea>), bold/italic/sub/sup
     - Lossless aspect-ratio image placement & native speaker notes

Coordinate math: 1280 x 720 px at 96 DPI == 13.3333 x 7.5 in (1 px == 9525 EMU exactly).
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from html import escape
from pathlib import Path
from typing import Any

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls, qn
from pptx.util import Emu, Inches, Pt

PX_TO_EMU = 9525          # 914400 / 96
PX_TO_PT = 0.75           # 72 / 96
SLIDE_W = 1280
SLIDE_H = 720


def _clean_hex(color: str | None) -> str | None:
    if not color or color.lower() == "none":
        return None
    c = color.strip().lstrip("#")
    if len(c) == 3:
        c = "".join(ch * 2 for ch in c)
    return c.upper() if len(c) == 6 else None


def _rgb(color: str) -> RGBColor:
    hx = _clean_hex(color) or "000000"
    return RGBColor(int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16))


def _primary_font_name(font_spec: str) -> tuple[str, str]:
    """Return (latin_font, east_asian_font) from a CSS-like font string."""
    parts = [p.strip().strip("'\"") for p in (font_spec or "Arial, Microsoft YaHei").split(",") if p.strip()]
    ea_candidates = {"Microsoft YaHei", "SimHei", "SimSun", "KaiTi", "FangSong", "PingFang SC", "Noto Sans SC"}
    latin = None
    ea = None
    for p in parts:
        if p in ea_candidates and ea is None:
            ea = p
        elif p not in ea_candidates and latin is None:
            latin = p
    if latin is None:
        latin = parts[0] if parts else "Arial"
    if ea is None:
        ea = "Microsoft YaHei"
    return latin, ea


@dataclass
class LinearGradient:
    id: str
    stops: list[tuple[float, str]]  # [(pos 0..1, "#RRGGBB"), ...]
    angle: float = 0.0              # CSS/SVG angle: 0 = left->right, 90 = top->bottom


def _parse_svg_path(d: str) -> list[tuple[str, list[float]]]:
    """Parse SVG path commands M, L, H, V, Q, C, Z (absolute coordinates)."""
    tokens = re.findall(r"[MLHVQCZmlhvqcz]|[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]?\d+)?", d)
    cmds: list[tuple[str, list[float]]] = []
    i = 0
    cur_cmd = ""
    cx, cy = 0.0, 0.0
    sx, sy = 0.0, 0.0

    def take(n: int) -> list[float]:
        nonlocal i
        vals = [float(tokens[i + k]) for k in range(n)]
        i += n
        return vals

    while i < len(tokens):
        t = tokens[i]
        if re.match(r"^[A-Za-z]$", t):
            cur_cmd = t
            i += 1
            if cur_cmd in ("Z", "z"):
                cmds.append(("Z", []))
                cx, cy = sx, sy
                continue
        if cur_cmd == "M":
            x, y = take(2)
            cmds.append(("M", [x, y]))
            cx, cy = x, y
            sx, sy = x, y
            cur_cmd = "L"
        elif cur_cmd == "L":
            x, y = take(2)
            cmds.append(("L", [x, y]))
            cx, cy = x, y
        elif cur_cmd == "H":
            (x,) = take(1)
            cmds.append(("L", [x, cy]))
            cx = x
        elif cur_cmd == "V":
            (y,) = take(1)
            cmds.append(("L", [cx, y]))
            cy = y
        elif cur_cmd == "Q":
            x1, y1, x, y = take(4)
            cmds.append(("Q", [x1, y1, x, y]))
            cx, cy = x, y
        elif cur_cmd == "C":
            x1, y1, x2, y2, x, y = take(6)
            cmds.append(("C", [x1, y1, x2, y2, x, y]))
            cx, cy = x, y
        else:
            # Skip unsupported token safely
            i += 1
    return cmds


def _path_bbox(cmds: list[tuple[str, list[float]]]) -> tuple[float, float, float, float]:
    xs: list[float] = []
    ys: list[float] = []
    for cmd, vals in cmds:
        for idx in range(0, len(vals), 2):
            xs.append(vals[idx])
            ys.append(vals[idx + 1])
    if not xs:
        return (0.0, 0.0, 1.0, 1.0)
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    return (min_x, min_y, max(max_x - min_x, 1.0), max(max_y - min_y, 1.0))


def _apply_fill_xml(spPr, fill: Any, opacity: float = 1.0):
    """Apply solid, gradient, or noFill to a DrawingML spPr element."""
    for child_tag in ("a:noFill", "a:solidFill", "a:gradFill", "a:pattFill"):
        existing = spPr.find(qn(child_tag))
        if existing is not None:
            spPr.remove(existing)

    if fill is None or (isinstance(fill, str) and fill.lower() == "none"):
        spPr.append(parse_xml(f"<a:noFill {nsdecls('a')}/>"))
        return

    alpha_xml = f'<a:alpha val="{int(round(opacity * 100000))}"/>' if opacity < 0.999 else ""

    if isinstance(fill, LinearGradient):
        gs_parts = []
        for pos, col in fill.stops:
            hx = _clean_hex(col) or "000000"
            p_val = int(round(max(0.0, min(1.0, pos)) * 100000))
            gs_parts.append(
                f'<a:gs pos="{p_val}"><a:srgbClr val="{hx}">{alpha_xml}</a:srgbClr></a:gs>'
            )
        ang_val = int(round((fill.angle % 360) * 60000))
        grad_xml = (
            f"<a:gradFill {nsdecls('a')} flip=\"none\" rotWithShape=\"1\">"
            f"<a:gsLst>{''.join(gs_parts)}</a:gsLst>"
            f"<a:lin ang=\"{ang_val}\" scaled=\"1\"/>"
            f"</a:gradFill>"
        )
        spPr.append(parse_xml(grad_xml))
    elif isinstance(fill, str):
        hx = _clean_hex(fill)
        if hx:
            spPr.append(parse_xml(
                f"<a:solidFill {nsdecls('a')}><a:srgbClr val=\"{hx}\">{alpha_xml}</a:srgbClr></a:solidFill>"
            ))
        else:
            spPr.append(parse_xml(f"<a:noFill {nsdecls('a')}/>"))


def _apply_line_xml(spPr, stroke: str | None, stroke_width: float = 1.0, dash: tuple | None = None, opacity: float = 1.0):
    existing = spPr.find(qn("a:ln"))
    if existing is not None:
        spPr.remove(existing)
    hx = _clean_hex(stroke)
    if not hx or stroke_width <= 0:
        spPr.append(parse_xml(f"<a:ln {nsdecls('a')}><a:noFill/></a:ln>"))
        return
    w_emu = int(round(stroke_width * PX_TO_EMU))
    alpha_xml = f'<a:alpha val="{int(round(opacity * 100000))}"/>' if opacity < 0.999 else ""
    dash_xml = '<a:prstDash val="dash"/>' if dash else '<a:prstDash val="solid"/>'
    ln_xml = (
        f'<a:ln {nsdecls("a")} w="{w_emu}" cap="flat" cmpd="sng" algn="ctr">'
        f'<a:solidFill><a:srgbClr val="{hx}">{alpha_xml}</a:srgbClr></a:solidFill>'
        f'{dash_xml}'
        f'<a:round/>'
        f'</a:ln>'
    )
    spPr.append(parse_xml(ln_xml))


def _set_run_fonts(run, latin: str, ea: str):
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:latin", "a:ea", "a:cs"):
        old = rPr.find(qn(tag))
        if old is not None:
            rPr.remove(old)
    rPr.append(parse_xml(f'<a:latin {nsdecls("a")} typeface="{escape(latin)}"/>'))
    rPr.append(parse_xml(f'<a:ea {nsdecls("a")} typeface="{escape(ea)}"/>'))
    rPr.append(parse_xml(f'<a:cs {nsdecls("a")} typeface="{escape(latin)}"/>'))


def _wrap_text_lines(text: str, max_w: float, font_size: float) -> list[str]:
    """Conservative CJK/Latin line wrapper for SVG preview parity with PowerPoint auto-wrap."""
    if not text:
        return [""]
    lines: list[str] = []
    for raw_para in text.split("\n"):
        if not raw_para:
            lines.append("")
            continue
        cur = ""
        cur_w = 0.0
        for ch in raw_para:
            # CJK/fullwidth chars ~1.02em, ASCII/digits ~0.56em
            cw = font_size * (1.02 if ord(ch) > 127 else 0.56)
            if cur and cur_w + cw > max_w + 2:
                lines.append(cur)
                cur = ch
                cur_w = cw
            else:
                cur += ch
                cur_w += cw
        if cur:
            lines.append(cur)
    return lines


class _GroupCtx:
    """Context manager matching `with slide.group('id') as g:` ergonomic API."""
    def __init__(self, slide: LabSlide, gid: str, role: str = ""):
        self.slide = slide
        self.gid = gid
        self.role = role

    def __enter__(self) -> LabSlide:
        return self.slide

    def __exit__(self, exc_type, exc, tb):
        return False


class LabSlide:
    """Dual-output 1280x720 academic slide canvas."""

    def __init__(
        self,
        width: int = SLIDE_W,
        height: int = SLIDE_H,
        bg: str = "#FFFFFF",
        font: str = "Arial, Microsoft YaHei",
        title: str = "",
        notes: str = "",
        images_dir: Path | None = None,
    ):
        self.width = width
        self.height = height
        self.bg = bg
        self.font = font
        self.title = title
        self.notes = notes
        self.images_dir = images_dir
        self._gradients: list[LinearGradient] = []
        self._ops: list[dict[str, Any]] = []
        self._grad_counter = 0

    def group(self, gid: str, role: str = "") -> _GroupCtx:
        return _GroupCtx(self, gid, role)

    def set_notes(self, text: str) -> None:
        self.notes = text

    def linear_gradient(self, stops: list[tuple[float, str]], angle: float = 0.0) -> LinearGradient:
        self._grad_counter += 1
        lg = LinearGradient(id=f"lg_{self._grad_counter}", stops=list(stops), angle=angle)
        self._gradients.append(lg)
        return lg

    def rect(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        rx: float = 0.0,
        fill: Any = None,
        stroke: str | None = None,
        stroke_width: float = 1.0,
        dash: tuple | None = None,
        opacity: float = 1.0,
    ) -> None:
        self._ops.append({
            "type": "rect", "x": x, "y": y, "w": w, "h": h, "rx": rx,
            "fill": fill, "stroke": stroke, "stroke_width": stroke_width,
            "dash": dash, "opacity": opacity,
        })

    def circle(
        self,
        cx: float,
        cy: float,
        r: float,
        fill: Any = None,
        stroke: str | None = None,
        stroke_width: float = 1.0,
        dash: tuple | None = None,
        opacity: float = 1.0,
    ) -> None:
        self.ellipse(cx - r, cy - r, 2 * r, 2 * r, fill=fill, stroke=stroke,
                     stroke_width=stroke_width, dash=dash, opacity=opacity)

    def ellipse(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        fill: Any = None,
        stroke: str | None = None,
        stroke_width: float = 1.0,
        dash: tuple | None = None,
        opacity: float = 1.0,
    ) -> None:
        self._ops.append({
            "type": "ellipse", "x": x, "y": y, "w": w, "h": h,
            "fill": fill, "stroke": stroke, "stroke_width": stroke_width,
            "dash": dash, "opacity": opacity,
        })

    def line(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        stroke: str = "#253E70",
        stroke_width: float = 1.5,
        dash: tuple | None = None,
        opacity: float = 1.0,
    ) -> None:
        self._ops.append({
            "type": "line", "x1": x1, "y1": y1, "x2": x2, "y2": y2,
            "stroke": stroke, "stroke_width": stroke_width, "dash": dash, "opacity": opacity,
        })

    def rule(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        stroke: str = "#CBD5E1",
        width: float = 1.2,
        dash: tuple | None = None,
    ) -> None:
        self.line(x1, y1, x2, y2, stroke=stroke, stroke_width=width, dash=dash)

    def path(
        self,
        d: str,
        fill: Any = None,
        stroke: str | None = None,
        stroke_width: float = 1.5,
        dash: tuple | None = None,
        opacity: float = 1.0,
    ) -> None:
        self._ops.append({
            "type": "path", "d": d, "fill": fill, "stroke": stroke,
            "stroke_width": stroke_width, "dash": dash, "opacity": opacity,
        })

    def polygon(
        self,
        points: list[tuple[float, float]],
        fill: Any = None,
        stroke: str | None = None,
        stroke_width: float = 1.0,
        opacity: float = 1.0,
    ) -> None:
        if not points:
            return
        d = f"M {points[0][0]:.2f} {points[0][1]:.2f} " + " ".join(
            f"L {px:.2f} {py:.2f}" for px, py in points[1:]
        ) + " Z"
        self.path(d, fill=fill, stroke=stroke, stroke_width=stroke_width, opacity=opacity)

    def text(
        self,
        x: float,
        y: float,
        w: float,
        content: str | None = None,
        *,
        spans: list[tuple[str, dict[str, Any]]] | None = None,
        size: float = 16.0,
        weight: str = "normal",
        italic: bool = False,
        color: str = "#1F2024",
        align: str = "left",
        font: str | None = None,
        leading: float = 1.38,
    ) -> None:
        """
        Place text at (x, y) with box width w.
        Input convention:
          - align='left': x is left edge of box
          - align='center': x is horizontal center of box
          - align='right': x is right edge of box
        """
        self._ops.append({
            "type": "text", "x": x, "y": y, "w": w,
            "content": content, "spans": spans,
            "size": size, "weight": weight, "italic": italic,
            "color": color, "align": align, "font": font or self.font,
            "leading": leading,
        })

    def photo(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        image_path: str | Path,
        fit: str = "contain",
        border_color: str | None = None,
    ) -> None:
        self._ops.append({
            "type": "photo", "x": x, "y": y, "w": w, "h": h,
            "path": str(image_path), "fit": fit, "border_color": border_color,
        })

    def table(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        headers: list[str],
        rows: list[list[str]],
        *,
        col_widths: list[float] | None = None,
        col_aligns: list[str] | None = None,
        highlight_rows: list[int] | None = None,
        style: str = "tinted-header",  # "three-line" | "tinted-header" | "filled-header"
        primary_color: str = "#253E70",
        header_bg: str = "#E8EEF9",
        highlight_bg: str = "#E8EEF9",
        row_bg: str = "#FFFFFF",
        hairline_color: str = "#CBD5E1",
        ink_color: str = "#1F2024",
        font_size: float = 15.5,
        header_size: float = 16.0,
        row_dividers: bool = True,
        font: str | None = None,
    ) -> None:
        """
        Add a publication-grade academic three-line table (dual SVG + Native Editable PPTX <a:tbl>).
        - `highlight_rows`: 0-based indices into `rows` (data rows, excluding header) to bold + tint.
        - `col_widths`: optional pixel widths or relative weights (auto-normalized to sum to `w`).
        - `col_aligns`: per-column 'left' | 'center' | 'right' (defaults to first col left, others center).
        """
        n_cols = len(headers)
        if col_widths and len(col_widths) == n_cols:
            tot = sum(col_widths) or 1.0
            norm_cw = [cw * w / tot for cw in col_widths]
        else:
            # Smart default: first column gets slightly more room if >= 3 columns
            if n_cols >= 3:
                weights = [1.55] + [1.0] * (n_cols - 1)
            else:
                weights = [1.0] * n_cols
            tot = sum(weights)
            norm_cw = [wt * w / tot for wt in weights]

        if col_aligns and len(col_aligns) == n_cols:
            aligns = list(col_aligns)
        else:
            aligns = ["left"] + ["center"] * (n_cols - 1) if n_cols > 1 else ["left"]

        self._ops.append({
            "type": "table", "x": x, "y": y, "w": w, "h": h,
            "headers": list(headers),
            "rows": [list(r) for r in rows],
            "col_widths": norm_cw,
            "col_aligns": aligns,
            "highlight_rows": set(highlight_rows or []),
            "style": style,
            "primary_color": primary_color,
            "header_bg": header_bg,
            "highlight_bg": highlight_bg,
            "row_bg": row_bg,
            "hairline_color": hairline_color,
            "ink_color": ink_color,
            "font_size": font_size,
            "header_size": header_size,
            "row_dividers": row_dividers,
            "font": font or self.font,
        })

    def _resolve_image(self, ref: str) -> Path | None:
        p = Path(ref)
        if p.is_absolute() and p.exists():
            return p
        if self.images_dir:
            for cand in (self.images_dir / ref, self.images_dir / p.name):
                if cand.exists():
                    return cand
        return p if p.exists() else None

    # ------------------------------------------------------------------
    # Output 1: Clean 1280 x 720 SVG (for fast PNG preview & static lint)
    # ------------------------------------------------------------------
    def to_svg(self) -> str:
        parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.width}" height="{self.height}" '
            f'viewBox="0 0 {self.width} {self.height}">',
            "<defs>",
        ]
        for lg in self._gradients:
            rad = math.radians(lg.angle)
            x1 = 0.5 - 0.5 * math.cos(rad)
            y1 = 0.5 - 0.5 * math.sin(rad)
            x2 = 0.5 + 0.5 * math.cos(rad)
            y2 = 0.5 + 0.5 * math.sin(rad)
            parts.append(
                f'  <linearGradient id="{lg.id}" x1="{x1*100:.1f}%" y1="{y1*100:.1f}%" '
                f'x2="{x2*100:.1f}%" y2="{y2*100:.1f}%">'
            )
            for pos, col in lg.stops:
                parts.append(f'    <stop offset="{pos*100:.1f}%" stop-color="{col}"/>')
            parts.append("  </linearGradient>")
        parts.append("</defs>")

        # Background
        parts.append(f'<rect x="0" y="0" width="{self.width}" height="{self.height}" fill="{self.bg}"/>')

        def fill_attr(val: Any) -> str:
            if val is None or (isinstance(val, str) and val.lower() == "none"):
                return "none"
            if isinstance(val, LinearGradient):
                return f"url(#{val.id})"
            return str(val)

        for op in self._ops:
            t = op["type"]
            if t == "rect":
                attrs = [
                    f'x="{op["x"]:.1f}"', f'y="{op["y"]:.1f}"',
                    f'width="{op["w"]:.1f}"', f'height="{op["h"]:.1f}"',
                    f'fill="{fill_attr(op["fill"])}"',
                ]
                if op["rx"]:
                    attrs.append(f'rx="{op["rx"]:.1f}"')
                if op["stroke"]:
                    attrs.append(f'stroke="{op["stroke"]}"')
                    attrs.append(f'stroke-width="{op["stroke_width"]:.2f}"')
                if op["dash"]:
                    attrs.append(f'stroke-dasharray="{",".join(str(v) for v in op["dash"])}"')
                if op["opacity"] < 0.999:
                    attrs.append(f'opacity="{op["opacity"]:.3f}"')
                parts.append(f'<rect {" ".join(attrs)}/>')

            elif t == "ellipse":
                cx = op["x"] + op["w"] / 2.0
                cy = op["y"] + op["h"] / 2.0
                attrs = [
                    f'cx="{cx:.1f}"', f'cy="{cy:.1f}"',
                    f'rx="{op["w"]/2.0:.1f}"', f'ry="{op["h"]/2.0:.1f}"',
                    f'fill="{fill_attr(op["fill"])}"',
                ]
                if op["stroke"]:
                    attrs.append(f'stroke="{op["stroke"]}"')
                    attrs.append(f'stroke-width="{op["stroke_width"]:.2f}"')
                if op["dash"]:
                    attrs.append(f'stroke-dasharray="{",".join(str(v) for v in op["dash"])}"')
                if op["opacity"] < 0.999:
                    attrs.append(f'opacity="{op["opacity"]:.3f}"')
                parts.append(f'<ellipse {" ".join(attrs)}/>')

            elif t == "line":
                attrs = [
                    f'x1="{op["x1"]:.1f}"', f'y1="{op["y1"]:.1f}"',
                    f'x2="{op["x2"]:.1f}"', f'y2="{op["y2"]:.1f}"',
                    f'stroke="{op["stroke"]}"', f'stroke-width="{op["stroke_width"]:.2f}"',
                ]
                if op["dash"]:
                    attrs.append(f'stroke-dasharray="{",".join(str(v) for v in op["dash"])}"')
                if op["opacity"] < 0.999:
                    attrs.append(f'opacity="{op["opacity"]:.3f}"')
                parts.append(f'<line {" ".join(attrs)}/>')

            elif t == "path":
                attrs = [f'd="{op["d"]}"', f'fill="{fill_attr(op["fill"])}"']
                if op["stroke"]:
                    attrs.append(f'stroke="{op["stroke"]}"')
                    attrs.append(f'stroke-width="{op["stroke_width"]:.2f}"')
                if op["dash"]:
                    attrs.append(f'stroke-dasharray="{",".join(str(v) for v in op["dash"])}"')
                if op["opacity"] < 0.999:
                    attrs.append(f'opacity="{op["opacity"]:.3f}"')
                parts.append(f'<path {" ".join(attrs)}/>')

            elif t == "photo":
                resolved = self._resolve_image(op["path"])
                href = str(resolved) if resolved else op["path"]
                dx, dy, dw, dh = op["x"], op["y"], op["w"], op["h"]
                if resolved and resolved.exists() and op["fit"] == "contain":
                    with Image.open(resolved) as im:
                        iw, ih = im.size
                    if iw > 0 and ih > 0:
                        scale = min(op["w"] / iw, op["h"] / ih)
                        dw, dh = iw * scale, ih * scale
                        dx = op["x"] + (op["w"] - dw) / 2.0
                        dy = op["y"] + (op["h"] - dh) / 2.0
                parts.append(
                    f'<image x="{dx:.1f}" y="{dy:.1f}" width="{dw:.1f}" height="{dh:.1f}" '
                    f'href="{escape(href)}" preserveAspectRatio="xMidYMid meet"/>'
                )

            elif t == "text":
                align = op["align"]
                anchor = {"left": "start", "center": "middle", "right": "end"}.get(align, "start")
                tx = op["x"]
                fs = op["size"]
                baseline_y = op["y"] + fs * 0.92
                f_family = escape(op["font"])
                f_style = "italic" if op["italic"] else "normal"
                if op["spans"]:
                    t_attrs = (
                        f'x="{tx:.1f}" y="{baseline_y:.1f}" text-anchor="{anchor}" '
                        f'font-family="{f_family}" font-size="{fs:.1f}" fill="{op["color"]}"'
                    )
                    inner = []
                    for stxt, sstyle in op["spans"]:
                        sa = []
                        if sstyle.get("font"):
                            sa.append(f'font-family="{escape(sstyle["font"])}"')
                        if sstyle.get("size"):
                            sa.append(f'font-size="{sstyle["size"]:.1f}"')
                        if sstyle.get("weight"):
                            sa.append(f'font-weight="{sstyle["weight"]}"')
                        if sstyle.get("italic"):
                            sa.append('font-style="italic"')
                        if sstyle.get("fill"):
                            sa.append(f'fill="{sstyle["fill"]}"')
                        if sstyle.get("sub"):
                            sa.append('baseline-shift="sub"')
                        elif sstyle.get("sup"):
                            sa.append('baseline-shift="super"')
                        inner.append(f'<tspan {" ".join(sa)}>{escape(stxt)}</tspan>')
                    parts.append(f'<text {t_attrs}>{"".join(inner)}</text>')
                else:
                    lines = _wrap_text_lines(op["content"] or "", op["w"], fs)
                    lh = fs * op["leading"]
                    t_attrs = (
                        f'x="{tx:.1f}" y="{baseline_y:.1f}" text-anchor="{anchor}" '
                        f'font-family="{f_family}" font-size="{fs:.1f}" font-weight="{op["weight"]}" '
                        f'font-style="{f_style}" fill="{op["color"]}"'
                    )
                    if len(lines) == 1:
                        parts.append(f"<text {t_attrs}>{escape(lines[0])}</text>")
                    else:
                        tspans = []
                        for idx, ln in enumerate(lines):
                            ly = baseline_y + idx * lh
                            tspans.append(f'<tspan x="{tx:.1f}" y="{ly:.1f}">{escape(ln)}</tspan>')
                        parts.append(f'<text {t_attrs}>{"".join(tspans)}</text>')

            elif t == "table":
                tx0, ty0, tw, th = op["x"], op["y"], op["w"], op["h"]
                headers = op["headers"]
                rows = op["rows"]
                cws = op["col_widths"]
                aligns = op["col_aligns"]
                hl_set = op["highlight_rows"]
                style = op["style"]
                p_col = op["primary_color"]
                f_family = escape(op["font"])
                n_data = len(rows)
                hdr_h = min(50.0, max(38.0, th / max(n_data + 1.15, 2.0) * 1.15))
                row_h = (th - hdr_h) / max(n_data, 1)

                # Header background
                h_fill = p_col if style == "filled-header" else (op["header_bg"] if style == "tinted-header" else op["row_bg"])
                h_txt_col = "#FFFFFF" if style == "filled-header" else p_col
                parts.append(f'<rect x="{tx0:.1f}" y="{ty0:.1f}" width="{tw:.1f}" height="{hdr_h:.1f}" fill="{h_fill}"/>')

                # Data row backgrounds & subtle horizontal rules
                for r_idx, row in enumerate(rows):
                    ry = ty0 + hdr_h + r_idx * row_h
                    is_hl = r_idx in hl_set
                    r_fill = op["highlight_bg"] if is_hl else op["row_bg"]
                    parts.append(f'<rect x="{tx0:.1f}" y="{ry:.1f}" width="{tw:.1f}" height="{row_h:.1f}" fill="{r_fill}"/>')
                    if op["row_dividers"] and r_idx > 0:
                        parts.append(
                            f'<line x1="{tx0:.1f}" y1="{ry:.1f}" x2="{tx0+tw:.1f}" y2="{ry:.1f}" '
                            f'stroke="{op["hairline_color"]}" stroke-width="0.9"/>'
                        )

                # Three classic academic horizontal rules (top thick, header-bottom mid, table-bottom thick)
                parts.append(f'<line x1="{tx0:.1f}" y1="{ty0:.1f}" x2="{tx0+tw:.1f}" y2="{ty0:.1f}" stroke="{p_col}" stroke-width="2.4"/>')
                parts.append(f'<line x1="{tx0:.1f}" y1="{ty0+hdr_h:.1f}" x2="{tx0+tw:.1f}" y2="{ty0+hdr_h:.1f}" stroke="{p_col}" stroke-width="1.4"/>')
                parts.append(f'<line x1="{tx0:.1f}" y1="{ty0+th:.1f}" x2="{tx0+tw:.1f}" y2="{ty0+th:.1f}" stroke="{p_col}" stroke-width="2.4"/>')

                def _emit_cell_svg(cell_txt: str, cx0: float, cy0: float, cw: float, ch: float, al: str, fs: float, weight: str, col: str):
                    anc = {"left": "start", "center": "middle", "right": "end"}.get(al, "center")
                    if al == "left":
                        ax = cx0 + 12.0
                    elif al == "right":
                        ax = cx0 + cw - 12.0
                    else:
                        ax = cx0 + cw / 2.0
                    lines = _wrap_text_lines(str(cell_txt), max(cw - 20.0, 24.0), fs)
                    lh = fs * 1.28
                    total_h = len(lines) * lh
                    base_y = cy0 + (ch - total_h) / 2.0 + fs * 0.90
                    ta = f'x="{ax:.1f}" y="{base_y:.1f}" text-anchor="{anc}" font-family="{f_family}" font-size="{fs:.1f}" font-weight="{weight}" fill="{col}"'
                    if len(lines) == 1:
                        parts.append(f"<text {ta}>{escape(lines[0])}</text>")
                    else:
                        ts = "".join(f'<tspan x="{ax:.1f}" y="{base_y + k*lh:.1f}">{escape(ln)}</tspan>' for k, ln in enumerate(lines))
                        parts.append(f"<text {ta}>{ts}</text>")

                # Header text
                cx = tx0
                for c_idx, htxt in enumerate(headers):
                    _emit_cell_svg(htxt, cx, ty0, cws[c_idx], hdr_h, aligns[c_idx], op["header_size"], "bold", h_txt_col)
                    cx += cws[c_idx]

                # Data text
                for r_idx, row in enumerate(rows):
                    ry = ty0 + hdr_h + r_idx * row_h
                    is_hl = r_idx in hl_set
                    cx = tx0
                    for c_idx in range(len(headers)):
                        val = row[c_idx] if c_idx < len(row) else ""
                        _emit_cell_svg(
                            val, cx, ry, cws[c_idx], row_h, aligns[c_idx],
                            op["font_size"], "bold" if is_hl else "normal",
                            p_col if is_hl else op["ink_color"],
                        )
                        cx += cws[c_idx]

        parts.append("</svg>")
        return "\n".join(parts)

    def save_svg(self, path: Path) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(self.to_svg(), encoding="utf-8")
        return path

    # ------------------------------------------------------------------
    # Output 2: 100% Native Editable PPTX DrawingML Rendering
    # ------------------------------------------------------------------
    def render_to_pptx_slide(self, prs: Presentation) -> Any:
        blank_layout = prs.slide_layouts[6]
        slide = prs.slides.add_slide(blank_layout)

        # Slide solid background
        bg_fill = slide.background.fill
        bg_fill.solid()
        bg_fill.fore_color.rgb = _rgb(self.bg)

        for op in self._ops:
            t = op["type"]
            if t == "rect":
                x, y, w, h = op["x"], op["y"], max(op["w"], 0.5), max(op["h"], 0.5)
                shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if op["rx"] > 0.5 else MSO_SHAPE.RECTANGLE
                shp = slide.shapes.add_shape(
                    shape_type,
                    Emu(int(round(x * PX_TO_EMU))),
                    Emu(int(round(y * PX_TO_EMU))),
                    Emu(int(round(w * PX_TO_EMU))),
                    Emu(int(round(h * PX_TO_EMU))),
                )
                shp.shadow.inherit = False
                if shape_type == MSO_SHAPE.ROUNDED_RECTANGLE:
                    short_side = max(min(w, h), 1.0)
                    adj = max(0.0, min(0.5, op["rx"] / short_side))
                    shp.adjustments[0] = adj
                _apply_fill_xml(shp._element.spPr, op["fill"], op["opacity"])
                _apply_line_xml(shp._element.spPr, op["stroke"], op["stroke_width"], op["dash"], op["opacity"])

            elif t == "ellipse":
                shp = slide.shapes.add_shape(
                    MSO_SHAPE.OVAL,
                    Emu(int(round(op["x"] * PX_TO_EMU))),
                    Emu(int(round(op["y"] * PX_TO_EMU))),
                    Emu(int(round(max(op["w"], 1.0) * PX_TO_EMU))),
                    Emu(int(round(max(op["h"], 1.0) * PX_TO_EMU))),
                )
                shp.shadow.inherit = False
                _apply_fill_xml(shp._element.spPr, op["fill"], op["opacity"])
                _apply_line_xml(shp._element.spPr, op["stroke"], op["stroke_width"], op["dash"], op["opacity"])

            elif t == "line":
                x1, y1, x2, y2 = op["x1"], op["y1"], op["x2"], op["y2"]
                bx, by = min(x1, x2), min(y1, y2)
                bw, bh = max(abs(x2 - x1), 1.0), max(abs(y2 - y1), 1.0)
                lx1, ly1 = int(round((x1 - bx) * PX_TO_EMU)), int(round((y1 - by) * PX_TO_EMU))
                lx2, ly2 = int(round((x2 - bx) * PX_TO_EMU)), int(round((y2 - by) * PX_TO_EMU))
                path_w, path_h = int(round(bw * PX_TO_EMU)), int(round(bh * PX_TO_EMU))
                self._add_custom_geom_shape(
                    slide, bx, by, bw, bh,
                    f'<a:moveTo><a:pt x="{lx1}" y="{ly1}"/></a:moveTo>'
                    f'<a:lnTo><a:pt x="{lx2}" y="{ly2}"/></a:lnTo>',
                    path_w, path_h,
                    fill=None, stroke=op["stroke"], stroke_width=op["stroke_width"],
                    dash=op["dash"], opacity=op["opacity"],
                )

            elif t == "path":
                cmds = _parse_svg_path(op["d"])
                if not cmds:
                    continue
                bx, by, bw, bh = _path_bbox(cmds)
                scale = 1000.0
                pw = max(int(round(bw * scale)), 1)
                ph = max(int(round(bh * scale)), 1)
                segs = []
                for cmd, vals in cmds:
                    if cmd == "M":
                        px, py = int(round((vals[0] - bx) * scale)), int(round((vals[1] - by) * scale))
                        segs.append(f'<a:moveTo><a:pt x="{px}" y="{py}"/></a:moveTo>')
                    elif cmd == "L":
                        px, py = int(round((vals[0] - bx) * scale)), int(round((vals[1] - by) * scale))
                        segs.append(f'<a:lnTo><a:pt x="{px}" y="{py}"/></a:lnTo>')
                    elif cmd == "Q":
                        p1x, p1y = int(round((vals[0] - bx) * scale)), int(round((vals[1] - by) * scale))
                        px, py = int(round((vals[2] - bx) * scale)), int(round((vals[3] - by) * scale))
                        segs.append(f'<a:quadBezTo><a:pt x="{p1x}" y="{p1y}"/><a:pt x="{px}" y="{py}"/></a:quadBezTo>')
                    elif cmd == "C":
                        p1x, p1y = int(round((vals[0] - bx) * scale)), int(round((vals[1] - by) * scale))
                        p2x, p2y = int(round((vals[2] - bx) * scale)), int(round((vals[3] - by) * scale))
                        px, py = int(round((vals[4] - bx) * scale)), int(round((vals[5] - by) * scale))
                        segs.append(
                            f'<a:cubicBezTo><a:pt x="{p1x}" y="{p1y}"/>'
                            f'<a:pt x="{p2x}" y="{p2y}"/><a:pt x="{px}" y="{py}"/></a:cubicBezTo>'
                        )
                    elif cmd == "Z":
                        segs.append("<a:close/>")
                self._add_custom_geom_shape(
                    slide, bx, by, bw, bh, "".join(segs), pw, ph,
                    fill=op["fill"], stroke=op["stroke"], stroke_width=op["stroke_width"],
                    dash=op["dash"], opacity=op["opacity"],
                )

            elif t == "photo":
                resolved = self._resolve_image(op["path"])
                if not resolved or not resolved.exists():
                    continue
                dx, dy, dw, dh = op["x"], op["y"], op["w"], op["h"]
                with Image.open(resolved) as im:
                    iw, ih = im.size
                if iw > 0 and ih > 0 and op["fit"] == "contain":
                    scale = min(op["w"] / iw, op["h"] / ih)
                    dw, dh = iw * scale, ih * scale
                    dx = op["x"] + (op["w"] - dw) / 2.0
                    dy = op["y"] + (op["h"] - dh) / 2.0
                slide.shapes.add_picture(
                    str(resolved),
                    Emu(int(round(dx * PX_TO_EMU))),
                    Emu(int(round(dy * PX_TO_EMU))),
                    width=Emu(int(round(dw * PX_TO_EMU))),
                    height=Emu(int(round(dh * PX_TO_EMU))),
                )

            elif t == "text":
                align = op["align"]
                w = max(op["w"], 20.0)
                if align == "center":
                    bx = op["x"] - w / 2.0
                elif align == "right":
                    bx = op["x"] - w
                else:
                    bx = op["x"]
                by = op["y"] - 2.0
                fs = op["size"]
                n_lines = max(1, len(_wrap_text_lines(op["content"] or "X", w, fs)))
                bh = max(fs * op["leading"] * n_lines + 8.0, fs * 1.6)

                tb = slide.shapes.add_textbox(
                    Emu(int(round(bx * PX_TO_EMU))),
                    Emu(int(round(by * PX_TO_EMU))),
                    Emu(int(round(w * PX_TO_EMU))),
                    Emu(int(round(bh * PX_TO_EMU))),
                )
                tf = tb.text_frame
                tf.word_wrap = True
                tf.margin_left = Emu(0)
                tf.margin_right = Emu(0)
                tf.margin_top = Emu(0)
                tf.margin_bottom = Emu(0)
                tf.vertical_anchor = MSO_ANCHOR.TOP

                pp_align = {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT}.get(
                    align, PP_ALIGN.LEFT
                )
                base_latin, base_ea = _primary_font_name(op["font"])

                if op["spans"]:
                    p = tf.paragraphs[0]
                    p.alignment = pp_align
                    p.line_spacing = op["leading"]
                    for stxt, sstyle in op["spans"]:
                        r = p.add_run()
                        r.text = stxt
                        r.font.size = Pt(sstyle.get("size", fs) * PX_TO_PT)
                        r.font.bold = (sstyle.get("weight", op["weight"]) == "bold")
                        r.font.italic = bool(sstyle.get("italic", op["italic"]))
                        r.font.color.rgb = _rgb(sstyle.get("fill", op["color"]))
                        rl, rea = _primary_font_name(sstyle.get("font", op["font"]))
                        _set_run_fonts(r, rl, rea)
                        if sstyle.get("sub"):
                            r._r.get_or_add_rPr().set("baseline", "-25000")
                        elif sstyle.get("sup"):
                            r._r.get_or_add_rPr().set("baseline", "30000")
                else:
                    raw_paras = (op["content"] or "").split("\n")
                    for idx, ptxt in enumerate(raw_paras):
                        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
                        p.alignment = pp_align
                        p.line_spacing = op["leading"]
                        r = p.add_run()
                        r.text = ptxt
                        r.font.size = Pt(fs * PX_TO_PT)
                        r.font.bold = (op["weight"] == "bold")
                        r.font.italic = bool(op["italic"])
                        r.font.color.rgb = _rgb(op["color"])
                        _set_run_fonts(r, base_latin, base_ea)

            elif t == "table":
                self._add_native_table(slide, op)

        if self.notes:
            notes_slide = slide.notes_slide
            notes_slide.notes_text_frame.text = self.notes

        return slide

    @staticmethod
    def _set_cell_borders(tcPr, top: tuple[str, float] | None, bottom: tuple[str, float] | None):
        """Set exact three-line academic cell borders (no left/right vertical borders)."""
        for tag in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
            old = tcPr.find(qn(tag))
            if old is not None:
                tcPr.remove(old)

        def make_ln(tag_name: str, spec: tuple[str, float] | None):
            if spec is None:
                return parse_xml(f'<{tag_name} {nsdecls("a")} w="0"><a:noFill/></{tag_name}>')
            col, width_px = spec
            hx = _clean_hex(col) or "000000"
            w_emu = int(round(width_px * PX_TO_EMU))
            return parse_xml(
                f'<{tag_name} {nsdecls("a")} w="{w_emu}" cap="flat" cmpd="sng" algn="ctr">'
                f'<a:solidFill><a:srgbClr val="{hx}"/></a:solidFill>'
                f'<a:prstDash val="solid"/>'
                f'</{tag_name}>'
            )

        # Insert borders at start of tcPr (OOXML schema order: lnL, lnR, lnT, lnB before solidFill)
        elems = [
            make_ln("a:lnL", None),
            make_ln("a:lnR", None),
            make_ln("a:lnT", top),
            make_ln("a:lnB", bottom),
        ]
        for idx, el in enumerate(elems):
            tcPr.insert(idx, el)

    def _add_native_table(self, slide, op: dict[str, Any]) -> Any:
        headers = op["headers"]
        rows = op["rows"]
        n_rows = 1 + len(rows)
        n_cols = len(headers)
        tx0, ty0, tw, th = op["x"], op["y"], op["w"], op["h"]

        tbl_shape = slide.shapes.add_table(
            n_rows, n_cols,
            Emu(int(round(tx0 * PX_TO_EMU))),
            Emu(int(round(ty0 * PX_TO_EMU))),
            Emu(int(round(tw * PX_TO_EMU))),
            Emu(int(round(th * PX_TO_EMU))),
        )
        tbl = tbl_shape.table

        # Strip PowerPoint default blue banded style completely!
        tblPr = tbl._tbl.tblPr
        if tblPr is not None:
            for attr in ("firstRow", "lastRow", "firstCol", "lastCol", "bandRow", "bandCol"):
                tblPr.set(attr, "0")
            style_el = tblPr.find(qn("a:tableStyleId"))
            if style_el is not None:
                tblPr.remove(style_el)

        # Column widths & row heights
        cws = op["col_widths"]
        for c_idx, cw in enumerate(cws):
            tbl.columns[c_idx].width = Emu(int(round(cw * PX_TO_EMU)))

        n_data = len(rows)
        hdr_h = min(50.0, max(38.0, th / max(n_data + 1.15, 2.0) * 1.15))
        row_h = (th - hdr_h) / max(n_data, 1)
        tbl.rows[0].height = Emu(int(round(hdr_h * PX_TO_EMU)))
        for r_idx in range(n_data):
            tbl.rows[r_idx + 1].height = Emu(int(round(row_h * PX_TO_EMU)))

        style = op["style"]
        p_col = op["primary_color"]
        h_fill = p_col if style == "filled-header" else (op["header_bg"] if style == "tinted-header" else op["row_bg"])
        h_txt_col = "#FFFFFF" if style == "filled-header" else p_col
        hl_set = op["highlight_rows"]
        aligns = op["col_aligns"]
        base_latin, base_ea = _primary_font_name(op["font"])

        def style_cell(cell, text_val: str, bg_hex: str, fg_hex: str, fs: float, bold: bool, align: str,
                       top_b: tuple[str, float] | None, bot_b: tuple[str, float] | None):
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Emu(int(round(10 * PX_TO_EMU)))
            cell.margin_right = Emu(int(round(10 * PX_TO_EMU)))
            cell.margin_top = Emu(int(round(4 * PX_TO_EMU)))
            cell.margin_bottom = Emu(int(round(4 * PX_TO_EMU)))

            cell.fill.solid()
            cell.fill.fore_color.rgb = _rgb(bg_hex)
            tcPr = cell._tc.get_or_add_tcPr()
            self._set_cell_borders(tcPr, top_b, bot_b)

            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT}.get(
                align, PP_ALIGN.CENTER
            )
            r = p.add_run()
            r.text = str(text_val)
            r.font.size = Pt(fs * PX_TO_PT)
            r.font.bold = bold
            r.font.color.rgb = _rgb(fg_hex)
            _set_run_fonts(r, base_latin, base_ea)

        # Populate header row (top thick rule + bottom mid rule)
        for c_idx, htxt in enumerate(headers):
            style_cell(
                tbl.cell(0, c_idx), htxt, h_fill, h_txt_col, op["header_size"], True, aligns[c_idx],
                top_b=(p_col, 2.4), bot_b=(p_col, 1.4),
            )

        # Populate data rows
        for r_idx, row in enumerate(rows):
            is_hl = r_idx in hl_set
            is_last = (r_idx == n_data - 1)
            bg_hex = op["highlight_bg"] if is_hl else op["row_bg"]
            fg_hex = p_col if is_hl else op["ink_color"]
            top_b = (op["hairline_color"], 0.8) if (op["row_dividers"] and r_idx > 0) else None
            bot_b = (p_col, 2.4) if is_last else None
            for c_idx in range(n_cols):
                val = row[c_idx] if c_idx < len(row) else ""
                style_cell(
                    tbl.cell(r_idx + 1, c_idx), val, bg_hex, fg_hex, op["font_size"], is_hl, aligns[c_idx],
                    top_b=top_b, bot_b=bot_b,
                )
        return tbl_shape

    @staticmethod
    def _add_custom_geom_shape(
        slide,
        bx: float,
        by: float,
        bw: float,
        bh: float,
        path_inner_xml: str,
        path_w: int,
        path_h: int,
        *,
        fill: Any = None,
        stroke: str | None = None,
        stroke_width: float = 1.0,
        dash: tuple | None = None,
        opacity: float = 1.0,
    ):
        shp = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            Emu(int(round(bx * PX_TO_EMU))),
            Emu(int(round(by * PX_TO_EMU))),
            Emu(int(round(max(bw, 1.0) * PX_TO_EMU))),
            Emu(int(round(max(bh, 1.0) * PX_TO_EMU))),
        )
        shp.shadow.inherit = False
        spPr = shp._element.spPr
        prst = spPr.find(qn("a:prstGeom"))
        if prst is not None:
            spPr.remove(prst)
        cust_xml = (
            f'<a:custGeom {nsdecls("a")}>'
            f'<a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/>'
            f'<a:rect l="l" t="t" r="r" b="b"/>'
            f'<a:pathLst><a:path w="{path_w}" h="{path_h}">{path_inner_xml}</a:path></a:pathLst>'
            f'</a:custGeom>'
        )
        # Insert custGeom right after xfrm
        xfrm = spPr.find(qn("a:xfrm"))
        if xfrm is not None:
            xfrm.addnext(parse_xml(cust_xml))
        else:
            spPr.insert(0, parse_xml(cust_xml))
        _apply_fill_xml(spPr, fill, opacity)
        _apply_line_xml(spPr, stroke, stroke_width, dash, opacity)
        return shp


class LabDeck:
    """Container for a full multi-slide presentation supporting dual SVG + Native PPTX export."""

    def __init__(self, images_dir: Path | None = None):
        self.slides: list[LabSlide] = []
        self.images_dir = images_dir

    def add_slide(self, slide: LabSlide) -> LabSlide:
        if slide.images_dir is None and self.images_dir is not None:
            slide.images_dir = self.images_dir
        self.slides.append(slide)
        return slide

    def export_svgs(self, svg_dir: Path) -> list[Path]:
        svg_dir.mkdir(parents=True, exist_ok=True)
        out = []
        for idx, s in enumerate(self.slides, 1):
            slug = re.sub(r"[^a-zA-Z0-9_-]+", "_", s.title).strip("_")[:24] if s.title else f"slide_{idx:02d}"
            p = svg_dir / f"{idx:02d}_{slug}.svg"
            s.save_svg(p)
            out.append(p)
        return out

    def export_pptx(self, pptx_path: Path) -> Path:
        pptx_path.parent.mkdir(parents=True, exist_ok=True)
        prs = Presentation()
        prs.slide_width = Emu(SLIDE_W * PX_TO_EMU)
        prs.slide_height = Emu(SLIDE_H * PX_TO_EMU)
        for s in self.slides:
            s.render_to_pptx_slide(prs)
        prs.save(str(pptx_path))
        return pptx_path
