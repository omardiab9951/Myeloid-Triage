"""

=====================================

    Step 1  List all sheets and columns
    Step 2  Build column_dictionary.csv (Input / Target / Leakage)
    Step 3  Label audit (circularity check)
    Step 4  Remove synthetic rows and count real cases per class
    Step 5  EDA: missing values, distributions, outliers

Data: download the workbook from https://doi.org/10.6084/m9.figshare.29586065
and put it next to this script.

Run:   python member_a_data_audit.py
Needs: pandas, openpyxl, matplotlib
Outputs:
    column_dictionary.csv
    eda_outputs/  (tables and plots)
"""

import os

import matplotlib
import pandas as pd

matplotlib.use("Agg")  # save plots to files, no window
import matplotlib.pyplot as plt

# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------
FILE = "Elsafty_Reports_of_Myeloid_Neoplasms_2024 (1).xlsx"
EDA_DIR = "eda_outputs"

REAL_SHEETS = ["Real Non-CML MN", "Real CML", "Real NGS Negative"]
SYNTHETIC_SHEET = "Synthetic Genomics"
CLASS_NAMES = {"Real CML": "CML", "Real Non-CML MN": "Non-CML MN",
               "Real NGS Negative": "Benign"}
PAPER_COUNTS = {"Real CML": 243, "Real Non-CML MN": 4567, "Real NGS Negative": 5984}

# Column rules (used in Step 2)
DEMOGRAPHICS = ["Age", "Gender"]
CBC = ["Hgb", "Hct", "MCV", "MCH", "RDW%", "PLT", "WBC",
       "NEUTRO%", "LYMPH%", "MONO%", "EOSINO%", "BASO%"]
SMEAR = ["Meta%", "Myelo%", "nRBCs / 100 WBCs", "Bands%", "Promyelocytes%",
         "Immature Mono Nuclear Cells (IMNC-%)", "BLASTS%", "Teardrop-RBCs",
         "Atypical Lymph", "Toxic Granulations", "Plt  Clumps", "Giant Plt "]
TARGETS = ["Myeloid Neoplasm Sub-Category"]
# Decided in Step 5: ~97% empty, but fully filled for CML only.
# Whether a value is present reveals the class, so the model must not see them.
MISSINGNESS_LEAK = ["BASO%", "Meta%", "Myelo%", "nRBCs / 100 WBCs"]

# Columns examined in EDA (before the missingness decision)
EDA_INPUTS = ["Age", "Gender", "Hgb", "Hct", "MCV", "MCH", "RDW%", "PLT", "WBC",
              "NEUTRO%", "LYMPH%", "MONO%", "EOSINO%", "BASO%",
              "Meta%", "Myelo%", "nRBCs / 100 WBCs"]
DIFFERENTIAL = ["NEUTRO%", "LYMPH%", "MONO%", "EOSINO%", "BASO%", "Meta%", "Myelo%"]


def header(title):
    print("\n" + "=" * 70)
    print(title)
    print("=" * 70)


# ---------------------------------------------------------------------------
# Step 1: List all sheets and columns
# ---------------------------------------------------------------------------
def step1_list_sheets(sheets):
    header("STEP 1: Sheets and columns")
    print(f"Number of sheets: {len(sheets)}")
    for name, table in sheets.items():
        print(f"\n  {name}: {table.shape[0]} rows, {table.shape[1]} columns")
        print(f"    First 15 columns: {list(table.columns[:15])}")
    print(f"\nTotal rows: {sum(t.shape[0] for t in sheets.values())}")


# ---------------------------------------------------------------------------
# Step 2: Column dictionary
# ---------------------------------------------------------------------------
def classify(col):
    """Return (role, reason) for one column name."""
    low = col.lower()
    if col in MISSINGNESS_LEAK:
        return "Leakage", "Missingness pattern reveals class (filled for CML, ~97% empty otherwise; Step 5)"
    if col in DEMOGRAPHICS:
        return "Input", "Demographic"
    if col in CBC:
        return "Input", "Routine CBC value"
    if col in SMEAR:
        return "Input", "Blood smear finding"
    if col in TARGETS:
        return "Target", "Diagnosis sub-type (the answer)"
    if "clinico-pathologic correlation" in low:
        return "Leakage", "Final written report; contains the diagnosis"
    if "flow cytometry" in low:
        return "Leakage", "Flow cytometry result (forbidden, Section 4.2)"
    if col == "Dysplasia":
        return "Leakage", "Flow-cytometry dysplasia screening per paper (forbidden)"
    return "Leakage", "Molecular / genetic / CML history result (forbidden)"


def step2_column_dictionary(sheets):
    header("STEP 2: Column dictionary")
    seen = {}
    for sheet, table in sheets.items():
        for col in table.columns:
            seen.setdefault(col, []).append(sheet)

    rows = [{
        "column_name": "[sheet name]",
        "role": "Target",
        "reason": "Main label: CML / Non-CML MN / NGS Negative (benign)",
        "available_in_real_data": True,
        "sheets": "; ".join(REAL_SHEETS),
    }]
    for col, where in seen.items():
        role, reason = classify(col)
        rows.append({
            "column_name": col,
            "role": role,
            "reason": reason,
            "available_in_real_data": any(s in REAL_SHEETS for s in where),
            "sheets": "; ".join(where),
        })

    out = pd.DataFrame(rows)
    out.to_csv("column_dictionary.csv", index=False)

    print(f"Columns classified: {len(out)}  -> column_dictionary.csv")
    print(out["role"].value_counts().to_string())
    usable = out[(out["role"] == "Input") & out["available_in_real_data"]]
    print(f"\nInputs usable on REAL data ({len(usable)}): {list(usable['column_name'])}")
    syn_only = out[(out["role"] == "Input") & ~out["available_in_real_data"]]
    print(f"Inputs only in Synthetic sheet ({len(syn_only)}): {list(syn_only['column_name'])}")


# ---------------------------------------------------------------------------
# Step 3: Label audit (circularity check)
# ---------------------------------------------------------------------------
def abnormal_cbc(df):
    # ASSUMPTION: approximate adult normal ranges, not sex-specific
    return (~df["WBC"].between(4, 11)) | (~df["Hgb"].between(12, 17)) | (~df["PLT"].between(150, 450))


def step3_label_audit(sheets):
    header("STEP 3: Label audit (circularity check)")
    non_cml = sheets["Real Non-CML MN"]
    cml = sheets["Real CML"]
    neg = sheets["Real NGS Negative"]

    print("A) Is each label backed by a molecular test?")
    n_genes = non_cml["Number of genes with mutations/aberrations"]
    print(f"   Non-CML MN: {(n_genes > 0).sum()} of {len(non_cml)} have >= 1 mutated gene")
    bcr = cml['"p210 M-bcr" BCR::ABL1 Fusion Transcripts IS%']
    print(f"   CML:        {bcr.notna().sum()} of {len(cml)} have a BCR::ABL1 result")
    ngs = neg["NGS Myeloid Driver Mutations/Aberrations"]
    print(f"   Benign:     {(ngs == 'Negative').sum()} of {len(neg)} have NGS = 'Negative'")

    print("\nB) Share with an abnormal CBC (WBC 4-11, Hgb 12-17, PLT 150-450):")
    for name, df in [("Non-CML MN", non_cml), ("CML", cml), ("Benign", neg)]:
        ab = abnormal_cbc(df)
        print(f"   {name:11s}: {ab.sum():5d} / {len(df):5d}  ({ab.mean() * 100:5.1f}%)")
    print("   -> Benign cases are also mostly abnormal, so labels did not come from a CBC rule.")


# ---------------------------------------------------------------------------
# Step 4: Remove synthetic rows and count real cases
# ---------------------------------------------------------------------------
def step4_count_real(sheets):
    header("STEP 4: Real cases per class")
    print(f"Removed '{SYNTHETIC_SHEET}' ({len(sheets[SYNTHETIC_SHEET])} rows)\n")

    print(f"   {'Class':20s} {'Ours':>6s} {'Paper':>6s}  Match")
    total = 0
    for name, expected in PAPER_COUNTS.items():
        n = len(sheets[name])
        total += n
        print(f"   {name:20s} {n:6d} {expected:6d}  {'YES' if n == expected else 'NO'}")
    print(f"   {'TOTAL':20s} {total:6d} {sum(PAPER_COUNTS.values()):6d}")

    pos = len(sheets["Real CML"]) + len(sheets["Real Non-CML MN"])
    neg = len(sheets["Real NGS Negative"])
    cml = len(sheets["Real CML"])
    print(f"\nMain task  (MN yes/no):  {pos} positive ({pos / total * 100:.1f}%), "
          f"{neg} negative ({neg / total * 100:.1f}%)")
    print(f"Second task (CML yes/no): {cml} CML ({cml / total * 100:.1f}%), "
          f"{total - cml} other ({(total - cml) / total * 100:.1f}%)")
    print("\nSub-types inside 'Real Non-CML MN':")
    print(sheets["Real Non-CML MN"]["Myeloid Neoplasm Sub-Category"].value_counts().to_string())


# ---------------------------------------------------------------------------
# Step 5: EDA
# ---------------------------------------------------------------------------
def step5_eda(sheets):
    header("STEP 5: EDA (real cases)")
    os.makedirs(EDA_DIR, exist_ok=True)
    numeric = [c for c in EDA_INPUTS if c != "Gender"]

    parts = []
    for sheet, label in CLASS_NAMES.items():
        df = sheets[sheet].reindex(columns=EDA_INPUTS)  # absent column -> empty
        df["class"] = label
        parts.append(df)
    data = pd.concat(parts, ignore_index=True)
    for c in numeric:
        data[c] = pd.to_numeric(data[c], errors="coerce")
    print(f"Real cases: {len(data)}")

    # 5a. Missing values
    miss = data.groupby("class")[EDA_INPUTS].apply(lambda g: g.isna().mean() * 100).T
    miss.insert(0, "Overall", data[EDA_INPUTS].isna().mean() * 100)
    miss = miss.round(1)
    miss.to_csv(f"{EDA_DIR}/missing_values.csv")
    print("\n5a) % missing per column")
    print(miss.to_string())

    # 5b. Distributions
    print("\n5b) Gender per class")
    print(pd.crosstab(data["class"], data["Gender"]).to_string())
    data[numeric].describe().T.round(2).to_csv(f"{EDA_DIR}/summary_overall.csv")
    medians = data.groupby("class")[numeric].median().T.round(2)
    medians.to_csv(f"{EDA_DIR}/median_by_class.csv")
    print("\n    Median per class")
    print(medians.to_string())

    fig, axes = plt.subplots(4, 4, figsize=(18, 16))
    for ax, col in zip(axes.flat, numeric):
        groups = [data.loc[data["class"] == k, col].dropna() for k in CLASS_NAMES.values()]
        ax.boxplot(groups, tick_labels=list(CLASS_NAMES.values()), showfliers=False)
        ax.set_title(col)
    plt.suptitle("Inputs by class (outliers hidden)", fontsize=16)
    plt.tight_layout()
    plt.savefig(f"{EDA_DIR}/boxplots_by_class.png", dpi=110)
    plt.close()

    fig, axes = plt.subplots(1, 4, figsize=(20, 4))
    for ax, col in zip(axes, ["WBC", "Hgb", "PLT", "Age"]):
        for k in CLASS_NAMES.values():
            ax.hist(data.loc[data["class"] == k, col].dropna(), bins=50,
                    alpha=0.5, density=True, label=k)
        ax.set_title(col)
        ax.legend()
    plt.tight_layout()
    plt.savefig(f"{EDA_DIR}/histograms_main_cbc.png", dpi=110)
    plt.close()

    # 5c. Outliers and impossible values
    print("\n5c) Impossible values")
    found = False
    for c in numeric:
        if (data[c] < 0).any():
            print(f"    {c}: {(data[c] < 0).sum()} negative values"); found = True
    for c in DIFFERENTIAL:
        if (data[c] > 100).any():
            print(f"    {c}: {(data[c] > 100).sum()} values above 100%"); found = True
    if not found:
        print("    None (no negatives, no percentages above 100)")
    print(f"    Age range: {data['Age'].min():.0f} to {data['Age'].max():.0f}")

    diff_sum = data[DIFFERENTIAL].sum(axis=1, min_count=1)
    print("\n    Differential sum below 90% (gap is likely flow-cytometry blasts):")
    print((diff_sum < 90).groupby(data["class"]).sum().to_string())

    print("\n    Extreme values (outside Q1 - 3*IQR .. Q3 + 3*IQR)")
    rows = []
    for c in numeric:
        s = data[c].dropna()
        q1, q3 = s.quantile([0.25, 0.75])
        iqr = q3 - q1
        n_out = ((s < q1 - 3 * iqr) | (s > q3 + 3 * iqr)).sum()
        rows.append({"column": c, "min": s.min(), "max": s.max(),
                     "extreme_count": n_out, "extreme_%": round(n_out / len(s) * 100, 1)})
    outliers = pd.DataFrame(rows)
    outliers.to_csv(f"{EDA_DIR}/outliers.csv", index=False)
    print(outliers.to_string(index=False))

    dups = data.duplicated(subset=EDA_INPUTS).sum()
    print(f"\n    Exact duplicate rows on inputs: {dups}")
    print(f"\nTables and plots saved to {EDA_DIR}/")


# ---------------------------------------------------------------------------
def main():
    if not os.path.exists(FILE):
        raise FileNotFoundError(
            f"'{FILE}' not found. Download it from "
            "https://doi.org/10.6084/m9.figshare.29586065 and place it next to this script.")
    sheets = pd.read_excel(FILE, sheet_name=None)

    step1_list_sheets(sheets)
    step2_column_dictionary(sheets)
    step3_label_audit(sheets)
    step4_count_real(sheets)
    step5_eda(sheets)


if __name__ == "__main__":
    main()
