"""Consistency checks that need no generator beyond a NumPy stream used for the negative-result scans.
Prints numbered observations; every number quoted in README.md comes from this output."""
from pathlib import Path

import numpy as np
from scipy import stats
from scipy.stats import rankdata

HERE = Path(__file__).resolve().parent
SHEET = next(HERE.glob("*-pd1-resistance-cervical-cancer.csv"))
import csv
rows = list(csv.DictReader(open(SHEET, encoding="utf-8")))
col = lambda c: np.array([float(r[c]) for r in rows])
txt = lambda c: np.array([r[c] for r in rows])
y = col("PD1_Resistance").astype(int)
R, S = y == 1, y == 0
print(f"sheet: {len(rows)} rows, PD1_Resistance=1 in {R.sum()} rows (IDs {int(col('Patient_ID')[R].min())}-{int(col('Patient_ID')[R].max())}), =0 in {S.sum()} rows")

# ---------------------------------------------------------------- 1
print("\n1. Table 1 means/SDs vs the sheet's own sample statistics vs the recipe parameters")
# (column, Table 1 total, resistant, non-resistant, recipe whole / resistant / non-resistant)
T1 = {
    "Age": ((54.12, 9.84), (55.47, 10.21), (52.86, 9.37), (54.1, 9.8), None, None),
    "BMI": ((23.68, 3.42), (23.51, 3.55), (23.83, 3.29), (23.7, 3.4), None, None),
    "NLR": ((3.53, 1.52), (4.09, 1.64), (3.02, 1.28), None, (4.09, 1.64), (3.02, 1.28)),
    "LDH_U_L": ((239.41, 81.67), (264.37, 88.92), (216.75, 69.43), None, (264.4, 88.9), (216.8, 69.4)),
    "Hemoglobin_g_L": ((119.42, 13.27), (118.06, 14.02), (120.69, 12.46), (119.4, 13.3), None, None),
    "Albumin_g_L": ((39.76, 4.12), (39.13, 4.25), (40.35, 3.94), (39.8, 4.1), None, None),
}
print(f"{'column':15s} {'group':5s} {'Table 1':>16s} {'sheet sample':>16s} {'recipe (mean, sd)':>18s}")
for c, (tot, res, non, rt, rr, rn) in T1.items():
    x = col(c)
    for g, m, t, rec in [("all", np.ones(len(x), bool), tot, rt), ("res", R, res, rr), ("non", S, non, rn)]:
        s = f"{x[m].mean():.2f} ± {x[m].std(ddof=1):.2f}"
        rec_s = f"{rec[0]} ± {rec[1]}" if rec else "-"
        print(f"{c:15s} {g:5s} {t[0]:7.2f} ± {t[1]:6.2f} {s:>16s} {rec_s:>18s}")

# ---------------------------------------------------------------- 2
print("\n2. Group tests recomputed from the sheet (paper's p values in brackets)")
paper_p = {"Age": 0.147, "BMI": 0.543, "NLR": "<0.001", "LDH_U_L": 0.003, "Hemoglobin_g_L": 0.298, "Albumin_g_L": 0.186}
for c, p in paper_p.items():
    x = col(c)
    t = stats.ttest_ind(x[R], x[S], equal_var=True)
    print(f"{c:15s} t-test p = {t.pvalue:.3g}   [{p}]")

# ---------------------------------------------------------------- 3
print("\n3. Categorical counts: sheet vs Table 1 (n resistant / n non-resistant)")
def cnt(mask): return f"{int((mask & R).sum())}/{int((mask & S).sum())}"
stage4, adeno = txt("FIGO_Stage") == "IV", txt("Histology") == "Adenocarcinoma"
cat = [("FIGO stage IV", stage4, "27/35"), ("Adenocarcinoma", adeno, "13/17"),
       ("PD-L1 positive", col("PDL1_Positive") == 1, "35/48"),
       ("Prior chemotherapy", col("Prior_Chemotherapy") == 1, "46/34"),
       ("Prior radiotherapy", col("Prior_Radiotherapy") == 1, "47/45")]
for name, m, t in cat:
    print(f"{name:20s} sheet {cnt(m):>6s} (total {int(m.sum()):3d})   Table 1 {t}")
print("columns in the sheet:", ", ".join(rows[0].keys()))
print("HPV status: no column in the sheet (Table 1 reports an HPV row)")
for name, m, t in cat:
    tab = np.array([[(m & R).sum(), (~m & R).sum()], [(m & S).sum(), (~m & S).sum()]])
    print(f"   chi-square p for {name:20s} from the sheet: {stats.chi2_contingency(tab, correction=False)[1]:.3f}")

# ---------------------------------------------------------------- 4
print("\n4. Values that cannot be physical measurements")
nlr, ldh = col("NLR"), col("LDH_U_L")
print(f"NLR < 0: {int((nlr < 0).sum())} rows (min {nlr.min()}), NLR < 1: {int((nlr < 1).sum())} rows; "
      f"negative NLR rows: {[int(i) for i in col('Patient_ID')[nlr < 0]]}")
print(f"LDH min {ldh.min()}, max {ldh.max()}; CEA min {col('CEA_ng_mL').min()}; CA125 min {col('CA125_U_mL').min()}")
print("(Methods: 'Outliers greater than three standard deviations from the mean were carefully rechecked and excluded if confirmed to be biologically implausible.')")
for c in ["NLR", "LDH_U_L", "Age"]:
    x = col(c)
    for g, m in (("res", R), ("non", S)):
        z = (x[m] - x[m].mean()) / x[m].std(ddof=1)
        print(f"   {c} {g}: values beyond 3 SD of their group: {int((np.abs(z) > 3).sum())}")

# ---------------------------------------------------------------- 5
print("\n5. Printed precision (decimals) of each column, and how many values end in a zero decimal")
for c in ["Age", "BMI", "NLR", "LDH_U_L", "Hemoglobin_g_L", "Albumin_g_L", "CEA_ng_mL", "CA125_U_mL"]:
    dec = max(len(r[c].split(".")[1]) if "." in r[c] else 0 for r in rows)
    print(f"{c:15s} up to {dec} decimals; trailing-zero values written without the zero: "
          f"{sum(1 for r in rows if '.' not in r[c])} integers")

# ---------------------------------------------------------------- 6
print("\n6. Table 1 CEA / CA125 medians (IQR) vs the sheet")
for c, t in [("CEA_ng_mL", "2.91 (1.72-5.48)"), ("CA125_U_mL", "23.87 (12.14-45.63)")]:
    x = col(c)
    q = np.percentile(x, [25, 50, 75])
    print(f"{c}: sheet median {q[1]:.2f} ({q[0]:.2f}-{q[2]:.2f})   Table 1 total {t}")
    for g, m in (("res", R), ("non", S)):
        q = np.percentile(x[m], [25, 50, 75])
        print(f"   {g}: {q[1]:.2f} ({q[0]:.2f}-{q[2]:.2f})")
print("   lognormal recipe parameters: CEA exp(1.1) =", f"{np.exp(1.1):.2f}", ", CA125 exp(3.1) =", f"{np.exp(3.1):.2f}", "(medians of the distributions)")

# ---------------------------------------------------------------- 7
print("\n7. Logistic regression and ROC of the sheet vs Table 2 / Table 3")
def logit(X, y, it=50):
    X = np.column_stack([np.ones(len(X)), X]); b = np.zeros(X.shape[1])
    for _ in range(it):
        p = 1 / (1 + np.exp(-X @ b)); W = p * (1 - p)
        H = X.T @ (X * W[:, None]); step = np.linalg.solve(H, X.T @ (y - p)); b = b + step
        if np.abs(step).max() < 1e-10: break
    se = np.sqrt(np.diag(np.linalg.inv(H)))
    return b, se
def auc(x, y):
    r = rankdata(x); n1 = y.sum(); return (r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * (len(y) - n1))
for c, per, label in [("NLR", 1, "NLR per 1 unit  [paper OR 1.74 (1.33-2.29)]"), ("LDH_U_L", 10, "LDH per 10 U/L  [paper OR 1.06 (1.02-1.10)]"),
                      ("Age", 1, "Age  [paper OR 1.02 (0.98-1.06)]"), ("Hemoglobin_g_L", 1, "Hb  [paper OR 0.98 (0.94-1.01)]")]:
    b, se = logit(col(c) / per, y)
    print(f"{label}: sheet OR {np.exp(b[1]):.2f} ({np.exp(b[1]-1.96*se[1]):.2f}-{np.exp(b[1]+1.96*se[1]):.2f})")
print(f"AUC NLR from the sheet: {auc(nlr, y):.3f} [paper 0.823];  AUC LDH: {auc(ldh, y):.3f} [paper 0.786]")

# ---------------------------------------------------------------- 8
print("\n8. Stream positions of the reproduced blocks (numpy RandomState(42) normal stream)")
blocks = [("Age", 0, 140), ("BMI", 140, 140), ("(not found)", 280, 542), ("NLR rows 1-68", 822, 68), ("(not found)", 890, 140),
          ("NLR rows 69-140", 1030, 72), ("LDH rows 1-68", 1102, 68), ("(not found)", 1170, 140), ("LDH rows 69-140", 1310, 72),
          ("Hemoglobin_g_L", 1382, 140), ("Albumin_g_L", 1522, 140), ("CEA_ng_mL (lognormal)", 1662, 140), ("CA125_U_mL (lognormal)", 1802, 140)]
for name, s, n in blocks:
    print(f"   {s:5d}-{s+n-1:5d}  {n:4d}  {name}")
print(f"   draws used by published columns: {sum(n for nm, s, n in blocks if nm != '(not found)')} of {blocks[-1][1] + blocks[-1][2]}")

# ---------------------------------------------------------------- 9
print("\n9. What the three unexplained stream gaps and the categorical columns do NOT match (seed 42 only)")
z = np.random.RandomState(42).standard_normal(6000)
num = {c: col(c) for c in ["Age", "BMI", "NLR", "LDH_U_L", "Hemoglobin_g_L", "Albumin_g_L", "CEA_ng_mL", "CA125_U_mL", "Patient_ID"]}
# a column (or its log) generated from the normal stream anywhere in the first 6000 draws gives |r| ~ 1
def scan(x, n, off=0):
    zz = np.lib.stride_tricks.sliding_window_view(z, n)
    zc = (zz - zz.mean(1, keepdims=True)); xc = x - x.mean()
    r = (zc @ xc) / (np.sqrt((zc ** 2).sum(1)) * np.sqrt((xc ** 2).sum()))
    return np.abs(r)
found = []
for c, x in num.items():
    for lab, v in (("raw", x), ("log", np.log(x) if (x > 0).all() else None)):
        if v is None: continue
        for part, sl in (("all", slice(0, 140)), ("res", slice(0, 68)), ("non", slice(68, 140))):
            r = scan(v[sl], len(v[sl])); o = int(r.argmax())
            if r[o] > 0.99: found.append((c, lab, part, o, round(float(r[o]), 6)))
known = [(0, 140), (140, 140), (822, 68), (1030, 72), (1102, 68), (1310, 72), (1382, 140), (1522, 140), (1662, 140), (1802, 140)]
outside = [f for f in found if not any(s_ <= f[3] < s_ + n_ for s_, n_ in known)]
print(f"   normal-stream windows (positions 0-5999) correlating |r| > 0.99 with a sheet column (raw or log), all/res/non rows: {len(found)}")
print("   columns found:", sorted({f[0] for f in found}))
print(f"   of those, starting outside the 10 known blocks (i.e. inside a gap or beyond 1942): {len(outside)}")
cats = {"PD1_Resistance": y, "PDL1_Positive": col("PDL1_Positive").astype(int), "Prior_Chemotherapy": col("Prior_Chemotherapy").astype(int),
        "Prior_Radiotherapy": col("Prior_Radiotherapy").astype(int), "FIGO_Stage=IV": stage4.astype(int), "Histology=Squamous": (~adeno).astype(int)}
rs = np.random.RandomState(42); rs.standard_normal(1942); u = rs.random_sample(8000)
def best_auc(stream, v, n):
    zz = np.lib.stride_tricks.sliding_window_view(stream, n); rk = np.apply_along_axis(rankdata, 1, zz)
    n1 = v.sum(); a = (rk[:, v == 1].sum(1) - n1 * (n1 + 1) / 2) / (n1 * (n - n1)); return float(np.maximum(a, 1 - a).max())
print("   best separation (AUC, 1.0 = a threshold on the draws reproduces the 0/1 column) over every window:")
for name, v in cats.items():
    b1 = best_auc(z[:3000], v, 140); b2 = best_auc(u, v, 140)
    print(f"      {name:20s} normal stream pos 0-2999: {b1:.3f}   uniform stream after the 1942 draws: {b2:.3f}")
print("   a separate rngdetect screen of the six categorical columns (all generators and seeds of the main index) found no hit: see screen/")
