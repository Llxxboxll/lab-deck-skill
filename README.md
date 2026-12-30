# lab-deck

**开源研究生组会 & 学术答辩多模板 PPT 技能 / 引擎**

专为高校硕博研究生打造的组会汇报、文献精读与学位答辩 PPT 生成引擎：输入高校名称与研究素材，自动提取校徽主色并全篇 100% 单色动态换肤，秒级输出 **100% 原生可编辑 PowerPoint (`.pptx`)**。

## 核心特性

- **4 套精选高校学术模板**：
  1. `pill-nav` — 顶部胶囊进度条 · 纯白清爽学术风（适合每周组会进度与多图实验汇报）
  2. `top-banner` — 深色顶部横幅切卡 · 模块化答辩风（适合开题、中期与可行性论证）
  3. `step-ribbon` — 顶部 6 段胶囊 · 阶梯步骤与竖标风（适合文献精读与综述汇报）
  4. `classic-wave` — 经典四段水平渐变顶条 · 虚线框与双层对称波浪风（适合论文创新点与毕业答辩）
- **高校校徽主色自动提取 + 100% 单色动态换肤**：
  - 内置 多所高校的中英文名和参考色，支持任意自定义高校与本地/在线校徽图片；
  - 自动去白底、提取校徽主导色并生成单色协调版校徽；
  - 全套 UI（画布、卡片、四段渐变顶条、虚线框、波浪、文字墨色）严格锁定同一色相，**例如红校徽自动全篇红白、紫校徽全篇紫白、蓝校徽全篇蓝白**，零不和谐杂色。
- **严谨反 AI 味与学术排版护栏**：
  - 内置 `<1 秒` 静态质检器 `scripts/fast_lint.py`，自动拦截违禁非单色杂色、AI 套话黑名单词与过小字号；
  - 支持**原生可编辑学术三线表**（`draw_academic_table` / `slide_table_comparison`，彻底剥离 PPT 默认蓝白条纹，支持最优行单色高亮）、真分式数学公式、无损论文原图嵌入与原生 PowerPoint 演讲备注。
- **零外部重依赖，秒级编译**：
  - 纯原创轻量双输出引擎（`engine/canvas.py`），直接基于 `python-pptx` + OOXML 生成原生渐变 `<a:gradFill>`、虚线 `<a:prstDash>`、贝塞尔自定义几何 `<a:custGeom>` 与中英文字体绑定；
  - 8–18 页整套 `.pptx` 导出耗时 `< 0.5 秒`。

## 使用方式

将整个 `lab-deck` 目录放入支持 `SKILL.md` 的工具的技能目录，或直接在本目录运行 Python 示例。需要 Python 3.10 或更高版本。

> 用 lab-deck 把我的材料整理成 8 页组会 PPT，使用 pill-nav 模板和本地校徽，导出可编辑的 PPTX。

示例里的学校、署名、课题及实验数据仅用于演示排版。未提供校徽时会生成示意图。可使用本地图片离线生成，公开分享前请检查演讲备注、图片、文件路径和文档属性。只在可信来源的 SVG 上使用预览脚本。

## 安装依赖

```bash
python -m pip install -r requirements.txt
# 如需运行下面的完整展示和预览脚本，请安装 Chromium
python -m playwright install chromium
```

## 快速体验（一键生成 4 套模板，各配 1 种高校主题）

```bash
python scripts/gen_showcase.py
```

生成的原生 `.pptx` 与预览拼图位于 `samples/showcase/`。

## 最小代码示例

```python
from pathlib import Path
from engine import LabDeck
from templates import create_template

sections = ["研究背景", "技术路线", "核心方法", "实验结果", "创新贡献", "总结展望"]
# 一键切换模板与学校：红白（北京大学）/ 紫白（清华大学）/ 蓝白（浙江大学 / 同济大学）
tpl, profile = create_template("classic-wave", "北京大学", sections=sections)

deck = LabDeck()
deck.add_slide(tpl.slide_cover(
    title="多模态时序表示学习与不确定性校准方法",
    subtitle="研究生组会进展汇报",
    presenter="示例同学",
    date="20XX 年 XX 月",
))
deck.add_slide(tpl.slide_toc(sections))
deck.add_slide(tpl.slide_closing(presenter="示例同学", date="20XX 年 XX 月"))

Path("out").mkdir(exist_ok=True)
deck.export_svgs(Path("out/svg"))
deck.export_pptx(Path("out/demo.pptx"))
```

## 开源协议

MIT License — 欢迎高校课题组与研究者自由使用、定制与贡献更多精品学术模板。
