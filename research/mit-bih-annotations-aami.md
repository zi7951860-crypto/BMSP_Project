# MIT-BIH 逐拍标注体系与 AAMI 类别映射的事实基线

- 票：#8（wayfinder:research）「MIT-BIH 逐拍标注体系与 AAMI 类别映射的事实基线」
- 日期：2026-12-21
- 范围：只记录一手来源可核验的事实与来源之间的分歧，不写实施建议。
- 数据快照：PhysioNet MIT-BIH Arrhythmia Database v1.0.0（DOI 10.13026/C2F305）。本票直接解析了 48 个官方 `.atr` 文件，并逐文件核对了 PhysioNet 发布的 [SHA256SUMS.txt](https://physionet.org/files/mitdb/1.0.0/SHA256SUMS.txt)，48/48 校验一致。计数为对官方标注文件原始符号的直接统计（口径见 §4）。

## 1. 记录、受试者、导联与信号

### 1.1 官方记录事实

- 48 条约半小时的双通道动态 ECG 记录，来自 47 名受试者；记录 201 和 202 来自同一名男性受试者。[PhysioNet mitdb 1.0.0](https://physionet.org/content/mitdb/1.0.0/)；[Database Directory §Introduction](https://archive.physionet.org/physiobank/database/html/mitdbdir/intro.htm)
- 受试者：25 名男性（32–89 岁）、22 名女性（23–89 岁），1975–1979 年在 Beth Israel Hospital 采集。[PhysioNet mitdb 1.0.0](https://physionet.org/content/mitdb/1.0.0/)
- 从约 4,000 条 24 小时动态 ECG 中选取：23 条随机抽取，25 条有意选择以包含不常见但临床重要的心律失常；约 60% 的源记录来自住院病人。[PhysioNet mitdb 1.0.0](https://physionet.org/content/mitdb/1.0.0/)；[Directory §Selection criteria](https://archive.physionet.org/physiobank/database/html/mitdbdir/intro.htm)
- 每条记录略长于 30 分钟（原文 “slightly over 30 minutes long”）。[Directory §Selection criteria](https://archive.physionet.org/physiobank/database/html/mitdbdir/intro.htm)
- 采样：每通道 360 samples/s，11-bit 分辨率，范围 ±5 mV（ADC 值 0–2047，1024 对应 0 V）；回放带通 0.1–100 Hz；两条信号的采样时刻相差约几微秒。[Directory §Digitization](https://archive.physionet.org/physiobank/database/html/mitdbdir/intro.htm)；[PhysioNet mitdb 1.0.0](https://physionet.org/content/mitdb/1.0.0/)
- 标注总数：PhysioNet 当前页面写 “approximately 110,000 beat annotations”；1997 年 Directory 写 “approximately 109,000 beat labels”。本票从 v1.0.0 文件数出 109,494 个 beat-type 标注（定义见 §2/§4），以及 112,647 个全部类型的 annotation。[PhysioNet mitdb 1.0.0](https://physionet.org/content/mitdb/1.0.0/)；[Directory §Annotations](https://archive.physionet.org/physiobank/database/html/mitdbdir/intro.htm)；本票计数
- 因为 25 条记录是刻意选入少见心律失常的，合并后的类别比例不能解释为一般临床人群的心律失常患病率。[PhysioNet mitdb 1.0.0 §Usage Notes](https://physionet.org/content/mitdb/1.0.0/)

### 1.2 导联

- 多数记录：上通道为改良肢体导联 II（MLII，胸壁电极），下通道通常为改良 V1（偶为 V2 或 V5，一例 V4）；正常 QRS 常在上通道明显，下通道可能接近等电位。[Directory §ECG lead configuration](https://archive.physionet.org/physiobank/database/html/mitdbdir/intro.htm)
- 例外（逐记录写在 [Directory §Records](https://archive.physionet.org/physiobank/database/html/mitdbdir/records.htm) 的每条记录标题里）：

| 记录 | 通道 1, 通道 2（记录标题原文） | 说明 |
| --- | --- | --- |
| 100 | MLII, V5 | |
| 102 | V5, V2 | 因手术敷料不能用 MLII，上通道改用 V5 |
| 103 | MLII, V2 | |
| 104 | V5, V2 | 因手术敷料不能用 MLII，上通道改用 V5 |
| 114 | V5, MLII | 两路信号接反（signals were reversed） |
| 117 | MLII, V2 | |
| 123 | MLII, V5 | |
| 124 | MLII, V4 | 全库唯一使用 V4 的记录 |
| 其余 40 条 | MLII, V1 | |

- 出处：每条记录标题见 [Directory §Records](https://archive.physionet.org/physiobank/database/html/mitdbdir/records.htm)；102/104 与 114 的说明及 “occasionally V2 or V5, and in one instance V4” 见 [Directory §ECG lead configuration](https://archive.physionet.org/physiobank/database/html/mitdbdir/intro.htm)。
- 模拟磁带造成的通道间时偏（skew）在某些记录上可高达 40 ms，并存在随磁带抖动的可变 skew；另有 wow/flutter（最显著的固定频率伪迹约 0.167 Hz）。[Directory §Analog recording and playback](https://archive.physionet.org/physiobank/database/html/mitdbdir/intro.htm)；[PhysioNet mitdb 1.0.0 §Usage Notes](https://physionet.org/content/mitdb/1.0.0/) 也提示 analog tape artifacts 与 interchannel timing skew。

### 1.3 标注是怎么来的、什么时候改过

- 初始 beat 标签来自一个斜率敏感的 QRS 检测器（全部先标为 normal）；两名 cardiologist 独立地在纸图上补标漏检、删伪检、改正异常 beat 类型，并加 rhythm、signal-quality 标注与 comment；背对背比较、逐 beat 找出分歧后经 consensus 解决；之后还有一致性审查程序。[Directory §Annotations](https://archive.physionet.org/physiobank/database/html/mitdbdir/intro.htm)；[PhysioNet mitdb 1.0.0 §Methods](https://physionet.org/content/mitdb/1.0.0/)
- 1983 年起，beat 标签从最初位置移到（通常取上通道信号的）滤波后 QRS 的局部主极值，并做相位校正；少数噪声 beat 手工对齐。记录 117 直到 1998 年 3 月才对齐。[Directory §Annotations](https://archive.physionet.org/physiobank/database/html/mitdbdir/intro.htm)
- v1.0.0 里仍能看到的历史修订（部分）：2003-04 记录 119 的 26 个 PVC 标注手工小距离对齐（最多 74 ms）；2008-04 改正 3 个 beat 标签；2010-06 记录 203 两个；2018 年更新 `102.atr`：zero-based 第 1991 号标注从 sample 590296 移到 590262（34 samples，360 Hz 下约 94.4 ms），旧文件保留为 `102-0.atr`。[Directory §Annotations](https://archive.physionet.org/physiobank/database/html/mitdbdir/intro.htm)；[PhysioNet mitdb 1.0.0 §Annotation correction](https://physionet.org/content/mitdb/1.0.0/)
- 本票没有从旧版副本重算，所有计数均指当前 v1.0.0 的 48 个 `.atr`（含 2018 修正）。

## 2. 逐拍标注符号及含义

以下 “含义” 取自 PhysioNet 的 [PhysioBank Annotations](https://archive.physionet.org/physiobank/annotations.shtml) 标准代码表；代码名/数值取自 WFDB 的 [ecgcodes.h](https://github.com/bemoody/wfdb/blob/master/lib/ecgcodes.h)；计数是本票对 v1.0.0 的 48 个 `.atr` 的统计。

### 2.1 Beat annotations（19 个代码在 v1.0.0 中出现 15 个）

| 符号 | WFDB 代码名（数值） | 含义（原文） | v1.0.0 全库计数 |
| --- | --- | --- | ---: |
| N（显示也作 ·） | NORMAL (1) | Normal beat | 75,052 |
| L | LBBB (2) | Left bundle branch block beat | 8,075 |
| R | RBBB (3) | Right bundle branch block beat | 7,259 |
| A | APC (8) | Atrial premature beat | 2,546 |
| a | ABERR (4) | Aberrated atrial premature beat | 150 |
| J | NPC (7) | Nodal (junctional) premature beat | 83 |
| S | SVPB (9) | Supraventricular premature or ectopic beat (atrial or nodal) | 2 |
| V | PVC (5) | Premature ventricular contraction | 7,130 |
| F | FUSION (6) | Fusion of ventricular and normal beat | 803 |
| e | AESC (34) | Atrial escape beat | 16 |
| j | NESC (11) | Nodal (junctional) escape beat | 229 |
| E | VESC (10) | Ventricular escape beat | 106 |
| / | PACE (12) | Paced beat | 7,028 |
| f | PFUS (38) | Fusion of paced and normal beat | 982 |
| Q | UNKNOWN (13) | Unclassifiable beat | 33 |
| B | BBB (25) | Bundle branch block beat (unspecified) | 0 |
| r | RONT (41) | R-on-T premature ventricular contraction | 0 |
| n | SVESC (35) | Supraventricular escape beat (atrial or nodal) | 0 |
| ? | LEARN (30) | Beat not classified during learning | 0 |

- 合计 109,494 个 beat-type 标注；15 个出现过的符号加 4 个未出现的 code 等于标准表中 19 个 beat 代码。
- Directory 的旧符号表把 S 写作 “Supraventricular premature beat”，且没有把 r、n、?、B 列出（旧表以白空间为主，不完整）；以 [PhysioBank Annotations](https://archive.physionet.org/physiobank/annotations.shtml) 为准。

### 2.2 Non-beat annotations（v1.0.0 中实际出现的）

| 符号 | 含义（原文） | v1.0.0 全库计数 |
| --- | --- | ---: |
| + | Rhythm change | 1,291 |
| ~ | Change in signal quality | 616 |
| \| | Isolated QRS-like artifact | 132 |
| x | Non-conducted P-wave (blocked APC) | 193 |
| [ | Start of ventricular flutter/fibrillation | 6 |
| ! | Ventricular flutter wave | 472 |
| ] | End of ventricular flutter/fibrillation | 6 |
| " | Comment annotation | 437 |

- 上表 8 类合计 3,153 个；109,494 + 3,153 = 112,647 = 全部 annotation 数。
- 该标准表还定义了 s（ST segment change）、T（T-wave change）、*（Systole）、D（Diastole）、=（Measurement annotation）、p/t/u（P/T/U wave peak）、^（non-captured pacemaker artifact）、@（link）、( 与 )（waveform onset/end）；v1.0.0 中没有出现这些代码。[PhysioBank Annotations](https://archive.physionet.org/physiobank/annotations.shtml)；本票计数
- Rhythm 不是用逐 beat 符号表达的：节律改变用 `+` 标注，其 `aux` 文本如 `(N`、`(AFIB`、`(AFL`、`(P`（paced）、`(B`、`(T`、`(VT` 等；[PhysioBank Annotations](https://archive.physionet.org/physiobank/annotations.shtml)。节律/信号质量/comment 等非 beat 标注不属于 AAMI 的 5 个 beat 类（见 §3）。
- `~` 与 `|` 的 `subtyp` 位：低 4 位每位对应一个通道的 noise，高位表示对应通道 unreadable；这是 annotator 的主观判断。[PhysioBank Annotations 脚注](https://archive.physionet.org/physiobank/annotations.shtml)
- 标注时间以 “sample number of the sample to which the annotation points” 记录；MIT 二进制格式的编码见 [WFDB annot(5)](https://physionet.org/physiotools/wag/annot-5.htm)。

## 3. AAMI / ANSI EC57 的五类映射、排除与分歧

### 3.1 标准本身与可核查的资料来源

- 标准名：ANSI/AAMI EC57（1998 版，及 ANSI/AAMI EC57:2012/(R)2020 修订版），*Testing and reporting performance results of cardiac rhythm and ST segment measurement algorithms*。当前 ANSI 商店条目见 [ANSI/AAMI EC57:2012 listing](https://webstore.ansi.org/standards/aami/ansiaamiec572012)，1998 版见 [ANSI/AAMI EC57:1998 listing](https://webstore.ansi.org/standards/aami/ansiaamiisoec571998r2008)。**标准正文是付费的，本票没有打开全文**（只看到了官方在线目录/预览页；预览 PDF 下载被 403 拒绝）。
- 本票使用的是与标准配套的 PhysioNet WFDB 参考实现：`bxb` 的 man page 自述 “ANSI/AAMI-standard beat-by-beat annotation comparator”，并说 “bxb is the reference implementation of these algorithms … (see EC38, section 5.2.14, and EC57, section 4.2)”。[bxb(1)](https://physionet.org/physiotools/wag/bxb-1.htm)
- `bxb.c` 的 `amap()` 把 MIT annotation code 映成 AAMI 的 test label，源码见 [wfdb/app/bxb.c](https://github.com/bemoody/wfdb/blob/master/app/bxb.c)（本票读的是 GitHub 上 bemooody/wfdb master 的原文件）；该源码注释说它实现 EC57:1998 的算法。
- 本票也用 PhysioNet 上另一份独立实现 ECG-Kit（Mariano Llamedo Soria）的 [AnnotationFilterConvert.m](https://www.physionet.org/content/ecgkit/1.0/common/AnnotationFilterConvert.m) 做交叉核对。
- 原始论文 de Chazal, O’Dwyer, Reilly (2004), *Automatic Classification of Heartbeats Using ECG Morphology and Heartbeat Interval Features*, IEEE TBME 51(7):1196–1206, DOI [10.1109/TBME.2004.827359](https://doi.org/10.1109/TBME.2004.827359)——论文全文本票未能直接打开（TARA 被 Cloudflare 挡）；其类别映射、DS1/DS2 划片与各类计数用下列二手转录核对：[Silva et al. 2025, arXiv:2503.07276](https://arxiv.org/html/2503.07276) 的表 1、表 2、表 3 与相关正文（该文明确把这些归给 de Chazal [13]）。

### 3.2 五类映射：de Chazal / 常用表与 WFDB `bxb.c` 不完全相同

五类是 N（normal 或 bundle branch block）、S（supraventricular ectopic）、V（ventricular ectopic）、F（fusion）、Q（unknown/unclassifiable）。[de Chazal 2004 摘要（PubMed 15248536）](https://pubmed.ncbi.nlm.nih.gov/15248536)；[arXiv:2503.07276 §3.1](https://arxiv.org/html/2503.07276)

| AAMI 类 | de Chazal 2004 常用映射（据 [arXiv:2503.07276](https://arxiv.org/html/2503.07276) 表 1 的转录） | WFDB [bxb.c](https://github.com/bemoody/wfdb/blob/master/app/bxb.c) `amap()`（SVEB 统计开启，`fflag > 3`） |
| --- | --- | --- |
| N | N, L, R, e, j | N, L, R, B |
| S | A, a, J, S | APC(8)=A, ABERR(4)=a, NPC(7)=J, SVPB(9)=S, NESC(11)=j, AESC(34)=e, SVESC(35)=n |
| V | V, E | PVC(5)=V, RONT(41)=r, VESC(10)=E |
| F | F | FUSION(6)=F |
| Q | /, f, Q | UNKNOWN(13)=Q；并显式把 PACE(12)=/、PFUS(38)=f 与 LEARN(30)=? 也映到 Q |

**已确认的分歧（会影响计数）**

1. **Escape beats（e, j；以及全库计数为 0 的 n）**：de Chazal 常用映射把 e、j 归 N；WFDB `bxb.c` 的 `amap()` 在开启 SVEB 统计时把 NESC(j)、AESC(e)、SVESC(n) 归 S；PhysioNet 的 ECG-Kit 也把 Atrial escape(e)、Nodal escape(j)、Supraventricular escape(n) 归 S。[bxb.c](https://github.com/bemoody/wfdb/blob/master/app/bxb.c)；[AnnotationFilterConvert.m](https://www.physionet.org/content/ecgkit/1.0/common/AnnotationFilterConvert.m)
   - 这正好造成全库 48 条记录的 S 计数差 245：2,781（e,j 归 N）对 3,026（e,j,n 归 S）。差额 = e 16 + j 229。
2. **`bxb.c` 的 S 类只在开启 SVEB 统计时才存在**：`return (fflag > 3 ? 'S' : 'N')`——缺省的 5 类标准报告（`-s`/`-c` 等，`fflag <= 3`）把上述 S 候选全部并入 N；要用 `-S`/`-L`/`-C` 才单列 S。[bxb.c](https://github.com/bemoody/wfdb/blob/master/app/bxb.c)；[bxb(1)](https://physionet.org/physiotools/wag/bxb-1.htm)
3. **起搏（paced）标注**：de Chazal 的常用表把 `/`、`f` 归 Q，但他的评估排除了含起搏心拍的记录（§3.3）。`bxb.c` 为了能跑这些记录，把 PACE、PFUS 映成 Q，并注释 “The AAMI RP excludes records containing paced beats from its reporting requirements. To permit this program to be used with such records, beats which are either paced (type PACE) or fusions of paced and normal beats (type PFUS) are treated in the same way as unknown beats.” LEARN(?) 若出现在测试期也按 Q 处理（应只出现在 test 文件的学习期）。[bxb.c](https://github.com/bemoody/wfdb/blob/master/app/bxb.c)
4. **把 paced 与 Q 分开报，还是并成一个 Q**：[arXiv:2503.07276](https://arxiv.org/html/2503.07276) 表 2 把 “P (pacemaker)” 单列为 8,010（7.32%），另列 Q 33（0.03%）；若并成 AAMI 的 Q 则是 8,010+33=8,043（7.35%）。de Chazal 表 1 的常用写法里 /、f 本来就在 Q。
5. **F 类**：常用映射与 bxb 都把 FUSION(6)=F 单独保留；bxb 不把 F 并到 V。另：PhysioNet ECG-Kit 的注释提供一个可选的 “AAMI2” 方案（N,S,V&F,Q，即 V 与 F 合并），这不是 EC57 五类方案。[AnnotationFilterConvert.m](https://www.physionet.org/content/ecgkit/1.0/common/AnnotationFilterConvert.m)
6. **“unknown” 与 “unclassifiable” 的符号写法**：PhysioNet [PhysioBank Annotations](https://archive.physionet.org/physiobank/annotations.shtml) 用 `Q` 表示 “Unclassifiable beat”；[arXiv:2503.07276](https://arxiv.org/html/2503.07276) 表 1 把 `U` 写作 unclassifiable、`P` 写作 paced（这是该文自己的字母列表，和 MIT-BIH 实际符号 `Q`、`/` 不同；而 MIT-BIH v1.0.0 的 19 个 beat 代码里没有 U、P）。

### 3.3 排除：起搏记录、学习期、非心拍

- 依赖起搏的记录：**102、104、107、217** 共 4 条，Directory 说 “Four of the 48 records (102, 104, 107, and 217) include paced beats.” [Directory §Analog recording and playback](https://archive.physionet.org/physiobank/database/html/mitdbdir/intro.htm)；[PhysioNet mitdb 1.0.0 §Usage Notes](https://physionet.org/content/mitdb/1.0.0/) 也提醒 4 条含 paced beats 的记录在全库中。
- `bxb.c` 注释明确说 AAMI 推荐做法把 “records containing paced beats” 排除在报告要求之外；de Chazal 等因此用剩余的 44 条（去掉 102/104/107/217）。[bxb.c](https://github.com/bemoody/wfdb/blob/master/app/bxb.c)；[arXiv:2503.07276 §4](https://arxiv.org/html/2503.07276)
- 这 4 条的计数（本票 v1.0.0 计数）：102 含 / 2,028、f 56、N 99、V 4；104 含 / 1,380、f 666、Q 18、N 163、V 2；107 含 / 2,078、V 59；217 含 / 1,542、f 260、V 162、N 244。共占 8,761 个 beat-type 标注（其中 paced 8,010、Q 18、N 506、V 227）。
- **前 5 分钟是学习期**：WFDB 程序员指南说 “Any annotations that appear in the first five minutes of an annotation file are treated as belonging to the detector’s learning period, and are not used in the evaluation.” 同页说评测要求 beat 标注与参考相差不超过 150 ms（所以给检测器用时不必精确落在主极值上）。[WFDB Programmer’s Guide: Evaluation of ECG Analyzers](https://www.physionet.org/physiotools/wpg/wpg_67.htm)
- `bxb` 的 `-f` 缺省从记录开始后 5 分钟起比较（默认 `-f 5 minutes`）。[bxb(1)](https://physionet.org/physiotools/wag/bxb-1.htm)
- Directory 的表也分 “entire records” 与 “test periods only (i.e. excluding the first five minutes of each record)”。[Directory §Tables](https://archive.physionet.org/physiobank/database/html/mitdbdir/tables.htm)
- 非 beat 标注（`+`、`~`、`|`、`x`、`[`、`!`、`]`、`"` 等）被 bxb 的 `amap()` 归 `'O'`（non-beat annotations，default 分支），不进入五类 beat 统计。[bxb.c](https://github.com/bemoody/wfdb/blob/master/app/bxb.c)
- 室颤/室扑（VF/FL）片段排除：二手综述 [arXiv:2503.07276 §3.1](https://arxiv.org/html/2503.07276) 说标准推荐排除包含 ventricular flutter/fibrillation 的片段；**本票没有在 EC57 原文中核到这句**，只知 mitdb 有 `[`、`!`、`]` 标注（如记录 207 的 VFL 段）。属未核实项。

## 4. 全库逐类别计数与占比

### 4.1 计数口径

- 对象：v1.0.0 的 48 个 `.atr`，sha256 与官方 [SHA256SUMS.txt](https://physionet.org/files/mitdb/1.0.0/SHA256SUMS.txt) 逐文件一致。
- 方法：按 [WFDB annot(5)](https://physionet.org/physiotools/wag/annot-5.htm) 的 MIT 格式解码（16-bit word：高 6 位 A=type，低 10 位 I=interval；处理 SKIP/NUM/SUB/CHN/AUX；逐条累加 sample 时间）；48 个文件都正常读到 EOF 且时间恰好在 ~30 分钟（~649,800 samples @ 360 Hz）。计数对象是 annotation type 的出现次数，不按 `subtyp`/`chan` 去重。
- “全库” = 48 条记录的全部时长（含前 5 分钟）。**不是** EC57 的 test-period 计数（排除每条前 5 分钟后会略小，本票未算该口径）。

### 4.2 48 条记录全部 beat-type 标注

| AAMI 类 | de Chazal 常用映射（e,j→N） | 占 109,494 | WFDB bxb `amap()`（SVEB 开启，e,j,n→S） | 占 109,494 |
| --- | ---: | ---: | ---: | ---: |
| N | 90,631 | 82.77% | 90,386 | 82.55% |
| S | 2,781 | 2.54% | 3,026 | 2.76% |
| V | 7,236 | 6.61% | 7,236 | 6.61% |
| F | 803 | 0.73% | 803 | 0.73% |
| Q（含 /、f） | 8,043 | 7.35% | 8,043 | 7.35% |
| 合计 | 109,494 | 100% | 109,494 | 100% |

- Q=8,043 的构成：UNKNOWN(Q) 33 + PACE(/) 7,028 + PFUS(f) 982；若把 paced 拆出单列：pacemaker 8,010（7.32%），Q 33（0.03%）。
- 参照：二手综述 [arXiv:2503.07276](https://arxiv.org/html/2503.07276) 表 2 印的是 Normal 90,631（82.78%）、SVEB 2,781（2.54%）、VEB 7,236（6.60%）、F 803（0.73%）、P (pacemaker) 8,010（7.32%）、Q 33（0.03%）、Total 109,494。其论文的计数与本票按 de Chazal 映射的计数**逐个相同**（只有个别百分比四舍五入差 0.01，例如 90,631/109,494=82.77%，论文印 82.78%、7,236/109,494=6.61% 论文印 6.60%）。

### 4.3 排除起搏 4 条后的 44 条（de Chazal 常用映射）

| 集合 | N | S | V | F | Q | 合计 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 44 条（去 102/104/107/217） | 90,125 (89.47%) | 2,781 (2.76%) | 7,009 (6.96%) | 803 (0.80%) | 15 (0.01%) | 100,733 |
| DS1（22 条） | 45,866 (89.90%) | 944 (1.85%) | 3,788 (7.42%) | 415 (0.81%) | 8 (0.02%) | 51,021 |
| DS2（22 条） | 44,259 (89.03%) | 1,837 (3.70%) | 3,221 (6.48%) | 388 (0.78%) | 7 (0.01%) | 49,712 |

- 本票直接算出的 DS1/DS2 计数与 [arXiv:2503.07276](https://arxiv.org/html/2503.07276) 表 3（该文称取自 de Chazal [13]）逐格相同：DS1 45,866 / 944 / 3,788 / 415 / 8 / 51,021；DS2 44,259 / 1,837 / 3,221 / 388 / 7 / 49,712；和 90,125 / 2,781 / 7,009 / 803 / 15 / 100,733。
- DS1 = 101, 106, 108, 109, 112, 114, 115, 116, 118, 119, 122, 124, 201, 203, 205, 207, 208, 209, 215, 220, 223, 230；DS2 = 100, 103, 105, 111, 113, 117, 121, 123, 200, 202, 210, 212, 213, 214, 219, 221, 222, 228, 231, 232, 233, 234。[arXiv:2503.07276 §4](https://arxiv.org/html/2503.07276)（转述 de Chazal 2004）
- 该综述也指出记录 201 和 202（同一受试者）被放在不同的 DS 集合中；PhysioNet 页面则说受试者独立时 201/202 应放同一 partition。[arXiv:2503.07276 §4](https://arxiv.org/html/2503.07276)；[PhysioNet mitdb 1.0.0 §Usage Notes](https://physionet.org/content/mitdb/1.0.0/)
- 注意：以上 44 条表按 de Chazal 的 e,j→N 映射。若按 bxb `amap()` 的 SVEB 开启口径，44 条中的 S 会多 245、N 少 245（本票未单列该表的 44 条版本；全库差异见 §4.2）。
- 本票没有从公开来源找到 de Chazal 完整 48 条表（他把 4 条起搏记录排除）之外的其它“官方”逐类计数；PhysioNet 官方只给总数约 110,000，不给逐类表。Directory 1997 的逐记录符号表是旧版且未按 AAMI 合并，本票未用它做分母。

## 5. 常被忽略的事实

1. **标注的 sample 点是人为对齐的 R 峰/局部主极值，不是精确的 R 波生理峰值定义**：1983 年后所有 beat 标签移到（通常取上通道信号的）滤波后 QRS 的 major local extremum 并做了相位校正；更早版本有些 label 在 R 峰，人为插入的不总在峰上；记录 117 在 1998 年 3 月才对齐；2003 年 119 的 26 个 PVC 被手工移了最多 74 ms。[Directory §Annotations](https://archive.physionet.org/physiobank/database/html/mitdbdir/intro.htm)
2. **2018 的 102.atr 修正改了标注位置**：零基第 1991 号从 sample 590296 移到 590262（34 samples ≈ 94.4 ms @360 Hz）；旧副本是 `102-0.atr`。[PhysioNet mitdb 1.0.0](https://physionet.org/content/mitdb/1.0.0/)
3. **评测匹配窗口 150 ms**：WFDB 指南说检测器的 beat 位置只要在参考的 150 ms 内即算匹配；`bxb` 的 `-w` 缺省 0.15 s。用 EXACT sample 相等当匹配标准不是 EC57 的口径。[WFDB Programmer’s Guide](https://www.physionet.org/physiotools/wpg/wpg_67.htm)；[bxb(1)](https://physionet.org/physiotools/wag/bxb-1.htm)
4. **学习期**：前 5 分钟按 EC57/WFDB 评测口径不算（见 §3.3），因此“全库计数”和“EC57 评测集计数”不是同一分母。[WFDB Programmer’s Guide](https://www.physionet.org/physiotools/wpg/wpg_67.htm)
5. **`isqrs()` 不是“beat type 过滤器”**：WFDB [ecgmap.h](https://github.com/bemoody/wfdb/blob/master/lib/ecgmap.h) 的 `wfdb_qrs[]` 对 30 LEARN、31 FLWAV（`!`，室扑波，不是心拍）、34 AESC、35 SVESC、38 PFUS 等也返回真；按它过滤会把 `!` 等非 beat 混进来。是否算 beat 应按 AAMI beat class 过滤而不只看 isqrs。
6. **信号质量与噪声**：v1.0.0 有 616 个 `~`（signal quality change，`subtyp` 指示哪个通道 noisy/unreadable）和 132 个 `|`（isolated QRS-like artifact，形态像 QRS 的孤立伪迹）；后者不是 beat。另有 193 个 `x`（non-conducted P-wave）等。[PhysioBank Annotations](https://archive.physionet.org/physiobank/annotations.shtml)；本票计数
7. **噪声/伪迹不是假设的**：PhysioNet 的 [MIT-BIH Noise Stress Test Database](https://physionet.org/content/nstdb/1.0.0/) 由 118、119 两条干净记录加校准噪声构成，三种噪声记录分别以 baseline wander（`bw`）、muscle/EMG artifact（`ma`）、electrode motion artifact（`em`）为主；页面说 electrode motion artifact 常被认为最难，因为可模拟 ectopic beats。它是独立派生数据集，不是 mitdb 的一部分。[NSTDB 1.0.0](https://physionet.org/content/nstdb/1.0.0/)
8. **模拟磁带伪迹**：通道间 skew 最高 40 ms；wow/flutter 与多个机械频率伪迹（最强约 0.167 Hz）；部分记录以 2 倍速数字化，因而 60 Hz 噪声在记录中出现在 30 Hz 及其倍数。[Directory §Analog recording and playback / §Digitization](https://archive.physionet.org/physiobank/database/html/mitdbdir/intro.htm)；[PhysioNet mitdb 1.0.0 §Usage Notes](https://physionet.org/content/mitdb/1.0.0/)
9. **类别比例不是患病率**（见 §1.1）：25 条是刻意为少见心律失常选的，且 4 条起搏记录若保留会显著改变 Q/paced 的占比。[PhysioNet mitdb 1.0.0 §Usage Notes](https://physionet.org/content/mitdb/1.0.0/)

## 6. 未能核实 / 备注

- ANSI/AAMI EC57:2012（及 1998 版）正文付费且本次未取得：五类名称、映射、排除规则的“标准原文”措辞没有逐字核到；本票的映射依据是 WFDB `bxb.c`/`bxb(1)`（自称 EC57 参考实现）、ECG-Kit 代码、以及二手转录的 de Chazal 映射。EC57:2012 与 EC57:1998 在类别映射上是否有字面修订未核。
- de Chazal 2004 的 PDF（TARA 链接）被 Cloudflare 拦截未能直接打开；表I/表III 的数值与映射是经 [arXiv:2503.07276](https://arxiv.org/html/2503.07276) 的转录核对的；但 DS1/DS2 的数值与本票独立统计逐格一致（§4.3），全库计数也与该文表 2 一致（§4.2）。
- “排除 VF/室扑片段”的 EC57 原文要求未核到（只看到二手综述的说法）；本票只确认 mitdb 中确有 `[`、`!`、`]` 标注（如 207 的 VFL 段）。
- 未计算 EC57 test-period 口径（去前 5 分钟）的逐类计数；未对每条记录做 SNR/基线漂移的定量汇总；未复核 Directory 1997 表与 v1.0.0 逐记录计数的差异。
- 归类细节提醒：de Chazal 的口径下 `N` 包含 e,j（16+229 个）；bxb/ECG-Kit 把它们归 S。任何公开“MIT-BIH 类别计数”如果不说用的是哪套映射、包不包含 paced 记录、有没有去掉前 5 分钟，数字就不会一致（本节及 §3.2 已列出可复现的差异来源）。
