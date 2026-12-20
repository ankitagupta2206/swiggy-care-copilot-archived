# Modelling Report (Part B)

## Customer Segmentation (K-Means)
| K | Inertia | Silhouette |
|---|---------|------------|
| 2 | 1473.63 | 0.5337 |
| 3 | 465.91 | 0.7000 |
| 4 | 362.45 | 0.5825 |
| 5 | 305.23 | 0.5777 |
| 6 | 260.35 | 0.4919 |

**Chosen K:** `3` (highest silhouette score: `0.7000`)

### Segment Profiles
| Segment | Customers | Avg Orders (90d) | Avg Tenure (days) | Refund Rate |
|---------|-----------|------------------|-------------------|-------------|
| 0 | 366 | 2.344 | 61.707 | 0.114 |
| 1 | 412 | 14.664 | 701.584 | 0.099 |
| 2 | 270 | 5.368 | 499.356 | 0.128 |

## Refund-Risk Baselines
- **Train class counts:** `{0: 2858, 1: 342}`
- **Test class counts:** `{0: 715, 1: 85}`
- **Always-no-refund accuracy:** `0.8938`

| Model | CV ROC-AUC | Test ROC-AUC | Precision | Recall | F1 |
|-------|------------|--------------|-----------|--------|----|
| LogReg | 0.7636 +/- 0.0245 | 0.7901 | 0.9000 | 0.2118 | 0.3429 |
| RF | 0.7366 +/- 0.0155 | 0.7397 | 0.9412 | 0.1882 | 0.3137 |
| XGB | 0.7032 +/- 0.0252 | 0.7103 | 0.6923 | 0.2118 | 0.3243 |
