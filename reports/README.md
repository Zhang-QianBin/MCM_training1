# 2026 MCM training

[**中英逐页对照**](M2027030/M2027030_Bilingual.pdf) · [英文论文](M2027030/M2027030.pdf) · [中文稿](M2027030/M2027030_ZH.pdf)

本轮合稿沿用 2027 MCM Training Model 2 的题面和数据，选题 C，队号 M2027030。中英文各 25 页，包含摘要、目录、五问解答和参考文献，另附 1 页 AI 使用报告。对照稿左英右中，第 2 页双侧目录可点击。

## 分工与校阅

| 页码 | 合稿内容 | 建议核对 |
| --- | --- | --- |
| 1 | 扩写中英文摘要，分别用 14 和 16.4 磅行距，段间距 5 磅，正文 12 磅 | 摘要中的验证结果、预测值和建议是否与正文一致 |
| 3–10 上半页 | 参考 [#14](https://github.com/Zhang-QianBin/MCM_training1/pull/14) 补充缺失分析和三组引用回归式，保留原稿的 62 字段核查、按论文标题分组的交叉验证、插补和入选偏差检验 | 第 7–8 页的 17、9、7 均为预测变量数。完整模型用发布年份减 2020，截距为 0.734157 |
| 10 下半页–17 | 接入 [#15](https://github.com/Zhang-QianBin/MCM_training1/pull/15) 的第三问双语模块，保留拟合系数、算例、聚类与同规模比较 | 第 12 页的 2.5 倍仅适用于该次后期验证中只计算漏判和误报的情形 |
| 18–22 | 展示两种预测模型的拟合方程、图 15、区间回测与敏感性分析，补充稠密模型词元算例及回归关系 | 主预测截至 2025 年，2026 年为部分数据。第 20 页的覆盖率检验包含重新选模 |
| 23–24 | 以两页备忘录提出一年试点，区分全球预测与校内 GPU 卡时预算 | 检查季度复核、训练记录、独立评估和算力共享建议是否可执行 |

## 编辑与复现

- [排版源码及运行说明](paper/README.md)和[独立排版包](M2027030/M2027030_Source.zip)均包含生成三份 PDF 所需的图表与缺失统计表。生成 PDF 无需原始赛题数据。
- [分析复现包](M2027030/M2027030_Analysis.zip)包含五问的脚本与汇总结果。解压后将原题 CSV 放入 `support/data/local/`，按 `support/README.md` 设置环境、运行主程序和补充核验。可在 `support/outputs/review/` 核对拟合系数和敏感性结果。
- [第四、五问建模笔记](C/README.md)和[五问篇幅与合稿建议](五问篇幅与合稿建议.md)保留供查阅，当前正文以本页顶部的三份 PDF 为准。

## 历史版本

- 合稿前的 25 页版本保留在 [2026_MCM_training](2026_MCM_training/) 目录，可分别查看[英文稿](2026_MCM_training/2026_MCM_training.pdf)、[中英对照稿](2026_MCM_training/2026_MCM_training_Bilingual.pdf)、[中文稿](2026_MCM_training/2026_MCM_training_ZH.pdf)、[排版包](2026_MCM_training/2026_MCM_training_Source.zip)和[分析包](2026_MCM_training/2026_MCM_training_Analysis.zip)。
- 更早的 24 页[英文稿](MCM_Problem_C.pdf)、[排版包](MCM_Problem_C_Source.zip)和[分析包](MCM_Problem_C_Analysis.zip)保留供对照。
