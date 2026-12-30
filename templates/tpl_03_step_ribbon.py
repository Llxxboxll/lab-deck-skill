"""
Template 3: `step-ribbon` (顶部 6 段胶囊顶栏 · 阶梯步骤与竖标学术答辩风)

Signature academic visual architecture:
  - Soft continuous tinted canvas (pal.bg)
  - Top-left emblem + wide rounded 6-segment capsule navigation track (active = solid primary)
  - Two-tier cover (top 66% full-bleed solid primary hero + bottom 34% light metadata strip)
  - Ascending 5-step staircase (第一步 -> 第五步), left vertical title pillar (研究方法),
    dual solid-cap comparison cards with soft bottom wave, full-width dark conclusion banner
"""
from __future__ import annotations

from pathlib import Path
from typing import Callable

from engine import LabSlide
from .base import BaseAcademicTemplate, FONT_CN, FONT_MONO, FONT_NAME


class StepRibbonTemplate(BaseAcademicTemplate):
    template_id = "step-ribbon"
    display_name = "顶部 6 段胶囊顶栏 · 阶梯步骤与竖标风"
    use_tinted_bg = True

    def draw_soft_bottom_wave(self, s: LabSlide) -> None:
        """Subtle symmetric sweeping footer wave seen in Template 3 (#22)."""
        s.path(
            "M 0 694 Q 320 676 640 698 Q 960 676 1280 694 L 1280 720 L 0 720 Z",
            fill=self.pal.primary, opacity=0.88,
        )

    def draw_chrome(self, s: LabSlide, chap_idx: int, title: str, page_num: int, total_pages: int) -> None:
        # Top-left circular emblem
        s.photo(36, 13, 44, 44, self.uni.emblem_path, fit="contain")

        # Full-width rounded capsule track (x=96..1244, y=16..54)
        s.rect(96, 16, 1148, 38, rx=19, fill=self.pal.tint, stroke=self.pal.border, stroke_width=1.1)
        secs = self.sections[:6]
        n = max(1, len(secs))
        seg_w = 1140.0 / n
        for i, sec in enumerate(secs):
            sx = 100 + i * seg_w
            active = (i == chap_idx)
            if active:
                s.rect(sx, 19, seg_w, 32, rx=16, fill=self.pal.primary)
            lbl = sec if len(sec) <= 7 else sec[:6] + "…"
            s.text(
                sx + seg_w / 2, 26, seg_w - 8, lbl,
                size=14.8, weight="bold" if active else "normal",
                color="#FFFFFF" if active else self.pal.muted, align="center",
            )

        # Crisp section title row
        s.rect(36, 74, 8, 26, rx=3, fill=self.pal.primary)
        s.text(54, 73, 980, title, size=22.0, weight="bold", color=self.pal.primary)
        s.text(1244, 78, 220, self.uni.name_zh, size=14.5, weight="bold", color=self.pal.muted, align="right", font=FONT_NAME)

        # Subtle bottom wave + page number
        self.draw_soft_bottom_wave(s)
        s.text(1244, 672, 80, f"{page_num:02d} / {total_pages:02d}",
               size=12.5, weight="bold", color=self.pal.muted, align="right", font=FONT_MONO)

    def slide_cover(self, title: str, subtitle: str, presenter: str, date: str, affiliation: str = "", notes: str = "") -> LabSlide:
        """Signature upper 66% full-bleed deep primary hero + lower 34% light metadata strip (#08)."""
        s = self.new_slide(title="cover", notes=notes, bg=self.pal.bg)
        hgrad = s.linear_gradient([(0, self.pal.primary_dk), (0.6, self.pal.primary), (1, self.pal.primary_mid)], angle=25)
        s.rect(0, 0, 1280, 476, fill=hgrad)

        # Subtle architectural accent stripes on hero
        s.rect(0, 468, 1280, 8, fill=self.pal.primary_lt)
        self.draw_brand(s, 72, 48, scale=1.18, on_dark=True)

        # Hero title
        s.text(72, 168, 1136, title, size=38.0, weight="bold", color="#FFFFFF", leading=1.34)
        s.rule(72, 304, 420, 304, stroke=self.pal.tint_2, width=2.2)
        if subtitle:
            s.text(72, 326, 1080, subtitle, size=20.5, color=self.pal.tint, leading=1.42)

        # Bottom 34% clean tinted metadata strip
        meta = [
            ("汇报人", presenter),
            ("所属单位", affiliation or self.uni.name_zh),
            ("汇报时间", date),
        ]
        for idx, (k, v) in enumerate(meta):
            mx = 72 + idx * 392
            s.rect(mx, 542, 360, 84, rx=10, fill="#FFFFFF", stroke=self.pal.border, stroke_width=1.2)
            s.rect(mx, 542, 8, 84, rx=3, fill=self.pal.primary)
            s.text(mx + 26, 554, 316, k, size=14.5, weight="bold", color=self.pal.muted)
            s.text(mx + 26, 582, 316, v, size=19.0, weight="bold", color=self.pal.primary)
        return s

    def slide_toc(self, sections: list[str] | None = None, notes: str = "") -> LabSlide:
        secs = sections or self.sections
        s = self.new_slide(title="toc", notes=notes, bg=self.pal.bg)
        # Left 36% full-height solid primary block (#08 top-right)
        vgrad = s.linear_gradient([(0, self.pal.primary_dk), (1, self.pal.primary)], angle=90)
        s.rect(0, 0, 456, 720, fill=vgrad)
        self.draw_brand(s, 54, 42, scale=1.0, on_dark=True)
        s.text(228, 286, 360, "目录", size=54, weight="bold", color="#FFFFFF", align="center")
        s.rule(138, 366, 318, 366, stroke=self.pal.tint_2, width=2.0)
        s.text(228, 384, 320, "CONTENTS", size=19, weight="bold", color=self.pal.tint, align="center", font=FONT_MONO)

        n = len(secs)
        start_y = 112 if n >= 6 else 148
        step = min(92, int(540 / max(1, n)))
        for i, sec in enumerate(secs):
            ry = start_y + i * step
            s.rect(520, ry, 692, 64, rx=10, fill="#FFFFFF", stroke=self.pal.border, stroke_width=1.15)
            s.rect(534, ry + 12, 54, 40, rx=8, fill=self.pal.primary)
            s.text(561, ry + 20, 48, f"{i+1:02d}", size=19, weight="bold", color="#FFFFFF", align="center", font=FONT_MONO)
            s.text(608, ry + 19, 580, sec, size=22.0, weight="bold", color=self.pal.ink)
        return s

    def slide_background(
        self, chap_idx: int, title: str, top_boxes: list[tuple[str, str]],
        bottom_cards: list[tuple[str, list[str]]], page_num: int, total_pages: int, notes: str = "",
    ) -> LabSlide:
        """Dual-column centered-cap comparison cards (#22) + upper context cards."""
        s = self.new_slide(title=f"p{page_num:02d}_bg", notes=notes)
        self.draw_chrome(s, chap_idx, title, page_num, total_pages)

        # Upper twin context boxes
        gap = 28
        tw = (1208 - gap) / 2
        for i, (heading, body) in enumerate(top_boxes[:2]):
            x = 36 + i * (tw + gap)
            s.rect(x, 118, tw, 154, rx=10, fill="#FFFFFF", stroke=self.pal.border, stroke_width=1.2)
            s.rect(x, 118, 8, 154, rx=3, fill=self.pal.primary)
            s.text(x + 24, 132, tw - 44, heading, size=18.0, weight="bold", color=self.pal.primary)
            s.text(x + 24, 168, tw - 44, body, size=17.2, color=self.pal.ink, leading=1.45)

        # Lower dual solid-cap comparison cards (#22 style)
        for i, (heading, bullets) in enumerate(bottom_cards[:2]):
            x = 36 + i * (tw + gap)
            s.rect(x, 294, tw, 360, rx=10, fill="#FFFFFF", stroke=self.pal.border, stroke_width=1.25)
            cap_w = 290
            cx = x + (tw - cap_w) / 2
            s.rect(cx, 294, cap_w, 40, rx=8, fill=self.pal.primary)
            s.text(x + tw / 2, 304, cap_w - 16, heading, size=17.8, weight="bold", color="#FFFFFF", align="center")
            self.draw_bullets(s, x + 26, 356, tw - 52, bullets, size=17.5, gap=14)
        return s

    def slide_method_pipeline(
        self, chap_idx: int, title: str, steps: list[tuple[str, str]],
        bottom_left: tuple[str, str], bottom_right: tuple[str, str],
        page_num: int, total_pages: int, notes: str = "",
    ) -> LabSlide:
        """Signature 5-step ascending staircase climbing bottom-left -> top-right (#08 & #24)."""
        s = self.new_slide(title=f"p{page_num:02d}_stair", notes=notes)
        self.draw_chrome(s, chap_idx, title, page_num, total_pages)

        st = steps[:5]
        n = len(st)
        shades = [self.pal.tint_2, self.pal.primary_lt, self.pal.primary_mid, self.pal.primary, self.pal.primary_dk]
        text_cols = [self.pal.primary, self.pal.primary_dk, "#FFFFFF", "#FFFFFF", "#FFFFFF"]
        step_w = 226.0
        step_h = 56.0
        base_x = 46.0
        dx = 236.0
        base_y = 446.0
        dy = 68.0

        for i, (st_title, st_desc) in enumerate(st):
            sx = base_x + i * dx
            sy = base_y - i * dy
            s.rect(sx, sy, step_w, step_h, rx=8, fill=shades[i % len(shades)], stroke=self.pal.border, stroke_width=0.8)
            s.text(sx + step_w / 2, sy + 15, step_w - 16, f"第{i+1}步 · {st_title[:6]}",
                   size=16.5, weight="bold", color=text_cols[i % len(text_cols)], align="center")
            # Place compact explanation card cleanly below each step (or above for step 1-2 if tight)
            desc_y = sy + step_h + 10
            desc_h = min(130, 646 - desc_y)
            if desc_h >= 78:
                s.rect(sx, desc_y, step_w, desc_h, rx=8, fill="#FFFFFF", stroke=self.pal.border, stroke_width=1.0)
                s.text(sx + 12, desc_y + 12, step_w - 24, st_desc, size=15.5, color=self.pal.ink, leading=1.38)
            else:
                # For lowest step 1, put description above it so it never hits the wave!
                s.rect(sx, sy - 134, step_w, 122, rx=8, fill="#FFFFFF", stroke=self.pal.border, stroke_width=1.0)
                s.text(sx + 12, sy - 122, step_w - 24, st_desc, size=15.5, color=self.pal.ink, leading=1.38)

        # Top-left summary box in the open triangle above steps 1-2
        s.rect(46, 124, 446, 146, rx=10, fill="#FFFFFF", stroke=self.pal.dash, stroke_width=1.3, dash=(5, 3))
        bl_w = min(400, max(148, len(bottom_left[0]) * 16.5 + 34))
        s.rect(62, 138, bl_w, 30, rx=15, fill=self.pal.primary)
        s.text(62 + bl_w / 2, 144, bl_w - 14, bottom_left[0], size=15.5, weight="bold", color="#FFFFFF", align="center")
        s.text(64, 182, 412, bottom_left[1], size=16.8, color=self.pal.ink, leading=1.42)
        return s

    def slide_formula_method(
        self, chap_idx: int, title: str, formula_title: str,
        formula_drawer: Callable[[LabSlide, float, float], None] | None,
        left_points: tuple[str, list[str]], right_points: tuple[str, list[str]],
        summary: tuple[str, str] | None, page_num: int, total_pages: int, notes: str = "",
    ) -> LabSlide:
        """Signature left vertical primary title pillar (#21) + right formula & dual breakdown."""
        s = self.new_slide(title=f"p{page_num:02d}_formula", notes=notes)
        self.draw_chrome(s, chap_idx, title, page_num, total_pages)

        # Left vertical title pillar (x=36..136, y=120..654)
        vgrad = s.linear_gradient([(0, self.pal.primary_dk), (1, self.pal.primary)], angle=90)
        s.rect(36, 120, 100, 534, rx=10, fill=vgrad)
        pillar_chars = list("核心方法")
        for idx, ch in enumerate(pillar_chars):
            s.text(86, 232 + idx * 72, 80, ch, size=34, weight="bold", color="#FFFFFF", align="center")

        # Right area: x=158..1244 (w=1086)
        s.rect(158, 120, 1086, 168, rx=10, fill="#FFFFFF", stroke=self.pal.border, stroke_width=1.25)
        s.rect(176, 134, 260, 32, rx=6, fill=self.pal.primary)
        s.text(306, 141, 244, formula_title, size=16.0, weight="bold", color="#FFFFFF", align="center")
        drawer = formula_drawer or self.draw_sample_fraction_formula
        drawer(s, 700, 226)

        bot_h = 266 if summary else 344
        for idx, (heading, bullets) in enumerate([left_points, right_points]):
            bx = 158 + idx * 555
            s.rect(bx, 308, 531, bot_h, rx=10, fill="#FFFFFF", stroke=self.pal.border, stroke_width=1.2)
            s.rect(bx, 308, 531, 40, rx=10, fill=self.pal.tint_2)
            s.rect(bx, 338, 531, 10, fill=self.pal.tint_2)
            s.text(bx + 20, 317, 490, heading, size=17.5, weight="bold", color=self.pal.primary)
            self.draw_bullets(s, bx + 20, 366, 490, bullets, size=17.0, gap=13)

        if summary:
            # Signature full-width deep primary conclusion strip (#25)
            s.rect(158, 594, 1086, 60, rx=8, fill=self.pal.primary)
            s.text(701, 612, 1040, f"{summary[0]}：{summary[1]}",
                   size=17.2, weight="bold", color="#FFFFFF", align="center")
        return s

    def slide_results_evidence(
        self, chap_idx: int, title: str, figure_path: str | Path | None, figure_caption: str,
        left_metrics: tuple[str, list[tuple[str, str]]], right_metrics: tuple[str, list[str]],
        takeaway: str, page_num: int, total_pages: int, notes: str = "",
    ) -> LabSlide:
        s = self.new_slide(title=f"p{page_num:02d}_res", notes=notes)
        self.draw_chrome(s, chap_idx, title, page_num, total_pages)

        # Left KPI stack + center/right wide figure + full-width dark takeaway banner
        s.rect(36, 120, 336, 456, rx=10, fill="#FFFFFF", stroke=self.pal.border, stroke_width=1.25)
        s.rect(36, 120, 336, 42, rx=10, fill=self.pal.primary)
        s.rect(36, 152, 336, 10, fill=self.pal.primary)
        s.text(204, 130, 310, left_metrics[0], size=17.2, weight="bold", color="#FFFFFF", align="center")
        for idx, (val, lbl) in enumerate(left_metrics[1][:2]):
            my = 180 + idx * 74
            s.rect(54, my, 300, 60, rx=8, fill=self.pal.card_tint, stroke=self.pal.hairline, stroke_width=1.0)
            s.text(68, my + 12, 118, val, size=23, weight="bold", color=self.pal.primary, font=FONT_MONO)
            s.text(192, my + 17, 152, lbl, size=15.5, color=self.pal.ink)
        s.rule(54, 340, 354, 340, stroke=self.pal.hairline, width=1.1)
        self.draw_bullets(s, 54, 358, 300, right_metrics[1], size=16.5, gap=12)

        self.draw_figure_frame(s, 394, 120, 850, 456, figure_path, caption=figure_caption)

        # Signature dark primary conclusion banner (#25)
        s.rect(36, 594, 1208, 60, rx=8, fill=self.pal.primary)
        s.text(640, 612, 1160, f"结果小结：{takeaway}", size=17.5, weight="bold", color="#FFFFFF", align="center")
        return s

    def slide_innovations(
        self, chap_idx: int, title: str, innovations: list[tuple[str, str]],
        figure_path: str | Path | None, figure_caption: str, significance: str,
        page_num: int, total_pages: int, notes: str = "",
    ) -> LabSlide:
        """Signature 3-card value row + full-width dark conclusion banner (#25 top)."""
        s = self.new_slide(title=f"p{page_num:02d}_innov", notes=notes)
        self.draw_chrome(s, chap_idx, title, page_num, total_pages)

        items = innovations[:3]
        gap = 26
        cw = (1208 - gap * (len(items) - 1)) / len(items)
        for i, (heading, body) in enumerate(items):
            x = 36 + i * (cw + gap)
            s.rect(x, 134, cw, 424, rx=10, fill="#FFFFFF", stroke=self.pal.border, stroke_width=1.25)
            # Centered top solid badge (auto-fits 1 crisp line)
            fs = 15.2 if len(heading) > 13 else 17.0
            s.rect(x + 20, 156, cw - 40, 40, rx=20, fill=self.pal.primary)
            s.text(x + cw / 2, 166 + (17.0 - fs) * 0.5, cw - 52, heading, size=fs, weight="bold", color="#FFFFFF", align="center")
            s.rule(x + 28, 214, x + cw - 28, 214, stroke=self.pal.hairline, width=1.1)
            s.text(x + 26, 236, cw - 52, body, size=18.0, color=self.pal.ink, leading=1.52)

        s.rect(36, 586, 1208, 66, rx=8, fill=self.pal.primary)
        s.text(640, 607, 1160, significance, size=18.5, weight="bold", color="#FFFFFF", align="center")
        return s

    def slide_closing(self, message: str = "敬请各位老师批评指正", subtitle: str = "", presenter: str = "", date: str = "", notes: str = "") -> LabSlide:
        s = self.new_slide(title="closing", notes=notes, bg=self.pal.bg)
        hgrad = s.linear_gradient([(0, self.pal.primary_dk), (0.6, self.pal.primary), (1, self.pal.primary_mid)], angle=25)
        s.rect(0, 0, 1280, 440, fill=hgrad)
        s.rect(0, 434, 1280, 6, fill=self.pal.primary_lt)
        self.draw_brand(s, 520, 66, scale=1.18, on_dark=True)
        s.text(640, 210, 1080, message, size=46.0, weight="bold", color="#FFFFFF", align="center")
        if subtitle:
            s.text(640, 294, 960, subtitle, size=20.0, color=self.pal.tint, align="center")
        meta = "  |  ".join(x for x in [f"汇报人：{presenter}" if presenter else "", date] if x)
        if meta:
            s.rect(340, 526, 600, 64, rx=10, fill="#FFFFFF", stroke=self.pal.border, stroke_width=1.2)
            s.text(640, 546, 560, meta, size=19.0, weight="bold", color=self.pal.primary, align="center")
        return s
