# Reproducing data in "Baseline inflammatory and metabolic indicators associated with early PD-1 inhibitor resistance in advanced cervical cancer: a retrospective cohort study" with a random number generator

**Summary**
- Eight numeric columns of the supplementary file `Data_sheet_2.csv` (140 patient rows, 1,120 cells: Age, BMI, NLR, LDH_U_L, Hemoglobin_g_L, Albumin_g_L, CEA_ng_mL, CA125_U_mL) equal the output of one seeded NumPy generator, `np.random.seed(42)`, at the printed precision. `replay.py` reproduces 1,120 of 1,120 cells. The automatic screen flagged 840 of them (six columns); the CEA and CA125 columns (280 cells) are further blocks of the same stream found in this review.
- Each column is a normal (or, for CEA and CA125, lognormal) draw with a round mean and SD, e.g. `normal(54.1, 9.8, 140)` for Age. NLR and LDH use one recipe for the 68 PD-1-resistant rows and another for the 72 non-resistant rows.
- The paper presents these as per-patient values from a retrospective cohort of 140 patients ("All clinical information was retrieved from the electronic medical record system ..."). It does not say they were simulated.
- The sheet's own summary statistics, counts and tests differ from Table 1 and Table 2, but the group means and SDs printed in Table 1 for NLR and LDH equal the generator's mean and SD arguments (observations 1 to 3).

## Paper
Zhao Xiaoyan, Liu Xiaojuan, Mo Shijiao, Zhou Xiaofan (author names as in the article metadata). "Baseline inflammatory and metabolic indicators associated with early PD-1 inhibitor resistance in advanced cervical cancer: a retrospective cohort study". *Frontiers in Medicine* 13 (2026), article 1779898.
DOI: [10.3389/fmed.2026.1779898](https://doi.org/10.3389/fmed.2026.1779898). Europe PMC: [PMC13033690](https://europepmc.org/article/PMC/PMC13033690).

## Table or Dataset
The values are in the supplementary file `Data_sheet_2.csv` (the article's SM2), one row per patient: `Patient_ID`, `PD1_Resistance`, `Age`, `BMI`, `FIGO_Stage`, `Histology`, `PDL1_Positive`, `Prior_Chemotherapy`, `Prior_Radiotherapy`, `NLR`, `LDH_U_L`, `Hemoglobin_g_L`, `Albumin_g_L`, `CEA_ng_mL`, `CA125_U_mL`. Rows 1 to 68 have `PD1_Resistance` = 1 and rows 69 to 140 have 0, matching the paper's groups of 68 resistant and 72 non-resistant patients. The file has no caption in the article and the text does not describe it. `Frontiers-in-Medicine-2026-PMC13033690-10.3389--fmed.2026.1779898-pd1-resistance-cervical-cancer.csv` in this repository is a copy of it.

What the paper says about the data:
- Methods, Study design and population: "A total of 140 female patients with histologically confirmed advanced or recurrent cervical cancer who received PD-1 inhibitor–based immunotherapy were included in the analysis."
- Methods: "All clinical information was retrieved from the electronic medical record system, picture archiving and communication system (PACS), and laboratory information system."
- Data availability statement: "The original contributions presented in the study are included in the article/Supplementary material, further inquiries can be directed to the corresponding author."
- Methods, Statistical analysis: SPSS 26.0 and R 4.3.1 are named. No random-number generator, seed, simulation or synthetic data is mentioned anywhere in the article.

## Finding
A single program, seeded once and drawing in order, gives every value (Python/NumPy; `replay.py` is the same thing with the comparison added):

```python
import numpy as np
np.random.seed(42)
age   = np.random.normal(54.1, 9.8, 140)          # Age, rounded to 1 decimal
bmi   = np.random.normal(23.7, 3.4, 140)          # BMI, 1 decimal
_     = np.random.normal(0, 1, 542)               # no published column found
nlr_r = np.random.normal(4.09, 1.64, 68)          # NLR, rows 1-68, 2 decimals
_     = np.random.normal(0, 1, 140)               # no published column found
nlr_n = np.random.normal(3.02, 1.28, 72)          # NLR, rows 69-140
ldh_r = np.random.normal(264.4, 88.9, 68)         # LDH_U_L, rows 1-68, 1 decimal
_     = np.random.normal(0, 1, 140)               # no published column found
ldh_n = np.random.normal(216.8, 69.4, 72)         # LDH_U_L, rows 69-140
hb    = np.random.normal(119.4, 13.3, 140)        # Hemoglobin_g_L, 1 decimal
alb   = np.random.normal(39.8, 4.1, 140)          # Albumin_g_L, 1 decimal
cea   = np.random.lognormal(1.1, 0.6, 140)        # CEA_ng_mL, 2 decimals
ca125 = np.random.lognormal(3.1, 0.7, 140)        # CA125_U_mL, 2 decimals
```

- Ranges and distributions: normal for the first six columns, lognormal for CEA and CA125. The columns are generated as written, not clipped: NLR has two negative values (observation 4).
- Stream positions (counted in standard-normal draws): Age 0-139, BMI 140-279, NLR rows 1-68 822-889, NLR rows 69-140 1030-1101, LDH rows 1-68 1102-1169, LDH rows 69-140 1310-1381, Hemoglobin 1382-1521, Albumin 1522-1661, CEA 1662-1801, CA125 1802-1941. The three stretches between them (542, 140 and 140 draws) match no published column; they are listed under "Not explained". 
- Every published cell is the generated value rounded to the printed decimals (one decimal, or two for NLR, CEA and CA125). Trailing zeros are dropped in the file (for example `59` for 59.0).
- The paper does not say the values were simulated.

Run `python replay.py`. It prints, per column, `140 of 140 cells reproduced`, and ends with:

`1120 of 1120 cells reproduced.`

It writes `compare.csv` (published, generated and diff for every cell, with the generator's exact output) and exits non-zero on any mismatch. No MATLAB/Octave or R replay is included: the stream is NumPy's legacy `RandomState`, which R's `rnorm` and MATLAB's `randn` do not reproduce.

## Published vs generated values
First rows of each group and the last row (generated values rounded as printed; all 140 rows are in `compare.csv`):

<table>
<tr><th rowspan="2">Patient_ID</th><th rowspan="2">PD1_Resistance</th><th colspan="2">Age</th><th colspan="2">BMI</th><th colspan="2">NLR</th><th colspan="2">LDH_U_L</th><th colspan="2">Hemoglobin_g_L</th><th colspan="2">Albumin_g_L</th><th colspan="2">CEA_ng_mL</th><th colspan="2">CA125_U_mL</th></tr>
<tr><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th></tr>
<tr><td>1</td><td>1</td><td>59.0</td><td>59.0</td><td>24.5</td><td>24.5</td><td>7.86</td><td>7.86</td><td>450.1</td><td>450.1</td><td>148.1</td><td>148.1</td><td>38.9</td><td>38.9</td><td>0.84</td><td>0.84</td><td>13.52</td><td>13.52</td></tr>
<tr><td>2</td><td>1</td><td>52.7</td><td>52.7</td><td>28.1</td><td>28.1</td><td>3.49</td><td>3.49</td><td>252.0</td><td>252.0</td><td>111.3</td><td>111.3</td><td>35.9</td><td>35.9</td><td>2.09</td><td>2.09</td><td>7.69</td><td>7.69</td></tr>
<tr><td>3</td><td>1</td><td>60.4</td><td>60.4</td><td>18.2</td><td>18.2</td><td>3.36</td><td>3.36</td><td>362.9</td><td>362.9</td><td>129.3</td><td>129.3</td><td>38.3</td><td>38.3</td><td>6.54</td><td>6.54</td><td>6.28</td><td>6.28</td></tr>
<tr><td>68</td><td>1</td><td>63.9</td><td>63.9</td><td>25.4</td><td>25.4</td><td>5.91</td><td>5.91</td><td>340.3</td><td>340.3</td><td>119.7</td><td>119.7</td><td>40.2</td><td>40.2</td><td>9.05</td><td>9.05</td><td>16.65</td><td>16.65</td></tr>
<tr><td>69</td><td>0</td><td>57.6</td><td>57.6</td><td>25.5</td><td>25.5</td><td>2.69</td><td>2.69</td><td>215.1</td><td>215.1</td><td>123.5</td><td>123.5</td><td>35.4</td><td>35.4</td><td>2.63</td><td>2.63</td><td>10.24</td><td>10.24</td></tr>
<tr><td>70</td><td>0</td><td>47.8</td><td>47.8</td><td>36.8</td><td>36.8</td><td>0.88</td><td>0.88</td><td>273.6</td><td>273.6</td><td>142.0</td><td>142.0</td><td>27.8</td><td>27.8</td><td>2.44</td><td>2.44</td><td>19.10</td><td>19.10</td></tr>
<tr><td>140</td><td>0</td><td>42.0</td><td>42.0</td><td>22.4</td><td>22.4</td><td>-0.69</td><td>-0.69</td><td>182.9</td><td>182.9</td><td>127.1</td><td>127.1</td><td>39.3</td><td>39.3</td><td>2.90</td><td>2.90</td><td>16.88</td><td>16.88</td></tr>
</table>

## Supporting observations
`python checks.py` prints all numbers below.
1. **Table 1 equals the recipe, not the sheet.** The Table 1 group values for NLR and LDH are "4.09 ± 1.64" and "3.02 ± 1.28" (NLR), "264.37 ± 88.92" and "216.75 ± 69.43" (LDH). They equal, after rounding to the printed digits of the recipe, the mean and SD arguments `4.09, 1.64`, `3.02, 1.28`, `264.4, 88.9`, `216.8, 69.4`. The sheet's own sample statistics for the same rows are 4.42 ± 1.64, 3.05 ± 1.31, 287.60 ± 100.64 and 208.30 ± 68.25. The Table 1 total column for Age, BMI, Hemoglobin and Albumin (54.12 ± 9.84, 23.68 ± 3.42, 119.42 ± 13.27, 39.76 ± 4.12) likewise rounds to the arguments `54.1, 9.8`, `23.7, 3.4`, `119.4, 13.3`, `39.8, 4.1`; the sheet gives 53.28 ± 9.25, 23.86 ± 3.50, 122.62 ± 13.27 and 39.88 ± 4.25. The Table 1 group columns for these four variables (for example Age 55.47 and 52.86) match neither the recipe nor the sheet (52.78 and 53.75).
2. **Group tests.** From the sheet, t-test p values are Age 0.54 (paper 0.147), BMI 0.741 (0.543), Hemoglobin 0.958 (0.298), Albumin 0.111 (0.186), NLR 1.92e-07 (paper < 0.001), LDH 1.93e-07 (paper 0.003).
3. **Categorical counts differ.** Sheet (resistant/non-resistant) vs Table 1: FIGO stage IV 34/32 vs 27/35; adenocarcinoma 22/11 vs 13/17; PD-L1 positive 50/39 vs 35/48; prior chemotherapy 37/48 vs 46/34; prior radiotherapy 49/39 vs 47/45. The sheet has no HPV column, although Table 1 and the Results report HPV status.
4. **Impossible values.** NLR (a ratio of cell counts) is negative in 2 rows (Patient_ID 100 and 140; minimum -0.69) and below 1 in 5 rows. The Methods say "Outliers greater than three standard deviations from the mean were carefully rechecked and excluded if confirmed to be biologically implausible."
5. **Regression and ROC.** From the sheet, the univariate OR for NLR is 1.95 (1.46-2.62) (Table 2: 1.74 (1.33-2.29)), for LDH per 10 U/L 1.12 (1.06-1.17) (1.06 (1.02-1.10)); AUC of NLR is 0.723 (Table 3: 0.823) and of LDH 0.737 (0.786).
6. **CEA and CA125 summaries.** Table 1 reports medians (IQR) of 2.91 (1.72-5.48) and 23.87 (12.14-45.63); the sheet gives 3.10 (2.21-4.62) and 20.66 (14.03-32.62).
7. **Stream order.** The ten reproduced blocks cover 1,120 of the first 1,942 normal draws, in an order (Age, BMI, NLR, LDH, Hemoglobin, Albumin, CEA, CA125) that is not the column order of the sheet. A scan of the first 6,000 normal draws against every numeric column (raw and logged) finds only these blocks.
Table 1 also prints the HPV row as "124 (88.57) | 124 (88.57) | 124 (88.57)" for the total, resistant and non-resistant columns, while the following row shows 9 and 7 negatives in the two groups (quoted from the article's XML).

## Not explained
- **Stream gaps:** 542 draws (positions 280-821), 140 (890-1029) and 140 (1170-1309) lie between reproduced blocks and match no column of the sheet (observation 7). They may be columns that were generated and not published, or draws made for another purpose; this cannot be told from the sheet.
- **Categorical columns:** `PD1_Resistance`, `FIGO_Stage`, `Histology`, `PDL1_Positive`, `Prior_Chemotherapy` and `Prior_Radiotherapy` were not reproduced. A threshold on any window of the seed-42 normal stream (positions 0-2999) or of the uniform stream after the 1,942 draws gives at most AUC 0.75 (chance level for this many windows); an `rngdetect` screen of the six columns found no hit (`screen/`). Binary columns carry little information, so this does not exclude a generator. `Patient_ID` is 1 to 140 in order.
- **Why Table 1 and the sheet disagree** (observations 1 to 5): the sheet is not the dataset behind Table 1 and Table 2, or Table 1 was written from the nominal parameters. This repository cannot decide.

## Open checks
- The other supplementary files, `Data_sheet_1.pdf` (Supplementary Tables S1 to S3) and `Table_1.docx`, were not examined.
- No earlier version (preprint, thesis or conference paper) of this study was searched for or compared.
- Whether `Data_sheet_2.csv` was meant as a template, a demonstration file or placeholder data is not stated in the article.

## Technical notes
- The generator is NumPy's legacy `RandomState` (Mersenne Twister, seed 42). `normal(loc, scale, n)` is `loc + scale * z`, with `z` from the polar (Marsaglia) method, which turns accepted pairs of uniforms into pairs of normals; positions above count the `z` values and every block starts on an even position. `lognormal(m, s, n)` is `exp(m + s * z)` from the same stream.
- `replay.py` accepts a cell when `round(generated, d)` equals the published number at its printed decimals `d`; there is no tolerance. The generated values in `compare.csv` are unrounded.

## Status
- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction
This repository documents one paper. A short script reproduces values that the paper presents as data or results exactly from a standard random-number generator with a well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the authors probably used that language), so you do not need to trust any detection tool: run them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every cell it reports as reproduced equals the published value, and any published cell that does not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's output. It does not show how they got there. There can be innocent explanations, such as a placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed anonymisation. The sections above state what the paper says about the values and what is still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | , column 'Age' | `np.random.seed(42)`, then `np.random.normal(54.1, 9.8, 140)` | — | 0–139 | 140 of 140 |
| F1B2 | , column 'BMI' | `np.random.seed(42)`, then `np.random.normal(23.7, 3.4, 280)` | — | 140–279 | 140 of 140 |
| F1B3 | , column 'Hemoglobin_g_L' | `np.random.seed(42)`, then `np.random.normal(119.4, 13.3, 1522)` | — | 1382–1521 | 140 of 140 |
| F1B4 | , column 'Albumin_g_L' | `np.random.seed(42)`, then `np.random.normal(39.8, 4.1, 1662)` | — | 1522–1661 | 140 of 140 |
| F1B5 | , column 'NLR' | `np.random.seed(42)`, then `np.random.normal(3.02, 1.28, 1102)` | — | 1030–1101 | 72 of 72 |
| F1B6 | , column 'LDH_U_L' | `np.random.seed(42)`, then `np.random.normal(216.8, 69.4, 1382)` | — | 1310–1381 | 72 of 72 |
| F1B7 | , column 'NLR' | `np.random.seed(42)`, then `np.random.normal(4.09, 1.64, 890)` | — | 822–889 | 68 of 68 |
| F1B8 | , column 'LDH_U_L' | `np.random.seed(42)`, then `np.random.normal(264.4, 88.9, 1170)` | — | 1102–1169 | 68 of 68 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files
| file | contents |
|---|---|
| `README.md` | this write-up |
| `Frontiers-in-Medicine-2026-PMC13033690-10.3389--fmed.2026.1779898-pd1-resistance-cervical-cancer.csv` | the published sheet `Data_sheet_2.csv` (copy) |
| `replay.py` | regenerates the eight columns from seed 42 with NumPy and compares every cell; writes `compare.csv` |
| `compare.csv` | published, generated and diff for every cell |
| `checks.py` | recomputed summaries, tests and negative-result scans (observations above) |
| `screen/` | input and log of an `rngdetect` screen of the categorical columns |
| `requirements.txt` | `numpy`, `scipy` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run
```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding statement). "The author(s) declared that financial support was received for this work and/or its publication. Hebei Provincial Health Commission (grant no. 20260780)."

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.
