"""Regenerate the supplementary sheet Data_sheet_2.csv of Frontiers in Medicine 2026 (10.3389/fmed.2026.1779898)
from one seeded NumPy stream, and compare every generated cell with the published value.

Only NumPy is needed. The recipe is a single program: seed once, draw in order. Draws that
do not correspond to any published column are made and discarded (`skip`), which keeps the
later blocks at their stream positions.

Writes compare.csv (published, generated, diff per column) and exits non-zero on any mismatch.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SHEET = next(HERE.glob("*-pd1-resistance-cervical-cancer.csv"))

N, N_RES, N_NON = 140, 68, 72          # patients; rows 1-68 PD1_Resistance = 1, rows 69-140 = 0

rs = np.random.RandomState(42)         # np.random.seed(42)
GEN = {}                               # column -> (generated values, decimals printed)
pos = 0                                # position in the standard-normal stream


def normal(col, loc, scale, n, dec, part=None):
    """np.random.normal(loc, scale, n); with `part`, the values fill that slice of the column."""
    global pos
    x = rs.normal(loc, scale, n)
    pos += n
    if part is None:
        GEN[col] = (x, dec)
    else:
        GEN.setdefault(col, (np.full(N, np.nan), dec))[0][part] = x


def lognormal(col, mean, sigma, n, dec):
    global pos
    GEN[col] = (rs.lognormal(mean, sigma, n), dec)   # exp(mean + sigma * z)
    pos += n


def skip(n):
    """Draws that are not in any published column (stream bookkeeping only)."""
    global pos
    rs.normal(0.0, 1.0, n)
    pos += n


RES, NON = slice(0, N_RES), slice(N_RES, N)

normal("Age", 54.1, 9.8, N, 1)                  # positions    0-139
normal("BMI", 23.7, 3.4, N, 1)                  # positions  140-279
skip(542)                                       # positions  280-821   (no published column found)
normal("NLR", 4.09, 1.64, N_RES, 2, RES)        # positions  822-889   resistant rows
skip(140)                                       # positions  890-1029  (no published column found)
normal("NLR", 3.02, 1.28, N_NON, 2, NON)        # positions 1030-1101  non-resistant rows
normal("LDH_U_L", 264.4, 88.9, N_RES, 1, RES)   # positions 1102-1169
skip(140)                                       # positions 1170-1309  (no published column found)
normal("LDH_U_L", 216.8, 69.4, N_NON, 1, NON)   # positions 1310-1381
normal("Hemoglobin_g_L", 119.4, 13.3, N, 1)     # positions 1382-1521
normal("Albumin_g_L", 39.8, 4.1, N, 1)          # positions 1522-1661
lognormal("CEA_ng_mL", 1.1, 0.6, N, 2)          # positions 1662-1801
lognormal("CA125_U_mL", 3.1, 0.7, N, 2)         # positions 1802-1941

# ---- compare with the published sheet -------------------------------------------------
with open(SHEET, newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
assert len(rows) == N

cols = list(GEN)
header = ["Patient_ID", "PD1_Resistance"]
for c in cols:
    header += [f"{c}_published", f"{c}_generated", f"{c}_diff"]
out = []
tally = {c: 0 for c in cols}
for i, r in enumerate(rows):
    line = [r["Patient_ID"], r["PD1_Resistance"]]
    for c in cols:
        g, dec = GEN[c]
        gen = float(g[i])
        pub_text = r[c]
        pub = float(pub_text)
        # reproduced = the generated value, rounded to the printed precision, is the published value
        ok = round(gen, dec) == round(pub, dec) and abs(round(gen, dec) - pub) < 10 ** -(dec + 6)
        tally[c] += ok
        d = pub - gen
        line += [pub_text, repr(gen), "0" if d == 0 else f"{d:.2e}"]
    out.append(line)
with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(header)
    w.writerows(out)

total = ok_total = 0
for c in cols:
    print(f"{c}: {tally[c]} of {N} cells reproduced")
    total += N
    ok_total += tally[c]
print(f"\n{ok_total} of {total} cells reproduced.")
sys.exit(0 if ok_total == total else 1)
