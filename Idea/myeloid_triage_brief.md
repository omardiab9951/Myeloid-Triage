# Triage of Referred Patients for Myeloid Neoplasms Using Blood Counts and Smear Findings: Risk Estimation, Prioritisation, and Rule-Out (Egyptian Real-World Data)

**Status:** Draft for team and supervisor discussion (revised).
**Prepared:** 3 December 2026 | **Revised:** 12 December 2026 (revision 2)
**Rule for this document:** Every number below comes from a source listed in Section 9, or it is marked as an *assumption*, an *illustration*, or *to be measured*. Nothing here is a confirmed result.

**What changed in revision 2:**

1. The contribution now has two parts that use the **same risk score**: (a) rank the referred queue so high-risk patients are tested first, and (b) identify a low-risk group whose molecular tests might be deferred at a fixed sensitivity (95% or 99%). Part (b) is the main business value.
2. The model is described as **estimating risk**, never as diagnosing cancer.
3. New headline metric: **specificity at 95% and 99% sensitivity**. New budget metrics: tests avoided or deferred, missed cases per 1,000 referred patients, and an assumed-cost estimate.
4. Method added for recalculating all prevalence-dependent metrics (including top-k and tests avoided) at assumed prevalences.
5. Experiments A and B now share **one locked split**. Cross-validation stays inside the training set. A patient-ID check was added.
6. New baseline comparison for rule-out, new risks, and updated limits and next steps.

**Earlier revision (still in force):** (1) the scope is "patients already referred for molecular testing", not routine screening; (2) metrics are split into prevalence-independent (headline) and prevalence-dependent (reported at assumed prevalences); (3) the negative class is treated as noisy and tested two ways; (4) only one Figshare version is used, to avoid duplicate patients.

---

## 1. The idea in one sentence

Among patients who have **already been referred for molecular testing**, a model reads their routine blood count (CBC) and blood smear findings and **estimates each patient's risk** of a myeloid neoplasm (a type of blood cancer, including chronic myeloid leukemia, CML), so that (1) the highest-risk patients are sent for confirmatory molecular testing first, and (2) a low-risk group can be identified whose molecular tests might be deferred while still catching 95% or 99% of true cases (in a research simulation only).

The model **estimates risk. It does not diagnose cancer.** Only molecular testing and the specialist's review confirm a diagnosis.

### 1.1 Scope (important)

- This project is **triage among already-suspected patients**. It is **not** screening of the general population or of everyone who gets a routine checkup.
- Every patient in the dataset had NGS testing, so a doctor already suspected a problem. The model can therefore only learn to separate suspected cases that are truly positive from suspected cases that are negative.
- We make **no claim** that the model works on healthy people coming for a normal blood count.
- We make **no claim** that the model diagnoses cancer. It outputs a risk score.
- The rule-out part is a **research simulation**, not a clinical recommendation. Deciding to defer or skip any test is always a doctor's decision.

---

## 2. Simple explanation (for a beginner)

- **CBC** is a cheap, routine blood test. It counts white cells, red cells, and platelets.
- **Smear review** is a doctor looking at the blood cells under a microscope.
- **Molecular tests** (PCR, NGS) look at the genes inside the cells. They confirm blood cancers, but they are expensive and slower. In the dataset we use, the molecular tests for Egyptian cases were done in the USA and Europe.
- **Our system** does not replace the molecular test and does not say "this patient has cancer". Among patients who are already suspected, it reads the cheap tests and gives each patient a **risk score**. We use the score in two ways: to decide **who should be tested first**, and to find patients who look so low-risk that their test could possibly wait.

Think of it as an emergency-room nurse who sorts patients by urgency. The nurse does not treat anyone, but sorts the line so the most urgent patients are seen first. The nurse also notices who looks low-risk and could wait longer, but never sends anyone home: the doctor decides. The line only contains people who already came to the emergency room.

---

## 3. The problem

**The business question.** Molecular tests are described as costly and hard to access in low- and middle-income countries (sources in 3.1), and for the Egyptian cases in our dataset they were done abroad. Labs and hospitals have limited test budgets, so the question is: *can we make sure the riskiest patients are tested first, and can we find a low-risk group whose tests could be deferred while still catching almost all true cases?* This brief tests that question in an offline simulation only.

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

We did **not** find an official Egyptian source (Ministry of Health, WHO Egypt, or the national cancer registry) that states how long molecular results take, how much a molecular test costs, or how many patients wait too long. The problem statement in a final report must therefore be worded carefully, for example:

> "Blood-cancer diagnosis depends on molecular tests that are costly and limited in low- and middle-income countries. In our Egyptian dataset, these tests were performed abroad. We propose a system that uses CBC and smear findings to estimate risk among patients already referred for molecular testing, to prioritise confirmatory testing, and to identify a low-risk group whose tests might be deferred at a fixed sensitivity."

**To strengthen it:** search the National Cancer Institute (Cairo University) and the Egyptian National Cancer Registry, interview a hematologist at your university about turnaround times, and ask a lab or hospital for the price of one NGS or PCR test (otherwise the cost stays an assumption, see Section 7).

---

## 4. The proposed solution

### 4.1 Workflow

1. The patient has already been referred for molecular testing and has a CBC and a smear review.
2. The model reads **only** the CBC and smear inputs and outputs a **risk score** for a myeloid neoplasm (and, as an optional stretch task, for CML specifically).
3. The score is compared with two thresholds, which split the referred queue into three groups:

| Group | Rule | Proposed action (simulation) |
|---|---|---|
| **High risk** | Score at or above the upper threshold | Fast-track the molecular test |
| **Middle** | Between the two thresholds | Routine queue |
| **Low risk** | Score below the lower threshold | Candidate for deferral (a research result only; no claim that tests can be skipped) |

4. Within the queue, patients are ranked by score, highest first.
5. The decision always stays with the doctor.

**How the thresholds are chosen (on validation data only, never on the test set):**

- **Lower threshold (rule-out):** the highest cutoff at which validation sensitivity is still at least 95%, and, as a second version, at least 99%. This gives two rule-out versions, reported side by side.
- **Upper threshold (fast-track):** the data cannot decide this alone. Two options: a fixed share of the queue that can be fast-tracked (for example the top 20%, an *assumption* about capacity), or a target PPV at an assumed prevalence. Agree on one option with the supervisor before testing.
- Both thresholds are fixed before the test set is opened. On the test set, the **achieved** sensitivity can fall below the validation target, so it is always reported with a confidence interval.

The risk score is presented as a **score**, not as an exact probability, unless a calibration check supports reading it as one (Section 4.5).

### 4.2 Safety rules (leakage and data control)

- **Allowed inputs:** CBC values and smear findings.
- **Forbidden inputs:** flow cytometry results, molecular (NGS/PCR) results, the final diagnosis, and any field generated from them.
- **Real versus synthetic rows:** train and test on the real cases. Keep the synthetic rows out of the validation and test sets (and out of training unless tested as a separate, clearly labeled experiment).
- **One dataset version only:** use either the 2024 or the 2025 Figshare version, not both. If both are ever combined, remove duplicate patients first so the same patient cannot be in train and test.
- **Splits:** split by patient. If the dataset has no patient ID (each row may be a report, not a patient), split by report, state that as a limitation, and check for duplicates by other means (Section 5.3, point 8). Choose all thresholds on validation data, never on the test set.
- **One shared split for both experiments:** make the split **once**, on the full real data with Experiment A labels, and lock it. Experiment B uses the **same** split with the inconclusive cases removed from each part. This keeps the comparison between A and B fair.
- **Cross-validation (if used)** is done inside the training set only, with folds grouped by patient (or by report if there is no ID). The validation and test sets are never part of it.
- **Preprocessing:** imputers and scalers are fitted on training data only, then applied to validation and test.
- **Test set:** opened once per experiment, only for the final numbers (both rule-out thresholds are evaluated in that one run).

### 4.3 Handling the noisy negative class

"NGS-negative across 66 genes" does **not** prove "no myeloid neoplasm". The paper calls this group "benign or inconclusive". Therefore:

1. Check whether the dataset separates truly benign cases from inconclusive ones (see Section 5.3).
2. Run **two experiments** on the shared split (Section 4.2) and report both:
   - **Experiment A:** all NGS-negative cases are labeled negative. **This is the primary result**, because the real referred queue contains inconclusive cases.
   - **Experiment B:** inconclusive cases are excluded, keeping only clearly benign negatives. This is a sensitivity analysis. Its negatives are probably easier to separate, so its rule-out results will look **better** than reality.
3. If the results differ a lot, say so in the paper. It means the label noise matters.
4. Experiment B has a different class balance (fewer negatives). Report its prevalence (*to be measured*) and recalculate its prevalence-dependent metrics the same way as for A.

### 4.4 Baselines to beat

| Baseline | What it tests |
|---|---|
| Random ranking | Is the model better than chance? |
| Simple rule, for example "flag any abnormal white-cell count" | Does the model beat what a clinician can do by eye? |
| Standard classifier at a default cutoff (for example 0.5) | Does choosing thresholds for a target sensitivity add anything? |

**For the rule-out claim,** compare the model with the simple rule **at the same sensitivity**: the rule gives one (sensitivity, specificity) point, so read the model's specificity at the rule's sensitivity from its ROC curve. If a simple score (for example the number of abnormal counts) is used, build its full curve the same way and compare specificity at 95% and 99% sensitivity.

If the model cannot beat the simple rule, there is no contribution. This is the main project risk.

### 4.5 Metrics

**Headline metrics (do not change with disease prevalence, if the case mix within each class stays the same):**
- AUROC
- **Specificity at 95% sensitivity and at 99% sensitivity** (the main business metric: the higher it is, the more low-risk patients can be identified at the same safety level)
- Sensitivity and specificity at the chosen thresholds (and the complements: missed-case rate = 1 − sensitivity, false-positive rate = 1 − specificity)
- Confidence intervals (bootstrap) for every main comparison
- If time allows: subgroup results by age and sex

**Prevalence-dependent metrics (report with a caveat):**
- Positive predictive value (PPV), negative predictive value (NPV), and "share of true cases found in the top 10%, 20%, and 30% of the ranked list"
- **Tests avoided or deferred** = share of the referred queue that falls in the low-risk group
- **Missed cases per 1,000 referred patients** at the lower threshold
- Calibration, if time allows (see the note below)
- The dataset has an artificially high disease prevalence (roughly 45% of the real cases are myeloid neoplasms, 4,810 of 10,794), so these metrics will look better here than in a real clinic.
- Report them (a) on the dataset as it is, and (b) recalculated at a few **assumed** prevalences `p` (for example 5%, 10%, 20%), clearly labeled as assumptions.

**Formulas** (`sens` and `spec` are measured at a fixed threshold, `p` is the assumed prevalence):

- `PPV = (sens × p) / (sens × p + (1 − spec) × (1 − p))`
- `NPV = (spec × (1 − p)) / (spec × (1 − p) + (1 − sens) × p)`
- `Tests avoided (share of queue) = spec × (1 − p) + (1 − sens) × p`
- `Missed cases per 1,000 = 1000 × p × (1 − sens)`
- `Cases found at budget B`: re-weight the two classes to prevalence `p`. Find the threshold `t` for which `sens(t) × p + (1 − spec(t)) × (1 − p) = B` (the share of the queue that gets tested). The share of true cases found is then `sens(t)`. This gives reproducible top-k results at any assumed `p`.

*Illustration only (made-up numbers, not a result):* if `sens = 0.95`, `spec = 0.40`, and `p = 0.10`, the tests avoided are `0.40 × 0.90 + 0.05 × 0.10 = 36.5%` of the queue, and the missed cases are `1000 × 0.10 × 0.05 = 5` per 1,000 referred patients.

**Caveats for the recalculation:**
- It assumes sensitivity and specificity stay the same when prevalence changes, which holds only if the real clinic's patients look like the dataset's patients within each class. This is a strong assumption and must be stated.
- **Calibration** depends on prevalence. A score that looks like "78% risk" in this dataset would be too high in a clinic with a lower prevalence. If scores are shown as probabilities, adjust them for the assumed prevalence (a prior-shift correction) and label them as assumptions.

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
8. **Patient ID:** is there a patient identifier, or is each row a report (CPC)? If there is no ID, "split by patient" and "remove duplicate patients" are not fully possible. State this as a limitation and look for repeated rows by other means (for example identical CBC values and dates, if available).

---

## 6. Research paper

- **Paper:** Elsafty A, et al. "14,441 Genomics-Based Validated Automated Comprehensive Clinicopathologic Correlations for Myeloid Neoplasms." *Scientific Data* 2025; 12: 1819.
- **DOI link:** https://doi.org/10.1038/s41597-025-06284-y
- **Free full text (PubMed Central ID PMC12630706):** https://pmc.ncbi.nlm.nih.gov/articles/PMC12630706/ *(this link was built from the ID and has not been opened)*
- **Where to find the exact data location:** open the paper's "Data Availability" section.

---

## 7. What resources and time could the system save

### 7.1 Honest status

**We have no results yet, and some savings cannot be measured at all with this dataset.** We found no source on current waiting times or prices of molecular tests in Egypt, and the dataset may not contain time information. Any "days saved" or "money saved" number written today would be invented. The offline simulation **can** later give two things: how many true cases are found at a fixed test budget, and what share of tests could be deferred at a fixed sensitivity. The table below shows **what to measure** and **how to calculate it**.

### 7.2 Where savings could come from

| Possible saving | How to measure | Data needed |
|---|---|---|
| **Molecular tests avoided or deferred** (cost) | Share of the referred queue in the low-risk group at 95% and 99% sensitivity, together with the missed cases per 1,000 patients | Available in the dataset (we can simulate this), but see the prevalence caveat in Section 4.5 |
| **Better use of limited molecular tests** (cost) | Share of true cases found within a fixed test budget, compared with random or rule-based ranking | Available in the dataset (we can simulate this), but see the prevalence caveat in Section 4.5 |
| **Earlier work-up for high-risk patients** (time) | Days from CBC to molecular result under the current process, minus days after fast-tracking | Turnaround times from a hospital or lab (not in the dataset as far as we know) |
| **Less time wasted on low-risk patients** (laboratory and staff effort) | Number of low-risk patients who could be handled in the routine queue instead of the urgent one | Queue data from a hospital |
| **Hematopathologist time** | Minutes saved per case if a risk score replaces part of the first review | Time-and-motion measurement with a specialist |

### 7.3 Simple formulas (fill in with real values)

- **Tests avoided or deferred** = share of the queue below the lower threshold. Formula in Section 4.5. It depends on prevalence, so report it on the dataset and at assumed prevalences.
- **Cases found at budget B** = share of true cases found when B% of the queue is tested. Method in Section 4.5.
- **Cost estimate (assumption only)** = tests avoided × assumed cost per test. The cost per test is **not in the dataset** and no official price was found, so it must be labeled as an assumption or taken from a lab quote. Always report it **next to the missed cases per 1,000 patients**, never alone, because it does not include the cost of a missed diagnosis.
- **Days saved per fast-tracked true case** = (current waiting days) − (fast-track waiting days). This needs hospital data.
- **Total days saved** = days saved per case × number of true cases correctly ranked high.

### 7.4 Important limits

- The system **does not replace** molecular testing for any patient who is tested. It reorders the queue and, in the simulation, identifies a low-risk group whose tests might be deferred.
- A missed case is a patient-safety risk. If the low-risk group is ever used to **delay or skip** tests, the miss rate must be measured and limited first. In this project, rule-out is a research result and not a clinical recommendation.
- A claim like "saves X days" or "saves X money" needs a pilot with a real lab. Until then, claim only what the offline simulation shows: *how many true cases are found at a fixed review budget, and what share of tests could be deferred at a given sensitivity, among already-referred patients*, together with the missed-case numbers and the stated assumptions.

---

## 8. Risks and open questions

1. **Selection bias:** all patients were already referred for NGS, so results apply only to referred patients, not to routine screening (Section 1.1).
2. **Artificially high prevalence (about 45%):** PPV, NPV, calibration, top-k, and tests-avoided results will look better than in a real clinic (Section 4.5).
3. **Noisy negative class:** NGS-negative does not prove "no neoplasm"; some cases may be inconclusive (Section 4.3). Experiment B is likely optimistic for rule-out.
4. Circular labels (Section 5.3, point 1) could make the project meaningless.
5. Only 243 CML cases, so results for CML alone may be unstable.
6. No official Egyptian source on the problem yet (Section 3.2), and no official price of a molecular test, so any cost estimate is an assumption.
7. Unknown license for commercial use.
8. A model trained on one source of cases may not work in other hospitals. We cannot claim generalisation without outside data.
9. Possible patient overlap between the 2024 and 2025 versions if both are used (Section 4.2).
10. This is a research prototype, not a medical device. Clinical use would need regulatory and ethical approval.
11. **Rule-out safety:** a patient wrongly placed in the low-risk group is a missed cancer. The miss rate must always be reported, and no claim of safe skipping is made.
12. **The simple rule may do as well as the model** at the same sensitivity. Doctors already suspected these patients, so a rule like "any abnormal white-cell count" may save as many tests. If so, that is the honest result (Section 4.4).
13. **Low specificity at 99% sensitivity** could mean very few tests are avoided. This is a valid negative finding and must be reported as is.
14. **Threshold drift:** a threshold chosen on validation to reach 95% or 99% sensitivity may give lower sensitivity on the test set. Report the achieved value with its confidence interval.
15. **No patient ID** (Section 5.3, point 8) would limit patient-level splitting and duplicate removal.
16. **Novelty:** CBC-based machine learning for leukemia is likely already published (to be confirmed in the literature search). The contribution must be stated as the Egyptian referred-patient setting and the honest rule-out analysis, not as a new way to detect leukemia from blood counts.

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

1. Download **one** Figshare version (the one matching the paper's 14,441 count) and complete the checklist in Section 5.3 (including the patient-ID check).
2. Print the sheet names and column headers, and mark each column as an allowed input, a target, or leakage.
3. Count real cases per class after removing synthetic rows, and check whether benign and inconclusive negatives can be separated.
4. Make **one** patient-level (or report-level) split with Experiment A labels, lock it, and derive Experiment B from it (Section 4.2).
5. Build the baselines (random, simple rule) and compute the simple rule's sensitivity and specificity, so the model can be compared **at the same sensitivity** (Section 4.4).
6. Do a focused literature search to confirm what is already published on CBC-based prediction of myeloid neoplasms, and write the contribution so it does not overclaim novelty (Section 8, point 16).
7. Look for Egyptian evidence on molecular-test delays and prices (Section 3.2), or label the cost per test as an assumption.
8. Agree with the supervisor on the target sensitivities (95% and 99%) and on how the upper threshold is set (Section 4.1).
9. Only then develop the model, choose both thresholds on validation data, and run Experiments A and B once each on the test set (Section 4.3), with bootstrap confidence intervals and the prevalence recalculation (Section 4.5).
