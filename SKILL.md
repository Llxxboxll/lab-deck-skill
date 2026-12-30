---
name: lab-deck
description: >-
  开源研究生组会与学术答辩专属 PPT 技能（内置 4 套精选高校模板 + 高校校徽主色提取与 100% 单色动态换肤 + 零外部重依赖秒级原生可编辑 PPTX 引擎）。
  适用于研究生每周组会汇报、文献精读汇报、论文创新点汇报、开题/中期/毕业答辩 PPT 制作。
  生成前自动确认高校名称并匹配校徽主色（如红校徽自动全篇红白、紫校徽全篇紫白、蓝校徽全篇蓝白），严格杜绝杂色与 AI 味套话，支持真分式公式、高清论文原图无损嵌入与原生演讲备注。
---

# `lab-deck` · 研究生组会与学术答辩多模板 PPT 技能

`lab-deck` 是专为硕博研究生组会、文献精读与学位答辩打造的**独立开源学术 PPT 引擎**。它内置 **4 套经典高校模板**、**校徽自动主色提取与 100% 单色动态换肤系统**，以及纯原创的 **SVG + 原生可编辑 `.pptx` 双输出引擎**（8–18 页编译耗时 `< 0.5 秒`，完全脱离重型第三方技能依赖）。

---

## 一、生成前必做前置流程（Step 0：先定高校与校徽，再定模板）

在编写任何一页幻灯片代码之前，**必须依次完成以下 3 步**：

1. **确认所属高校名称**
   - 若用户未说明学校，先简短询问：「请告诉我你的高校名称（以及是否有偏好的 1–4 号模板，不指定则我按汇报场景自动匹配）」。
2. **获取校徽并提取主色 → 派生 100% 单色主题**
   - 调用 [themes/university.py](./themes/university.py) 的 `resolve_university(university_name, emblem_path=..., emblem_url=...)`：
     - **优先获取真实校徽**：若 `assets/emblems/` 中尚未缓存该校校徽，优先使用用户提供的本地图片。仅在用户明确同意后访问公开校徽网址，勿将姓名、学校、文件路径或课题材料发送给搜索服务；
     - **自动提取校徽主色**：通过 [themes/emblem.py](./themes/emblem.py) 自动去除纯白底并提取校徽最高辨识度主色 HEX，同时生成单色协调版校徽；
     - **无网/未找到校徽时优雅回退**：自动命中内置 多所高校的参考色与中英文名库（含清北复交浙南哈工大等）并生成端庄单色校徽印章，绝不报错中断；
     - **动态全篇换肤**：通过 [themes/palette.py](./themes/palette.py) 将主色自动派生为 17 个 WCAG 高对比度单色语义 Token（**例如红色校徽 → 全篇红白；紫色校徽 → 全篇紫白；靛蓝校徽 → 全篇蓝白**）。
3. **选择最适配的 1 套模板（共 4 套，全部支持任意单色换肤）**

| 编号 / ID | 模板风格 | 核心视觉特征 | 最推荐场景 |
| :--- | :--- | :--- | :--- |
| **1 · `pill-nav`** | 顶部胶囊进度条 · 纯白清爽风 | 纯白画布 + 顶部 4–6 胶囊进度条（当前实心反白）+ `■` 结论式主标题 + 左侧满高目录屏 + 5 步圆环路线 | 每周组会进度汇报、实验数据复盘、多图结果展示 |
| **2 · `top-banner`** | 深色顶部横幅切卡 · 模块化答辩风 | 顶部全宽深主色导航栏 + 当前页签纯白反白切卡 + `▸` 二级标题 + 错落 `STEP 1–5` 燕尾轴 + 右侧结果纵栏 | 开题报告、中期检查、研究方案与可行性论证 |
| **3 · `step-ribbon`** | 顶部 6 段胶囊 · 阶梯步骤与竖标风 | 柔和浅主题底 + 顶部圆角槽 6 段导航 + 上深下浅封面 + 5 级阶梯上升步骤 + 左侧深色竖标柱 + 全宽深底结论横幅 | 文献精读组会、领域综述汇报、技术路线清晰型答辩 |
| **4 · `classic-wave`** | 经典渐变顶条 · 虚线框与双层波浪风 | 编号块+渐变标题带 + **四段左深右浅水平渐变顶条** + 虚线圆角框 + 巨型五边形目录箭头 + 封面/封底双层对称弧形波浪 | 论文创新点汇报、顶会/期刊论文精讲、毕业答辩（默认首选） |

> 若用户未指定模板，调用 `templates.recommend_template(scenario)` 自动匹配；4 套模板共享统一 8 大版式方法，换模只需改 1 个参数。

---

## 二、绝对红线（每次生成必须逐条严格遵守）

1. **100% 严格纯「校徽主色 + 纯白」单色 UI 体系（严禁杂色！）**
   - 整套幻灯片所有 UI 组件（画布底色、卡片底色、虚线/实线边框、渐变顶条、底部条、标牌、正文墨色、大数字）**只能使用当前校徽派生的 `MonochromePalette`**。
   - **严禁**自作主张混入绿色框、橙色框、红色警示框、青色数字、彩虹图标等与校徽主色无关的杂色！
   - 唯一允许出现非主色的两处例外：① 无损嵌入的**论文原图**本身；② 自绘科学曲线图中用于区分对比基线的**极克制浅灰虚线（`pal.ref_gray`）**。
2. **彻底清除 AI 味套话与提示词泄漏**
   - **严禁把用户指令写进正文**（禁止出现“按要求重点讲……”“先立背景再衔接……”等元描述）。
   - **彻底拉黑以下高频 AI / 咨询套话词**（[scripts/fast_lint.py](./scripts/fast_lint.py) 会自动拦截报错）：
     `核心诉求`、`破局思路`、`核心成效`、`核心症结`、`核心实证`、`形成闭环`、`痛点`、`赋能`、`抓手`、`双轮驱动`、`降维打击`、`顶层设计`、`生态闭环`。
   - 底部总结条只使用朴素学术标签：`结果小结`、`研究目标`、`学术意义`、`方法小结`；无需总结条的页面（如研究背景页）自然留白，不硬塞底栏。
3. **严谨学术叙事逻辑**
   - 「研究背景」页只讲真实科研/工程约束与现有方法缺口，**绝不在介绍方法前剧透本文实验结果对比图**。
   - 论文已有高清原图（架构图、热力图、实验图）一律无损嵌入，不擅自用简陋方框重画替代。
   - 核心数学公式必须使用真分式横分数线与标准上下标（`Cambria` 斜体变量 + 正体运算符），禁止单行代码式 `a / (b + c)`。
4. **饱满字号与协调留白平衡铁律**
   - **每页只讲 1 个（最多 2 个）核心问题**，内容多就大方分页。
   - 每张信息卡只放 **1–2 行凝练短句**，整页正文控制在 **70–130 字**，详细口头展开全部写入原生演讲备注（`notes=`）。
   - 卡片正文保持 **17–18.5 px** 饱满清晰字号，次要图注 ≥ **14 px**，同时保持 **30%–35%** 协调留白，保证教室投影远看省力、近看大气。

---

## 三、极速标准制作流程（< 10 秒出稿）

1. **初始化模板与演示对象**：
   ```python
   import sys
   from pathlib import Path

   LAB_DECK = Path("<path-to-lab-deck>")  # 替换为本技能所在目录
   sys.path.insert(0, str(LAB_DECK))

   from engine import LabDeck
   from templates import create_template

   sections = ["研究背景", "技术路线", "核心方法", "实验结果", "创新贡献", "总结展望"]
   tpl, profile = create_template("classic-wave", "北京大学", sections=sections)
   out_dir = Path("out")
   out_dir.mkdir(exist_ok=True)
   deck = LabDeck(images_dir=Path("images"))
   ```
2. **调用 9 大标准学术版式（或结合 `tpl.draw_chrome` / `tpl.draw_academic_table` 自由拼装定制页）**：
   - `tpl.slide_cover(...)` — 封面
   - `tpl.slide_toc(...)` — 目录
   - `tpl.slide_background(...)` — 研究背景 / 问题提出
   - `tpl.slide_method_pipeline(...)` — 研究思路 / 技术路线
   - `tpl.slide_formula_method(...)` — 核心方法与真分式公式
   - `tpl.slide_results_evidence(...)` — 实验结果与论文原图实证
   - `tpl.slide_table_comparison(...)` — **原生可编辑学术三线表对比页**（支持全宽 SOTA 表 / 左表右要点消融表、`three-line` & `tinted-header` 样式与最优行单色高亮）
   - `tpl.slide_innovations(...)` — 创新贡献 / 三栏核心结论
   - `tpl.slide_closing(...)` — 致谢封底
3. **秒级双输出（SVG + 100% 原生可编辑 `.pptx`）**：
   ```python
   svgs = deck.export_svgs(out_dir / "svg_output")
   pptx_file = deck.export_pptx(out_dir / "seminar_deck.pptx")
   ```
4. **极速质检（`< 1 秒`）与按需预览**：
   - 运行单色与反 AI 味静态质检：
     `python "<LAB_DECK>\scripts\fast_lint.py" "<out_dir>\svg_output" --primary "<profile.primary_hex>"`
   - 需要视觉复核时，渲染 PNG 拼图抽查（切忌单轮往上下文塞入十几张全尺寸原图）：
     `python "<LAB_DECK>\scripts\preview_svg.py" "<out_dir>\svg_output" "<out_dir>\png_preview"`

---

## 四、目录结构参考

- [engine/canvas.py](./engine/canvas.py)：纯原创双输出矢量引擎（原生渐变、虚线框、自定义贝塞尔几何、原生可编辑学术三线表 `<a:tbl>`、上下标富文本、无损插图与演讲备注）
- [themes/palette.py](./themes/palette.py) / [emblem.py](./themes/emblem.py) / [university.py](./themes/university.py)：高校库、校徽主色提取与 100% 单色色板引擎
- [templates/](./templates/)：`base.py` 与 4 套完整模板实现
- [scripts/fast_lint.py](./scripts/fast_lint.py) / [preview_svg.py](./scripts/preview_svg.py) / [gen_showcase.py](./scripts/gen_showcase.py)：极速质检、预览与多校多色样例生成器
- [references/template_matrix.md](./references/template_matrix.md)：4 套模板详细视觉 DNA 拆解与接口契约
