# 2026 MCM training

[**英文论文**](2026_MCM_training/2026_MCM_training.pdf) · [中英逐页对照](2026_MCM_training/2026_MCM_training_Bilingual.pdf) · [中文稿](2026_MCM_training/2026_MCM_training_ZH.pdf)

本次合稿沿用 2027 MCM Training Model 2 的题面和数据。首页选题和队号留空，页眉仅保留页码。英文论文共 25 页，含摘要、目录、五问解答和参考文献，另附 1 页 AI 使用报告。

## 校阅与复现

| 目标 | 文件 | 使用方法 |
| --- | --- | --- |
| 核对篇幅与分工 | [五问篇幅与合稿建议](五问篇幅与合稿建议.md) | 第三问从第 10 页开始，到第 17 页结束。第 10 页与第二问共用。 |
| 编辑正文与图表 | [排版源码](paper/README.md) · [独立源码包](2026_MCM_training/2026_MCM_training_Source.zip) | 按说明执行 paper.py、paper.py --zh 和 parallel.py，可生成上述三份 PDF。 |
| 从题目附件复算五问 | [分析与支撑材料](2026_MCM_training/2026_MCM_training_Analysis.zip) | 解压后把原题 CSV 放入 support/data/local，在 support 下按 README 的顺序运行。 |
| 查看第四、五问推导和验证 | [任务 C](C/README.md) | 第 4(a) 问使用 q4a_final.py，教学笔记仅用于练习。 |

## 上一版

原 24 页[英文稿](MCM_Problem_C.pdf)、[排版包](MCM_Problem_C_Source.zip)和[分析包](MCM_Problem_C_Analysis.zip)保留供对照。旧稿的英文、中文及对照排版入口分别为 paper 目录下的 build.py、build_zh.py 和 parallel_legacy.py。
