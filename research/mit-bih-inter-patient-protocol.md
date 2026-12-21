# MIT-BIH 患者隔离划分与评价口径的文献基线

- 工单：GitHub issue #7（wayfinder:research）
- 分支：`research/mit-bih-inter-patient-protocol`
- 日期：2026-12-21
- 范围：只记录文献事实与分歧，不含实施建议。
- 来源标识：正文用 [S1]…[S13]，完整链接见文末“来源”。一手来源优先；无法读取原文全文时，明确标注“二手复述”或“未核实”。

## 0. 要点

1. 通行的“inter-patient”（患者隔离）逐拍划分来自 de Chazal, O'Dwyer & Reilly (2004)：44 条非起搏记录的 360 Hz 双导联 MIT-BIH 记录被分成 DS1 与 DS2，各 22 条、各约 5 万拍；DS1 用于挑选分类器配置，DS2 只用于最终的独立评估 [S1]。具体记录名单见 §1.2（由三篇独立开放获取论文转引核对，见“未核实”一节）。
2. 四条起搏记录 102、104、107、217 不进入该 44 条划分；PhysioNet 记录说明也显示这四条含 Paced/Pacemaker fusion 拍 [S1][S5][S10][S12]。
3. 该“标准”划分并非严格的患者不重叠：MIT-BIH 的 201 与 202 来自同一受试者 [S3]，而 DS1 含 201、DS2 含 202 [S10][S11][S12]。PhysioNet 明确建议“受试者独立评估时应把 201 和 202 放进同一划分” [S3]。
4. 逐拍随机划分或 intra-patient 交叉验证会让同一患者的心拍同时出现在训练与测试中，已有论文明确称这类评估“有偏、不可靠” [S11]。
5. ANSI/AAMI EC57 对心律失常检测的推荐报告量是 **sensitivity、false positive rate、positive predictive value**（逐类），而不是总体 accuracy；accuracy 被批评为不足以描述性能，且在 MIT-BIH 这类高度不平衡数据上会被多数类主导 [S9][S10]。
6. 文献数字只有同时对齐“同一划分、同一类别集合、同一导联/预处理、同一评价单位（拍级/记录级、是否排除前 5 分钟学习段）”时才可横向比较；本笔记 §4 列出了可核实条件与原文数字。

---

## 1. 数据集与通行的 inter-patient 划分

### 1.1 MIT-BIH Arrhythmia Database 的基本事实

- 48 条约半小时的双导联记录，来自 47 名受试者；约 110,000 个心拍标注；25 名男性 32–89 岁、22 名女性 23–89 岁 [S3]。
- 来源是 1975–1979 年 Beth Israel Hospital 的 4000 多条 Holter 记录；其中 23 条（100–124 段，有缺号）随机抽取，25 条（200–234 段，有缺号）为覆盖少见但有临床意义的心律而选择 [S4]。
- “Each of the 48 records is slightly over 30 minutes long” [S4]；目录写为 30 分 5.556 秒，并对每拍给出“前 5 分钟（EC38 的 learning period）/其后（test period）”两段计数 [S5]。
- 201 与 202 来自同一受试者 [S3]；记录 202 的目录注记：“This record was taken from the same analog tape as record 201.” [S5]。
- 导联配置逐记录不同（常见 MLII 加 V1/V2/V4/V5，也有其他组合），PhysioNet 提醒导联配置会变、模拟带伪迹与通道间时序偏差会影响分析 [S3][S5]。
- 数据库中 25 条是刻意选入少见心律失常的，PhysioNet 说明“pooled results should not be interpreted as estimates of arrhythmia prevalence in a general clinical population” [S3]。

### 1.2 de Chazal et al. (2004) 的 DS1 / DS2（5 类 AAMI 口径）

原文摘要：取“44 nonpacemaker recordings”，分成两个数据集，每个约 50,000 拍、来自 22 条记录；“The first dataset was used to select a classifier configuration from candidate configurations… The second dataset was used to provide an independent performance assessment of the selected configuration.” [S1]

**DS1（22 条，训练/选型）**

```
101, 106, 108, 109, 112, 114, 115, 116, 118, 119, 122, 124,
201, 203, 205, 207, 208, 209, 215, 220, 223, 230
```

**DS2（22 条，独立测试）**

```
100, 103, 105, 111, 113, 117, 121, 123, 200, 202, 210, 212, 213, 214,
219, 221, 222, 228, 231, 232, 233, 234
```

**不进入该划分的 4 条起搏记录：`102, 104, 107, 217`。**

名单核对：三篇独立开放获取论文都以同一顺序转引 de Chazal et al. (2004) 的这两组记录：

- Garcia et al. 2017, *Scientific Reports*, Table 3：DS1 = 101, 106, 108, 109, 112, 114, 115, 116, 118, 119, 122, 124, 201, 203, 205, 207, 208, 209, 215, 220, 223, 230；DS2 = 100, 103, 105, 111, 113, 117, 121, 123, 200, 202, 210, 212, 213, 214, 219, 221, 222, 228, 231, 232, 233, 234 [S10]。
- Mousavi et al. 2019, ICASSP, §2 同一名单；该文 DS1 列表里把 101 重复写了一次（笔误），其余与上表一致 [S11]。
- arXiv:1607.03822 §3 同一名单，并单独列出 `Paced beats = [102, 104, 107, 217]` [S12]。
- PhysioNet 目录（非划分来源）独立显示 102、104、107、217 四条含 Paced 拍；其余 44 条不含 Paced 标注（目录节选可见 102 的 Paced 2028 拍、104 的 Paced 1380 拍等）[S5]。

> 注：de Chazal et al. (2004) 原文 PDF（TARA 镜像）在本环境被 Cloudflare 拦截，上述名单没有直接从原 PDF 逐字抄录，而是由三篇独立论文的转引 + PhysioNet 记录统计交叉核对；见 §6。

### 1.3 “5-class 文献”用什么类别集合

- de Chazal 2004 的 5 类是 ANSI/AAMI EC57:1998 的 5 个超类：N（normal）、S（supraventricular ectopic，SVEB）、V（ventricular ectopic，VEB）、F（fusion of a normal and a VEB）、Q（unknown beat type）[S1]。
- 后续论文并不都沿用 5 类：
  - Garcia et al. 2017 只报告 N/S/V 三类（Table 3 的 N、S、V 计数）[S10]；
  - Mousavi et al. 2019 用 N/S/V/F 四类（去掉 Q），且只用 Lead II、只在训练侧做 SMOTE [S11]；
  - PMC10477390（CvT-13 心电分类）写“由于 F 和 Q 样本数偏少，未包含在分类范围之内”，实际只分 N/S/V [S13]；
  - 不少论文仍报告 5 类 N/S/V/F/Q，但 Q 类只有个位数到十几个测试拍（例：PMC10477390 表 4 为 DS1 的 Q=8、DS2 的 Q=7；F 分别为 414/388）[S13]。
- 因此“同一个 DS1/DS2”不等于“同一个任务”：类别集合不同，S/F/Q 的 Se/PPV 不可直接比较。

### 1.4 201/202：通行划分里的已知裂缝

- MIT-BIH 的 201 与 202 来自同一受试者 [S3]；目录说 202 与 201 来自同一盘模拟带 [S5]。
- de Chazal 的 DS1 含 201、DS2 含 202 [S10][S11][S12]。
- PhysioNet 在 MIT-BIH v1.0.0 的 Usage Notes 写明：“For subject-independent evaluation, records 201 and 202 should be assigned to the same partition because they originate from the same subject.” [S3]
- Mousavi et al. 2019 在转引该划分后称“Using this division approach, there is no concern about including the heartbeats from the same patient in both training and test sets” [S11]；这与 PhysioNet 关于 201/202 的 Usage Note 存在事实性出入（至少对 201/202 这一对受试者不成立）[S3]。

---

## 2. 为什么不能按心拍随机划分或 intra-patient 交叉验证（患者泄漏）

- **两类范式的定义（同行评议论文）**：Mousavi et al. 2019 写道：
  - “In the intra-patient paradigm, two sets of data samples (beats) are chosen randomly as training and test samples in which there may be the heartbeat samples of the same patient in the training and test sets.”
  - “in the inter-patient paradigm … the training and test set are constructed from different patients, following the protocol proposed by de Chazal et al.” [S11]
- **对 intra-patient 结果的直接评价（原文）**：同一篇论文说，“most previously reported works in the literature have been evaluated based on intra-patient paradigm rather than the interpatient scheme, which is an obviously more realistic scenario to prevent training and test the model using the samples from the same patients. Therefore, although some of these methods achieved good accuracies using the intra-patient scheme, their results are not reliable as their evaluation process was biased [13].” [S11]
- **de Chazal 2004 的设计本身**：DS1 只用于在 12 个候选配置中挑配置，DS2 “was not used at any point” 的独立评估（原文摘要：第二数据集用于独立性能评估）[S1]；ResearchGate 索引到的原文字句：“…configuration IX on DS2. This assessment is unbiased as DS2 was not used at any point…”（转引片段，未能打开原 PDF 核对上下文）[S1 注]。
- **PhysioNet 的受试者独立评估提醒**：对 201/202 必须同划分，说明官方把“同一受试者不得跨训练/测试”视为 subject-independent evaluation 的要求 [S3]。
- **“随机按拍划分”比 intra-patient 更严重**：按 §2 第一句的定义，intra-patient 就是“随机取拍的训练/测试样本，其中可能有同一患者的心拍”；这种划分让同一患者的形态学/节律特征同时进入两边 [S11]。
- **de Chazal 2004 自己也只声称“44 nonpacemaker recordings … 22 recordings each”**，即按记录（患者）而不是按拍划分 [S1]；但 §1.4 的 201/202 是这一“患者隔离”叙事的例外 [S3][S10]。

> 公开来源中没有找到一篇专门量化“心拍级随机划分会把 MIT-BIH 精度抬高多少个百分点”的一手实验论文；本笔记只记录上述对偏倚的定性依据与范式/结果差异（§4 的 Mousavi intra vs inter 数字可作直观对照）。

---

## 3. 评价指标：EC57 怎么说，常用口径是什么

### 3.1 ANSI/AAMI EC57 的推荐报告量

- 标准名称：*Testing and reporting performance results of cardiac rhythm and ST segment measurement algorithms*，ANSI/AAMI EC57:2012/(R)2020，2012-12-18 批准、2020-10-09 重申；“establishes a method for testing and reporting the performance of algorithms used to detect cardiac rhythm disturbances, including the ST segment” [S8]。
- 目录显示的相关章节 [S8]：
  - §3.1.2 Records to be excluded during testing
  - §3.5.1 Required statistics；§3.5.2 Requirements for all arrhythmia algorithms
  - §4.3 Beat-by-beat comparison；§4.3.2 Method for beat-by-beat comparison
  - Table 3 Beat label classifications；Table A.1 Records to be included in a complete test
  （预览 PDF 只含封面/目录/摘要，正文具体措辞未读到。）
- 对 PVC 检测，AAMI 推荐实践（EC57 系）规定的报告量是 **1) sensitivity、2) false positive rate、3) positive predictive value**；Wang (2013) 明说“The reason for selecting the false positive rate, instead of specificity, is to make it easier to estimate the actual number of false positives.” [S9]
- 各量的定义（Wang 2013 Table 1 / §2.1）：Sensitivity = TP/(TP+FN)；PPV = TP/(TP+FP)；Specificity = TN/(TN+FP)；Accuracy = (TP+TN)/(TP+TN+FP+FN)；False positive rate 与 (1 − specificity) 对应 [S9]。
- 逐拍比较的实现（PhysioNet WFDB）：`bxb` 实现 EC38 §4.2.14.2.2 与 EC57 §4.3.2 的 beat-by-beat comparison；测试标注与参考标注的拍位置需在 150 ms 内匹配；`sumstats` 计算 EC57 §3.5.2/§3.5.3 的 “record-by-record … and aggregate performance statistics” [S6][S7]。

### 3.2 类别不平衡下的失真点

- **Accuracy 不够，且会被多数类主导**：
  - Wang 2013：“Overall accuracy, which combines the true positive and true negative into a single performance measure, is not sufficient to describe the performance of a test.” [S9]
  - Garcia et al. 2017：“Overall accuracy can be strongly distorted by majority class figures. Therefore, the first three metrics are the most relevant for comparing the methods, since the classes for heartbeat types are extremely imbalanced in MIT-BIH database.”（“前三个”指 Se、+P、FPR）[S10]
  - Garcia et al. Table 3 的 DS1 计数：N 45,543、S 782、V 3,469；DS2：N 44,049、S 1,808、V 3,143 → 仅 N 就占约 91–92% 的拍 [S10]。
  - PMC10477390 的 5 类计数：DS1 N 45,866 / S 944 / V 3,788 / F 414 / Q 8；DS2 N 44,259 / S 1,837 / V 3,221 / F 388 / Q 7 [S13]。注意与 Garcia 的三类计数不同（类别集合、标注归并与预处理不同），这些计数不是同一把尺 [S10][S13]。
- **Specificity 会被大量 TN 撑高**：Wang 2013 用 99.5% specificity 的例子指出，在平均心率 70 时一天仍会产生约 500 个假阳性 PVC；因此建议同时报告实际假阳性个数 [S9]。
- **PPV 依赖患病率/类别先验**：Wang 2013：“Due to the low PVC prevalence in most monitored patients, the high positive predictive values (PPV) reported using databases with high PVC prevalence are not clinically relevant.” [S9]；同理，MIT-BIH 的 25 条记录是刻意选的少见心律失常样本，pooled 结果不代表一般人群患病率 [S3]。
- **Macro-F1 / 混淆矩阵 / accuracy 不在 EC57 的推荐报告量里**：EC57 的推荐是逐类 Se、FPR、PPV [S9]；F1 = 2·Se·PPV/(Se+PPV) 不含 TN，macro-F1 对每类等权，和 pooled accuracy 的加权方式不同——两者是不同口径，不可互换。文献里常见混用 accuracy、macro-F1、per-class Se/+P 并存 [S10][S11][S13]。
- **必须说明统计单位**：EC57/WFDB 同时给出逐记录统计与 aggregate 统计 [S6][S7]；“对所有测试拍 pooled 的 Se”与“逐记录算 Se 再平均”在记录长度/心拍数不均衡时不等价。这一点在多篇论文中没有说明。

### 3.3 评价流程里的其他硬性口径

- **前 5 分钟 = learning period，不计入评价**：WFDB 文档：“Any annotations that appear in the first five minutes of an annotation file are treated as belonging to the detector's learning period, and are not used in the evaluation.” [S6]；MIT-BIH 目录也把每条记录分成“前 5 分钟 / 其余”两段给出拍数 [S5]。只在全部 30 分钟上算指标、不剔除前 5 分钟的论文，与 EC57 口径不可比。
- **拍位置匹配容差 150 ms** [S6]。
- **目录的“拍数”里混有非心拍**：records.htm 写明：“the totals include two types of non-beats (blocked APCs and ventricular flutter waves) for those few records in which they occur.” [S5] 例：记录 207 有 472 个 “Ventricular flutter wave” 标注，并含 6 段 ventricular flutter（143–358）[S5]。怎么处理这些标注会改变计数。
- **用户被要求报告**：PhysioNet 主页 Usage Notes：“Users should report the records included in their analysis, any exclusions, and the annotation classes and evaluation procedures used.” [S3]

---

## 4. 文献报告的基线数字与其实验条件

> 读表说明：“原文摘要”= 从 PubMed 摘要直接核对；“二手复述”= 其他论文表格中引用的数字，未在原文表核对；“原文片段”= 搜索引擎索引到的原文句子，未能打开原 PDF。

### 4.1 de Chazal, O'Dwyer & Reilly (2004), IEEE TBME 51(7):1196–1206

| 项 | 内容 | 来源 |
|---|---|---|
| 数据 | MIT-BIH 的 44 nonpacemaker recordings；DS1/DS2 各 22 条、各约 50,000 拍 | 原文摘要 [S1] |
| 类别集合 | 5 类（ANSI/AAMI EC57:1998）：normal（N）、ventricular ectopic beat（VEB/V）、supraventricular ectopic beat（SVEB/S）、fusion of a normal and a VEB（F）、unknown beat type（Q） | 原文摘要 [S1] |
| 特征 | ECG morphology、heartbeat intervals、RR-intervals 三类特征集组合；共比较 12 个配置 | 原文摘要 [S1] |
| 导联 | 两个 ECG 导联（derived from two ECG leads） | 原文摘要 [S1] |
| 分类器 | “statistical classifier model utilizing supervised learning”；Garcia Table 2 的分类器栏写 “Weighted LD”，并称该文用 weighted linear discriminant；搜索索引到的原文片段提到选中的是 “configuration IX” | 摘要 [S1]；二手 [S10]；原文片段 |
| 评估 | DS1 选配置；DS2 做 independent performance assessment（原文片段：“not used at any point”） | 摘要 [S1]；原文片段 |
| SVEB（S） | Se 75.9%，PPV 38.5%，FPR 4.7% | 原文摘要 [S1] |
| VEB（V） | Se 77.7%，PPV 81.9%，FPR 1.2% | 原文摘要 [S1] |
| N/S/V（二手 Table 2） | Acc 83%；Se_N 87%；Se_S 76%；Se_V 77%；+P_N 99%；+P_S 38%；+P_V 82%；分类器栏“Weighted LD” | 二手复述 [S10] |
| F、Q 的数值 | 摘要未报；未在原文表核对 | 未核实 |

说明：S 的 PPV 38.5% 与 V 的 PPV 81.9% 是摘要原文数字；二手表里的 38%、82%、76%、77%、87%、99% 是四舍五入后的转引 [S1][S10]。

### 4.2 de Chazal & Reilly (2006), IEEE TBME 53(12):2535–2543（患者自适应）

| 项 | 内容 | 来源 |
|---|---|---|
| 类别集合 | 同为 ANSI/AAMI EC57:1998 的 5 类 | 原文摘要 [S2] |
| 方法 | 先用 global classifier 出第一版拍标注；专家校验/修正一部分拍；用新标注训练 local classifier 并与 global classifier 合并，再更新标注 | 原文摘要 [S2] |
| 结论（摘要） | 性能随 local record 上的训练量增加；“performance … can be significantly boosted with a small amount of adaptation even when all beats used for adaptation are from a single class” | 原文摘要 [S2] |
| 具体数字（Se/PPV/特征维度/导联） | 摘要未给出；TARA PDF 未能在本环境打开 | 未核实 |

> 该文是“患者自适应/局部适配”的基准，不属于把 DS2 当作纯独立测试的固定分类器设定；它需要目标记录上的（专家修正）标注。

### 4.3 Mousavi et al. (2019), ICASSP 2019, pp.1308–1312（同时报 intra 与 inter）

| 项 | 内容 | 来源 |
|---|---|---|
| 模型 | deep CNN + sequence-to-sequence | 摘要 [S11] |
| 类别集合 | N、S、V、F 四类（不含 Q） | 正文 [S11] |
| 导联 | 只用 ECG lead II | 正文 [S11] |
| 不平衡处理 | 训练集做 SMOTE（intra 只对训练；inter 只对 DS1） | 正文 [S11] |
| inter 划分 | 44 条，按 de Chazal 的 DS1/DS2 | 正文 [S11] |
| intra-patient | 随机取拍，同患者可同时在训练与测试 | 正文 [S11] |
| intra 结果 | S：PPV 96.46%，Se 100%；F：PPV 98.68%，Se 97.40% | 摘要 [S11] |
| inter 结果 | S：PPV 92.57%，Se 88.94%；V：PPV 99.50%，Se 99.94% | 摘要 [S11] |
| 结果解读 | 同一模型在 intra 与 inter 下差距明显；作者称 intra 结果不可靠/有偏 | 摘要/正文 [S11] |

未核对：该文 N 与 F（inter）以及 V（intra）的完整逐类数字；表中只录了摘要列出的四组。

### 4.4 其他常被当作“基线”的数字（不同任务，不可与 §4.1–4.3 混比）

- **Wang 2013（Philips 商用监测系统，PVC 检测）**：MIT-BIH 44 条记录上 Se 94.11–94.39%、Specificity(F+ rate) 99.73–99.80（0.21–0.27）、PPV 96.19–97.17%；AHA 78 条记录上 Se 95.82–97.24%、Specificity 99.83–99.85（0.15–0.17）、PPV 98.26–98.53%。这是“检测算法输出 vs 参考”的逐拍 PVC 检测，不是 5 类逐拍心拍分类，而且作者本人指出高患病率数据库的 PPV 不可外推 [S9]。
- **Garcia et al. 2017** 自己的方法（同一 DS1/DS2）在其论文中有报告，但本笔记未摘录其表内数字；其 Table 2 是“inter-patient 文献汇总”而非本文方法 [S10]。

### 4.5 可比性清单（事实性差异点）

| 维度 | 文献中的不同取值（例） | 影响 |
|---|---|---|
| 划分 | DS1/DS2（de Chazal）；intra 随机；见 §4.3 | 同一模型 intra 与 inter 数字不可互换 [S11] |
| 类别集合 | 5 类 N/S/V/F/Q [S1]；4 类 N/S/V/F [S11]；3 类 N/S/V [S10][S13] | S/F/Q 是否有定义、分母不同 |
| 导联 | 两导联 [S1]；仅 Lead II [S11] | 信息量不同 |
| 起搏记录 | 排除 102/104/107/217（44 条）[S10][S12]；48 条全用 [S13] | 测试集与各类计数不同 |
| 前 5 分钟 | EC57/WFDB 口径要剔除 [S6]；有些论文未见说明 | 评价拍数不同 |
| 训练侧重采样 | 无（de Chazal）[S1]；SMOTE [S11] | 类别先验与训练分布不同 |
| 指标聚合 | 逐类 Se/+P/FPR [S9]；accuracy、macro-F1 混用 [S10][S11][S13] | 数值不可直接对齐 |
| 计数本身 | Garcia 的 DS1 N/S/V = 45,543/782/3,469 [S10]；PMC10477390 DS1 N/S/V/F/Q = 45,866/944/3,788/414/8 [S13] | 同一 DS1 在不同论文里拍数不同，说明归并/清洗不同 |

---

## 5. 已知评测陷阱与争议（汇总）

1. **“标准 inter-patient 划分”其实含一对同源受试者**：201（DS1）与 202（DS2）同一人 [S3][S5][S10]；PhysioNet 要求 subject-independent evaluation 时二者同划分 [S3]。另一方面 Mousavi 等仍称该划分“没有同一患者同时出现在两边的顾虑” [S11]。这是文献中的事实性分歧。
2. **4 条起搏记录（102/104/107/217）**：de Chazal 只用了 44 条 nonpacemaker recordings [S1]；多条后续论文以“符合 AAMI 标准”为由排除这 4 条 [S10][S12][S13]；EC57 目录有 §3.1.2 “Records to be excluded during testing” 与 Table A.1 “Records to be included in a complete test” [S8]，但本环境未读到该条正文。起搏拍本身多数会落入 Q 类（paced / fusion of paced and normal）[S1]；混入或排除会改变 Q 类的分母。
3. **室性扑动（ventricular flutter）不是心拍**：PhysioNet 目录说明拍数总计里含 blocked APC 与 ventricular flutter wave 两类 non-beat；记录 207 有 472 个 “Ventricular flutter wave” 标注、6 段 ventricular flutter [S5]。把它们当拍或丢拍都会改计数。
4. **除颤（defibrillation）**：在本次查阅的 PhysioNet MIT-BIH 主页、Directory 的 intro/records、WFDB 评价文档与 EC57 目录/预览里没有检索到“defibrillation”相关的评价规则或专门排除条款；此项**未核实**，不在本笔记下结论。
5. **类别合并与类别数**：从 15 种 MIT-BIH 拍类型映射到 AAMI 5 类超类（EC57 Table 3 “Beat label classifications”）[S8]；不同论文使用 3/4/5 类（§1.3）。F、Q 样本极少（Q 为个位数）[S13]，其逐类指标方差大、也常被直接丢弃 [S13]。
6. **Accuracy / specificity 的错觉**：多数类 N 占 DS1 约 91–92% [S10]，全判 N 也可得很高 accuracy；specificity 被 TN 撑高 [S9]。EC57 推荐 Se/FPR/PPV，不推荐单独用 accuracy [S9]。
7. **PPV 的患病率依赖**：数据集中 PVC 比例远高于一般人群，报告的 PPV 不可外推 [S9]；PhysioNet 也提醒 25 条记录刻意选入少见心律、pooled 结果不代表患病率 [S3]。
8. **学习期不剔除**：EC57/EC38 口径把前 5 分钟当 detector learning period 不计入评估 [S6][S5]；若在全部 30 分钟算指标，数字与 EC57 不可比。
9. **记录级 vs 心拍级**：WFDB/EC57 同时有逐记录与 aggregate 统计 [S6][S7]；论文常报告 pooled 心拍级 Se/+P，少数按记录平均。两种聚合在记录长度/心拍数不等时不一样，论文必须明说用了哪一种（PhysioNet 也要求报告 evaluation procedures [S3]）。
10. **指标集合不一致**：EC57 的推荐量是逐类 Se、PPV、FPR [S9]；大量机器学习论文报 accuracy、macro-F1、混淆矩阵 [S10][S11][S13]，这些是另一套口径。
11. **DS1 被用于多轮选择**：de Chazal 2004 用 DS1 在 12 个配置中选型，只在 DS2 上评一次 [S1]。之后任何在 DS2 上调参/选模的做法都会破坏该协议的独立性（这是由 [S1] 的“第二数据集未用于任何环节”直接推出的）。
12. **转引笔误**：Mousavi 的 DS1 列表把 101 写了两次 [S11]；引用时照抄会产生 23 个元素的列表。规范为 22 条互异记录 [S10][S12]。

---

## 6. 未核实 / 限制（务必与已核实事实区分）

- **de Chazal 2004 与 2006 的原文 PDF 未直接读到**：TARA（tara.tcd.ie）在本环境返回 Cloudflare 挑战页 403；CiteSeerX、Wayback、Jina reader、Semantic Scholar 页面亦不可用。已核实的内容来自 PubMed 官方摘要 [S1][S2] 与 ResearchGate 搜索索引中的原文短句（只用于“configuration IX on DS2 … unbiased … not used at any point”这一句，标注为“原文片段”）。
- **DS1/DS2 名单不是从原文 PDF 抄的**：由 Garcia 2017 Table 3 [S10]、Mousavi 2019 §2 [S11]、arXiv:1607.03822 §3 [S12] 三处一致转引 + PhysioNet 目录的起搏记录交叉核对 [S5]。三处一致，但严格说属“转引核对”。
- **de Chazal 2004 的完整逐类表（含 F、Q、总体 accuracy）未在原文核对**；Table 2 引自 Garcia et al. 的汇总表（Acc 83%、Se_N 87% 等）[S10]，属二手复述。摘要只给 SVEB 与 VEB 的 Se/PPV/FPR [S1]。
- **EC57:2012 正文未读到**：只读到 AAMI 官方预览（封面、摘要、目录）[S8] 与 Wang 2013 对 AAMI 推荐实践的描述 [S9]；“Records to be excluded during testing = 102/104/107/217”的 EC57 原文措辞未核实（4 条名单见 [S10][S12][S13] 与 PhysioNet 记录统计 [S5]）。
- **“起搏拍在 EC57 Table 3 中归入 Q”** 这一映射未从 EC57 正文核对；本笔记只使用 de Chazal 摘要列出的 5 类名称 [S1]。
- **“defibrillation/除颤”相关的评测规则或排除条款未找到**（PhysioNet 与 EC57 预览中未检索到）；只核实了 ventricular flutter（记录 207，472 个 flutter wave）[S5]。
- **“随机按拍划分会抬高多少”没有一手量化实验**；只有 Mousavi 的定性陈述与 intra/inter 对照数字 [S11]。
- **de Chazal & Reilly 2006 的具体数字、导联与特征维度未核实**（摘要无数字，PDF 不可达）[S2]。
- **Mousavi 2019 的完整逐类数字未全部录入**（摘要仅列 4 组，其余在正文表格中未核）。
- **EC57 是否规定/推荐 95% 置信区间**：Wang 2013 将其作为“提案”提出（bootstrap 95% CI），说明当时标准未含；本笔记未把 CI 当作 EC57 要求 [S9]。

---

## 来源

- [S1] de Chazal P, O'Dwyer M, Reilly RB. *Automatic classification of heartbeats using ECG morphology and heartbeat interval features.* IEEE Trans Biomed Eng. 2004;51(7):1196–1206. doi:10.1109/TBME.2004.827359. PubMed 摘要（PMID 15248536）：https://pubmed.ncbi.nlm.nih.gov/15248536/ ；同一 DOI 页：https://doi.org/10.1109/TBME.2004.827359
- [S2] de Chazal P, Reilly RB. *A patient-adapting heartbeat classifier using ECG morphology and heartbeat interval features.* IEEE Trans Biomed Eng. 2006;53(12 Pt 1):2535–2543. doi:10.1109/TBME.2006.883802. PubMed 摘要（PMID 17153211）：https://pubmed.ncbi.nlm.nih.gov/17153211/
- [S3] PhysioNet. *MIT-BIH Arrhythmia Database v1.0.0*（数据描述与 Usage Notes；Moody & Mark；DOI 10.13026/C2F305）：https://physionet.org/content/mitdb/1.0.0/
- [S4] Moody GB, Mark RG. *MIT-BIH Arrhythmia Database Directory — Introduction.* https://physionet.org/physiobank/database/html/mitdbdir/intro.htm
- [S5] *MIT-BIH Arrhythmia Database Directory — Records.* https://physionet.org/physiobank/database/html/mitdbdir/records.htm
- [S6] *WFDB Programmer's Guide — Evaluation of ECG Analyzers.* https://physionet.org/physiotools/wpg/wpg_67.htm
- [S7] *WFDB Applications Guide — Comparing Annotation Files.* https://www.physionet.org/physiotools/wag/evnode10.htm ；sumstats(1)：https://physionet.org/physiotools/wag/sumsta-1.htm
- [S8] ANSI/AAMI EC57:2012/(R)2020, *Testing and reporting performance results of cardiac rhythm and ST segment measurement algorithms* — publisher sample PDF（封面、摘要、目录）：https://www.normsplash.com/Samples/AAMI/181225925/AAMI-EC57-2012-(R)2020-en.pdf ；AAMI 页面：https://aami.org/standard/ansi-aami-ec572012-r2020-pdf/
- [S9] Wang J. *Proposed New Requirements for Testing and Reporting Performance Results of Arrhythmia Detection Algorithms.* Computing in Cardiology 2013;40:967–970. https://cinc.org/archives/2013/pdf/0967.pdf
- [S10] Garcia G, Moreira G, Menotti D, Luz E. *Inter-Patient ECG Heartbeat Classification with Temporal VCG Optimized by PSO.* Scientific Reports 2017;7:10543. doi:10.1038/s41598-017-09837-3. https://pmc.ncbi.nlm.nih.gov/articles/PMC5585360/ ；Table 2：https://www.nature.com/articles/s41598-017-09837-3/tables/2 ；Table 3：https://www.nature.com/articles/s41598-017-09837-3/tables/3
- [S11] Mousavi S, Afghah F, et al. *Inter- and intra-patient ECG heartbeat classification for arrhythmia detection: A sequence to sequence deep learning approach.* Proc. IEEE ICASSP 2019:1308–1312. doi:10.1109/ICASSP.2019.8683140. https://pmc.ncbi.nlm.nih.gov/articles/PMC7570975/
- [S12] *Feature Extraction and Automated Classification of Heartbeats by Machine Learning.* arXiv:1607.03822. https://arxiv.org/html/1607.03822
- [S13] *Electrocardiogram classification algorithm based on CvT-13 and multimodal image fusion.* PMC10477390. https://pmc.ncbi.nlm.nih.gov/articles/PMC10477390/

（访问日期：2026-12-21；URL 均为上述页面/PDF。）
