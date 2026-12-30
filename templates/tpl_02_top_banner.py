"""
Template 2: `top-banner` (深色顶部导航横幅 · 模块化答辩风)

Signature academic visual architecture:
  - Full-width solid deep primary top navigation banner (y=0..62)
  - Active chapter pops as a crisp pure-white cutout tab flush with the white canvas
  - Bold section subtitle preceded by primary chevron triangle (▸)
  - 3-column solid-cap cards, staggered 5-step chevron timeline (STEP 1-5),
    central hub + 4-corner radial diagram, left-main figure + right dark-header summary
"""
from __future__ import annotations

from pathlib import Path
from typing import Callable

from engine import LabSlide
from .base import BaseAcademicTemplate, FONT_CN, FONT_MONO, FONT_NAME


class TopBannerTemplate(BaseAcademicTemplate):
    template_id = "top-banner"
    display_name = "深色顶部导航横幅 · 模块化答辩风"
    use_tinted_bg = False

    def draw_chrome(self, s: LabSlide, chap_idx: int, title: str, page_num: int, total_pages: int) -> None:
        # Full-width deep primary top banner
        bgrad = s.linear_gradient([(0, self.pal.primary_dk), (0.5, self.pal.primary), (1, self.pal.primary_dk)], angle=0)
        s.rect(0, 0, 1280, 62, fill=bgrad)

        # Compact university emblem on far-left of banner
        s.circle(46, 31, 20, fill="#FFFFFF")
        s.photo(29, 14, 34, 34, self.uni.emblem_path, fit="contain")

        # 4-6 navigation tabs across banner with active white cutout tab
        secs = self.sections[:6]
        n = max(1, len(secs))
        start_x = 92.0
        avail_w = 1152.0
        tab_w = avail_w / n
        for i, sec in enumerate(secs):
            tx = start_x + i * tab_w
            active = (i == chap_idx)
            if active:
                # Crisp white cutout tab flush with white canvas below
                s.rect(tx + 4, 10, tab_w - 8, 52, rx=8, fill="#FFFFFF")
                s.rect(tx + 4, 52, tab_w - 8, 12, fill="#FFFFFF")
            lbl = sec if len(sec) <= 8 else sec[:7] + "…"
            s.text(
                tx + tab_w / 2, 24 if active else 21, tab_w - 14, lbl,
                size=15.0, weight="bold" if active else "normal",
                color=self.pal.primary if active else "#FFFFFF", align="center",
            )

        # Subtitle row with signature primary chevron triangle ▸
        s.path("M 36 80 L 48 88 L 36 96 Z", fill=self.pal.primary)
        s.text(58, 76, 940, title, size=22.0, weight="bold", color=self.pal.primary)
        s.text(1244, 81, 260, self.uni.name_zh, size=14.5, weight="bold", color=self.pal.muted, align="right", font=FONT_NAME)
        s.rule(36, 112, 1244, 112, stroke=self.pal.hairline, width=1.1)

        # Footer anchor
        s.rect(0, 714, 1280, 6, fill=self.pal.primary)
        s.text(1244, 689, 80, f"{page_num:02d} / {total_pages:02d}",
               size=12.5, weight="bold", color=self.pal.muted, align="right", font=FONT_MONO)

    def slide_cover(self, title: str, subtitle: str, presenter: str, date: str, affiliation: str = "", notes: str = "") -> LabSlide:
        s = self.new_slide(title="cover", notes=notes, bg="#FFFFFF")
        # Top deep primary header band
        bgrad = s.linear_gradient([(0, self.pal.primary_dk), (0.6, self.pal.primary), (1, self.pal.primary_mid)], angle=0)
        s.rect(0, 0, 1280, 148, fill=bgrad)
        self.draw_brand(s, 64, 46, scale=1.25, on_dark=True)

        # Main centered white/tinted title card
        s.rect(92, 210, 1096, 260, rx=12, fill=self.pal.card_tint, stroke=self.pal.border, stroke_width=1.4)
        s.rect(92, 210, 1096, 10, rx=4, fill=self.pal.primary)
        s.text(640, 262, 1020, title, size=35.0, weight="bold", color=self.pal.primary, align="center", leading=1.35)
        if subtitle:
            s.text(640, 376, 980, subtitle, size=20.0, color=self.pal.muted, align="center", leading=1.4)

        # Bottom metadata pills
        meta_parts = [f"汇报人：{presenter}", f"汇报时间：{date}"]
        if affiliation:
            meta_parts.insert(1, affiliation)
        total_w = len(meta_parts) * 320 + (len(meta_parts) - 1) * 24
        sx = (1280 - total_w) / 2
        for idx, txt in enumerate(meta_parts):
            bx = sx + idx * 344
            s.rect(bx, 526, 320, 48, rx=8, fill=self.pal.tint, stroke=self.pal.border, stroke_width=1.0)
            s.text(bx + 160, 539, 300, txt, size=17.0, weight="bold", color=self.pal.primary, align="center")

        s.rect(0, 706, 1280, 14, fill=self.pal.primary)
        return s

    def slide_toc(self, sections: list[str] | None = None, notes: str = "") -> LabSlide:
        secs = sections or self.sections
        s = self.new_slide(title="toc", notes=notes, bg="#FFFFFF")
        bgrad = s.linear_gradient([(0, self.pal.primary_dk), (1, self.pal.primary)], angle=0)
        s.rect(0, 0, 1280, 118, fill=bgrad)
        s.text(64, 34, 400, "汇报目录  |  CONTENTS", size=30.0, weight="bold", color="#FFFFFF")
        self.draw_brand(s, 940, 34, scale=1.05, on_dark=True)

        # Clean 2x3 modular grid cards
        cols = 2
        card_w = 566.0
        card_h = 136.0
        gx, gy = 36.0, 28.0
        sx = 56.0
        sy = 166.0
        for i, sec in enumerate(secs[:6]):
            r, c = divmod(i, cols)
            x = sx + c * (card_w + gx)
            y = sy + r * (card_h + gy)
            s.rect(x, y, card_w, card_h, rx=10, fill=self.pal.card_tint, stroke=self.pal.border, stroke_width=1.25)
            s.rect(x, y, 92, card_h, rx=10, fill=self.pal.primary)
            s.rect(x + 80, y, 12, card_h, fill=self.pal.primary)
            s.text(x + 46, y + 46, 80, f"{i+1:02d}", size=32, weight="bold", color="#FFFFFF", align="center", font=FONT_MONO)
            s.text(x + 118, y + 48, card_w - 138, sec, size=23.5, weight="bold", color=self.pal.ink)

        s.rect(0, 712, 1280, 8, fill=self.pal.primary)
        return s

    def slide_background(
        self, chap_idx: int, title: str, top_boxes: list[tuple[str, str]],
        bottom_cards: list[tuple[str, list[str]]], page_num: int, total_pages: int, notes: str = "",
    ) -> LabSlide:
        """Signature left-tag target strip + modular 2/3-column top-cap cards."""
        s = self.new_slide(title=f"p{page_num:02d}_bg", notes=notes)
        self.draw_chrome(s, chap_idx, title, page_num, total_pages)

        # Top summary strip (Left dark tag + right tint bar)
        if top_boxes:
            t_lbl, t_txt = top_boxes[0]
            self.draw_bottom_summary_bar(s, 36, 128, 1208, 72, t_lbl[:4], t_txt, text_size=17.5)
        if len(top_boxes) > 1:
            t_lbl2, t_txt2 = top_boxes[1]
            self.draw_bottom_summary_bar(s, 36, 212, 1208, 66, t_lbl2[:4], t_txt2, text_size=17.0)
            cards_y, cards_h = 298, 366
        else:
            cards_y, cards_h = 224, 440

        n = min(3, len(bottom_cards))
        gap = 24
        cw = (1208 - gap * (n - 1)) / max(1, n)
        for i, (heading, bullets) in enumerate(bottom_cards[:3]):
            x = 36 + i * (cw + gap)
            s.rect(x, cards_y, cw, cards_h, rx=9, fill="#FFFFFF", stroke=self.pal.border, stroke_width=1.25)
            # Signature full-width solid primary top header
            s.rect(x, cards_y, cw, 44, rx=9, fill=self.pal.primary)
            s.rect(x, cards_y + 34, cw, 10, fill=self.pal.primary)
            s.text(x + cw / 2, cards_y + 10, cw - 20, heading, size=18.0, weight="bold", color="#FFFFFF", align="center")
            self.draw_bullets(s, x + 22, cards_y + 66, cw - 44, bullets, size=17.5, gap=14)
        return s

    def slide_method_pipeline(
        self, chap_idx: int, title: str, steps: list[tuple[str, str]],
        bottom_left: tuple[str, str], bottom_right: tuple[str, str],
        page_num: int, total_pages: int, notes: str = "",
    ) -> LabSlide:
        """Signature staggered 5-step chevron timeline (STEP 1-5) with alternating cards above & below."""
        s = self.new_slide(title=f"p{page_num:02d}_step", notes=notes)
        self.draw_chrome(s, chap_idx, title, page_num, total_pages)

        st = steps[:5]
        n = len(st)
        bar_y = 372.0
        bar_h = 46.0
        seg_w = 1190.0 / n
        arrow = 18.0
        shades = [self.pal.primary_dk, self.pal.primary, self.pal.primary_mid, self.pal.primary, self.pal.primary_dk]

        for i, (st_title, st_desc) in enumerate(st):
            x0 = 42 + i * seg_w
            x1 = x0 + seg_w - 6
            if i == 0:
                d = f"M {x0} {bar_y} L {x1-arrow} {bar_y} L {x1} {bar_y+bar_h/2} L {x1-arrow} {bar_y+bar_h} L {x0} {bar_y+bar_h} Z"
            else:
                d = (f"M {x0-arrow+6} {bar_y} L {x1-arrow} {bar_y} L {x1} {bar_y+bar_h/2} "
                     f"L {x1-arrow} {bar_y+bar_h} L {x0-arrow+6} {bar_y+bar_h} L {x0+6} {bar_y+bar_h/2} Z")
            s.path(d, fill=shades[i % len(shades)])
            cx = (x0 + x1) / 2 - 4
            s.text(cx, bar_y + 11, seg_w - 24, f"STEP {i+1}", size=17.0, weight="bold", color="#FFFFFF", align="center", font=FONT_MONO)

            # Alternating top (even: 0, 2, 4) and bottom (odd: 1, 3) description cards
            if i % 2 == 0:
                cw = 356.0
                card_x = max(36, min(1244 - cw, cx - cw / 2))
                s.rect(card_x, 146, cw, 192, rx=9, fill=self.pal.card_tint, stroke=self.pal.border, stroke_width=1.2)
                s.rect(card_x, 146, cw, 38, rx=9, fill=self.pal.tint_2)
                s.rect(card_x, 174, cw, 10, fill=self.pal.tint_2)
                s.text(card_x + cw / 2, 155, cw - 20, st_title, size=17.0, weight="bold", color=self.pal.primary, align="center")
                s.text(card_x + 18, 200, cw - 36, st_desc, size=16.5, color=self.pal.ink, leading=1.42)
                s.line(cx, 338, cx, bar_y, stroke=self.pal.primary, stroke_width=1.6, dash=(4, 3))
            else:
                cw = 420.0
                card_x = max(36, min(1244 - cw, cx - cw / 2))
                s.line(cx, bar_y + bar_h, cx, 456, stroke=self.pal.primary, stroke_width=1.6, dash=(4, 3))
                s.rect(card_x, 456, cw, 200, rx=9, fill=self.pal.card_tint, stroke=self.pal.border, stroke_width=1.2)
                s.rect(card_x, 456, cw, 38, rx=9, fill=self.pal.tint_2)
                s.rect(card_x, 484, cw, 10, fill=self.pal.tint_2)
                s.text(card_x + cw / 2, 465, cw - 20, st_title, size=17.0, weight="bold", color=self.pal.primary, align="center")
                s.text(card_x + 18, 510, cw - 36, st_desc, size=16.5, color=self.pal.ink, leading=1.42)
        return s

    def slide_formula_method(
        self, chap_idx: int, title: str, formula_title: str,
        formula_drawer: Callable[[LabSlide, float, float], None] | None,
        left_points: tuple[str, list[str]], right_points: tuple[str, list[str]],
        summary: tuple[str, str] | None, page_num: int, total_pages: int, notes: str = "",
    ) -> LabSlide:
        s = self.new_slide(title=f"p{page_num:02d}_formula", notes=notes)
        self.draw_chrome(s, chap_idx, title, page_num, total_pages)

        s.rect(36, 128, 1208, 168, rx=9, fill=self.pal.card_tint, stroke=self.pal.border, stroke_width=1.25)
        s.rect(36, 128, 1208, 38, rx=9, fill=self.pal.primary)
        s.rect(36, 156, 1208, 10, fill=self.pal.primary)
        s.text(56, 137, 900, formula_title, size=17.0, weight="bold", color="#FFFFFF")
        drawer = formula_drawer or self.draw_sample_fraction_formula
        drawer(s, 640, 232)

        bot_h = 272 if summary else 344
        for idx, (heading, bullets) in enumerate([left_points, right_points]):
            bx = 36 + idx * 618
            s.rect(bx, 314, 590, bot_h, rx=9, fill="#FFFFFF", stroke=self.pal.border, stroke_width=1.25)
            s.rect(bx, 314, 590, 40, rx=9, fill=self.pal.tint_2)
            s.rect(bx, 344, 590, 10, fill=self.pal.tint_2)
            s.text(bx + 20, 323, 550, heading, size=17.5, weight="bold", color=self.pal.primary)
            self.draw_bullets(s, bx + 22, 372, 546, bullets, size=17.5, gap=14)

        if summary:
            self.draw_bottom_summary_bar(s, 36, 608, 1208, 58, summary[0], summary[1])
        return s

    def slide_results_evidence(
        self, chap_idx: int, title: str, figure_path: str | Path | None, figure_caption: str,
        left_metrics: tuple[str, list[tuple[str, str]]], right_metrics: tuple[str, list[str]],
        takeaway: str, page_num: int, total_pages: int, notes: str = "",
    ) -> LabSlide:
        """Signature left 68% figure + right dedicated dark-header '研究结果' column."""
        s = self.new_slide(title=f"p{page_num:02d}_res", notes=notes)
        self.draw_chrome(s, chap_idx, title, page_num, total_pages)

        self.draw_figure_frame(s, 36, 128, 818, 456, figure_path, caption=figure_caption)

        # Right vertical summary column with solid dark header
        rx = 876
        rw = 368
        s.rect(rx, 128, rw, 456, rx=9, fill=self.pal.card_tint, stroke=self.pal.border, stroke_width=1.25)
        s.rect(rx, 128, rw, 44, rx=9, fill=self.pal.primary)
        s.rect(rx, 162, rw, 10, fill=self.pal.primary)
        s.text(rx + rw / 2, 138, rw - 20, "研究结果与核心指标", size=17.5, weight="bold", color="#FFFFFF", align="center")

        for idx, (val, lbl) in enumerate(left_metrics[1][:2]):
            my = 188 + idx * 72
            s.rect(rx + 18, my, rw - 36, 58, rx=8, fill="#FFFFFF", stroke=self.pal.border, stroke_width=1.0)
            s.text(rx + 32, my + 11, 120, val, size=23, weight="bold", color=self.pal.primary, font=FONT_MONO)
            s.text(rx + 158, my + 16, 180, lbl, size=15.5, color=self.pal.ink)

        s.rule(rx + 18, 344, rx + rw - 18, 344, stroke=self.pal.hairline, width=1.1)
        self.draw_bullets(s, rx + 20, 362, rw - 40, right_metrics[1], size=16.8, gap=13)

        self.draw_bottom_summary_bar(s, 36, 604, 1208, 60, "结果小结", takeaway)
        return s

    def slide_innovations(
        self, chap_idx: int, title: str, innovations: list[tuple[str, str]],
        figure_path: str | Path | None, figure_caption: str, significance: str,
        page_num: int, total_pages: int, notes: str = "",
    ) -> LabSlide:
        """Signature 3-row horizontal feasibility/innovation strips with right tag pills."""
        s = self.new_slide(title=f"p{page_num:02d}_innov", notes=notes)
        self.draw_chrome(s, chap_idx, title, page_num, total_pages)

        items = innovations[:3]
        row_h = 136.0
        gap = 18.0
        for i, (heading, body) in enumerate(items):
            ry = 134 + i * (row_h + gap)
            s.rect(36, ry, 1208, row_h, rx=10, fill=self.pal.card_tint, stroke=self.pal.border, stroke_width=1.2)
            s.rect(36, ry, 12, row_h, rx=4, fill=self.pal.primary)
            s.text(72, ry + 18, 860, heading, size=19.5, weight="bold", color=self.pal.primary)
            s.text(72, ry + 56, 920, body, size=17.5, color=self.pal.ink, leading=1.45)
            # Right outlined badge
            s.rect(1038, ry + 44, 178, 46, rx=23, fill="#FFFFFF", stroke=self.pal.primary, stroke_width=1.5)
            s.text(1127, ry + 56, 166, f"核心亮点 0{i+1}", size=16.0, weight="bold", color=self.pal.primary, align="center")

        self.draw_bottom_summary_bar(s, 36, 604, 1208, 60, "学术意义", significance)
        return s

    def slide_closing(self, message: str = "敬请各位老师批评指正", subtitle: str = "", presenter: str = "", date: str = "", notes: str = "") -> LabSlide:
        s = self.new_slide(title="closing", notes=notes, bg="#FFFFFF")
        bgrad = s.linear_gradient([(0, self.pal.primary_dk), (1, self.pal.primary)], angle=0)
        s.rect(0, 0, 1280, 118, fill=bgrad)
        self.draw_brand(s, 64, 34, scale=1.05, on_dark=True)

        s.rect(180, 210, 920, 248, rx=14, fill=self.pal.card_tint, stroke=self.pal.border, stroke_width=1.4)
        s.rect(180, 210, 920, 10, rx=4, fill=self.pal.primary)
        s.text(640, 276, 860, message, size=42.0, weight="bold", color=self.pal.primary, align="center")
        if subtitle:
            s.text(640, 362, 840, subtitle, size=19.5, color=self.pal.muted, align="center")
        meta = "  |  ".join(x for x in [f"汇报人：{presenter}" if presenter else "", date] if x)
        if meta:
            s.text(640, 512, 760, meta, size=18.5, weight="bold", color=self.pal.ink, align="center")
        s.rect(0, 706, 1280, 14, fill=self.pal.primary)
        return s
