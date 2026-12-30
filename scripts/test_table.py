#!/usr/bin/env python3
"""
Test & showcase native editable academic three-line tables across 3 university monochrome themes
using generic fictional academic benchmark data (zero personal or real-paper data).
"""
from __future__ import annotations

import sys
from pathlib import Path
from PIL import Image
from pptx import Presentation

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from engine import LabDeck
from fast_lint import lint_svg
from preview_svg import render_svgs
from templates import create_template


def main() -> int:
    out_dir = ROOT / "samples" / "table_test"
    svg_dir = out_dir / "svg_output"
    png_dir = out_dir / "png_preview"
    svg_dir.mkdir(parents=True, exist_ok=True)

    sections = ["研究背景", "技术路线", "核心方法", "实验结果", "创新贡献", "总结展望"]
    all_svgs: list[Path] = []

    # Case 1: PKU Red + classic-wave + full-width comparison table
    tpl1, prof1 = create_template("classic-wave", "北京大学", sections=sections)
    d1 = LabDeck()
    d1.add_slide(tpl1.slide_table_comparison(
        chap_idx=3,
        title="多变量时序基准上的主结果对比（SOTA 对比示例）",
        table_title="表 1：不同方法在两个公开基准上的准确率与校准误差对比",
        headers=["方法名称", "模型规模", "Benchmark-A", "Benchmark-B", "校准误差 ECE", "单次延迟"],
        rows=[
            ["Baseline-A（单模态基线）", "轻量", "78.3%", "74.6%", "0.084", "1.8 ms"],
            ["Baseline-B（特征拼接）", "中等", "81.9%", "78.2%", "0.069", "2.9 ms"],
            ["Baseline-C（注意力融合）", "较大", "84.1%", "80.5%", "0.058", "4.6 ms"],
            ["Ours（双路秩融合校准）", "轻量", "87.4%", "85.1%", "0.034", "2.4 ms"],
        ],
        col_widths=[2.1, 0.9, 1.1, 1.1, 1.1, 0.95],
        highlight_rows=[3],
        table_style="tinted-header",
        takeaway="本文方法在两项基准上均取得最高准确率，同时将期望校准误差降低至 0.034 并保持毫秒级延迟。",
        page_num=6, total_pages=12,
        notes="展示红白单色三线表与最优行高亮效果。",
    ))
    s1 = d1.export_svgs(svg_dir / "pku_red")[0]
    p1 = d1.export_pptx(out_dir / "table_pku_red.pptx")

    # Case 2: Tsinghua Purple + pill-nav + split ablation table
    tpl2, prof2 = create_template("pill-nav", "清华大学", sections=sections)
    d2 = LabDeck()
    d2.add_slide(tpl2.slide_table_comparison(
        chap_idx=3,
        title="消融实验：各子模块对精度与校准误差的独立贡献",
        table_title="表 2：核心模块消融实验对比（Benchmark-A，H=96）",
        headers=["模型配置", "尺度解耦", "秩次融合", "准确率", "校准误差"],
        rows=[
            ["M0（基础骨干）", "—", "—", "78.3%", "0.084"],
            ["M1（仅尺度解耦）", "✓", "—", "82.7%", "0.061"],
            ["M2（仅秩次融合）", "—", "✓", "84.0%", "0.052"],
            ["M3（完整方案）", "✓", "✓", "87.4%", "0.034"],
        ],
        col_widths=[1.7, 1.0, 1.0, 1.0, 1.0],
        highlight_rows=[3],
        table_style="tinted-header",
        side_notes=("消融关键发现", [
            "加入跨尺度解耦模块后准确率提升 4.4%，有效过滤高频噪声干扰。",
            "引入双路秩次融合进一步降低校准误差，增强跨分布稳健性。",
            "两模块组合呈现互补增益，综合指标达到最优。",
        ]),
        takeaway="尺度解耦与秩次融合均贡献独立正向收益，组合方案实现精度与可靠度双优。",
        page_num=7, total_pages=12,
        notes="展示左表右要点消融版式与紫白单色主题。",
    ))
    s2 = d2.export_svgs(svg_dir / "thu_purple")[0]
    p2 = d2.export_pptx(out_dir / "table_thu_purple.pptx")

    # Case 3: Zhejiang University Blue + top-banner + classic pure three-line table
    tpl3, prof3 = create_template("top-banner", "浙江大学", sections=sections)
    d3 = LabDeck()
    d3.add_slide(tpl3.slide_table_comparison(
        chap_idx=3,
        title="公开基准数据集规模与实验划分协议概览",
        table_title="表 3：基准数据集统计与统一评估协议",
        headers=["基准名称", "通道维度", "样本总数", "预测步长", "评估指标", "切分方式"],
        rows=[
            ["Benchmark-A", "18 维", "24,000", "H = 96", "Acc / ECE", "按时间顺序"],
            ["Benchmark-B", "32 维", "36,500", "H = 192", "Acc / ECE", "跨季节切分"],
            ["统一实验规范", "多模态", "60,500", "多步长", "双指标联合", "零泄露验证"],
        ],
        col_widths=[1.5, 1.0, 1.0, 1.0, 1.1, 1.1],
        highlight_rows=[2],
        table_style="three-line",
        takeaway="两组基准覆盖高维多模态与跨季节偏移场景，确保实验结论具有充分代表性。",
        page_num=4, total_pages=12,
        notes="展示纯出版级三线表样式与深蓝白单色主题。",
    ))
    s3 = d3.export_svgs(svg_dir / "zju_blue")[0]
    p3 = d3.export_pptx(out_dir / "table_zju_blue.pptx")

    for label, svg_p, pptx_p, prof in [
        ("PKU Red", s1, p1, prof1),
        ("THU Purple", s2, p2, prof2),
        ("ZJU Blue", s3, p3, prof3),
    ]:
        rep = lint_svg(svg_p, primary_hex=prof.primary_hex)
        assert len(rep["errors"]) == 0, f"{label} lint errors: {rep['errors']}"
        prs = Presentation(str(pptx_p))
        sl = prs.slides[0]
        tbl_shapes = [sh for sh in sl.shapes if sh.has_table]
        assert len(tbl_shapes) == 1
        assert "tableStyleId" not in tbl_shapes[0].table._tbl.xml
        print(f"[PASS] {label:12s} | native table OK | lint_err=0 | {pptx_p.name}")
        all_svgs.append(svg_p)

    pngs = [render_svgs([sp], png_dir / f"case{i}", scale=1)[0] for i, sp in enumerate(all_svgs, 1)]
    tw, th, pad = 640, 360, 16
    sheet = Image.new("RGB", (tw * 3 + pad * 4, th + pad * 2), (236, 239, 245))
    for i, p in enumerate(pngs):
        with Image.open(p) as im:
            sheet.paste(im.convert("RGB").resize((tw, th), Image.LANCZOS), (pad + i * (tw + pad), pad))
    sheet.save(ROOT / "samples" / "table_showcase.jpg", quality=92)
    print("Clean generic table tests passed!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
