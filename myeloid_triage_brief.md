# Triage of Referred Patients for Myeloid Neoplasms Using Blood Counts and Smear Findings (Egyptian Real-World Data)

**Status:** Draft for team and supervisor discussion (revised).
**Prepared:** 3 December 2026 | **Revised:** 12 December 2026
**Rule for this document:** Every number below comes from a source listed in Section 9, or it is marked as an *assumption* or *to be measured*. Nothing here is a confirmed result.

**What changed in this revision:** (1) the scope is now "patients already referred for molecular testing", not routine screening; (2) metrics are split into prevalence-independent (headline) and prevalence-dependent (reported at assumed prevalences); (3) the negative class is treated as noisy and tested two ways; (4) only one Figshare version is used, to avoid duplicate patients.

---

## 1. The idea in one sentence

Among patients who have **already been referred for molecular testing**, a model reads their routine blood count (CBC) and blood smear findings and estimates how likely it is that the patient has a myeloid neoplasm (a type of blood cancer, including chronic myeloid leukemia, CML), so the highest-risk patients are sent for confirmatory molecular testing first.

### 1.1 Scope (important)

- This project is **triage among already-suspected patients**. It is **not** screening of the general population or of everyone who gets a routine checkup.
- Every patient in the dataset had NGS testing, so a doctor already suspected a problem. The model can therefore only learn to separate suspected cases that are truly positive from suspected cases that are negative.
- We make **no claim** that the model works on healthy people coming for a normal blood count.

---

## 2. Simple explanation (for a beginner)

- **CBC** is a cheap, routine blood test. It counts white cells, red cells, and platelets.
- **Smear review** is a doctor looking at the blood cells under a microscope.
- **Molecular tests** (PCR, NGS) look at the genes inside the cells. They confirm blood cancers, but they are expensive and slower. In the dataset we use, the molecular tests for Egyptian cases were done in the USA and Europe.
- **Our system** does not replace the molecular test. Among patients who are already suspected, it helps decide **who should be tested first** by reading the cheap tests.

Think of it as an emergency-room nurse who sorts patients by urgency. The nurse does not treat anyone, but sorts the line so the most urgent patients are seen first. The line only contains people who already came to the emergency room.

---

## 3. The problem

### 3.1 What we can support with sources

| Claim | Source | Strength |
|---|---|---|
| Egypt had an estimated 150,578 new cancer cases and 95,275 cancer deaths in 2022. | IARC / GLOBOCAN Egypt fact sheet (Section 9, [R4]) | Official, but about cancer in general |
| GLOBOCAN counted about 5,231 new leukemia cases in Egypt in 2020. | Springer chapter citing GLOBOCAN 2020 ([R5]) | Secondary source citing an official database |
| Reliable CML epidemiology in Egypt is scarce, and under-monitoring and poorly timed treatment decisions are named as problem areas. | Ain Shams University MD thesis, 2021 ([R6]) | Academic thesis, not an official statistic |
| In low- and middle-income countries, access to PCR testing is described as one of the most widespread barriers to good CML outcomes. | Peer-reviewed analysis of 60 countries, 2021 ([R7]) | Peer-reviewed, not specific to Egypt |
| Leukemia diagnosis in Africa is often delayed or missed because of weak infrastructure, few trained staff, and limited advanced tests. | WHO-focused narrative review, 2025 ([R8]) | Peer-reviewed review about Africa in general |
| Egyptian cases in our dataset had molecular testing done in the USA and Europe. | Dataset paper ([R1]) | Strong as a hint, but not proof of a national problem |

### 3.2 What we could NOT find (must be stated honestly)

We did **not** find an official Egyptian source (Ministry of Health, WHO Egypt, or the national cancer registry) that states how long molecular results take, or how many patients wait too long. The problem statement in a final report must therefore be worded carefully, for example:

> "Blood-cancer diagnosis depends on molecular tests that are costly and limited in low- and middle-income countries. In our Egyptian dataset, these tests were performed abroad. We propose a triage system that uses CBC and smear findings to prioritise confirmatory testing among patients already referred for molecular testing."

**To strengthen it:** search the National Cancer Institute (Cairo University) and the Egyptian National Cancer Registry, and interview a hematologist at your university about turnaround times.

---

## 4. The proposed solution

### 4.1 Workflow

1. The patient has already been referred for molecular testing and has a CBC and a smear review.
2. The model reads **only** the CBC and smear inputs and outputs a **risk score** for a myeloid neoplasm (and, as a second task, for CML specifically).
3. Patients in the referred queue are ranked by risk score.
4. High-risk patients are fast-tracked for molecular confirmation. The decision always stays with the doctor.

### 4.2 Safety rules (leakage and data control)

- **Allowed inputs:** CBC values and smear findings.
- **Forbidden inputs:** flow cytometry results, molecular (NGS/PCR) results, the final diagnosis, and any field generated from them.
- **Real versus synthetic rows:** train and test on the real cases. Keep the synthetic rows out of the test set (and out of training unless tested as a separate, clearly labeled experiment).
- **One dataset version only:** use either the 2024 or the 2025 Figshare version, not both. If both are ever combined, remove duplicate patients first so the same patient cannot be in train and test.
- **Splits:** split by patient, and choose all thresholds on validation data, never on the test set.

### 4.3 Handling the noisy negative class

"NGS-negative across 66 genes" does **not** prove "no myeloid neoplasm". The paper calls this group "benign or inconclusive". Therefore:

1. Check whether the dataset separates truly benign cases from inconclusive ones (see Section 5.3).
2. Run **two experiments** and report both:
   - **Experiment A:** all NGS-negative cases are labeled negative.
   - **Experiment B:** inconclusive cases are excluded, keeping only clearly benign negatives.
3. If the results differ a lot, say so in the paper. It means the label noise matters.

### 4.4 Baselines to beat

| Baseline | What it tests |
|---|---|
| Random ranking | Is the model better than chance? |
| Simple rule, for example "flag any abnormal white-cell count" | Does the model beat what a clinician can do by eye? |
| Standard classifier with a fixed threshold | Does our ranking add anything? |

If the model cannot beat the simple rule, there is no contribution. This is the main project risk.

### 4.5 Metrics

**Headline metrics (do not change much with disease prevalence):**
- AUROC
- Sensitivity and specificity (and its complement, the missed-case rate = 1 − sensitivity, and the false-positive rate = 1 − specificity)
- Subgroup results by age and sex
- Confidence intervals for every main comparison

**Prevalence-dependent metrics (report with a caveat):**
- Positive predictive value (PPV), negative predictive value (NPV), calibration, and "share of true cases found in the top 10%, 20%, and 30% of the ranked list"
- The dataset has an artificially high disease prevalence (roughly 45% of the real cases are myeloid neoplasms, 4,810 of 10,794), so these metrics will look better here than in a real clinic.
- Report them (a) on the dataset as it is, and (b) recalculated at a few **assumed** prevalences (for example 5%, 10%, 20%), clearly labeled as assumptions. Formula:
  `PPV = (sens × p) / (sens × p + (1 − spec) × (1 − p))`, where `p` is the assumed prevalence.

Accuracy alone is **not** a main metric.

---

## 5. Dataset

**Name:** Elsafty_Reports_of_Myeloid_Neoplasms (2024 and 2025 versions; we will use **one**, see Section 4.2)
**Access:** Open on Figshare, no approval form.

### 5.1 Links

- **Figshare, 2024 version (posted October 2024):** https://figshare.com/articles/dataset/Elsafty_Reports_of_Myeloid_Neoplasms_2024/27307665
- **Figshare, 2025 version (posted April 2025):** https://figshare.com/articles/dataset/_b_Elsafty_Reports_of_Myeloid_Neoplasms_2025_b_/28736597

### 5.2 What the paper says it contains

- 14,441 clinicopathologic correlations (CPCs) in total.
- 10,794 real-world reports from cases served in Egypt, made of:
  - 243 CML cases
  - 4,567 non-CML myeloid neoplasm cases
  - 5,984 benign or inconclusive cases (negative NGS across 66 genes)
- 3,647 additional records that use **synthetic** genomics.
- Fields described: CBC, smear findings, flow-cytometry dysplasia screening, and molecular results.
- Format: an Excel workbook with separate sheets for real non-CML cases, real CML, real NGS-negative cases, and synthetic cases.

### 5.3 Must-check list before committing

1. **How were the labels created?** The paper says an online platform generated the reports automatically from the lab results. If rules produced the labels, a model may simply relearn those rules. This could make the project meaningless.
2. **Which columns exist?** The 2024 file is about 800 kB, which is small. We have not opened it, so we do not know if CBC values are stored as numbers or only as text.
3. **Which version matches the paper's 14,441 count?** Choose that one and use only it.
4. **License:** not verified. The article itself is non-commercial. Check the dataset license before any commercial use.
5. **Is there any date or turnaround-time column?** If not, time savings cannot be measured from this dataset (see Section 7).
6. **Benign versus inconclusive:** is there a column that separates truly benign cases from inconclusive ones? If not, Experiment B in Section 4.3 may not be possible, and this becomes a stated limitation.
7. **Referral context:** confirm that all real cases were referred for NGS (we believe so, but it must be checked), so that the scope in Section 1.1 is accurate.

---

## 6. Research paper

- **Paper:** Elsafty A, et al. "14,441 Genomics-Based Validated Automated Comprehensive Clinicopathologic Correlations for Myeloid Neoplasms." *Scientific Data* 2025; 12: 1819.
- **DOI link:** https://doi.org/10.1038/s41597-025-06284-y
- **Free full text (PubMed Central ID PMC12630706):** https://pmc.ncbi.nlm.nih.gov/articles/PMC12630706/ *(this link was built from the ID and has not been opened)*
- **Where to find the exact data location:** open the paper's "Data Availability" section.

---

## 7. What resources and time could the system save

### 7.1 Honest status

**We cannot give numbers yet.** We found no source on current waiting times for molecular tests in Egypt, and the dataset may not contain time information. Any number written today would be invented. The table below shows **what to measure** and **how to calculate it** once data exists.

### 7.2 Where savings could come from

| Possible saving | How to measure | Data needed |
|---|---|---|
| **Earlier work-up for high-risk patients** (time) | Days from CBC to molecular result under the current process, minus days after fast-tracking | Turnaround times from a hospital or lab (not in the dataset as far as we know) |
| **Less time wasted on low-risk patients** (laboratory and staff effort) | Number of low-risk patients who could be handled in the routine queue instead of the urgent one | Queue data from a hospital |
| **Better use of limited molecular tests** (cost) | Share of true cases found within a fixed test budget, compared with random or rule-based ranking | Available in the dataset (we can simulate this), but see the prevalence caveat below |
| **Hematopathologist time** | Minutes saved per case if a risk score replaces part of the first review | Time-and-motion measurement with a specialist |

### 7.3 Simple formulas (fill in with real values)

- **Cases found at budget B** = number of true cases in the top B% of the ranked list. This **can** be computed from the dataset, but it depends on prevalence. Report it on the dataset and at assumed realistic prevalences (Section 4.5).
- **Days saved per fast-tracked true case** = (current waiting days) − (fast-track waiting days). This needs hospital data.
- **Total days saved** = days saved per case × number of true cases correctly ranked high.

### 7.4 Important limits

- The system **does not remove** the need for molecular tests. It reorders them.
- If it is ever used to **delay** low-risk patients, a missed case is a patient-safety risk. The miss rate must be measured and limited before any such use.
- A claim like "saves X days" needs a pilot with a real lab. Until then, claim only what the offline simulation shows, which is *how many true cases are found at a fixed review budget, among already-referred patients*.

---

## 8. Risks and open questions

1. **Selection bias:** all patients were already referred for NGS, so results apply only to referred patients, not to routine screening (Section 1.1).
2. **Artificially high prevalence (about 45%):** PPV, NPV, calibration, and top-k results will look better than in a real clinic (Section 4.5).
3. **Noisy negative class:** NGS-negative does not prove "no neoplasm"; some cases may be inconclusive (Section 4.3).
4. Circular labels (Section 5.3, point 1) could make the project meaningless.
5. Only 243 CML cases, so results for CML alone may be unstable.
6. No official Egyptian source on the problem yet (Section 3.2).
7. Unknown license for commercial use.
8. A model trained on one source of cases may not work in other hospitals. We cannot claim generalisation without outside data.
9. Possible patient overlap between the 2024 and 2025 versions if both are used (Section 4.2).
10. This is a research prototype, not a medical device. Clinical use would need regulatory and ethical approval.

---

## 9. References and links

- **[R1]** Dataset paper (Scientific Data, 2025): https://doi.org/10.1038/s41597-025-06284-y
- **[R2]** Dataset, Figshare 2024: https://figshare.com/articles/dataset/Elsafty_Reports_of_Myeloid_Neoplasms_2024/27307665
- **[R3]** Dataset, Figshare 2025: https://figshare.com/articles/dataset/_b_Elsafty_Reports_of_Myeloid_Neoplasms_2025_b_/28736597
- **[R4]** IARC / GLOBOCAN Egypt fact sheet 2022: https://gco.iarc.who.int/media/globocan/factsheets/populations/818-egypt-fact-sheet.pdf
- **[R5]** Egypt cancer overview citing GLOBOCAN 2020 (Springer): https://link.springer.com/10.1007/978-981-16-7945-2_4
- **[R6]** Ain Shams University MD thesis on CML in Egypt (2021): https://research.asu.edu.eg/bitstream/123456789/207952/1/BB9598.pdf
- **[R7]** PCR monitoring gap in 60 low- and middle-income countries (2021): https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7953726/
- **[R8]** WHO-supported laboratory innovations for leukemia in Africa (2025): https://pmc.ncbi.nlm.nih.gov/articles/PMC12205951/
- **[R9]** News summary of the dataset (EMJ): https://www.emjreviews.com/hematology/news/comprehensive-myeloid-neoplasm-genomics-dataset-released/

---

## 10. Next steps

1. Download **one** Figshare version (the one matching the paper's 14,441 count) and complete the checklist in Section 5.3.
2. Print the sheet names and column headers, and mark each column as an allowed input, a target, or leakage.
3. Count real cases per class after removing synthetic rows, and check whether benign and inconclusive negatives can be separated.
4. Build the baselines (random, simple rule).
5. Do a focused literature search to confirm what is already published on CBC-based prediction of myeloid neoplasms.
6. Look for Egyptian evidence on molecular-test delays (Section 3.2).
7. Only then develop the triage model, and run Experiments A and B (Section 4.3).
