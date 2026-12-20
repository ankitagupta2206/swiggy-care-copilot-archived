# Modelling Report — Swiggy Care Copilot (Part B)

## Customer Segmentation (K-Means)
- Selected **K = 3** (highest silhouette score: **0.7000**, inertia: **465.91**).
- K = 2..6 comparison:
  - K = 2: inertia `1473.63`, silhouette `0.5337`[cite: 4]
  - K = 3: inertia `465.91`, silhouette `0.7000`[cite: 4]
  - K = 4: inertia `362.45`, silhouette `0.5825`[cite: 4]
  - K = 5: inertia `305.23`, silhouette `0.5777`[cite: 4]
  - K = 6: inertia `260.35`, silhouette `0.4919`[cite: 4]
- Segment counts & refund rates:
  - Segment 0: `366` customers, refund rate `0.114`[cite: 4]
  - Segment 1: `412` customers, refund rate `0.099`[cite: 4]
  - Segment 2: `270` customers, refund rate `0.128`[cite: 4]

## Train / Test Split & Dummy Baseline
- Train class counts: `{0: 2858, 1: 342}`[cite: 4]
- Test class counts: `{0: 715, 1: 85}`[cite: 4]
- Always-no-refund accuracy: `0.8938`[cite: 4]

## Baseline Models (Untuned)
- **LogReg**: CV AUC `0.7636 +/- 0.0245`, test ROC AUC `0.7901`, precision `0.9`, recall `0.2118`, F1 `0.3429`[cite: 4]
- **RF**: CV AUC `0.7366 +/- 0.0155`, test ROC AUC `0.7397`, precision `0.9412`, recall `0.1882`, F1 `0.3137`[cite: 4]
- **XGB**: CV AUC `0.7032 +/- 0.0252`, test ROC AUC `0.7103`, precision `0.6923`, recall `0.2118`, F1 `0.3243`[cite: 4]

## Hyperparameter Tuning
- **RF GridSearchCV** best (`max_depth=5`, `n_estimators=200`): CV AUC `0.762`[cite: 4]
- **XGB RandomizedSearchCV** best (`n_estimators=100`, `max_depth=3`, `learning_rate=0.05`): CV AUC `0.7678` (selected champion)[cite: 4]

## Threshold & Cost Analysis (FP = INR 15, FN = INR 120)
- `0.2`: FP `70`, FN `46`, precision `0.358`, recall `0.459`, F1 `0.402`, total cost **INR 6570** (selected)[cite: 4]
- `0.3`: FP `19`, FN `56`, precision `0.604`, recall `0.341`, F1 `0.436`, total cost `INR 7005`[cite: 4]
- `0.4`: FP `7`, FN `62`, precision `0.767`, recall `0.271`, F1 `0.400`, total cost `INR 7545`[cite: 4]
- `0.5`: FP `2`, FN `67`, precision `0.900`, recall `0.212`, F1 `0.343`, total cost `INR 8070`[cite: 4]

## Regularization, Feature Importance & Fairness
- Paste the L1/L2 zero-coefficient counts, top feature importances, and Metro vs. Tier-2 fairness numbers printed below the threshold table in your terminal (they weren't visible in the screenshot).