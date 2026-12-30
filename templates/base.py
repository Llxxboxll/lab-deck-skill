"""
Shared base class and universal academic drawing primitives for all 4 lab-deck templates.

Guarantees:
  - 100% monochrome dynamic Palette binding (zero hardcoded blue/green/orange colors)
  - Consistent readable typography floor (17-18.5px card body, >=14.5px captions)
  - True vertical fraction formula helper, clean paper figure frame, plain academic summary bar
  - Unified 8-layout API across all 4 templates so switching templates takes 1 parameter
"""
from __future__ import annotations

from pathlib import Path
from typing import Callable

from engine import LabDeck, LabSlide
from themes import MonochromePalette, UniversityProfile

FONT_CN = "Arial, Microsoft YaHei"
FONT_NAME = "Arial, KaiTi"
FONT_MONO = "Consolas"
FONT_MATH = "Cambria"


class BaseAcademicTemplate:
    """Base class inherited by all 4 lab-deck academic templates."""

    template_id: str = "base"
    display_name: str = "Base Academic Template"
    use_tinted_bg: bool = False  # Pure white for tpl_01/tpl_02, soft tinted bg for tpl_03/tpl_04

    def __init__(self, university: UniversityProfile, sections: list[str] | None = None):
        self.uni = university
        self.pal: MonochromePalette = university.palette
        self.sections: list[str] = sections or [
            "研究背景", "文献综述", "研究方法", "实验结果", "创新点", "结论展望"
        ]

    @property
    def canvas_bg(self) -> str:
        return self.pal.bg if self.use_tinted_bg else self.pal.white

    def new_slide(self, title: str = "", notes: str = "", bg: str | None = None) -> LabSlide:
        return LabSlide(
            width=1280,
            height=720,
            bg=bg or self.canvas_bg,
            font=FONT_CN,
            title=title,
            notes=notes,
        )

    def draw_brand(self, s: LabSlide, x: float, y: float, scale: float = 1.0, on_dark: bool = False) -> None:
        """Draw official university emblem + bilingual university name."""
        sz = round(38 * scale)
        if not on_dark:
            s.photo(x, y, sz, sz, self.uni.emblem_path, fit="contain")
        else:
            # Crisp white circular badge backing so monochrome emblem pops cleanly on dark banners
            s.circle(x + sz / 2, y + sz / 2, sz / 2 + 2, fill="#FFFFFF")
            s.photo(x + 2, y + 2, sz - 4, sz - 4, self.uni.emblem_path, fit="contain")

        tx = x + sz + round(9 * scale)
        zh_color = "#FFFFFF" if on_dark else self.pal.primary
        en_color = self.pal.tint if on_dark else self.pal.muted
        zh_size = round(20.5 * scale) if len(self.uni.name_zh) <= 6 else round(17.5 * scale)
        s.text(tx, y + round(1 * scale), round(205 * scale), self.uni.name_zh,
               size=zh_size, weight="bold", color=zh_color, font=FONT_NAME)
        en_text = self.uni.name_en if len(self.uni.name_en) <= 32 else self.uni.name_en[:30] + "…"
        s.text(tx, y + round(25 * scale), round(210 * scale), en_text,
               size=round(7.8 * scale), weight="bold", color=en_color, font=FONT_MONO)

    def draw_gradient_bar(
        self, s: LabSlide, x: float, y: float, w: float, h: float, label: str,
        rx: float = 6, font_size: float = 17.5, pad_x: float = 16,
    ) -> None:
        """Signature 4-stop horizontal deep-primary -> pale-tint gradient header bar."""
        hgrad = s.linear_gradient(self.pal.gradient_bar_stops(), angle=0)
        if rx > 0:
            s.rect(x, y, w, h, rx=rx, fill=hgrad)
            s.rect(x, y + h - rx, w, rx, fill=hgrad)
        else:
            s.rect(x, y, w, h, rx=0, fill=hgrad)
        s.text(x + pad_x, y + (h - font_size * 1.25) / 2, w - pad_x * 2, label,
               size=font_size, weight="bold", color="#FFFFFF")

    def draw_solid_cap_box(
        self, s: LabSlide, x: float, y: float, w: float, h: float, label: str,
        cap_w: float | None = None, cap_h: float = 34, fill: str | None = None,
        font_size: float = 16.2, centered_cap: bool = True,
    ) -> None:
        """Clean rounded card with a centered or full-width solid primary header cap (auto-fits 1 line)."""
        s.rect(x, y, w, h, rx=9, fill=fill or self.pal.card_tint, stroke=self.pal.border, stroke_width=1.25)
        max_cw = w - 28
        # Estimate single-line pixel width (CJK ~ 1.02em, ASCII ~ 0.56em)
        est_w = sum(font_size * (1.02 if ord(ch) > 127 else 0.56) for ch in label)
        fs = font_size
        if est_w + 34 > max_cw:
            fs = max(13.8, font_size * ((max_cw - 34) / max(est_w, 1.0)))
            est_w = sum(fs * (1.02 if ord(ch) > 127 else 0.56) for ch in label)
        cw = min(max_cw, max(cap_w or 150, est_w + 38))
        cx = x + (w - cw) / 2 if centered_cap else x + 16
        cy = y + 10
        s.rect(cx, cy, cw, cap_h, rx=cap_h / 2 if centered_cap else 6, fill=self.pal.primary)
        s.text(cx + cw / 2, cy + (cap_h - fs * 1.24) / 2, cw - 12, label,
               size=fs, weight="bold", color="#FFFFFF", align="center")

    def draw_dashed_box(self, s: LabSlide, x: float, y: float, w: float, h: float, fill: str | None = None, rx: float = 9) -> None:
        s.rect(x, y, w, h, rx=rx, fill=fill or self.pal.card_tint, stroke=self.pal.dash, stroke_width=1.4, dash=(5, 3))

    def draw_bullets(
        self, s: LabSlide, x: float, y: float, w: float, items: list[str],
        size: float = 17.0, gap: float = 12.0, leading: float = 1.42, bullet_char: str = "▪",
    ) -> None:
        """Render clean, airy academic bullet lines with primary square bullets."""
        cur_y = y
        for item in items:
            s.text(x, cur_y, 18, bullet_char, size=size - 1.5, weight="bold", color=self.pal.primary)
            s.text(x + 20, cur_y, w - 20, item, size=size, color=self.pal.ink, leading=leading)
            # Estimate rendered lines to compute vertical advance
            approx_chars_per_line = max(12, int((w - 20) / (size * 0.98)))
            n_lines = max(1, (len(item) + approx_chars_per_line - 1) // approx_chars_per_line)
            cur_y += n_lines * size * leading + gap

    def draw_bottom_summary_bar(
        self, s: LabSlide, x: float, y: float, w: float, h: float, tag: str, text: str,
        ribbon: bool = False, text_size: float = 16.8,
    ) -> None:
        """Plain academic summary bar (only plain labels: 结果小结/研究目标/学术意义/方法小结)."""
        tag_w = 132 if ribbon else 104
        s.rect(x + tag_w - 8, y + 2, w - tag_w + 8, h - 4, rx=6,
               fill=self.pal.tint, stroke=self.pal.border, stroke_width=1.0)
        if ribbon:
            pts = f"M {x} {y} L {x+tag_w-16} {y} L {x+tag_w} {y+h/2} L {x+tag_w-16} {y+h} L {x} {y+h} Z"
            s.path(pts, fill=self.pal.primary)
            s.text(x + (tag_w - 14) / 2, y + h / 2 - 11, tag_w - 20, tag,
                   size=16.5, weight="bold", color="#FFFFFF", align="center")
        else:
            s.rect(x, y, tag_w, h, rx=6, fill=self.pal.primary)
            s.text(x + tag_w / 2, y + h / 2 - 11, tag_w - 10, tag,
                   size=16.5, weight="bold", color="#FFFFFF", align="center")
        avail_w = w - tag_w - 30
        est_w = sum(text_size * (1.02 if ord(ch) > 127 else 0.56) for ch in text)
        n_lines = 2 if (est_w > avail_w or "\n" in text) else 1
        text_y = y + (h - n_lines * text_size * 1.32) / 2
        s.text(x + tag_w + 18, text_y, avail_w, text,
               size=text_size, weight="bold", color=self.pal.ink, leading=1.32)

    def draw_sample_fraction_formula(self, s: LabSlide, cx: float, cy: float, scale: float = 1.0) -> None:
        """Reusable publication-grade true vertical fraction renderer (e.g. RRF / weighted score)."""
        c = self.pal.primary
        fs_big = round(25 * scale)
        fs_sub = round(13.5 * scale)
        fs_frac = round(21 * scale)
        fw = round(114 * scale)

        x0 = cx - round(205 * scale)
        s.text(x0, cy - round(14 * scale), round(140 * scale), spans=[
            ("S", {"font": FONT_MATH, "italic": True, "size": fs_big, "fill": c, "weight": "bold"}),
            ("fuse", {"font": FONT_CN, "size": fs_sub, "sub": True, "fill": c, "weight": "bold"}),
            ("(", {"font": FONT_MATH, "size": fs_big, "fill": c}),
            ("i", {"font": FONT_MATH, "italic": True, "size": fs_big, "fill": c}),
            (") =", {"font": FONT_MATH, "size": fs_big, "fill": c}),
        ])
        f1x = cx - round(34 * scale)
        s.text(f1x, cy - round(34 * scale), fw, "λ", font=FONT_MATH, italic=True,
               size=fs_frac, weight="bold", color=c, align="center")
        s.line(f1x - fw / 2, cy - round(2 * scale), f1x + fw / 2, cy - round(2 * scale),
               stroke=c, stroke_width=2.0 * scale)
        s.text(f1x, cy + round(5 * scale), fw + 20, align="center", spans=[
            ("k + ", {"font": FONT_MATH, "size": fs_frac, "fill": c}),
            ("r", {"font": FONT_MATH, "italic": True, "size": fs_frac, "fill": c, "weight": "bold"}),
            ("1", {"font": FONT_MATH, "size": fs_sub, "sub": True, "fill": c, "weight": "bold"}),
            ("(", {"font": FONT_MATH, "size": fs_frac, "fill": c}),
            ("i", {"font": FONT_MATH, "italic": True, "size": fs_frac, "fill": c}),
            (")", {"font": FONT_MATH, "size": fs_frac, "fill": c}),
        ])
        px = cx + round(42 * scale)
        s.text(px, cy - round(15 * scale), 30, "+", font=FONT_MATH, size=fs_big, weight="bold", color=c, align="center")

        f2x = cx + round(120 * scale)
        s.text(f2x, cy - round(34 * scale), fw, "1 − λ", font=FONT_MATH, italic=True,
               size=fs_frac, weight="bold", color=c, align="center")
        s.line(f2x - fw / 2, cy - round(2 * scale), f2x + fw / 2, cy - round(2 * scale),
               stroke=c, stroke_width=2.0 * scale)
        s.text(f2x, cy + round(5 * scale), fw + 20, align="center", spans=[
            ("k + ", {"font": FONT_MATH, "size": fs_frac, "fill": c}),
            ("r", {"font": FONT_MATH, "italic": True, "size": fs_frac, "fill": c, "weight": "bold"}),
            ("2", {"font": FONT_MATH, "size": fs_sub, "sub": True, "fill": c, "weight": "bold"}),
            ("(", {"font": FONT_MATH, "size": fs_frac, "fill": c}),
            ("i", {"font": FONT_MATH, "italic": True, "size": fs_frac, "fill": c}),
            (")", {"font": FONT_MATH, "size": fs_frac, "fill": c}),
        ])

    def draw_figure_frame(
        self, s: LabSlide, x: float, y: float, w: float, h: float,
        figure_path: str | Path | None, caption: str = "",
    ) -> None:
        """Lossless white figure frame with subtle border and crisp caption."""
        s.rect(x, y, w, h, rx=8, fill="#FFFFFF", stroke=self.pal.border, stroke_width=1.2)
        cap_h = 30 if caption else 8
        if figure_path and Path(figure_path).exists():
            s.photo(x + 10, y + 10, w - 20, h - cap_h - 14, figure_path, fit="contain")
        else:
            # Clean academic placeholder diagram (pure monochrome)
            s.rect(x + 18, y + 18, w - 36, h - cap_h - 28, rx=6, fill=self.pal.card_tint,
                   stroke=self.pal.dash, stroke_width=1.2, dash=(5, 3))
            s.text(x + w / 2, y + (h - cap_h) / 2 - 12, w - 60, "【此处无损嵌入论文原图 / 实验可视化图】",
                   size=16, weight="bold", color=self.pal.muted, align="center")
        if caption:
            cap_fs = 13.5 if len(caption) > 32 else 14.5
            s.text(x + w / 2, y + h - 25, w - 16, caption, size=cap_fs, color=self.pal.muted, align="center")

    def draw_academic_table(
        self,
        s: LabSlide,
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
        style: str = "tinted-header",
        font_size: float = 15.8,
        header_size: float = 16.5,
        row_dividers: bool = True,
    ) -> None:
        """Draw a strictly monochrome academic three-line table bound to the current university Palette."""
        s.table(
            x, y, w, h, headers, rows,
            col_widths=col_widths,
            col_aligns=col_aligns,
            highlight_rows=highlight_rows,
            style=style,
            primary_color=self.pal.primary,
            header_bg=self.pal.tint,
            highlight_bg=self.pal.tint,
            row_bg="#FFFFFF",
            hairline_color=self.pal.hairline,
            ink_color=self.pal.ink,
            font_size=font_size,
            header_size=header_size,
            row_dividers=row_dividers,
            font=FONT_CN,
        )

    def slide_table_comparison(
        self,
        chap_idx: int,
        title: str,
        table_title: str,
        headers: list[str],
        rows: list[list[str]],
        *,
        col_widths: list[float] | None = None,
        col_aligns: list[str] | None = None,
        highlight_rows: list[int] | None = None,
        table_style: str = "tinted-header",
        side_notes: tuple[str, list[str]] | None = None,
        takeaway: str | None = None,
        page_num: int = 1,
        total_pages: int = 1,
        notes: str = "",
    ) -> LabSlide:
        """
        Universal academic comparison / ablation table slide inherited by all 4 templates:
          - Full-width mode (side_notes=None): crisp wide three-line table inside clean white card
          - Split mode (side_notes=(heading, bullets)): left 68% three-line table + right 29% findings card
          - Optional bottom plain academic '结果小结' bar
        """
        s = self.new_slide(title=f"p{page_num:02d}_table", notes=notes)
        self.draw_chrome(s, chap_idx, title, page_num, total_pages)

        top_y = 122.0 if self.template_id in ("pill-nav", "top-banner", "step-ribbon") else 94.0
        bot_limit = 592.0 if takeaway else 666.0
        card_h = bot_limit - top_y

        if side_notes:
            tbl_card_w = 816.0
            side_x = 36 + tbl_card_w + 24
            side_w = 1208 - tbl_card_w - 24
        else:
            tbl_card_w = 1208.0
            side_x, side_w = 0.0, 0.0

        # Outer clean card for table
        s.rect(36, top_y, tbl_card_w, card_h, rx=9, fill="#FFFFFF", stroke=self.pal.border, stroke_width=1.25)
        if self.template_id == "classic-wave":
            self.draw_gradient_bar(s, 37, top_y + 1, tbl_card_w - 2, 40, table_title, rx=7, font_size=17.2)
        else:
            s.rect(36, top_y, tbl_card_w, 40, rx=9, fill=self.pal.tint_2)
            s.rect(36, top_y + 30, tbl_card_w, 10, fill=self.pal.tint_2)
            s.rect(52, top_y + 11, 6, 18, rx=2, fill=self.pal.primary)
            s.text(68, top_y + 9, tbl_card_w - 86, table_title, size=17.2, weight="bold", color=self.pal.primary)

        self.draw_academic_table(
            s, 54, top_y + 56, tbl_card_w - 36, card_h - 74, headers, rows,
            col_widths=col_widths, col_aligns=col_aligns, highlight_rows=highlight_rows,
            style=table_style,
        )

        if side_notes:
            sh, sbullets = side_notes
            s.rect(side_x, top_y, side_w, card_h, rx=9, fill=self.pal.card_tint, stroke=self.pal.border, stroke_width=1.25)
            if self.template_id == "classic-wave":
                self.draw_gradient_bar(s, side_x + 1, top_y + 1, side_w - 2, 40, sh, rx=7, font_size=17.0)
            else:
                s.rect(side_x, top_y, side_w, 40, rx=9, fill=self.pal.primary)
                s.rect(side_x, top_y + 30, side_w, 10, fill=self.pal.primary)
                s.text(side_x + side_w / 2, top_y + 10, side_w - 20, sh, size=17.0, weight="bold", color="#FFFFFF", align="center")
            self.draw_bullets(s, side_x + 20, top_y + 58, side_w - 40, sbullets, size=16.8, gap=14)

        if takeaway:
            self.draw_bottom_summary_bar(s, 36, bot_limit + 14, 1208, 58, "结果小结", takeaway)
        return s

    # ------------------------------------------------------------------
    # Abstract / Default Hooks overridden by each of the 4 templates
    # ------------------------------------------------------------------
    def draw_chrome(self, s: LabSlide, chap_idx: int, title: str, page_num: int, total_pages: int) -> None:
        raise NotImplementedError

    def slide_cover(self, title: str, subtitle: str, presenter: str, date: str, affiliation: str = "", notes: str = "") -> LabSlide:
        raise NotImplementedError

    def slide_toc(self, sections: list[str] | None = None, notes: str = "") -> LabSlide:
        raise NotImplementedError

    def slide_background(
        self, chap_idx: int, title: str, top_boxes: list[tuple[str, str]],
        bottom_cards: list[tuple[str, list[str]]], page_num: int, total_pages: int, notes: str = "",
    ) -> LabSlide:
        raise NotImplementedError

    def slide_method_pipeline(
        self, chap_idx: int, title: str, steps: list[tuple[str, str]],
        bottom_left: tuple[str, str], bottom_right: tuple[str, str],
        page_num: int, total_pages: int, notes: str = "",
    ) -> LabSlide:
        raise NotImplementedError

    def slide_formula_method(
        self, chap_idx: int, title: str, formula_title: str,
        formula_drawer: Callable[[LabSlide, float, float], None] | None,
        left_points: tuple[str, list[str]], right_points: tuple[str, list[str]],
        summary: tuple[str, str] | None, page_num: int, total_pages: int, notes: str = "",
    ) -> LabSlide:
        raise NotImplementedError

    def slide_results_evidence(
        self, chap_idx: int, title: str, figure_path: str | Path | None, figure_caption: str,
        left_metrics: tuple[str, list[tuple[str, str]]], right_metrics: tuple[str, list[str]],
        takeaway: str, page_num: int, total_pages: int, notes: str = "",
    ) -> LabSlide:
        raise NotImplementedError

    def slide_innovations(
        self, chap_idx: int, title: str, innovations: list[tuple[str, str]],
        figure_path: str | Path | None, figure_caption: str, significance: str,
        page_num: int, total_pages: int, notes: str = "",
    ) -> LabSlide:
        raise NotImplementedError

    def slide_closing(self, message: str = "敬请各位老师批评指正", subtitle: str = "", presenter: str = "", date: str = "", notes: str = "") -> LabSlide:
        raise NotImplementedError
