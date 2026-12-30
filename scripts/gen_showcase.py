#!/usr/bin/env python3
"""
Generate complete 8-slide generic academic demo decks for all 4 lab-deck templates
across 4 distinct university monochrome color schemes (Purple, Cyan-Blue, Red, Deep Blue),
run fast_lint, render PNGs, and stitch crisp 2x4 visual inspection sheets.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from engine import LabDeck
from fast_lint import lint_svg
from preview_svg import render_svgs
from templates import create_template


def make_monochrome_chart(primary: str, primary_lt: str, ref_gray: str, out_path: Path) -> Path:
    """Generate a clean publication-grade demo curve strictly using theme primary + restrained gray dashed baseline."""
    plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "Arial"]
    plt.rcParams["axes.unicode_minus"] = False

    fig, ax = plt.subplots(figsize=(6.4, 3.9), dpi=180)
    horizon = np.array([12, 24, 48, 72, 96, 144, 192, 240])
    ours = np.array([94.2, 92.8, 90.6, 88.9, 87.4, 85.1, 83.2, 81.8])
    base = np.array([91.0, 88.2, 84.5, 81.0, 78.3, 74.6, 71.2, 68.5])

    ax.plot(horizon, ours, marker="o", linewidth=2.6, markersize=6.5, color=primary, label="本文融合校准方法")
    ax.plot(horizon, base, marker="s", linewidth=1.9, markersize=5.5, linestyle="--", color=ref_gray, label="常规单模态基线")
    ax.fill_between(horizon, base, ours, color=primary_lt, alpha=0.22)
    ax.axvline(96, color=primary, linestyle=":", linewidth=1.4, alpha=0.8)
    ax.annotate("+9.1% @ H=96", xy=(96, 87.4), xytext=(116, 90.5),
                fontsize=10.5, fontweight="bold", color=primary,
                arrowprops=dict(arrowstyle="->", color=primary, lw=1.3))

    ax.set_xlabel("预测步长 H（小时）", fontsize=11, color="#222222")
    ax.set_ylabel("跨分布预测准确率 (%)", fontsize=11, color="#222222")
    ax.set_ylim(62, 100)
    ax.grid(True, linestyle="--", alpha=0.28, color=ref_gray)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=True, facecolor="#FFFFFF", edgecolor=ref_gray, fontsize=9.8, loc="lower left")
    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=180, facecolor="#FFFFFF")
    plt.close(fig)
    return out_path


def stitch_sheet(pngs: list[Path], out_path: Path, cols: int = 4, thumb_w: int = 480) -> Path:
    rows = (len(pngs) + cols - 1) // cols
    thumb_h = int(thumb_w * 720 / 1280)
    pad = 14
    canvas = Image.new("RGB", (cols * (thumb_w + pad) + pad, rows * (thumb_h + pad) + pad), (236, 239, 245))
    for i, p in enumerate(pngs):
        r, c = divmod(i, cols)
        x = pad + c * (thumb_w + pad)
        y = pad + r * (thumb_h + pad)
        with Image.open(p) as im:
            im = im.convert("RGB").resize((thumb_w, thumb_h), Image.LANCZOS)
            canvas.paste(im, (x, y))
    canvas.save(out_path, quality=92)
    return out_path


def build_showcase(template_id: str, university_name: str, slug: str, out_root: Path) -> dict:
    sections = ["研究背景", "技术路线", "核心方法", "实验结果", "创新贡献", "总结展望"]
    tpl, profile = create_template(template_id, university_name, sections=sections)

    proj = out_root / slug
    svg_dir = proj / "svg_output"
    png_dir = proj / "png_preview"
    img_dir = proj / "images"
    img_dir.mkdir(parents=True, exist_ok=True)

    chart_path = make_monochrome_chart(
        profile.palette.primary, profile.palette.primary_lt, profile.palette.ref_gray,
        img_dir / "fig_demo_curve.png",
    )

    deck = LabDeck(images_dir=img_dir)
    total = 8

    deck.add_slide(tpl.slide_cover(
        title="多模态时序表示学习与不确定性校准方法",
        subtitle="基于跨尺度特征对齐与稳健置信度估计的组会汇报示例",
        presenter="示例同学",
        date="20XX 年 XX 月",
        affiliation=f"{profile.name_zh} · 课题组研讨会",
        notes="示例封面备注：欢迎各位老师与同学，本示例展示 lab-deck 模板的自动单色换肤与学术排版效果。",
    ))

    deck.add_slide(tpl.slide_toc(sections, notes="汇报目录分为六个部分，结构清晰紧凑。"))

    deck.add_slide(tpl.slide_background(
        chap_idx=0,
        title="复杂非平稳环境下的多源时序预测与分布漂移挑战",
        top_boxes=[
            ("研究背景一：多源传感器采样异步与噪声干扰", "实际观测系统常同时采集高频传感信号与低频状态记录，时间对齐偏差与局部缺失易引发特征失真。"),
            ("研究背景二：长步长预测面临分布外置信度失准", "在工况切换或季节突变阶段，常规深度模型容易给出高置信度错误预测，影响下游风险决策。"),
        ],
        bottom_cards=[
            ("现有时序建模方法的主要局限", [
                "单一尺度滑动窗口难以兼顾高频局部突变与长周期宏观趋势。",
                "直接拼接异构模态特征易受高方差通道主导，泛化能力受限。",
                "缺乏轻量化、可解释的不确定性校准机制以评估预测可靠度。",
            ]),
            ("本汇报聚焦的两个研究问题", [
                "如何在低计算开销下实现跨模态、多尺度时序特征的稳健融合？",
                "如何构建免重训的后验校准框架以提升长步长预测可靠性？",
            ]),
        ],
        page_num=3, total_pages=total,
        notes="背景页仅陈述领域背景与具体科学问题，不提前展示本文实验对比结果。",
    ))

    deck.add_slide(tpl.slide_method_pipeline(
        chap_idx=1,
        title="轻量跨尺度对齐与后验校准总体研究路线",
        steps=[
            ("多源对齐", "对异步采样序列进行统一时间戳插值与缺失掩码编码"),
            ("尺度分解", "通过可学习滤波将序列拆分为趋势项与高频扰动项"),
            ("跨模融合", "在统一归一化空间内融合主序列与辅助状态表示"),
            ("置信校准", "结合残差秩分布动态估计各预测步长的置信区间"),
            ("稳健评估", "在多组公开基准上验证准确率与校准误差综合表现"),
        ],
        bottom_left=("基准数据集与协议", "覆盖 Benchmark-A 与 Benchmark-B 两大公开多变量时序基准，严格划分训练、验证与跨季节测试集。"),
        bottom_right=("方法设计准则", "保持骨干网络轻量化，避免冗余超参数搜索，兼顾长步长预测精度与置信度可解释性。"),
        page_num=4, total_pages=total,
        notes="展示五个衔接清晰的总体技术步骤与统一实验协议。",
    ))

    deck.add_slide(tpl.slide_formula_method(
        chap_idx=2,
        title="无量纲跨模态秩融合与平滑权重建模",
        formula_title="双路特征融合核心评分表达式",
        formula_drawer=None,
        left_points=("为什么引入平滑秩次融合？", [
            "不同模态得分分布尺度差异大，直接线性相加易被离群波动主导。",
            "分母平滑常数 k 抑制头部微小名次抖动，提升跨数据集稳健性。",
        ]),
        right_points=("双路互补如何提升长步长表现？", [
            "主路保留局部高频突变敏感度，辅路提供宏观趋势先验约束。",
            "二者在秩次空间协同排序，避免单一分支在噪声段失效。",
        ]),
        summary=("方法小结", "秩次空间融合消除多源量纲差异，在极低计算开销下实现跨步长稳健表示。"),
        page_num=5, total_pages=total,
        notes="通过真分式公式清晰展示核心数学结构与设计动机。",
    ))

    deck.add_slide(tpl.slide_results_evidence(
        chap_idx=3,
        title="跨预测步长准确率对比与长程衰减稳健性验证",
        figure_path=chart_path,
        figure_caption="图 1：不同预测步长 H 下的跨分布准确率曲线对比（实线为本文方法，灰虚线为基线）",
        left_metrics=("关键量化结果", [
            ("+9.1%", "H=96 准确率提升"),
            ("87.4%", "长步长平均准确率"),
            ("2.4 ms", "单样本推理延迟"),
        ]),
        right_metrics=("核心实验观察", [
            "随预测步长拉长，常规基线衰减加剧，本文方法保持平缓下降。",
            "在多组跨季节分布偏移子集上均取得稳定正向提升。",
            "校准后期望校准误差下降 41%，区间覆盖率更贴近名义水平。",
        ]),
        takeaway="在 H=96 及以上长步长区间优势尤为突出，兼顾高预测精度与毫秒级推理效率。",
        page_num=6, total_pages=total,
        notes="结合单色科学曲线与关键指标卡说明实验验证结果。",
    ))

    deck.add_slide(tpl.slide_innovations(
        chap_idx=4,
        title="本研究的三项主要创新贡献与学术价值",
        innovations=[
            ("创新点一：轻量跨尺度趋势解耦", "针对非平稳序列高频噪声干扰问题，提出低开销可解释解耦模块，有效分离周期趋势与局部突变。"),
            ("创新点二：无量纲双路秩次融合", "在秩次空间完成异构模态证据融合，消除跨量纲漂移，无需繁琐逐域调参即可稳健迁移。"),
            ("创新点三：免重训残差不确定性校准", "基于验证集残差分布构建后验置信度估计，在不改变主干推理速度的前提下显著降低校准误差。"),
        ],
        figure_path=chart_path,
        figure_caption="图 2：核心方法跨步长综合性能表现",
        significance="在轻量化框架下同步提升多模态时序预测精度与置信可靠性，为实际工程风险预警提供通用工具。",
        page_num=7, total_pages=total,
        notes="系统总结三项核心研究贡献及其应用价值。",
    ))

    deck.add_slide(tpl.slide_closing(
        message="敬请各位老师批评指正",
        subtitle="多模态时序表示学习与不确定性校准方法",
        presenter="示例同学",
        date="20XX 年 XX 月",
        notes="感谢各位老师与同学聆听，欢迎提出宝贵意见。",
    ))

    t0 = time.time()
    svgs = deck.export_svgs(svg_dir)
    pptx_path = deck.export_pptx(proj / f"{slug}.pptx")
    export_sec = time.time() - t0

    errs = 0
    for sp in svgs:
        rep = lint_svg(sp, primary_hex=profile.primary_hex)
        errs += len(rep["errors"])
        if rep["errors"]:
            print(f"  [LINT ERR] {slug}/{sp.name}: {rep['errors']}")

    t1 = time.time()
    pngs = render_svgs(svgs, png_dir, images_dir=img_dir, scale=1)
    render_sec = time.time() - t1

    sheet = stitch_sheet(pngs, out_root / f"sheet_{slug}.jpg", cols=4, thumb_w=480)
    print(
        f"[SHOWCASE] {slug:28s} | uni={profile.name_zh} ({profile.primary_hex}) "
        f"| pptx={export_sec:.2f}s ({pptx_path.stat().st_size//1024}KB) "
        f"| png={render_sec:.2f}s | lint_err={errs}"
    )
    return {"slug": slug, "errs": errs, "sheet": str(sheet), "pptx": str(pptx_path)}


def main() -> int:
    out_root = ROOT / "samples" / "showcase"
    out_root.mkdir(parents=True, exist_ok=True)
    configs = [
        ("pill-nav", "清华大学", "tpl01_pillnav_purple"),
        ("top-banner", "同济大学", "tpl02_topbanner_blue"),
        ("step-ribbon", "北京大学", "tpl03_stepribbon_red"),
        ("classic-wave", "浙江大学", "tpl04_classicwave_zju_blue"),
    ]
    results = [build_showcase(tid, uni, slug, out_root) for tid, uni, slug in configs]
    total_errs = sum(r["errs"] for r in results)
    print(f"\nALL {len(results)} DEMO SHOWCASES BUILT! Total lint errors = {total_errs}")
    return 0 if total_errs == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
