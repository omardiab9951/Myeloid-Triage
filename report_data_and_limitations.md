# Report Draft: Data and Limitations Sections

Author: Member A (Data Audit & Research). Draft 1, 8 December 2026.
Every number below was produced by the scripts `step1` to `step5` in this folder. Items in **[brackets]** must be filled in later.

---

## 3. Data

### 3.1 Source

We used the *Elsafty_Reports_of_Myeloid_Neoplasms_2024* dataset (Figshare, DOI 10.6084/m9.figshare.29586065), described in Elsafty A, et al., "14,441 Genomics-Based Validated Automated Comprehensive Clinicopathologic Correlations for Myeloid Neoplasms," *Scientific Data* 2025; 12: 1819 (doi:10.1038/s41597-025-06284-y). The file is an Excel workbook with four sheets. Two smaller files on Figshare (posted October 2024 and April 2025) contain only the 3,647 synthetic records and were not used.

| Sheet | Rows | Columns | Content |
|---|---|---|---|
| Real Non-CML MN | 4,567 | 159 | Real cases with a non-CML myeloid neoplasm |
| Real CML | 243 | 35 | Real cases with chronic myeloid leukemia |
| Real NGS Negative | 5,984 | 20 | Real cases with negative myeloid NGS |
| Synthetic Genomics | 3,647 | 85 | Records with simulated genomics |
| **Total** | **14,441** | | |

The row counts match the paper exactly.

### 3.2 Labels

The dataset has no single diagnosis column. The label of each case is given by the sheet it belongs to.

- **Main task (myeloid neoplasm yes/no):** positive = Real CML + Real Non-CML MN (4,810; 44.6%); negative = Real NGS Negative (5,984; 55.4%).
- **Secondary task (CML yes/no):** 243 CML (2.3%) vs 10,551 other (97.7%).

Sub-types within Real Non-CML MN: MDS 1,746; MPN 1,380; MDS/MPN 745; Acute Leukemia 501; Clonal Hematopoiesis (CH) 195.

**Label audit (circularity check).** We checked whether labels could have been produced by rules on CBC values, which would make a CBC model trivially relearn them.
- All 4,567 Non-CML MN cases have at least one mutated gene; all 243 CML cases have a BCR::ABL1 result; all 5,984 negative cases have NGS recorded as "Negative". Labels are therefore based on molecular testing.
- Using approximate adult normal ranges (WBC 4–11 ×10⁹/L, Hgb 12–17 g/dL, PLT 150–450 ×10⁹/L; *assumption, not sex-specific*), an abnormal CBC was found in 89.6% of Non-CML MN, 100% of CML, and **94.4% of NGS-negative cases**. Because negative cases are almost as often abnormal as positive ones, the labels cannot have come from a simple CBC rule.
- The automated part of the dataset is the free-text report column (*Clinico-Pathologic Correlation*), which we excluded as leakage.

### 3.3 Synthetic records

All 3,647 synthetic records were removed from the main analysis. They are never used in validation or test sets. They also lack `Age` and `Gender`.

### 3.4 Input selection

Each of the 232 column names was classified as Input, Target, or Leakage (`column_dictionary.csv`). The rule was: *would the clinician have this value at the time the CBC result is available?*

**Allowed inputs (13):** `Age`, `Gender`, `Hgb`, `Hct`, `MCV`, `MCH`, `RDW%`, `PLT`, `WBC`, `NEUTRO%`, `LYMPH%`, `MONO%`, `EOSINO%`.

**Excluded as leakage (208), by reason:**

| Reason | Examples |
|---|---|
| Contains the diagnosis | `Clinico-Pathologic Correlation ( CPC )`, `Myeloid Neoplasm Sub-Category` |
| Flow cytometry (forbidden by protocol) | `BLAST by Flow Cytometry%`, `Promyelocyte by Flow Cytometry%`, `Dysplasia` (flow-cytometry dysplasia screening per the paper) |
| Molecular results (the test we aim to prioritise) | all gene `VAF%` and amino-acid columns, `BCR::ABL1`, `NGS Myeloid Driver Mutations/Aberrations` |
| Missingness reveals the class | `BASO%`, `Meta%`, `Myelo%`, `nRBCs / 100 WBCs` (see 3.5) |

Nine smear fields (e.g., `BLASTS%`, `Teardrop-RBCs`) exist only in the synthetic sheet and are not available for real cases.

### 3.5 Exploratory analysis (real cases, n = 10,794)

**Missing values.** The 13 allowed inputs are complete, except `EOSINO%` (0.9% missing overall; 1.7% in negatives, 0% in positives). Four further columns were about 97% empty overall but **fully recorded in CML cases** (0% missing). Their presence alone would identify CML, so they were excluded.

**Demographics.** Age ranged from 19 to 96 years. Median age: negatives 72, CML 65, Non-CML MN 77. Sex: negatives 3,328 F / 2,656 M; CML 110 F / 133 M; Non-CML MN 2,091 F / 2,476 M.

**Distributions (median by class).**

| Input | Negative | CML | Non-CML MN |
|---|---|---|---|
| WBC (×10⁹/L) | 6.5 | 28.2 | 7.5 |
| Hgb (g/dL) | 10.75 | 13.2 | 11.7 |
| PLT (×10⁹/L) | 263 | 299 | 272 |
| NEUTRO% | 52.5 | 67.3 | 73.9 |
| LYMPH% | 36.8 | 9.0 | 14.1 |
| RDW% | 15.2 | 16.1 | 13.2 |

CML differs strongly from the other groups (WBC about four times higher). Non-CML MN and negatives have similar WBC, Hgb, and PLT and differ mainly in the differential (NEUTRO%, LYMPH%). This is the harder part of the task.

**Outliers.** No impossible values were found (no negatives, no percentages above 100, no implausible ages). Extreme values (e.g., WBC up to 382.3, PLT up to 1,829, Hgb from 2.4 to 25.2) are clinically plausible in myeloid neoplasms and were **kept**. No exact duplicate rows were found across the inputs.

**Differential sum.** The sum of the white-cell differential was below 90% in 670 Non-CML MN cases, compared with 7 CML and 5 negative cases. The missing share most likely reflects blasts, which are recorded only by flow cytometry. Features derived from this gap (e.g., `100 − sum`) are therefore forbidden.

Figures: `eda_outputs/boxplots_by_class.png`, `eda_outputs/histograms_main_cbc.png`.

---

## 7. Limitations

**Population**
1. **Referred population (spectrum bias).** Every case was sent for molecular testing, so all were already suspected. Results apply to ranking *referred* patients, not to screening the general population.
2. **Single source.** All cases come from one reporting platform serving Egypt. Without outside data we cannot claim the model works in other hospitals, analysers, or countries.
3. **Demographic differences between classes.** Non-CML MN cases are older and more often male than negatives. A model may use age or sex as a shortcut. Subgroup results are needed **[to be added by C]**.

**Labels**
4. **Negative NGS is not proof of no disease.** The negative class is defined by a negative myeloid NGS panel. Some neoplasms (e.g., those defined only by cytogenetics) could be missed, which would add label noise.
5. **Clonal hematopoiesis.** 195 cases labelled as CH are counted as positive. CH is not considered a neoplasm in all definitions. **[Final decision with supervisor.]**

**Inputs**
6. **Only 13 basic inputs.** Real cases lack smear findings and advanced analyser parameters used in several published studies, so performance may be lower than reported elsewhere.
7. **Excluded clinically available information.** Blast counts and dysplasia were excluded because they come from flow cytometry in this dataset. In practice a smear review could provide a blast estimate, so our setting may be stricter than real clinical use.
8. **Recording differences between sheets.** Each class comes from a separate sheet with different columns and recording habits. We removed the clear cases (missingness patterns, differential gap), but other sheet-level artefacts (e.g., rounding) cannot be fully excluded.
9. **Approximate normal ranges.** The abnormal-CBC analysis used non-sex-specific ranges (assumption).

**Design**
10. **No patient identifier.** Each row is treated as one case. If a patient appears more than once, the train and test sets could share the same person and results would be optimistic.
11. **No dates.** The dataset contains no dates or turnaround times. We cannot estimate days saved; we only report how many true cases are found at a fixed review budget.
12. **Small CML group.** With 243 CML cases, CML-only results will be unstable and have wide confidence intervals.
13. **Synthetic records** lack age and sex, which limits their use in Experiment 2.

**Model errors**
14. **[To be added after Sprint 2 error analysis: which cases the model misses and what they have in common.]**

**Use and licence**
15. This is a research prototype, not a medical device. Clinical use would need prospective validation and ethical and regulatory approval. The dataset licence for commercial use has not been verified.
