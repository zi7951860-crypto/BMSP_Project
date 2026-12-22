# Patient-Independent Heartbeat Classification on MIT-BIH Using Morphology and RR-Interval Features

| Cover field | Value |
|---|---|
| Course | Biomedical Signal Processing |
| Name | [Student Name] |
| Student ID | [Student ID] |
| Project title | Patient-Independent Heartbeat Classification on MIT-BIH Using Morphology and RR-Interval Features |
| Date | 2027-01-04 |

Repository: https://github.com/zi7951860-crypto/BMSP_Project

## Abstract

Automatic classification of individual heartbeats in ambulatory electrocardiogram (ECG) must cope with strong class imbalance and with differences between patients. This report studies a reproducible, patient-independent three-class (N, S, V) heartbeat classification pipeline on the MIT-BIH Arrhythmia Database. We use the 44 non-pacemaker records of the de Chazal et al. (2004) benchmark and move record 202 from DS2 to DS1 so that records 201 and 202, which come from the same subject, are in the same partition (DS1: 23 records, 52,688 beats; DS2: 21 records, 47,140 beats). Each record is band-pass filtered at 0.5-40 Hz, cut into 216-sample beats centred on the expert beat annotations, z-scored per beat and lead, and described by 20 morphology features and 5 RR-interval features. A RandomForest model (400 trees, maximum depth 24, balanced class weights) was selected by record-grouped five-fold cross-validation on DS1 only. On the held-out DS2 set it reached a macro-F1 of 0.6687 (95% record-level bootstrap CI 0.6266-0.7771) and an accuracy of 0.9555. Ventricular ectopic beats reached a sensitivity of 0.9403 and a positive predictive value of 0.9409, meeting the pre-specified soft target of 0.75 for both, whereas supraventricular ectopic beats remained difficult to detect (Se 0.0483, PPV 0.6099, F1 0.0895). A HistGradientBoosting comparator achieved a higher macro-F1 (0.7621), and adding RR features to morphology increased macro-F1 from 0.5877 to 0.6687. These results suggest that simple interpretable features can identify ventricular ectopic beats well but are not sufficient for supraventricular ectopic beat detection. The code and all generated results are available at https://github.com/zi7951860-crypto/BMSP_Project.

**Keywords:** arrhythmia; heartbeat classification; MIT-BIH; patient-independent evaluation; RR interval; random forest; class imbalance

## 1. Introduction

### 1.1 Background and motivation

Electrocardiography records the electrical activity of the heart. An arrhythmia is an abnormality of the rate or rhythm of the heartbeat, and its detection is a core task in biomedical signal processing. A practical automatic analyser must assign each detected heartbeat to a clinically meaningful category using the morphology of the beat and its timing relative to the surrounding beats. Two properties make this difficult on real ambulatory recordings. First, normal beats are far more frequent than abnormal ones, so a classifier may obtain a high accuracy while missing the abnormal cases that matter. Second, ECG morphology and heart rate differ between patients, so a model evaluated on beats from the same patients that it was trained on can look much better than it is.

The MIT-BIH Arrhythmia Database [1] is the standard public benchmark for this problem. It contains 48 half-hour two-lead ambulatory ECG records from 47 subjects, sampled at 360 Hz, with cardiologist beat-level annotations. The database has a widely used inter-patient protocol proposed by de Chazal et al. [2]: 44 non-pacemaker records are divided into two sets, DS1 and DS2, of 22 records each; DS1 is used to select a classifier configuration and DS2 is used for a single independent assessment. The protocol is attractive because it approximates the situation in which a new patient is seen after training.

### 1.2 Research question and contributions

This project asks: **How well can an interpretable pipeline based on beat-morphology and RR-interval features classify individual heartbeats into arrhythmia classes under patient-independent evaluation on MIT-BIH?** The task is beat-level classification into three primary classes: normal (N), supraventricular ectopic (S), and ventricular ectopic (V). The classes F (fusion) and Q (unknown) are excluded from the primary task because they are very rare in the 44 selected records (803 and 15 beat annotations, respectively).

Our contributions are: (i) a fully reproducible pipeline that starts from raw PhysioNet WFDB records and ends with tables, figures and this report; (ii) a patient-disjoint primary split that corrects the known 201/202 same-subject issue of the original de Chazal split, together with the original 22/22 split as an appendix comparison; (iii) an honest evaluation of three classical models, a feature-set ablation, record-level bootstrap confidence intervals, and a per-record error analysis. We report a clear positive result for ventricular ectopic beats and a clear negative result for supraventricular ectopic beats rather than hiding the latter.

### 1.3 Related work

de Chazal et al. [2] used 44 non-pacemaker records and a 22/22 DS1/DS2 partition. Their features combined ECG morphology, heartbeat interval and RR-interval information, and a statistical classifier was selected from 12 candidate configurations on DS1. The abstract reports SVEB sensitivity 75.9%, PPV 38.5% and false positive rate 4.7%, and VEB sensitivity 77.7%, PPV 81.9% and false positive rate 1.2%. Their results are the main reference point for the present report.

Later studies have used the same database with different class sets and models. Garcia et al. [8] reported a three-class (N/S/V) inter-patient study, while Mousavi et al. [9] used four classes (N/S/V/F) and compared intra-patient and inter-patient evaluation; they report that intra-patient beat classification is biased and that inter-patient results are more realistic. The number of classes, the lead configuration, the exclusion of the first five minutes and the evaluation metric therefore differ among papers. ANSI/AAMI EC57 [7] recommends reporting per-class sensitivity, false positive rate and positive predictive value (PPV) for arrhythmia detectors, rather than relying on overall accuracy alone. These recommendations motivate the per-class metric set used here.

The PhysioNet MIT-BIH v1.0.0 usage notes [1] point out that records 201 and 202 come from the same subject and should be assigned to the same partition for subject-independent evaluation. The original DS1/DS2 split places 201 in DS1 and 202 in DS2. We therefore use a corrected primary split that moves 202 to DS1, and report the original split separately in the appendix.

## 2. Data and Methods

### 2.1 Data acquisition and annotation understanding

The MIT-BIH Arrhythmia Database v1.0.0 [1] contains 48 half-hour, two-channel ambulatory ECG recordings from 47 subjects (25 men aged 32-89 and 22 women aged 23-89), collected at Beth Israel Hospital between 1975 and 1979. Each channel is sampled at 360 Hz with 11-bit resolution over a nominal ±5 mV range. Twenty-three records were chosen randomly from about 4,000 Holter recordings and 25 were selected to include uncommon but clinically important arrhythmias. Because of this selection, the class proportions of the database are not an estimate of arrhythmia prevalence in the general population [1].

Four records (102, 104, 107 and 217) contain paced beats and are excluded, leaving 44 records with 100,733 beat annotations. Most records use modified lead II (MLII) and V1, but the second lead varies (V2, V4, V5) in several records, record 100 uses MLII + V5, and record 114 has the two channels reversed [1]. Both available channels are used throughout; no lead-specific correction is applied. Beat annotation sample positions are aligned to the major local extremum of the filtered QRS complex (usually the R peak), rather than to a mathematically defined R-peak maximum [1].

### 2.2 Label scheme

Following the de Chazal mapping [2], the annotation symbols are grouped into the five AAMI super-classes (EC57 [7]): N = {N, L, R, e, j}; S = {A, a, J, S}; V = {V, E}; F = {F}; Q = {/, f, Q}. (The four beat codes B, r, n and ? never occur in this version and are mapped harmlessly.) Two mapping conventions matter for reproducibility: escape beats e and j are assigned to N here, as in de Chazal's common table, whereas the WFDB bxb reference implementation maps them to S (245 beats in the 44 records). We follow de Chazal so that our class counts match the published partition. After excluding F and Q from the primary task, the 44 records contain N 90,125, S 2,781 and V 7,009 beats.

Two additional exclusions define the input to the classifier. First, F and Q beats are removed (803 F and 15 Q beats in 44 records). Second, the first and last beat of every record are discarded (88 beats: N 83, S 2, V 2, F 1). The resulting primary dataset contains 99,828 N/S/V beats: N 90,042, S 2,779, V 7,007. Non-beat annotations (rhythm changes, noise markers, flutter waves, etc.) were never used as samples. Noise annotations were not used to remove nearby beats in the baseline.

### 2.3 Preprocessing and beat segmentation

Each whole record (both leads) is passed through a third-order zero-phase Butterworth band-pass filter with cut-offs 0.5 Hz and 40 Hz, implemented with scipy.signal.butter(... output="sos") and scipy.signal.sosfiltfilt. No notch filter and no wavelet or median denoising are applied. We note that analog tape artifacts (including inter-channel skew of up to about 40 ms) exist in this database [1] but were not corrected in this baseline pipeline.

Beat locations are the expert annotation sample positions. For each retained beat we cut a 216-sample window: 72 samples (200 ms) before the annotation sample and 144 samples (400 ms) after it, i.e. [center-72, center+144). At 360 Hz this is about 600 ms of signal, with the R index at position 72 of the window. The window is long enough to contain the P wave, QRS complex and T wave. Each window is then z-scored separately for each lead: the mean of the 216 samples is subtracted and the result is divided by their population standard deviation (ddof=0). The window standard deviation is therefore 1 by construction and is not used as a feature. The resulting array has shape 99,828 x 216 x 2 (float32) and no missing values.

### 2.4 Feature extraction

All features are computed from the z-scored 216-sample beat window and from adjacent annotation times. There are 25 features: 10 morphology features per lead (20 in total) and 5 RR-interval features.

Per-lead morphology features (lead1 = first WFDB channel, lead2 = second channel): `r_amp` (value at the R index); `win_max` and `win_min` (window maximum and minimum); `qrs_width_ms` (width of the region whose absolute amplitude is at least half the largest absolute amplitude in a ±100 ms search window around R); `qrs_energy` (sum of squared z-scores in that ±100 ms window); `max_up_slope` and `max_down_slope` (largest positive / most negative first difference of the z-scored window, per sample); `skew` and `kurtosis` (shape moments of the window); `t_amp` (signed value at the largest absolute deviation in the R+200 to R+400 ms segment).

RR-interval features: `rr_prev_ms` and `rr_next_ms` (time from the previous / to the next beat annotation), `rr_ratio` = rr_prev / rr_next, `hr_bpm` = 60000 / rr_prev, and `rr_diff_ms` = rr_next - rr_prev. The adjacent beat samples include the discarded first/last beat as neighbours, so the first and last retained beats still have valid RR features. Missing values: none.

### 2.5 Classifiers and model selection

We compared three scikit-learn [4] models with the same features, the same splits and the same metrics: RandomForest (main), HistGradientBoosting and LogisticRegression (comparators). All classifiers use `class_weight="balanced"` and `random_state=42`; the decision rule is the default argmax of the predicted class probabilities (no per-class threshold tuning). The main model is RandomForest; the other two models are treated as comparators and are not used to change the main model after seeing DS2.

The RandomForest grid used n_estimators in {200, 400} and max_depth in {None, 24}. The HistGradientBoosting grid used learning_rate in {0.05, 0.1} and max_iter in {200, 400}, with early_stopping=False. The LogisticRegression grid used alpha in {0.1, 1.0, 10.0} inside a pipeline whose StandardScaler is fitted only on the training folds (in scikit-learn 1.10 alpha = 1/C replaces the former C parameter). The full grid therefore contains 11 configurations; each configuration is evaluated on the same five record-grouped folds of DS1 (55 runs in total). Hyperparameters are ranked by the pooled out-of-fold (OOF) macro-F1 on DS1. The selected main configuration is the best RandomForest configuration.

### 2.6 Validation protocol, metrics and pre-registration

The original de Chazal split has DS1 = 22 records and DS2 = 22 records [2]. Because records 201 and 202 come from the same subject [1], the primary split used for all main results moves record 202 from DS2 into DS1. DS1 then contains 23 records and 52,688 beats (N 47,883, S 998, V 3,807), and DS2 contains 21 records and 47,140 beats (N 42,159, S 1,781, V 3,200). The original 22/22 partition is evaluated only as an appendix comparison (DS1 50,555 beats; DS2 49,273 beats).

Within DS1 we use five record-grouped folds from splits/splits.json: every fold holds out complete records (validation sizes 5, 5, 5, 4 and 4 records; validation beat counts 10,426, 12,312, 12,127, 9,249 and 8,574), and training uses the remaining DS1 records only. No record appears in both the training and validation part of a fold. The DS2 records were never used to fit, select or tune anything; DS2 was scored once, after the configuration was selected and after the models were retrained on all of DS1.

Metrics follow EC57 [7] and our analysis plan: per-class sensitivity (Se), PPV, F1 and false positive rate (FPR = FP / (FP + TN)), support, a 3x3 confusion matrix, macro-F1 (unweighted mean of the three per-class F1 values) and accuracy for reference only. For the main DS2 result we report 95% confidence intervals obtained by a record-level percentile bootstrap: 1,000 resamples with replacement of the 21 DS2 records (seed 42), each resample pooling all beats of the sampled records and recomputing the metrics.

**Pre-registration statement.** The evaluation plan (main model RandomForest, primary corrected split, feature sets, metrics, bootstrap procedure and soft target) was fixed before primary DS2 was scored. All results obtained on DS2 are reported as produced. The soft target (VEB Se and PPV both at least 0.75) is a target, not a filter for which results are shown. No repeated tuning and no threshold selection were performed on DS2.

Software: Python 3.12.10 with NumPy 2.5.5 [5], SciPy 1.18.1 [6], scikit-learn 1.10.0 [4], WFDB 6.3.0 [3], Matplotlib 3.11.2 [10] and pandas 3.1.2 [11]. The repository contains the code, the split files and all result files; `python -m bmsp check` runs 100 self-checks on the data, splits, predictions and report files.

## 3. Results

### 3.1 Dataset and splits

Table 1 summarizes the two partitions and their class counts. The primary DS2 test set has 47,140 beats: 42,159 N (89.4%), 1,781 S (3.8%) and 3,200 V (6.8%).

**Table 1. Dataset and splits.**

| Split | Records | Beats | N | S | V |
|---|---:|---:|---:|---:|---:|
| primary DS1 | 23 | 52,688 | 47,883 | 998 | 3,807 |
| primary DS2 | 21 | 47,140 | 42,159 | 1,781 | 3,200 |
| original DS1 | 22 | 50,555 | 45,824 | 943 | 3,788 |
| original DS2 | 22 | 49,273 | 44,218 | 1,836 | 3,219 |

### 3.2 Main result on the held-out DS2 set

Table 2 gives the main result of the selected RandomForest model (rf_04: n_estimators=400, max_depth=24). Its pooled out-of-fold macro-F1 during DS1 cross-validation was 0.5993 (accuracy 0.9430). On DS2 the model reached a macro-F1 of 0.6687 (95% CI 0.6266-0.7771) and an accuracy of 0.9555 (95% CI 0.8953-0.9893).

**Table 2. Main results on primary DS2 (RandomForest rf_04; 95% record-bootstrap CI).**

| Class | Support | Se (95% CI) | PPV (95% CI) | F1 (95% CI) | FPR (95% CI) |
|---|---:|---|---|---|---|
| N | 42,159 | 0.9949 (0.9902-0.9982) | 0.9576 (0.8933-0.9932) | 0.9759 (0.9415-0.9945) | 0.3726 (0.0837-0.6911) |
| S | 1,781 | 0.0483 (0.0027-0.2768) | 0.6099 (0.1611-0.8106) | 0.0895 (0.0054-0.4035) | 0.0012 (0.0003-0.0025) |
| V | 3,200 | 0.9403 (0.9097-0.9688) | 0.9409 (0.8169-0.9814) | 0.9406 (0.8715-0.9679) | 0.0043 (0.0014-0.0086) |

The model met the pre-specified soft target for ventricular ectopic beats: Se 0.9403 and PPV 0.9409, both above 0.75, with bootstrap lower bounds 0.9097 and 0.8169. In contrast, performance on supraventricular ectopic beats was very low: only 86 of the 1,781 S beats were classified correctly (Se 0.0483); 1,681 S beats were classified as N and 14 as V. The N class had high Se and PPV (0.9949 and 0.9576), but its FPR was 0.3726 because most S beats and a few V beats were counted as false positives for N. The confusion matrix (rows = true N, S, V) is shown in Figure 1: [[41,945, 39, 175], [1,681, 86, 14], [175, 16, 3,009]].

![Figure 1. Confusion matrix, primary DS2 (21 records, 47,140 beats).](../figures/fig1_confusion_matrix.png)

**Figure 1.** Confusion matrix of the main model on primary DS2 (counts; row percentages in parentheses).

### 3.3 Model comparison and feature-set ablation

Table 3 and Figure 2 compare the three models and the feature-set ablations on DS2. During DS1 cross-validation the best configurations had pooled macro-F1 values of 0.5993 (RandomForest rf_04), 0.5868 (HistGradientBoosting hgb_04) and 0.5133 (LogisticRegression lr_03). On DS2, however, the HistGradientBoosting comparator achieved a substantially higher macro-F1 (0.7621 versus 0.6687), with accuracy 0.9632 versus 0.9555; it detected many more S beats (Se 0.2223, PPV 0.8049, F1 0.3484) while also improving V (Se 0.9622, PPV 0.9538, F1 0.9580). LogisticRegression reached macro-F1 0.6596 (accuracy 0.8850).

**Table 3. Model comparison and feature-set ablations on DS2.**

| Variant | Features | Macro-F1 | Accuracy | F1 N | F1 S | F1 V |
|---|---:|---:|---:|---:|---:|---:|
| model: random_forest (main) | 25 | 0.6687 | 0.9555 | 0.9759 | 0.0895 | 0.9406 |
| model: hist_gradient_boosting | 25 | 0.7621 | 0.9632 | 0.9799 | 0.3484 | 0.9580 |
| model: logistic_regression | 25 | 0.6596 | 0.8850 | 0.9395 | 0.2092 | 0.8301 |
| ablation: morphology_plus_rr (full) | 25 | 0.6687 | 0.9555 | 0.9759 | 0.0895 | 0.9406 |
| ablation: morphology_only | 20 | 0.5877 | 0.9335 | 0.9636 | 0.0066 | 0.7928 |
| ablation: lead1_only | 15 | 0.6786 | 0.9517 | 0.9748 | 0.1486 | 0.9124 |
| ablation: lead2_only | 15 | 0.6143 | 0.9249 | 0.9622 | 0.1308 | 0.7498 |

![Figure 2. Model comparison and feature-set ablation on DS2.](../figures/fig2_model_comparison_ablation.png)

**Figure 2.** Model comparison (left) and feature-set ablation (right) on DS2; bars show macro-F1, F1 for S and F1 for V.

Removing the five RR-interval features lowered macro-F1 from 0.6687 to 0.5877, lowered F1 for V from 0.9406 to 0.7928 and almost eliminated S detection (F1 0.0895 to 0.0066). The single-lead variants retained all RR features: lead1-only (10 lead1 morphology + 5 RR features) reached macro-F1 0.6786, slightly above the full 25-feature model, mainly through a higher F1 for S (0.1486 versus 0.0895) but a lower F1 for V (0.9124 versus 0.9406); lead2-only reached 0.6143. These single-lead comparisons were exploratory: the selection metric from DS1 cross-validation was the full-feature set, and no DS2 result was used to change the model.

### 3.4 Error analysis

Of the 47,140 DS2 beats, 2,100 were misclassified (overall error rate 4.45%). The confusion pairs (true to predicted) are dominated by S to N: 1,681 beats. N to V and V to N each account for 175 errors; the remaining pairs are N to S (39), V to S (16) and S to V (14). Thus, almost all of the macro-F1 loss comes from the S class rather than from N/V confusion.

Figure 3 shows the per-record error rate. The errors are concentrated in a small number of records: record 232 has 1,778 beats and 1,381 errors (77.7%; of its 1,381 S beats, 1,371 were predicted as N, 9 as V and only 1 was correct). The next worst records are 222 (6.29%, 156/2,481), 200 (3.66%, 95/2,597), 105 (3.51%, 90/2,565) and 228 (3.17%, 65/2,051). Because record 232 contains 1,381 of the 1,781 DS2 S beats (77.5%), the S-class estimates are dominated by this single record; this also explains the very wide bootstrap interval for S sensitivity (0.0027-0.2768).

![Figure 3. Per-record error rate on primary DS2.](../figures/fig3_per_record_error_rate.png)

**Figure 3.** Per-record error rate of the main model on primary DS2; the dashed line is the overall error rate (4.45%).

### 3.5 Original 22/22 split and comparison with the literature

As an appendix comparison, the main RandomForest configuration was also trained on the original de Chazal DS1 (22 records, 50,555 beats) and evaluated on the original DS2 (22 records, 49,273 beats), which contains record 202 and thus splits the same subject 201/202 across the two sets. It reached macro-F1 0.6659 and accuracy 0.9553. The per-class results (Table A1) are close to the primary split: SVEB Se 0.0474, PPV 0.5029, F1 0.0866; VEB Se 0.9382, PPV 0.9321, F1 0.9351.

Table A1 also lists the de Chazal et al. (2004) abstract values [2] beside our original-split numbers. These numbers are not directly comparable: de Chazal's 5-class task (N/S/V/F/Q) differs from our 3-class task, and the feature sets and classifiers differ. For example, their SVEB Se is 0.7590 but their SVEB PPV is only 0.3850, and their VEB Se/PPV are 0.7770/0.8190. We therefore present this table as context, not as a claim to outperform the published baseline. Table A2 summarizes the main comparability differences.

## 4. Discussion

### 4.1 Did the model meet the soft target?

Yes, for ventricular ectopic beats. The pre-specified soft target was VEB Se and PPV of at least 0.75 on DS2. The main RandomForest reached Se 0.9403 (95% CI 0.9097-0.9688) and PPV 0.9409 (95% CI 0.8169-0.9814); both lower confidence bounds exceed 0.75. Accuracy alone would have hidden the main failure: 0.9555 accuracy with an S-class F1 of 0.0895. This is exactly why we report per-class measures.

### 4.2 Why is SVEB classification so hard?

Three factors are visible in the data. First, the class imbalance is severe: DS2 has 42,159 N beats but only 1,781 S beats (3.8%). Even with class_weight="balanced", a RandomForest can reduce its weighted loss by rarely predicting S; in total only 141 beats were predicted as S, of which 86 were correct. Second, supraventricular ectopic beats often have a QRS morphology very similar to normal beats, with the abnormality carried mainly by prematurity and by a P wave that may be small or absent; morphology features alone therefore have little to separate S from N. Third, the S support is concentrated: record 232 contains 1,381 of the 1,781 S beats (77.5%) and accounts for 1,380 of the 1,695 missed S beats (81%). The S estimate therefore reflects one hard record more than a broad property of the class. Even de Chazal et al. [2] reported a low SVEB PPV (38.5%) in a 5-class task, so S is known to be the difficult class.

### 4.3 What do the RR features add?

The ablation gives a clear answer: removing the five RR features decreases macro-F1 from 0.6687 to 0.5877, F1 for V from 0.9406 to 0.7928, and F1 for S from 0.0895 to 0.0066. This is consistent with the physiology: ventricular ectopic beats are premature and are followed by a compensatory pause, so interval timing carries strong discriminative information. The single-lead variants give a mixed picture: lead1-only (all RR features plus lead1 morphology) reaches 0.6786, slightly higher than the full set, while lead2-only reaches 0.6143. With only 21 test records, differences of about 0.01 in macro-F1 are not decisive; we report them as exploratory and do not select the best test-set ablation post hoc.

### 4.4 Why did HistGradientBoosting outperform the primary RandomForest?

The most important honest finding of this study is that model ranking on DS1 cross-validation did not transfer to DS2. On CV, RandomForest rf_04 had a higher pooled OOF macro-F1 than HistGradientBoosting hgb_04 (0.5993 versus 0.5868). On DS2 the order reversed: HGB reached 0.7621 versus 0.6687. HGB was particularly better for S (F1 0.3484 vs 0.0895, Se 0.2223 vs 0.0483) and slightly better for V (F1 0.9580 vs 0.9406).

There are several plausible explanations: boosting may exploit weak non-linear interactions among morphology and interval features; the CV spread across folds was large (the selected RF's fold macro-F1 ranged from 0.4716 to 0.6548), so differences of about 0.01 on DS1 are within selection uncertainty; and 21 DS2 records are a small sample. Once DS2 was scored, it was too late to switch the main model without turning the single evaluation into model selection on test. We therefore kept the pre-registered main model and report HGB as a comparator. This result should be read as a caution about relying on a single small CV for model choice, not as a reason to silently change the protocol.

### 4.5 What does the error analysis show?

Almost all errors are S to N: 1,681 of the 2,100 errors. The symmetric N to V and V to N pairs (175 each) indicate a small but genuine difficulty at the N/V boundary; remaining errors are minor. The per-record analysis identifies record 232 (77.7% error) as the main driver, followed by records 222 (6.29%) and 200 (3.66%). We did not remove record 232 after seeing its result; doing so would be cherry-picking. Instead, the wide S confidence interval and the error breakdown make the uncertainty explicit. For a future version, this record should be inspected for unusual morphology, annotation ambiguity or lead configuration before any modeling change is attempted.

### 4.6 Differences from de Chazal et al. (2004)

Our numbers are not directly comparable with those of de Chazal et al. [2]. They used five AAMI classes, all 22 original DS2 records and a different feature set and statistical classifier. We use three classes (N/S/V), exclude F/Q, move record 202 to DS1 to avoid the same-subject split, and use a RandomForest with 25 handcrafted features and per-beat z-scoring. Our VEB Se/PPV (0.9403/0.9409) are higher than their abstract values (0.7770/0.8190), but our SVEB Se (0.0483) is much lower than theirs (0.7590). The original 22/22 split result (macro-F1 0.6659) is close to the primary result, which suggests that moving 202 has only a small effect on our own metrics. Any comparison across papers must first align the class set, split, leads, exclusion of the first five minutes and metric definition; Table A2 lists the differences.

### 4.7 Limitations

This study has several limitations. (i) Only one public database (44 records) is used; no external validation was performed. (ii) The primary task has only three classes; F (fusion) and Q (unknown) are excluded, so the model cannot recognise them. (iii) SVEB detection is very weak (F1 0.0895), and the estimate is dominated by record 232. (iv) The DS2 test set has only 21 records; the record-bootstrap confidence intervals are correspondingly wide. (v) Only a small hyperparameter grid was searched, and no deep representation learning, threshold optimization, resampling or cost-sensitive decision rule was evaluated. (vi) The first five minutes of every record are included; a detector-oriented EC57 evaluation would exclude the learning period. (vii) We did not remove beats flagged by noise annotations, and the baseline assumes expert R-peak positions rather than autonomous R-peak detection. (viii) HistGradientBoosting outperformed the pre-registered main model on DS2; the CV-based selection was therefore not reliable with 23 DS1 records. (ix) No formal significance tests were performed; the bootstrap intervals are descriptive.

## 5. Conclusion

Under a patient-independent evaluation on MIT-BIH, an interpretable pipeline using 20 beat-morphology features and 5 RR-interval features classified N/S/V heartbeats with macro-F1 0.6687 on the corrected 21-record DS2 set. Ventricular ectopic beats were detected well (Se 0.9403, PPV 0.9409), meeting the pre-specified soft target, while supraventricular ectopic beats were not (Se 0.0483, F1 0.0895). Adding RR-interval features improved macro-F1 from 0.5877 to 0.6687, and a HistGradientBoosting comparator reached a higher macro-F1 (0.7621), showing that model choice is uncertain at this dataset size.

The main contribution is a fully reproducible, honest evaluation: a corrected patient-disjoint split, record-grouped cross-validation restricted to DS1, a single DS2 assessment with record-level bootstrap intervals, and a complete error analysis. The negative S-class result is a useful boundary: simple morphology plus RR features are not enough for SVEB detection. Future work should focus on SVEB-specific features or subclasses, carefully validated resampling or threshold strategies on DS1, stronger sequence models, and external validation on other ECG datasets.

## Data Availability

The code, split definitions, generated tables, predictions and figures are publicly available at https://github.com/zi7951860-crypto/BMSP_Project. The raw WFDB records are not redistributed; `python -m bmsp download` retrieves the 44 non-paced records of MIT-BIH v1.0.0 [1] from PhysioNet and verifies every file against the official SHA256SUMS.txt.

## References

[1] PhysioNet. *MIT-BIH Arrhythmia Database*, version 1.0.0. DOI: 10.13026/C2F305. https://physionet.org/content/mitdb/1.0.0/ (accessed 21 December 2026).

[2] P. de Chazal, M. O'Dwyer, and R. B. Reilly, "Automatic classification of heartbeats using ECG morphology and heartbeat interval features," *IEEE Transactions on Biomedical Engineering*, vol. 51, no. 7, pp. 1196-1206, Jul. 2004, doi: 10.1109/TBME.2004.827359. (PubMed abstract: PMID 15248536.)

[3] PhysioNet. *WFDB Programmer's Guide: Evaluation of ECG Analyzers*. https://physionet.org/physiotools/wpg/wpg_67.htm (accessed 21 December 2026).

[4] F. Pedregosa et al., "Scikit-learn: Machine learning in Python," *Journal of Machine Learning Research*, vol. 12, pp. 2825-2830, 2011.

[5] C. R. Harris et al., "Array programming with NumPy," *Nature*, vol. 585, pp. 357-362, 2020, doi: 10.1038/s41586-020-2649-2.

[6] P. Virtanen et al., "SciPy 1.0: Fundamental algorithms for scientific computing in Python," *Nature Methods*, vol. 17, pp. 261-272, 2020, doi: 10.1038/s41592-019-0686-2.

[7] ANSI/AAMI EC57:2012/(R)2020, *Testing and Reporting Performance Results of Cardiac Rhythm and ST Segment Measurement Algorithms*. Arlington, VA, USA: AAMI, 2020.

[8] G. Garcia, G. Moreira, D. Menotti, and E. Luz, "Inter-patient ECG heartbeat classification with temporal VCG optimized by PSO," *Scientific Reports*, vol. 7, Art. no. 10543, 2017, doi: 10.1038/s41598-017-09837-3.

[9] S. Mousavi, F. Afghah, et al., "Inter- and intra-patient ECG heartbeat classification for arrhythmia detection: A sequence to sequence deep learning approach," in *Proc. IEEE ICASSP*, 2019, pp. 1308-1312, doi: 10.1109/ICASSP.2019.8683140.

[10] J. D. Hunter, "Matplotlib: A 2D graphics environment," *Computing in Science & Engineering*, vol. 9, no. 3, pp. 90-95, 2007, doi: 10.1109/MCSE.2007.55.

[11] W. McKinney, "Data structures for statistical computing in Python," in *Proc. 9th Python in Science Conference*, 2010, pp. 56-61.

## Appendix A. Additional tables

**Table A1. Original 22/22 split (appendix comparison).**

| Class | Metric | Ours (3-class, original 22/22) | de Chazal 2004 abstract (5-class) |
|---|---|---:|---:|
| N | se | 0.9942 |  |
| N | ppv | 0.9586 |  |
| N | fpr | 0.3753 |  |
| S | se | 0.0474 | 0.7590 |
| S | ppv | 0.5029 | 0.3850 |
| S | fpr | 0.0018 | 0.0470 |
| V | se | 0.9382 | 0.7770 |
| V | ppv | 0.9321 | 0.8190 |
| V | fpr | 0.0048 | 0.0120 |

**Table A2. Comparability notes.**

- Class set: ours is 3-class N/S/V; de Chazal 2004 reports 5-class AAMI (N/S/V/F/Q).
- Split: our primary split moves record 202 from DS2 to DS1 (DS1 23 / DS2 21); the original 22/22 split (201 in DS1, 202 in DS2 - same subject) is reported only as an appendix comparison.
- Features: ours 25 handcrafted morphology + RR-interval features; de Chazal used ECG morphology, heartbeat-interval and RR-interval feature sets.
- Classifier: ours RandomForest rf_04 (n_estimators=400, max_depth=24); theirs a statistical classifier (weighted linear discriminant per secondary sources).
- Preprocessing: ours 0.5-40 Hz zero-phase Butterworth, R-200..+400 ms (216 samples at 360 Hz), per-beat per-lead z-score.
- Both include the first five minutes of each record (no learning-period exclusion).
- Primary results use the corrected split; the literature numbers were obtained on the original split. Do not compare them directly.
