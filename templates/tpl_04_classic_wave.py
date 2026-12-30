"""
Template 4: `classic-wave` (经典渐变顶条 · 虚线圆角框与双层波浪风)

Signature academic visual architecture (100% university- & monochrome-parameterized):
  - Soft continuous monochrome-tinted canvas (pal.bg)
  - Top-left solid primary chapter badge + pale-to-canvas horizontal gradient title band + top-right brand
  - Signature 4-stop horizontal deep-to-pale gradient header bars on ALL titled cards
  - Signature dashed rounded-rect boxes (dash=(5,3))
  - Cover/closing symmetric double-layer primary curved waves
  - TOC giant left 38% deep-primary gradient pentagon arrow pointing right
  - 5-step numbered cards + curved bottom arrow, 3-column results evidence,
    innovations left-3-dashed-gradient-cards + right figure + pointed chevron '学术意义' ribbon
"""
from __future__ import annotations

from pathlib import Path
from typing import Callable

from engine import LabSlide
from .base import BaseAcademicTemplate, FONT_CN, FONT_MONO, FONT_NAME


class ClassicWaveTemplate(BaseAcademicTemplate):
    template_id = "classic-wave"
    display_name = "经典渐变顶条 · 虚线圆角框与双层波浪风"
    use_tinted_bg = True

    def draw_cover_waves(self, s: LabSlide) -> None:
        """Signature symmetric double-layer primary curved wave band at cover/closing bottom."""
        wgrad = s.linear_gradient(self.pal.wave_stops(), angle=0)
        s.path(
            "M 0 656 Q 320 622 640 662 Q 960 622 1280 656",
            fill="none", stroke=self.pal.primary_mid, stroke_width=2.2, opacity=0.72,
        )
        s.path(
            "M 0 666 Q 320 634 640 676 Q 960 634 1280 666 L 1280 720 L 0 720 Z",
            fill=wgrad,
        )
        s.path(
            "M 0 678 Q 320 650 640 688 Q 960 650 1280 678",
            fill="none", stroke=self.pal.primary_lt, stroke_width=1.4, opacity=0.45,
        )

    def draw_titled_box(
        self, s: LabSlide, x: float, y: float, w: float, h: float, label: str,
        header_h: float = 40, fill: str = "#FFFFFF", dashed: bool = False, font_size: float = 17.2,
    ) -> None:
        """Signature Classic-Wave panel: solid/dashed border + 4-stop horizontal gradient header bar."""
        if dashed:
            s.rect(x, y, w, h, rx=8, fill=fill, stroke=self.pal.dash, stroke_width=1.35, dash=(5, 3))
        else:
            s.rect(x, y, w, h, rx=8, fill=fill, stroke=self.pal.border, stroke_width=1.25)
        self.draw_gradient_bar(s, x + 1, y + 1, w - 2, header_h, label, rx=7, font_size=font_size)

    def draw_chrome(self, s: LabSlide, chap_idx: int, title: str, page_num: int, total_pages: int) -> None:
        chap_num = f"{chap_idx + 1:02d}"
        # Chapter number badge
        s.rect(36, 16, 46, 40, rx=5, fill=self.pal.primary)
        s.text(59, 23, 46, chap_num, size=21, weight="bold", color="#FFFFFF", align="center", font=FONT_MONO)

        # Signature soft pale -> canvas horizontal gradient title band
        tgrad = s.linear_gradient(self.pal.header_band_stops(), angle=0)
        s.rect(90, 16, 760, 40, rx=4, fill=tgrad)
        s.text(106, 21, 740, title, size=23.0, weight="bold", color=self.pal.primary)

        # Top-right official university brand
        self.draw_brand(s, 1012, 16, scale=0.95)
        s.rule(36, 72, 1244, 72, stroke=self.pal.hairline, width=1.2)

        # Bottom gradient anchor bar + page number
        fgrad = s.linear_gradient([(0, self.pal.primary_dk), (0.5, self.pal.primary), (1, self.pal.primary_mid)], angle=0)
        s.rect(0, 712, 1280, 8, fill=fgrad)
        s.text(1244, 688, 80, f"{page_num:02d} / {total_pages:02d}",
               size=12.5, weight="bold", color=self.pal.muted, align="right", font=FONT_MONO)

    def slide_cover(self, title: str, subtitle: str, presenter: str, date: str, affiliation: str = "", notes: str = "") -> LabSlide:
        s = self.new_slide(title="cover", notes=notes, bg=self.pal.bg)
        # Centered university emblem & name
        self.draw_brand(s, 495, 76, scale=1.28)

        # Airy translucent title card
        s.rect(128, 198, 1024, 246, rx=14, fill="#FFFFFF", stroke=self.pal.border, stroke_width=1.4)
        s.rect(128, 198, 1024, 7, rx=3, fill=self.pal.primary)
        s.text(640, 246, 950, title, size=34.0, weight="bold", color=self.pal.primary, align="center", leading=1.36)
        if subtitle:
            s.text(640, 362, 920, subtitle, size=19.5, color=self.pal.muted, align="center", leading=1.4)

        # Centered presenter & date pill strip
        meta_parts = [f"汇报人：{presenter}", f"汇报时间：{date}"]
        if affiliation:
            meta_parts.insert(1, affiliation)
        s.rect(170, 496, 940, 50, rx=25, fill=self.pal.tint, stroke=self.pal.border, stroke_width=1.0)
        s.text(640, 510, 900, "    |    ".join(meta_parts), size=17.5, weight="bold", color=self.pal.primary, align="center")

        self.draw_cover_waves(s)
        return s

    def slide_toc(self, sections: list[str] | None = None, notes: str = "") -> LabSlide:
        secs = sections or self.sections
        s = self.new_slide(title="toc", notes=notes, bg=self.pal.bg)
        # Signature left 38% giant deep-primary gradient pentagon arrow pointing right
        pgrad = s.linear_gradient([(0, self.pal.primary_dk), (0.65, self.pal.primary), (1.0, self.pal.primary_mid)], angle=0)
        s.path("M 0 0 L 408 0 L 498 360 L 408 720 L 0 720 Z", fill=pgrad)
        s.path("M 420 0 L 510 360 L 420 720", fill="none", stroke=self.pal.primary_lt, stroke_width=2.0, opacity=0.55)
        s.text(218, 286, 300, "目录", size=54, weight="bold", color="#FFFFFF", align="center")
        s.rule(138, 366, 298, 366, stroke=self.pal.tint_2, width=2.0)
        s.text(218, 384, 300, "CONTENTS", size=19, weight="bold", color=self.pal.tint, align="center", font=FONT_MONO)

        self.draw_brand(s, 1002, 24, scale=0.98)

        n = len(secs)
        start_y = 128 if n >= 6 else 160
        step = min(88, int(516 / max(1, n)))
        for i, sec in enumerate(secs):
            ry = start_y + i * step
            s.rect(562, ry, 54, 42, rx=7, fill=self.pal.primary)
            s.text(589, ry + 9, 48, f"{i+1:02d}", size=20, weight="bold", color="#FFFFFF", align="center", font=FONT_MONO)
            s.rect(630, ry, 594, 42, rx=7, fill="#FFFFFF", stroke=self.pal.border, stroke_width=1.1)
            s.text(650, ry + 8, 560, sec, size=21.5, weight="bold", color=self.pal.ink)

        fgrad = s.linear_gradient([(0, self.pal.primary_dk), (1, self.pal.primary_mid)], angle=0)
        s.rect(0, 712, 1280, 8, fill=fgrad)
        return s

    def slide_background(
        self, chap_idx: int, title: str, top_boxes: list[tuple[str, str]],
        bottom_cards: list[tuple[str, list[str]]], page_num: int, total_pages: int, notes: str = "",
    ) -> LabSlide:
        """Signature dual dashed top boxes + dual gradient-header white bottom cards (no forced footer)."""
        s = self.new_slide(title=f"p{page_num:02d}_bg", notes=notes)
        self.draw_chrome(s, chap_idx, title, page_num, total_pages)

        gap = 28
        w2 = (1208 - gap) / 2
        for i, (heading, body) in enumerate(top_boxes[:2]):
            x = 36 + i * (w2 + gap)
            self.draw_dashed_box(s, x, 94, w2, 178)
            s.text(x + 22, 110, w2 - 44, heading, size=18.5, weight="bold", color=self.pal.primary)
            s.text(x + 22, 146, w2 - 44, body, size=17.5, color=self.pal.ink, leading=1.46)

        for i, (heading, bullets) in enumerate(bottom_cards[:2]):
            x = 36 + i * (w2 + gap)
            self.draw_titled_box(s, x, 296, w2, 368, heading, header_h=42, font_size=18.0)
            self.draw_bullets(s, x + 22, 358, w2 - 44, bullets, size=17.5, gap=14)
        return s

    def slide_method_pipeline(
        self, chap_idx: int, title: str, steps: list[tuple[str, str]],
        bottom_left: tuple[str, str], bottom_right: tuple[str, str],
        page_num: int, total_pages: int, notes: str = "",
    ) -> LabSlide:
        """Signature 5-step top-badge cards + curved gradient arc arrow + twin bottom gradient cards."""
        s = self.new_slide(title=f"p{page_num:02d}_pipe", notes=notes)
        self.draw_chrome(s, chap_idx, title, page_num, total_pages)

        st = steps[:5]
        n = len(st)
        gap = 18
        cw = (1208 - gap * (n - 1)) / n
        for i, (st_title, st_desc) in enumerate(st):
            x = 36 + i * (cw + gap)
            s.rect(x, 122, cw, 250, rx=9, fill="#FFFFFF", stroke=self.pal.border, stroke_width=1.2)
            # Straddling deep-primary number badge
            s.rect(x + cw / 2 - 26, 102, 52, 36, rx=7, fill=self.pal.primary)
            s.text(x + cw / 2, 109, 44, f"0{i+1}", size=18.0, weight="bold", color="#FFFFFF", align="center", font=FONT_MONO)
            s.text(x + cw / 2, 152, cw - 20, st_title, size=17.8, weight="bold", color=self.pal.primary, align="center")
            s.rule(x + 16, 186, x + cw - 16, 186, stroke=self.pal.hairline, width=1.0)
            s.text(x + 16, 200, cw - 32, st_desc, size=16.2, color=self.pal.ink, leading=1.42)

        # Signature curved gradient supporting arrow under the 5 cards
        agrad = s.linear_gradient([(0, self.pal.tint_2), (0.55, self.pal.primary_mid), (1, self.pal.primary)], angle=0)
        s.path(
            "M 56 396 Q 640 456 1196 394 L 1196 382 L 1240 404 L 1196 426 L 1196 414 Q 640 476 56 414 Z",
            fill=agrad,
        )

        # Bottom twin gradient-header cards
        for idx, (lbl, desc) in enumerate([bottom_left, bottom_right]):
            bx = 36 + idx * 618
            self.draw_titled_box(s, bx, 476, 590, 192, lbl, header_h=40, font_size=17.5)
            s.text(bx + 22, 534, 546, desc, size=17.5, color=self.pal.ink, leading=1.46)
        return s

    def slide_formula_method(
        self, chap_idx: int, title: str, formula_title: str,
        formula_drawer: Callable[[LabSlide, float, float], None] | None,
        left_points: tuple[str, list[str]], right_points: tuple[str, list[str]],
        summary: tuple[str, str] | None, page_num: int, total_pages: int, notes: str = "",
    ) -> LabSlide:
        s = self.new_slide(title=f"p{page_num:02d}_formula", notes=notes)
        self.draw_chrome(s, chap_idx, title, page_num, total_pages)

        self.draw_titled_box(s, 36, 94, 1208, 178, formula_title, header_h=40, font_size=17.5)
        drawer = formula_drawer or self.draw_sample_fraction_formula
        drawer(s, 640, 204)

        bot_h = 296 if summary else 372
        for idx, (heading, bullets) in enumerate([left_points, right_points]):
            bx = 36 + idx * 618
            self.draw_titled_box(s, bx, 292, 590, bot_h, heading, header_h=40, font_size=17.5)
            self.draw_bullets(s, bx + 22, 352, 546, bullets, size=17.5, gap=14)

        if summary:
            self.draw_bottom_summary_bar(s, 36, 608, 1208, 60, summary[0], summary[1])
        return s

    def slide_results_evidence(
        self, chap_idx: int, title: str, figure_path: str | Path | None, figure_caption: str,
        left_metrics: tuple[str, list[tuple[str, str]]], right_metrics: tuple[str, list[str]],
        takeaway: str, page_num: int, total_pages: int, notes: str = "",
    ) -> LabSlide:
        """Signature 3-column evidence page: left KPI card + center wide figure + right analysis card + bottom bar."""
        s = self.new_slide(title=f"p{page_num:02d}_res", notes=notes)
        self.draw_chrome(s, chap_idx, title, page_num, total_pages)

        # Left column (x=36, w=276)
        self.draw_titled_box(s, 36, 94, 276, 488, left_metrics[0], header_h=40, font_size=17.0)
        for idx, (val, lbl) in enumerate(left_metrics[1][:3]):
            my = 154 + idx * 128
            self.draw_dashed_box(s, 52, my, 244, 108)
            val_fs = 21.5 if len(val) >= 9 else (25.0 if len(val) >= 7 else 29.0)
            s.text(174, my + (20 if val_fs < 25 else 15), 228, val, size=val_fs, weight="bold", color=self.pal.primary, align="center", font=FONT_MONO)
            lbl_fs = 14.0 if "\n" in lbl else 15.8
            s.text(174, my + (56 if "\n" in lbl else 62), 228, lbl, size=lbl_fs, color=self.pal.ink, align="center", leading=1.32)

        # Center wide paper figure (x=332, w=616)
        self.draw_figure_frame(s, 332, 94, 616, 488, figure_path, caption=figure_caption)

        # Right column (x=968, w=276)
        self.draw_titled_box(s, 968, 94, 276, 488, right_metrics[0], header_h=40, font_size=17.0)
        self.draw_bullets(s, 984, 156, 244, right_metrics[1], size=16.8, gap=16)

        self.draw_bottom_summary_bar(s, 36, 602, 1208, 62, "结果小结", takeaway)
        return s

    def slide_innovations(
        self, chap_idx: int, title: str, innovations: list[tuple[str, str]],
        figure_path: str | Path | None, figure_caption: str, significance: str,
        page_num: int, total_pages: int, notes: str = "",
    ) -> LabSlide:
        """Signature innovations page: left 3 dashed gradient-bar cards + right evidence figure + chevron ribbon."""
        s = self.new_slide(title=f"p{page_num:02d}_innov", notes=notes)
        self.draw_chrome(s, chap_idx, title, page_num, total_pages)

        items = innovations[:3]
        card_h = 152.0
        gap = 16.0
        for i, (heading, body) in enumerate(items):
            cy = 94 + i * (card_h + gap)
            self.draw_titled_box(s, 36, cy, 628, card_h, heading, header_h=38, fill=self.pal.card_tint, dashed=True, font_size=17.2)
            s.text(56, cy + 52, 588, body, size=17.2, color=self.pal.ink, leading=1.42)

        self.draw_figure_frame(s, 686, 94, 558, 488, figure_path, caption=figure_caption)

        self.draw_bottom_summary_bar(s, 36, 602, 1208, 62, "学术意义", significance, ribbon=True)
        return s

    def slide_closing(self, message: str = "敬请各位老师批评指正", subtitle: str = "", presenter: str = "", date: str = "", notes: str = "") -> LabSlide:
        s = self.new_slide(title="closing", notes=notes, bg=self.pal.bg)
        self.draw_brand(s, 495, 86, scale=1.28)
        self.draw_dashed_box(s, 180, 210, 920, 236, fill="#FFFFFF", rx=14)
        s.text(640, 272, 860, message, size=44.0, weight="bold", color=self.pal.primary, align="center")
        if subtitle:
            s.text(640, 358, 840, subtitle, size=19.5, color=self.pal.muted, align="center")
        meta = "    |    ".join(x for x in [f"汇报人：{presenter}" if presenter else "", date] if x)
        if meta:
            s.text(640, 498, 760, meta, size=18.5, weight="bold", color=self.pal.ink, align="center")
        self.draw_cover_waves(s)
        return s
