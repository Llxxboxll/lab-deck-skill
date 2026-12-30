"""
Template 1: `pill-nav` (顶部胶囊进度条 · 纯白清爽学术风)

Signature academic visual architecture:
  - Pure crisp white #FFFFFF canvas
  - Top 4-6 rounded navigation pills (active = solid primary + white bold, inactive = soft tint)
  - Top-right official university emblem + name
  - Bold statement headline preceded by solid primary square marker (■)
  - Full-height left solid primary TOC panel with stacked vertical '目录'
  - Circular ringed 5-step pipeline, centered pill-cap cards, dual observation boxes
"""
from __future__ import annotations

from pathlib import Path
from typing import Callable

from engine import LabSlide
from .base import BaseAcademicTemplate, FONT_CN, FONT_MONO, FONT_NAME


class PillNavTemplate(BaseAcademicTemplate):
    template_id = "pill-nav"
    display_name = "顶部胶囊进度条 · 纯白清爽学术风"
    use_tinted_bg = False

    def draw_chrome(self, s: LabSlide, chap_idx: int, title: str, page_num: int, total_pages: int) -> None:
        # Top pill progress bar (x=36..948)
        secs = self.sections[:6]
        n = max(1, len(secs))
        avail_w = 908.0
        gap = 10.0
        pill_w = (avail_w - gap * (n - 1)) / n
        for i, sec in enumerate(secs):
            px = 36 + i * (pill_w + gap)
            active = (i == chap_idx)
            s.rect(
                px, 19, pill_w, 32, rx=14,
                fill=self.pal.primary if active else self.pal.tint,
                stroke=None if active else self.pal.border,
                stroke_width=1.0,
            )
            lbl = sec if len(sec) <= 7 else sec[:6] + "…"
            s.text(
                px + pill_w / 2, 26, pill_w - 8, lbl,
                size=14.2, weight="bold" if active else "normal",
                color="#FFFFFF" if active else self.pal.muted, align="center",
            )

        # Top-right university brand
        self.draw_brand(s, 992, 14, scale=0.92)
        s.rule(36, 62, 1244, 62, stroke=self.pal.hairline, width=1.1)

        # Statement headline with signature solid square marker
        s.rect(36, 80, 11, 11, rx=2, fill=self.pal.primary)
        s.text(56, 73, 1180, title, size=22.0, weight="bold", color=self.pal.ink)

        # Discreet footer bar & page number
        s.rect(0, 715, 1280, 5, fill=self.pal.primary)
        s.text(1244, 690, 80, f"{page_num:02d} / {total_pages:02d}",
               size=12.5, weight="bold", color=self.pal.muted, align="right", font=FONT_MONO)

    def slide_cover(self, title: str, subtitle: str, presenter: str, date: str, affiliation: str = "", notes: str = "") -> LabSlide:
        s = self.new_slide(title="cover", notes=notes, bg="#FFFFFF")
        # Left clean vertical primary accent block + subtle double hairline
        vgrad = s.linear_gradient([(0, self.pal.primary_dk), (1, self.pal.primary)], angle=90)
        s.rect(0, 0, 108, 720, fill=vgrad)
        s.rect(116, 0, 6, 720, fill=self.pal.tint_2)

        # Top university brand
        self.draw_brand(s, 176, 68, scale=1.25)
        s.rule(176, 140, 1200, 140, stroke=self.pal.hairline, width=1.2)

        # Center crisp title card area
        s.rect(176, 200, 1024, 240, rx=12, fill=self.pal.card_tint, stroke=self.pal.border, stroke_width=1.2)
        s.rect(176, 200, 10, 240, rx=4, fill=self.pal.primary)
        s.text(224, 242, 940, title, size=34.0, weight="bold", color=self.pal.primary, leading=1.35)
        if subtitle:
            s.text(224, 348, 940, subtitle, size=20.0, color=self.pal.muted, leading=1.4)

        # Presenter metadata row
        meta_y = 510
        info = [f"汇报人：{presenter}", f"时间：{date}"]
        if affiliation:
            info.insert(1, affiliation)
        for idx, item in enumerate(info):
            bx = 176 + idx * 330
            s.rect(bx, meta_y, 300, 46, rx=23, fill=self.pal.tint, stroke=self.pal.border, stroke_width=1.0)
            s.text(bx + 150, meta_y + 12, 280, item, size=17.0, weight="bold", color=self.pal.primary, align="center")

        s.rect(0, 712, 1280, 8, fill=self.pal.primary)
        return s

    def slide_toc(self, sections: list[str] | None = None, notes: str = "") -> LabSlide:
        secs = sections or self.sections
        s = self.new_slide(title="toc", notes=notes, bg="#FFFFFF")
        # Signature left 35% full-height solid primary block with stacked '目 / 录'
        vgrad = s.linear_gradient([(0, self.pal.primary_dk), (1, self.pal.primary)], angle=90)
        s.rect(0, 0, 446, 720, fill=vgrad)
        s.rect(34, 34, 378, 652, rx=10, fill="none", stroke=self.pal.primary_lt, stroke_width=1.2, opacity=0.45)
        s.text(223, 215, 200, "目", size=72, weight="bold", color="#FFFFFF", align="center")
        s.text(223, 330, 200, "录", size=72, weight="bold", color="#FFFFFF", align="center")
        s.rule(148, 448, 298, 448, stroke=self.pal.tint_2, width=2.0)
        s.text(223, 466, 260, "CONTENTS", size=18, weight="bold", color=self.pal.tint, align="center", font=FONT_MONO)

        # Right side university brand + numbered section rows
        self.draw_brand(s, 960, 28, scale=1.0)
        n = len(secs)
        start_y = 148 if n >= 6 else 172
        row_step = min(84, int(490 / max(1, n)))
        for i, sec in enumerate(secs):
            ry = start_y + i * row_step
            s.rect(520, ry, 54, 42, rx=8, fill=self.pal.primary)
            s.text(547, ry + 9, 50, f"{i+1:02d}", size=20, weight="bold", color="#FFFFFF", align="center", font=FONT_MONO)
            s.text(596, ry + 8, 590, sec, size=22.5, weight="bold", color=self.pal.ink)
            s.rule(520, ry + 56, 1210, ry + 56, stroke=self.pal.hairline, width=1.1)

        s.rect(0, 715, 1280, 5, fill=self.pal.primary)
        return s

    def slide_background(
        self, chap_idx: int, title: str, top_boxes: list[tuple[str, str]],
        bottom_cards: list[tuple[str, list[str]]], page_num: int, total_pages: int, notes: str = "",
    ) -> LabSlide:
        s = self.new_slide(title=f"p{page_num:02d}_bg", notes=notes)
        self.draw_chrome(s, chap_idx, title, page_num, total_pages)

        # Upper 2 pill-cap problem boxes
        n_top = min(2, len(top_boxes))
        gap = 28
        tw = (1208 - gap * (n_top - 1)) / n_top
        for i, (heading, body) in enumerate(top_boxes[:2]):
            x = 36 + i * (tw + gap)
            self.draw_solid_cap_box(s, x, 120, tw, 176, heading, cap_w=220, fill=self.pal.card_tint)
            s.text(x + 24, 178, tw - 48, body, size=17.5, color=self.pal.ink, leading=1.45)

        # Lower 2 crisp white comparison cards
        n_bot = min(2, len(bottom_cards))
        bw = (1208 - gap * (n_bot - 1)) / n_bot
        for i, (heading, bullets) in enumerate(bottom_cards[:2]):
            x = 36 + i * (bw + gap)
            s.rect(x, 322, bw, 336, rx=10, fill="#FFFFFF", stroke=self.pal.border, stroke_width=1.25)
            s.rect(x, 322, bw, 42, rx=10, fill=self.pal.tint)
            s.rect(x, 354, bw, 10, fill=self.pal.tint)
            s.rect(x + 16, 334, 6, 18, rx=2, fill=self.pal.primary)
            s.text(x + 32, 332, bw - 48, heading, size=18.0, weight="bold", color=self.pal.primary)
            self.draw_bullets(s, x + 22, 384, bw - 44, bullets, size=17.5, gap=14)
        return s

    def slide_method_pipeline(
        self, chap_idx: int, title: str, steps: list[tuple[str, str]],
        bottom_left: tuple[str, str], bottom_right: tuple[str, str],
        page_num: int, total_pages: int, notes: str = "",
    ) -> LabSlide:
        """Signature 5-step ringed circular node pipeline + twin bottom cards."""
        s = self.new_slide(title=f"p{page_num:02d}_pipe", notes=notes)
        self.draw_chrome(s, chap_idx, title, page_num, total_pages)

        st = steps[:5]
        n = len(st)
        step_w = 1208.0 / n
        cy = 248.0
        r_outer = 62.0
        r_inner = 52.0
        for i, (st_title, st_desc) in enumerate(st):
            cx = 36 + step_w * (i + 0.5)
            # Dashed outer halo + solid primary circle
            s.circle(cx, cy, r_outer, fill="none", stroke=self.pal.dash, stroke_width=1.4, dash=(4, 3))
            s.circle(cx, cy, r_inner, fill=self.pal.primary)
            s.text(cx, cy - 12, r_inner * 1.75, st_title, size=17.0, weight="bold", color="#FFFFFF", align="center")
            if i < n - 1:
                ax = cx + r_outer + 8
                ax2 = 36 + step_w * (i + 1.5) - r_outer - 8
                s.line(ax, cy, ax2, cy, stroke=self.pal.primary_lt, stroke_width=2.2)
            # Clean description directly below circle
            s.text(cx, 332, step_w - 22, st_desc, size=16.5, color=self.pal.ink, align="center", leading=1.42)

        # Bottom twin cards
        for idx, (lbl, desc) in enumerate([bottom_left, bottom_right]):
            bx = 36 + idx * 618
            s.rect(bx, 476, 590, 184, rx=10, fill=self.pal.card_tint, stroke=self.pal.border, stroke_width=1.2)
            pw = min(540, max(156, len(lbl) * 17 + 36))
            s.rect(bx + 20, 492, pw, 32, rx=16, fill=self.pal.primary)
            s.text(bx + 20 + pw / 2, 499, pw - 14, lbl, size=16.0, weight="bold", color="#FFFFFF", align="center")
            s.text(bx + 22, 542, 546, desc, size=17.5, color=self.pal.ink, leading=1.45)
        return s

    def slide_formula_method(
        self, chap_idx: int, title: str, formula_title: str,
        formula_drawer: Callable[[LabSlide, float, float], None] | None,
        left_points: tuple[str, list[str]], right_points: tuple[str, list[str]],
        summary: tuple[str, str] | None, page_num: int, total_pages: int, notes: str = "",
    ) -> LabSlide:
        s = self.new_slide(title=f"p{page_num:02d}_formula", notes=notes)
        self.draw_chrome(s, chap_idx, title, page_num, total_pages)

        # Top clean formula showcase card
        s.rect(36, 120, 1208, 166, rx=10, fill=self.pal.card_tint, stroke=self.pal.border, stroke_width=1.25)
        s.rect(56, 134, 240, 32, rx=16, fill=self.pal.primary)
        s.text(176, 141, 224, formula_title, size=15.8, weight="bold", color="#FFFFFF", align="center")
        drawer = formula_drawer or self.draw_sample_fraction_formula
        drawer(s, 640, 224)

        # Bottom twin mechanism cards
        bot_h = 278 if summary else 348
        for idx, (heading, bullets) in enumerate([left_points, right_points]):
            bx = 36 + idx * 618
            self.draw_solid_cap_box(s, bx, 308, 590, bot_h, heading, cap_w=240, fill="#FFFFFF")
            self.draw_bullets(s, bx + 24, 368, 542, bullets, size=17.5, gap=14)

        if summary:
            self.draw_bottom_summary_bar(s, 36, 610, 1208, 58, summary[0], summary[1])
        return s

    def slide_results_evidence(
        self, chap_idx: int, title: str, figure_path: str | Path | None, figure_caption: str,
        left_metrics: tuple[str, list[tuple[str, str]]], right_metrics: tuple[str, list[str]],
        takeaway: str, page_num: int, total_pages: int, notes: str = "",
    ) -> LabSlide:
        s = self.new_slide(title=f"p{page_num:02d}_res", notes=notes)
        self.draw_chrome(s, chap_idx, title, page_num, total_pages)

        # Upper 58% figure frame (centered wide) + left metrics strip
        self.draw_figure_frame(s, 36, 120, 796, 466, figure_path, caption=figure_caption)

        # Right side: top KPI numbers card + bottom observation bullets card
        s.rect(856, 120, 388, 212, rx=10, fill=self.pal.card_tint, stroke=self.pal.border, stroke_width=1.2)
        s.rect(876, 134, 180, 30, rx=15, fill=self.pal.primary)
        s.text(966, 140, 168, left_metrics[0], size=15.5, weight="bold", color="#FFFFFF", align="center")
        for idx, (val, lbl) in enumerate(left_metrics[1][:2]):
            my = 180 + idx * 72
            s.rect(876, my, 348, 60, rx=8, fill="#FFFFFF", stroke=self.pal.hairline, stroke_width=1.0)
            s.text(892, my + 12, 130, val, size=24, weight="bold", color=self.pal.primary, font=FONT_MONO)
            s.text(1026, my + 17, 188, lbl, size=15.8, color=self.pal.ink)

        s.rect(856, 350, 388, 236, rx=10, fill="#FFFFFF", stroke=self.pal.border, stroke_width=1.2)
        s.rect(876, 364, 180, 30, rx=15, fill=self.pal.primary)
        s.text(966, 370, 168, right_metrics[0], size=15.5, weight="bold", color="#FFFFFF", align="center")
        self.draw_bullets(s, 874, 412, 354, right_metrics[1], size=16.8, gap=12)

        self.draw_bottom_summary_bar(s, 36, 606, 1208, 60, "结果小结", takeaway)
        return s

    def slide_innovations(
        self, chap_idx: int, title: str, innovations: list[tuple[str, str]],
        figure_path: str | Path | None, figure_caption: str, significance: str,
        page_num: int, total_pages: int, notes: str = "",
    ) -> LabSlide:
        """Signature 3-column pill-header summary / innovation cards + bottom callout."""
        s = self.new_slide(title=f"p{page_num:02d}_innov", notes=notes)
        self.draw_chrome(s, chap_idx, title, page_num, total_pages)

        items = innovations[:3]
        gap = 24
        cw = (1208 - gap * (len(items) - 1)) / len(items)
        for i, (heading, body) in enumerate(items):
            x = 36 + i * (cw + gap)
            self.draw_solid_cap_box(s, x, 130, cw, 444, heading, cap_w=min(cw - 40, 220), fill=self.pal.card_tint)
            s.text(x + 24, 198, cw - 48, body, size=18.0, color=self.pal.ink, leading=1.52)

        self.draw_bottom_summary_bar(s, 36, 600, 1208, 62, "学术意义", significance)
        return s

    def slide_closing(self, message: str = "敬请各位老师批评指正", subtitle: str = "", presenter: str = "", date: str = "", notes: str = "") -> LabSlide:
        s = self.new_slide(title="closing", notes=notes, bg="#FFFFFF")
        vgrad = s.linear_gradient([(0, self.pal.primary_dk), (1, self.pal.primary)], angle=90)
        s.rect(0, 0, 108, 720, fill=vgrad)
        s.rect(116, 0, 6, 720, fill=self.pal.tint_2)

        self.draw_brand(s, 540, 108, scale=1.25)
        self.draw_dashed_box(s, 250, 224, 880, 210, fill=self.pal.card_tint, rx=14)
        s.text(690, 276, 820, message, size=40.0, weight="bold", color=self.pal.primary, align="center")
        if subtitle:
            s.text(690, 354, 820, subtitle, size=19.0, color=self.pal.muted, align="center")
        meta = "  |  ".join(x for x in [f"汇报人：{presenter}" if presenter else "", date] if x)
        if meta:
            s.text(690, 488, 760, meta, size=18.5, weight="bold", color=self.pal.ink, align="center")
        s.rect(0, 712, 1280, 8, fill=self.pal.primary)
        return s
