# Handoff from A (Inspector) to B (Data Engineering)

Date: 8 December 2026. Source of truth for columns: `column_dictionary.csv`.
If something here conflicts with your plan, ask A before changing it.

---

## 1. What to load

- **File:** `Elsafty_Reports_of_Myeloid_Neoplasms_2024 (1).xlsx` (3.24 MB, 4 sheets). Do **not** use the two ~800 kB files; they contain synthetic rows only.
- **Sheets to use:** `Real Non-CML MN`, `Real CML`, `Real NGS Negative` (10,794 rows).
- **Do not use:** `Synthetic Genomics` (3,647 rows). It must never appear in validation or test.

## 2. How to build the labels

There is no diagnosis column. Create the label from the sheet name:

| Sheet | `label_mn` (main task) | `label_cml` (stretch task) |
|---|---|---|
| Real CML | 1 | 1 |
| Real Non-CML MN | 1 | 0 |
| Real NGS Negative | 0 | 0 |

Also keep `sheet` and `Myeloid Neoplasm Sub-Category` in a **separate** table for A's error analysis. They must not enter the model.

Expected counts: `label_mn` = 4,810 positive / 5,984 negative; `label_cml` = 243 positive.

## 3. Allowed inputs (13 only)

```
Age, Gender, Hgb, Hct, MCV, MCH, RDW%, PLT, WBC, NEUTRO%, LYMPH%, MONO%, EOSINO%
```

Everything else is forbidden. In particular:

| Forbidden | Why |
|---|---|
| `Clinico-Pathologic Correlation ( CPC )` | Report text containing the diagnosis |
| `Myeloid Neoplasm Sub-Category` | It is a label |
| `BLAST by Flow Cytometry%`, `Promyelocyte by Flow Cytometry%`, `Dysplasia` | Flow cytometry |
| All gene / `VAF%` / `BCR::ABL1` / `NGS ...` columns | Molecular results |
| `BASO%`, `Meta%`, `Myelo%`, `nRBCs / 100 WBCs` | ~97% empty but fully filled for CML: presence reveals the class |

## 4. Rules for each of your tasks

**Clean text into numbers / fix units**
- All 13 inputs are already numeric except `Gender` ("Male"/"Female"). No unit problems were found. Check again after loading and report to A if anything is text.

**Missing values**
- Only `EOSINO%` has missing values (0.9% overall; **all in negatives**).
- Impute with the **median computed on the training set only**.
- **Do NOT create a missing-value flag for `EOSINO%`.** Missing occurs only in negatives, so the flag would leak the label.
- If you add missing-value flags anywhere, show A first.

**Outliers**
- **Do not remove or clip outliers.** Values such as WBC 382 or PLT 1,829 are real and clinically meaningful. No impossible values were found.
- If a model needs it, use a log transform (e.g., on `WBC`, `PLT`) instead of removing rows.

**Duplicates**
- A found **0 exact duplicates** on the 13 inputs. Re-check after cleaning.

**Encode categories**
- `Gender` → 0/1.
- There are **no smear findings** in the real data, so nothing else to encode.

**Scale numbers**
- Fit the scaler on **train only**, then apply it to validation and test.

**Feature engineering**
- Allowed: `NLR = NEUTRO% / LYMPH%` (protect against division by zero), abnormal-range flags for allowed inputs, log transforms.
- **Forbidden:** anything built from `100 − sum of differential`. The gap is mostly blasts measured by flow cytometry (sum < 90% in 670 Non-CML cases vs 12 in all others).
- Forbidden: any feature built from a forbidden column.

**Split**
- There is **no patient ID**. Split by row and write this in the README as a limitation.
- Suggested: stratified on `label_mn` **and** sheet (so CML is present in every split), e.g. 70 / 15 / 15, fixed `random_state`.
- Lock the test set: save it once, never refit anything on it.

**Pipeline**
- Every step that learns from data (imputer, scaler) must sit inside the pipeline and be fitted on train only.

## 5. Open decisions (do not finalise until confirmed)

1. **Clonal Hematopoiesis (195 cases):** currently counted as positive. Supervisor to confirm. Keep the sub-category table so it can be changed easily.
2. **`Dysplasia` and the 4 missingness columns** are excluded. Team/supervisor to confirm.

## 6. What A will check when reviewing your work

- [ ] Only the 13 inputs (plus allowed engineered features) reach the model.
- [ ] No row from `Synthetic Genomics` in validation or test.
- [ ] Imputer and scaler fitted on train only.
- [ ] No missing-value flag on `EOSINO%`; no `100 − sum` feature.
- [ ] Class counts per split add up to 10,794 and CML appears in every split.
- [ ] Test set saved once and unchanged afterwards.
- [ ] README states: no patient ID, row-level split, random seed used.
