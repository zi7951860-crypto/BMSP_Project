# Generated tables (ticket #17)

Produced by `python -m bmsp evaluate` from `results/final_metrics.json`.

## Table 1. Dataset and splits

| Split | Records | Beats | N | S | V |
|---|---:|---:|---:|---:|---:|
| primary DS1 | 23 | 52,688 | 47,883 | 998 | 3,807 |
| primary DS2 | 21 | 47,140 | 42,159 | 1,781 | 3,200 |
| original DS1 | 22 | 50,555 | 45,824 | 943 | 3,788 |
| original DS2 | 22 | 49,273 | 44,218 | 1,836 | 3,219 |

## Table 2. Main results on primary DS2 (RandomForest rf_04; 95% record-bootstrap CI)

| Class | Support | Se (95% CI) | PPV (95% CI) | F1 (95% CI) | FPR (95% CI) |
|---|---:|---|---|---|---|
| N | 42,159 | 0.9949 (0.9902-0.9982) | 0.9576 (0.8933-0.9932) | 0.9759 (0.9415-0.9945) | 0.3726 (0.0837-0.6911) |
| S | 1,781 | 0.0483 (0.0027-0.2768) | 0.6099 (0.1611-0.8106) | 0.0895 (0.0054-0.4035) | 0.0012 (0.0003-0.0025) |
| V | 3,200 | 0.9403 (0.9097-0.9688) | 0.9409 (0.8169-0.9814) | 0.9406 (0.8715-0.9679) | 0.0043 (0.0014-0.0086) |

Macro-F1 = 0.6687 (0.6266-0.7771); accuracy = 0.9555 (0.8953-0.9893).

## Table 3. Model comparison and feature-set ablations (DS2)

| Variant | Features | Macro-F1 | Accuracy | F1 N | F1 S | F1 V |
|---|---:|---:|---:|---:|---:|---:|
| model: random_forest | 25 | 0.6687 | 0.9555 | 0.9759 | 0.0895 | 0.9406 |
| model: hist_gradient_boosting | 25 | 0.7621 | 0.9632 | 0.9799 | 0.3484 | 0.9580 |
| model: logistic_regression | 25 | 0.6596 | 0.8850 | 0.9395 | 0.2092 | 0.8301 |
| ablation: morphology_plus_rr | 25 | 0.6687 | 0.9555 | 0.9759 | 0.0895 | 0.9406 |
| ablation: morphology_only | 20 | 0.5877 | 0.9335 | 0.9636 | 0.0066 | 0.7928 |
| ablation: lead1_only | 15 | 0.6786 | 0.9517 | 0.9748 | 0.1486 | 0.9124 |
| ablation: lead2_only | 15 | 0.6143 | 0.9249 | 0.9622 | 0.1308 | 0.7498 |

## Table A1. Original 22/22 split (appendix comparison)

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

## Table A2. Comparability notes

- Class set: ours is 3-class N/S/V; de Chazal 2004 reports 5-class AAMI (N/S/V/F/Q).
- Split: our primary split moves record 202 from DS2 to DS1 (DS1 23 / DS2 21); the original 22/22 split (201 in DS1, 202 in DS2 - same subject) is reported only as an appendix comparison.
- Features: ours 25 handcrafted morphology + RR-interval features; de Chazal used ECG morphology, heartbeat-interval and RR-interval feature sets.
- Classifier: ours RandomForest rf_04 (n_estimators=400, max_depth=24); theirs a statistical classifier (weighted linear discriminant per secondary sources).
- Preprocessing: ours 0.5-40 Hz zero-phase Butterworth, R-200..+400 ms (216 samples at 360 Hz), per-beat per-lead z-score.
- Both include the first five minutes of each record (no learning-period exclusion).
- Primary results use the corrected split; the literature numbers were obtained on the original split. Do not compare them directly.
