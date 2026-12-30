# `lab-deck` 四套精品模板对照矩阵与统一接口契约

## 一、四套模板速览与智能推荐规则

| 模板 ID | 中文简称 | 标志性页眉/视觉特征 | 画布风格 | 最推荐汇报场景 |
| :--- | :--- | :--- | :--- | :--- |
| **`pill-nav`** (`tpl_01`) | 顶部胶囊进度条白底风 | 顶部 4–6 胶囊进度条（当前实心反白）+ `■` 结论式主标题 + 左侧满高深色目录屏 | 纯白 `#FFFFFF` | **高频每周组会进度汇报、多图实验数据展示、实验复盘** |
| **`top-banner`** (`tpl_02`) | 深色顶部横幅切卡风 | 顶部全宽深主色导航条 + 当前页签纯白反白切卡 + `▸` 二级标题 + 错落 STEP 轴/辐射图 | 纯白 `#FFFFFF` | **开题报告、中期检查、研究方案与可行性论证、多模块方法拆解** |
| **`step-ribbon`** (`tpl_03`) | 顶部 6 段胶囊与阶梯步骤风 | 左上校徽 + 顶部圆角槽 6 段导航 + 阶梯上升步骤 + 左侧竖标柱 + 上深下浅封面 | 柔和浅主题底 `bg` | **文献精读组会、综述汇报、技术路线清晰的硕士/博士答辩** |
| **`classic-wave`** (`tpl_04`) | 经典渐变顶条与波浪风 | 编号块+渐变标题带 + 四段左深右浅渐变顶条 + 虚线圆角框 + 五边形目录箭头 + 双层波浪 | 柔和浅主题底 `bg` | **论文创新点汇报、顶会/期刊论文讲解、毕业答辩（默认首选）** |

## 二、统一模板接口契约（4 套模板全部实现以下核心方法）

为了确保任意高校、任意色系、任意模板之间可以**无缝一键切换**，所有模板类均继承 `BaseAcademicTemplate`，统一提供以下 8 大高频学术页面构建器（并自动继承 100% 单色动态色板与校徽注入）：

1. `slide_cover(title, subtitle, presenter, date, affiliation="")` — 封面页
2. `slide_toc(sections)` — 目录页（支持 4–6 个章节）
3. `slide_background(chap_idx, title, top_boxes, bottom_cards, page_num, total_pages)` — 研究背景 / 问题提出页
4. `slide_method_pipeline(chap_idx, title, steps, bottom_left, bottom_right, page_num, total_pages)` — 研究思路 / 技术路线 / 多步方法页
5. `slide_formula_method(chap_idx, title, formula_title, formula_drawer, left_points, right_points, summary, page_num, total_pages)` — 核心方法与真分式数学公式页
6. `slide_results_evidence(chap_idx, title, figure_path, figure_caption, left_metrics, right_metrics, takeaway, page_num, total_pages)` — 实验结果与高清原图实证页
7. `slide_innovations(chap_idx, title, innovations, figure_path, metric_callouts, significance, page_num, total_pages)` — 核心创新点 / 三栏对比结论页
8. `slide_closing(message, subtitle, presenter, date)` — 致谢封底页

> 此外，各模板均暴露自身的特色页眉 `draw_chrome(...)` 与标志性卡片组件，方便针对特殊论文内容灵活自由拼装自定义页面。
