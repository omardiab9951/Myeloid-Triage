# Agile Scrum Plan: Myeloid Neoplasm Triage Project

**Duration:** Sun 6 Dec 2026 to Sun 20 Dec 2026 (2 weeks)
**Team:** 3 members (A, B, C)
**Product Owner:** Supervisor
**Project:** Early-warning triage for myeloid neoplasms from routine blood counts (CBC + smear), using the Elsafty dataset (Egyptian real-world data)

---

## 1. Project Goal

Build a model that reads CBC and smear findings and **ranks patients by risk** of a myeloid neoplasm, so high-risk patients are sent for molecular testing first.

**Main claim we can make:** how many true cases are found at a fixed review budget (top 10%, 20%, 30% of the ranked list), compared with a random ranking and a simple rule.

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
- Build `column_dictionary.csv`: mark each column as **Input**, **Target**, or **Leakage**
- Audit the labels: were they created by rules built from CBC values? (circularity check)
- Remove synthetic rows and count real cases per class (check against the paper: 243 CML, 4,567 non-CML, 5,984 benign)
- Run EDA: distributions, missing values, outliers
- Literature search: what is already published on CBC-based prediction of myeloid neoplasms
- Review B's work for leakage
- Sprint 2: error analysis (which cases does the model miss?)
- Optional: SHAP feature importance
- Write the data and limitations sections of the report

### Member B: Data Engineering (the chef, never ML)

B prepares the data using only what A approved. B does not train models, build baselines, tune, or calculate scores.

- Clean text into numbers, fix units
- Handle missing values (imputation methods), outliers, and duplicates
- Encode categories (for example sex, smear findings)
- Scale numbers
- Feature engineering (about 1 day only): neutrophil-to-lymphocyte ratio, abnormal-range flags, missing-value flags
- **Split by patient** into train, validation, and test, then **lock the test set**
- Build the **preprocessing pipeline** (stops before the model)
- Data documentation, README, reproducibility check
- Write the methods section of the report

### Member C: Modeling & Evaluation (the builder)

C owns everything that involves a model or a score.

- Build the evaluation function (true cases found in the top 10/20/30%)
- Build baselines: random ranking and simple rule
- Train models: logistic regression, then random forest or gradient boosting
- Tune on validation data only and choose thresholds on validation data only
- **Gate 2:** does the model beat the simple rule?
- **Run the test set once**, with bootstrap confidence intervals
- Stretch: CML-only task
- Slides and demo notebook

---

## 3. Scope

### Must have

1. Dataset audit and column dictionary
2. Clean, patient-level train/validation/test split using real rows only
3. Baselines: random and simple rule
4. One or two real models
5. Evaluation at fixed review budgets, with confidence intervals
6. Short report and demo slides

### Stretch (only if ahead of schedule)

- CML-only task (only 243 real cases, so results will be unstable)
- Calibration plots and subgroup analysis by age and sex
- SHAP feature importance
- Experiment 2: add synthetic rows to the **training set only**, test on the same real test set

### Out of scope

- Deployment or a web app
- Any claim of "days saved"
- Synthetic rows in the validation or test sets
- Deep learning

---

## 4. Sprint 1: "Know your data" (Sun 6 to Thu 10 Dec)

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

**If the answer is bad:** reframe the project honestly as *"How much of the diagnosis can routine blood counts recover, and is the labeling circular?"* This is still a valid finding. Talk to the supervisor the same day.

---

## 5. Sprint 2: "Build, test, report" (Sun 13 to Sun 20 Dec)

**Sprint goal:** By Thursday 17 Dec, we have a tested model, honest results, and a finished report. Sunday is polish and demo.

| Day | A | B | C |
|---|---|---|---|
| **Sun 13** | Literature search, report | Data-quality fixes requested by C, report (methods) | Model v1 with cross-validation |
| **Mon 14** | Literature search, report | Data-quality fixes, report (methods) | Model v2 and tuning on validation, threshold selection |
| **Tue 15** | Report (data and limitations) | Report, README. | Finalize model. **Gate 2** |
| **Wed 16** | Error analysis | Reproducibility check | **Run test set once**, bootstrap confidence intervals |
| **Thu 17** | Finish report sections | README done | Slides. **Feature freeze** (stretch tasks only if on schedule) |
| **Fri 18 to Sat 19** | Rest or buffer | Rest or buffer | Rest or buffer |
| **Sun 20** | Final review | Final review | Demo, final supervisor review, retrospective, submit |

### Gate 2: Does the model beat the rule? (Tue 15 Dec)

- **Yes:** proceed to the final test run.
- **No:** do not hide it. Report it honestly. "A simple rule is as good as machine learning here" is a legitimate result. Spend the saved time on error analysis and a strong limitations section.

---

## 6. Scrum Ceremonies

| Ceremony | When | Length |
|---|---|---|
| Sprint planning | Sun 6 Dec, Sun 13 Dec | 45 to 60 min |
| Daily stand-up | Every working day, same time | 10 min (async chat is fine) |
| Sprint review | Thu 10 Dec, Sun 20 Dec | 30 min |
| Retrospective | Right after each review | 20 min |
| Supervisor check-in | Tue 8 Dec (Gate 1), Sun 20 Dec | 20 min |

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
- [ ] Results are saved with the random seed and data version noted

---

## 8. Rules for Everyone

1. **Never use leakage columns** (flow cytometry, NGS/PCR results, final diagnosis, or anything generated from them).
2. **Fit imputers and scalers on training data only**, then apply them to validation and test.
3. **Split by patient**, so one patient never appears in both train and test.
4. **Real rows only** in the validation and test sets. Synthetic rows are never tested on.
5. **Only C touches the test set, and only once.**
6. **Report honestly.** If a simple rule beats the model, that is still a valid result.

---

## 9. Dependencies and Handoffs

| Handoff | From → To | Deadline |
|---|---|---|
| First-draft `column_dictionary.csv` | A → B | Mon 7 Dec, end of day |
| Class counts and Gate 1 recommendation | A → All | Tue 8 Dec |
| Frozen train/validation/test files | B → C | Wed 9 Dec |
| Preprocessing pipeline object | B → C | Thu 10 Dec |
| Final model and test results | C → A | Wed 16 Dec |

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
| Peeking at the test set | Only C runs it, once |
| Scope creep ("let's add deep learning") | The Product Owner decides. Anything new replaces something else |
| Only 243 CML cases | CML-only results are stretch and reported with wide confidence intervals |

---

## 11. Known Limits of the Project

- Dataset details (columns, label creation, license, version) are **not yet verified**. Section 5.3 of the project brief is the checklist.
- No official Egyptian source on molecular-test waiting times was found, so the problem statement must be worded carefully.
- Results come from one source of cases and cannot be claimed to generalize to other hospitals.
- This is a research prototype, not a medical device.
