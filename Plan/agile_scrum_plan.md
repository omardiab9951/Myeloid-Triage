# Agile Scrum Plan: Myeloid Neoplasm Triage Project

**Duration:** Sun 6 Dec 2026 to Sun 20 Dec 2026 (2 weeks)
**Team:** 3 members (A, B, C)
**Product Owner:** Supervisor
**Project:** Risk estimation, prioritisation, and rule-out simulation for patients already referred for molecular testing, using CBC + smear findings, on the Elsafty dataset (Egyptian real-world data)
**Revised:** Sat 12 Dec 2026 (revision 2), to match revision 2 of the project brief

**What changed in revision 2:**

1. The contribution now has two parts that use the **same risk score**: (a) rank the referred queue so high-risk patients are tested first, and (b) identify a low-risk group whose molecular tests might be deferred at a fixed sensitivity (95% or 99%). Part (b) is the main business value and a research simulation only.
2. The model **estimates risk**. It never "diagnoses cancer".
3. New headline metric: **specificity at 95% and 99% sensitivity**. New prevalence-dependent metrics: tests avoided or deferred, missed cases per 1,000 referred patients, and an assumed-cost estimate.
4. Experiments A and B share **one locked split**. Cross-validation stays inside the training set. A patient-ID check is added.
5. Gate 2 now compares the model with the simple rule **at the same sensitivity**.
6. Gate 1's outcome was not recorded in the plan, so Section 4 now has a table to fill in.
7. New claims we will **not** make, new risks, and an updated cut order if time runs short.

**Earlier revision (still in force):** (1) scope is "triage among already-referred patients", not routine screening; (2) headline metrics are prevalence-independent, and prevalence-dependent metrics are reported at assumed prevalences too; (3) the negative class is treated as noisy, so C runs two experiments (A and B); (4) only one Figshare version is used; (5) Sprint 1 ended on Thu 10 Dec, so any Sprint 1 item not finished, or affected by the changes, moves to a catch-up block on Sun 13 Dec.

---

## 1. Project Goal

Build a model that reads CBC and smear findings and gives each already-referred patient a **risk score** for a myeloid neoplasm. We use the score in two ways:

1. **Prioritise:** rank the referred queue so high-risk patients are sent for molecular testing first.
2. **Rule-out (simulation):** with a lower threshold, identify a low-risk group whose tests might be deferred while still catching 95% or 99% of true cases.

**Scope reminder:** every patient in the dataset was already sent for NGS testing, so a doctor already suspected a problem. We make **no claim** about screening the general population or people coming for a routine checkup.

**Main claims we can make:**

- **Headline (stable across prevalence):** AUROC and **specificity at 95% and 99% sensitivity**, compared with a random ranking and a simple rule **at the same sensitivity**. Sensitivity and specificity at the chosen thresholds are reported too, with confidence intervals.
- **Budget and rule-out view (depends on prevalence):** tests avoided or deferred at 95% and 99% sensitivity, missed cases per 1,000 referred patients, and how many true cases are found at a fixed review budget (top 10%, 20%, 30% of the ranked list). All are reported on the dataset **and** at assumed realistic prevalences (for example 5%, 10%, 20%), clearly labeled as assumptions.
- **Cost view (assumption only):** tests avoided × an assumed cost per test, always shown next to the missed cases per 1,000 patients.

**Claims we will NOT make:**

- That the model diagnoses cancer (only molecular testing confirms it).
- That tests can be safely skipped in a clinic (rule-out is a research result, not a clinical recommendation).
- That it saves "days" or "money" in a real hospital (this needs a pilot).
- That it works for routine screening or in other hospitals.

---

## 2. Team Roles

| Member | Role | The one question they answer |
|---|---|---|
| **A** | Data Audit & Research | "Is the data valid?" |
| **B** | Data Engineering (data only, **no ML**) | "Is the data ready?" |
| **C** | Modeling & Evaluation | "Does the model work?" |

**Flow of work:** A decides what is allowed → B cleans and splits it → C trains and tests on it → A analyzes the errors.

**Scrum Master:** A in Sprint 1, B in Sprint 2. The Scrum Master runs stand-ups and removes blockers.

### Member A: Data Audit & Research (the inspector)

A studies the data and decides what is allowed. A does not change the data.

- Open the file and list all sheets and columns
- **Choose one Figshare version** (the one matching the paper's 14,441 count) and write down which one in the README
- Build `column_dictionary.csv`: mark each column as **Input**, **Target**, or **Leakage**
- Audit the labels: were they created by rules built from CBC values? (circularity check)
- **Check the negative class:** is there a column that separates truly benign cases from inconclusive ones? Report the counts. This decides whether Experiment B is possible.
- **Confirm the referral context:** were all real cases referred for NGS? This keeps the scope statement accurate.
- **Check for a patient ID:** is each row a patient or a report? If there is no ID, write down how duplicates will be detected and state "no patient-level split" as a limitation.
- Remove synthetic rows and count real cases per class (check against the paper: 243 CML, 4,567 non-CML, 5,984 benign or inconclusive). Note the resulting prevalence (about 45% positive is expected).
- Run EDA: distributions, missing values, outliers
- Literature search: what is already published on CBC-based prediction of myeloid neoplasms, including a **novelty check** (our contribution is the Egyptian referred-patient setting and the honest rule-out analysis, not a new way to detect leukemia)
- Review B's work for leakage
- Sprint 2: error analysis, with a focus on **the true cases that fall into the low-risk group** at the 95% and 99% thresholds (what do their CBC and smear findings look like, and are they CML or non-CML?)
- Optional: SHAP feature importance
- Write the data and limitations sections of the report (selection bias, high prevalence, noisy negatives, rule-out safety)

### Member B: Data Engineering (the chef, never ML)

B prepares the data using only what A approved. B does not train models, build baselines, tune, or calculate scores.

- Clean text into numbers, fix units
- Handle missing values (imputation methods), outliers, and duplicates
- **Remove duplicate patients** (as far as A's patient-ID finding allows) and never combine the 2024 and 2025 versions without deduplicating first
- Encode categories (for example sex, smear findings)
- Scale numbers
- Feature engineering (about 1 day only): neutrophil-to-lymphocyte ratio, abnormal-range flags, missing-value flags
- **Prepare two label versions** from A's audit (data work only):
  - **Version A:** all NGS-negative cases labeled negative
  - **Version B:** inconclusive cases excluded, only clearly benign negatives kept (if A confirms they can be separated)
- **Make ONE split** (by patient if there is an ID, otherwise by report) into train, validation, and test on the real rows with Version A labels, then **lock the test set**. **Version B is the same split with the inconclusive cases removed from each part.** Never make a separate split for Version B, so the comparison of A and B stays fair.
- Build the **preprocessing pipeline** (stops before the model; imputers and scalers fitted on training data only)
- Data documentation, README, reproducibility check
- Write the methods section of the report

### Member C: Modeling & Evaluation (the builder)

C owns everything that involves a model or a score.

- Build the evaluation function:
  - Headline: AUROC, **specificity at 95% and 99% sensitivity**, sensitivity and specificity at the chosen thresholds (and missed-case and false-positive rates)
  - Budget view: true cases found in the top 10/20/30%
  - **Prevalence recalculation** at assumed prevalences `p` (sens and spec measured at a fixed threshold):
    - `PPV = (sens × p) / (sens × p + (1 − spec) × (1 − p))`
    - `NPV = (spec × (1 − p)) / (spec × (1 − p) + (1 − sens) × p)`
    - `Tests avoided (share of queue) = spec × (1 − p) + (1 − sens) × p`
    - `Missed cases per 1,000 = 1000 × p × (1 − sens)`
    - `Cases found at budget B`: re-weight the two classes to prevalence `p`, find the threshold `t` where `sens(t) × p + (1 − spec(t)) × (1 − p) = B`, and report `sens(t)`
  - **Cost estimate (assumption only):** tests avoided × assumed cost per test
- Build baselines: random ranking, simple rule, and a standard classifier at a default cutoff. Compute the simple rule's sensitivity and specificity so the model can be compared **at the same sensitivity**.
- Train models: logistic regression, then random forest or gradient boosting. Cross-validation, if used, runs **inside the training set only**, with folds grouped by patient (or by report if there is no ID).
- **Run Experiments A and B** (all negatives vs. inconclusive excluded) on the shared split and compare. Experiment A is the primary result.
- Tune on validation data only. Choose both thresholds on validation data only:
  - **Lower (rule-out) threshold:** the highest cutoff with validation sensitivity of at least 95%, and a second version at least 99%
  - **Upper (fast-track) threshold:** set as the Product Owner decides (a fixed share of the queue, for example the top 20%, or a target PPV), fixed on validation data
- **Gate 2:** does the model beat the simple rule at the same sensitivity?
- **Run the test set once per experiment** (both rule-out thresholds in that one run), with bootstrap confidence intervals. Report the **achieved** test sensitivity, which can be lower than the validation target.
- Save the test predictions (with case IDs) for A's error analysis
- Stretch: CML-only task
- Slides and demo notebook

---

## 3. Scope

### Must have

1. Dataset audit and column dictionary (including benign vs. inconclusive check, referral check, and patient-ID check)
2. One Figshare version, deduplicated as far as the data allows
3. One clean train/validation/test split using real rows only (by patient if there is an ID), shared by Experiments A and B
4. Baselines: random, simple rule (compared at the same sensitivity), and a default-cutoff classifier
5. One or two real models
6. Evaluation with headline metrics (AUROC, specificity at 95% and 99% sensitivity, sensitivity and specificity at the thresholds) plus prevalence-dependent metrics (PPV, NPV, top-k, tests avoided, missed cases per 1,000) at the dataset prevalence and at assumed prevalences, with confidence intervals
7. Two thresholds chosen on validation data (lower for rule-out, upper for fast-track)
8. Experiments A and B for the noisy negative class (B only if the data allows)
9. Assumed-cost estimate, labeled as an assumption and shown with the missed cases per 1,000 (lowest priority of the must-haves)
10. Short report and demo slides

### Stretch (only if ahead of schedule)

- CML-only task (only 243 real cases, so results will be unstable)
- Calibration plots (with a prior-shift adjustment for assumed prevalences) and subgroup analysis by age and sex
- SHAP feature importance
- Experiment 2: add synthetic rows to the **training set only**, test on the same real test set

### Out of scope

- Deployment or a web app
- Any claim of "days saved" or "money saved" in a real hospital
- Any claim that the model diagnoses cancer
- Any claim that tests can be safely skipped in clinical use
- Any claim that the model works for routine screening of the general population
- Synthetic rows in the validation or test sets
- Deep learning

---

## 4. Sprint 1: "Know your data" (Sun 6 to Thu 10 Dec) — ended

**Sprint goal:** By Thursday, we have a verified, leak-free dataset, a locked test set, and working baselines.

| Day | A | B | C |
|---|---|---|---|
| **Sun 6** | Set up repo, download data, read the paper | Download data, build pipeline skeleton | Start evaluation function |
| **Mon 7** | Column dictionary (first draft by end of day), EDA | Cleaning on safe CBC columns | Evaluation function |
| **Tue 8** | Label audit, remove synthetic rows, class counts. **Gate 1 at end of day** | Full cleaning using A's dictionary | Evaluation function |
| **Wed 9** | Leakage review of B's work | Imputation, patient-level split, lock test set | Baselines |
| **Thu 10** | Literature search | Feature engineering, hand over preprocessing pipeline | Baselines done. **Sprint review and retrospective** |
| **Fri 11 to Sat 12** | Rest or buffer | Rest or buffer | Rest or buffer |

### Gate 1: Go/No-Go (Tue 8 Dec, with supervisor)

Ask:

1. Were labels created by rules that use CBC values? (If yes, the model may just relearn those rules.)
2. Are there enough real cases per class?
3. Are CBC values stored as numbers, not only as text?
4. Are there any date or turnaround-time columns?
5. **Can benign and inconclusive negatives be separated?** (decides whether Experiment B is possible)
6. **Were all real cases referred for NGS?** (confirms the scope statement)
7. **Which Figshare version are we using?** (one only)
8. **Is there a patient ID?** (decides whether a real patient-level split and duplicate removal are possible)

**If the answer is bad:** reframe the project honestly as *"How much of the diagnosis can routine blood counts recover, and is the labeling circular?"* This is still a valid finding. Talk to the supervisor the same day.

### Gate 1 outcome (fill in; A records, the whole team checks)

This plan did not record what Gate 1 found, and everything in Sprint 2 depends on it. Fill in the table at the Sun 13 planning meeting. If Gate 1 was skipped or only partly done, write that down and do it now.

| Question | Answer | Evidence (sheet, column, count) | Decision |
|---|---|---|---|
| 1. Labels created by CBC-based rules? | *to fill* | | |
| 2. Real cases per class | *to fill* | | |
| 3. CBC stored as numbers? | *to fill* | | |
| 4. Date or turnaround columns? | *to fill* | | |
| 5. Benign vs. inconclusive separable? | *to fill* | | Experiment B: possible or not |
| 6. All real cases referred for NGS? | *to fill* | | |
| 7. Figshare version used | *to fill* | | |
| 8. Patient ID present? | *to fill* | | Split by patient or by report |

### Sprint 1 carry-over check (Sat 12 or Sun 13 morning)

Because the brief was revised after Sprint 1, the team checks these items and finishes any that are missing:

- [ ] A: version choice, benign-vs-inconclusive check, referral check, and patient-ID check are written in the column dictionary or README
- [ ] A: the Gate 1 outcome table above is filled in
- [ ] B: duplicates removed (as far as the ID allows), one data version used, label Versions A and B prepared (or B marked "not possible" with A's reason)
- [ ] B: **one** split and locked test set exist on Version A labels, and Version B is that same split with the inconclusive cases removed. If a separate split was made for Version B, redo it and tell C.
- [ ] C: evaluation function includes AUROC, sensitivity, specificity, **specificity at 95% and 99% sensitivity**, and the prevalence recalculation (PPV, NPV, tests avoided, missed cases per 1,000, cases found at budget)
- [ ] C: the simple rule's sensitivity and specificity are computed, so the model can be compared at the same sensitivity

---

## 5. Sprint 2: "Build, test, report" (Sun 13 to Sun 20 Dec)

**Sprint goal:** By Thursday 17 Dec, we have a tested model, honest results, and a finished report. Sunday is polish and demo.

| Day | A | B | C |
|---|---|---|---|
| **Sun 13** | Finish carry-over items, fill in the Gate 1 table, literature search (including novelty check), report | Finish carry-over items (dedup, label versions, shared split), report (methods) | Finish carry-over items in the evaluation function. Model v1 with cross-validation (training set only) on Experiment A labels |
| **Mon 14** | Literature search, report | Data-quality fixes requested by C, report (methods) | Model v2 and tuning on validation. Choose the lower thresholds (95% and 99% sensitivity) and the upper threshold on validation. Repeat on Experiment B labels if available |
| **Tue 15** | Report (data and limitations) | Report, README | Finalize model and thresholds. **Gate 2** |
| **Wed 16** | Error analysis (validation errors first, test errors after C's handoff, no model changes afterwards) | Reproducibility check | **Run test set once per experiment**, bootstrap confidence intervals, prevalence recalculation, tests avoided, assumed-cost estimate. Hand over saved predictions to A |
| **Thu 17** | Finish report sections | README done | Slides. **Feature freeze** (stretch tasks only if on schedule) |
| **Fri 18 to Sat 19** | Rest or buffer | Rest or buffer | Rest or buffer |
| **Sun 20** | Final review | Final review | Demo, final supervisor review, retrospective, submit |

### Gate 2: Does the model beat the rule? (Tue 15 Dec, on validation data)

- **Compare at the same sensitivity:** the model's specificity at the simple rule's sensitivity, and at 95% and 99% sensitivity, against the rule's specificity. Also compare AUROC with the baselines.
- **Yes:** proceed to the final test run.
- **No:** do not hide it. Report it honestly. "A simple rule is as good as machine learning here" is a legitimate result. Spend the saved time on error analysis and a strong limitations section.
- **If specificity at 99% sensitivity is very low** (few tests avoided), the rule-out claim is not supported at that level. Report it as is. The ranking result can still stand on its own.
- Also compare Experiment A and Experiment B. If the results differ a lot, label noise matters, and the report must say so. Remember that Experiment B is probably optimistic for rule-out.

---

## 6. Scrum Ceremonies

| Ceremony | When | Length |
|---|---|---|
| Sprint planning | Sun 6 Dec, Sun 13 Dec (the Sun 13 meeting also fills in the Gate 1 table and settles the open decisions in Section 9) | 45 to 60 min |
| Daily stand-up | Every working day, same time | 10 min (async chat is fine) |
| Sprint review | Thu 10 Dec, Sun 20 Dec | 30 min |
| Retrospective | Right after each review | 20 min |
| Supervisor check-in | Tue 8 Dec (Gate 1), Sun 13 Dec (decisions on thresholds, 15 min), Sun 20 Dec | 15 to 20 min |

**Daily stand-up questions:**

1. What did I finish?
2. What will I do today?
3. What is blocking me?

**Task board columns:** Backlog → To Do → In Progress → Review → Done (Trello, Notion, or GitHub Projects).

---

## 7. Definition of Done

A task is done only if:

- [ ] Code is in the shared repo and runs from top to bottom
- [ ] Another team member reviewed it
- [ ] It uses no forbidden columns (flow cytometry, NGS/PCR results, final diagnosis)
- [ ] Imputers, scalers, and thresholds were fitted or chosen without using the test set
- [ ] Results are saved with the random seed, data version, and label version (A or B) noted
- [ ] Any prevalence-dependent metric (PPV, NPV, calibration, top-k, tests avoided, missed cases per 1,000) is labeled with the prevalence it was computed at
- [ ] For any fixed-sensitivity result, the validation target (95% or 99%) **and** the achieved test sensitivity with its confidence interval are both reported
- [ ] Any cost figure is labeled as an assumption and shown next to the missed cases per 1,000

---

## 8. Rules for Everyone

1. **Never use leakage columns** (flow cytometry, NGS/PCR results, final diagnosis, or anything generated from them).
2. **Fit imputers and scalers on training data only**, then apply them to validation and test.
3. **Split by patient**, so one patient never appears in both train and test. If there is no patient ID, split by report and state it as a limitation.
4. **Real rows only** in the validation and test sets. Synthetic rows are never tested on.
5. **Only C runs the model on the test set, and only once per experiment.** Others only read C's saved results.
6. **Use one Figshare version only.** If versions are ever combined, deduplicate patients first.
7. **Word the scope correctly:** "risk estimation, prioritisation, and rule-out simulation among patients already referred for molecular testing". Never write "routine screening", and never write that the model "diagnoses" cancer.
8. **Lead with prevalence-independent metrics** (AUROC, specificity at 95% and 99% sensitivity). Report PPV, NPV, calibration, top-k, tests avoided, and missed cases per 1,000 with the prevalence caveat and at assumed prevalences. The recalculation assumes sensitivity and specificity stay the same at other prevalences, which must be stated.
9. **Report honestly.** If a simple rule beats the model, that is still a valid result.
10. **One shared split for Experiments A and B.** Cross-validation happens inside the training set only, with grouped folds.
11. **Rule-out is a research result, not a clinical recommendation.** Never write "safe to skip", "days saved", or "money saved". Any cost is an assumption.
12. **Choose thresholds on validation data only.** On the test set, report the achieved sensitivity, even if it is below the target.

---

## 9. Dependencies and Handoffs

| Handoff | From → To | Deadline |
|---|---|---|
| First-draft `column_dictionary.csv` | A → B | Mon 7 Dec, end of day |
| Class counts and Gate 1 recommendation | A → All | Tue 8 Dec |
| Version choice, benign-vs-inconclusive result, referral check, patient-ID answer | A → B, C | Sun 13 Dec (carry-over) |
| Frozen train/validation/test files: one split on Version A labels, with Version B as the same split minus the inconclusive cases | B → C | Wed 9 Dec for the Version A split (check it is the shared one); Sun 13 Dec for Version B |
| Preprocessing pipeline object | B → C | Thu 10 Dec |
| **Decision:** target sensitivities (95% and 99%) and how the upper threshold is set | Product Owner → C | Sun 13 Dec (planning meeting and supervisor check-in) |
| Final model, thresholds, and saved test predictions | C → A | Wed 16 Dec |

---

## 10. Risks and Responses

| Risk | Response |
|---|---|
| Data file is messy or text-only | Give it a full extra day, drop stretch tasks first |
| Labels turn out to be circular | Use the reframe at Gate 1 |
| B cannot clean before A's dictionary is ready | B builds the skeleton on obviously safe CBC columns until Mon 7 |
| Feature engineering takes too long | Limit to about 1 day |
| Someone is sick or blocked | Every task has a reviewer. Cut stretch work first |
| Report left to the last day | Report outline starts in Sprint 1, sections written as work finishes |
| Peeking at the test set | Only C runs it, once per experiment. A reads saved predictions only after the final run |
| Scope creep ("let's add deep learning") | The Product Owner decides. Anything new replaces something else |
| Only 243 CML cases | CML-only results are stretch and reported with wide confidence intervals |
| Selection bias (all patients already referred) | Word the scope as triage among referred patients, never screening |
| Artificially high prevalence (about 45%) | Lead with AUROC and specificity at fixed sensitivity. Report PPV, NPV, top-k, tests avoided, and missed cases per 1,000 at assumed prevalences |
| Noisy negative class | Run Experiments A and B and compare. If benign and inconclusive cannot be separated, state it as a limitation. Treat B as optimistic for rule-out |
| Duplicate patients across 2024 and 2025 versions | Use one version. Deduplicate if versions are combined |
| No patient ID in the dataset | Split by report, state the limitation, and look for repeated rows by other means |
| Revision added work late in the schedule | Use the Sun 13 carry-over block. Use the cut order below |
| C is overloaded (new metrics and thresholds) | Follow the cut order below. A reviews C's evaluation code. B stays on data work only |
| Rule-out safety: true cases land in the low-risk group | Always report missed cases per 1,000 and the achieved test sensitivity. A analyses these cases. No claim of safe skipping |
| Simple rule matches the model at the same sensitivity | Report it honestly at Gate 2. The ranking result and error analysis still stand |
| Very low specificity at 99% sensitivity (few tests avoided) | Report it as a valid negative finding. Keep the 95% version if it is the only informative one |
| Test sensitivity falls below the validation target | Report the achieved value with a confidence interval. Never re-tune on the test set |
| Contribution looks like existing work | The literature search includes a novelty check. State the contribution as the Egyptian referred-patient setting plus the honest rule-out analysis |
| Cost per test is unknown | Label the cost as an assumption, or use a lab quote if one is found |

**Cut order if time runs short (proposed, the Product Owner can change it):** 1) stretch tasks, 2) Experiment B, 3) the assumed-cost estimate, 4) the 99% sensitivity version (keep the 95% version). Experiment A, the baselines, and the missed-case reporting are never cut.

---

## 11. Known Limits of the Project

- Dataset details (columns, label creation, license, version, patient ID) are **not yet verified** in this document. Section 5.3 of the project brief is the checklist, and the Gate 1 outcome table in Section 4 is where the answers go.
- Results apply only to patients **already referred for molecular testing**. They do not show the model works for routine screening.
- The model estimates risk. It does not diagnose cancer.
- The rule-out result is a **research simulation**, not a clinical recommendation. Any real use would need a pilot, a measured miss rate, and ethical and regulatory approval.
- The dataset has an artificially high disease prevalence, so PPV, NPV, calibration, top-k, and tests-avoided results may not transfer to real clinics. The recalculation at assumed prevalences also assumes sensitivity and specificity stay the same, which may not be true.
- The NGS-negative group may contain inconclusive cases, not only truly benign ones. Experiment B probably makes rule-out look better than it is.
- Without a patient ID, the split is by report and duplicate patients cannot be fully removed.
- The achieved sensitivity on the test set can be lower than the 95% or 99% target chosen on validation.
- No official Egyptian source on molecular-test waiting times or prices was found, so the problem statement must be worded carefully and any cost estimate is an assumption.
- Results come from one source of cases and cannot be claimed to generalize to other hospitals.
- CBC-based machine learning for leukemia is likely already published (to be confirmed), so novelty must not be overclaimed.
- This is a research prototype, not a medical device.
