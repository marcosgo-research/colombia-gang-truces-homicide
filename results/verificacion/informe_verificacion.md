# Independent verification: the Barranquilla truce study (commit 9914c73)

Verifier: language model (Claude), 2026-12-15. All code in this folder was written from scratch from `data/raw/*.csv` and does not import `src/`.
Raw-file sha256 values match `data/raw/SOURCES.md`; no existing file was changed.
Scripts: `comun.py` (estimators), `v01_audit_datos.py`, `v02_reproducir.py`, `v03_fuente.py`, `v04_estadistica.py`; their outputs are in `v0*_salida.txt`, `reproduccion*.csv` and `series_mensuales.csv`.

## 1. Reproduction: everything matches exactly
- The metro monthly homicide and extortion counts are in `series_mensuales.csv`. Homicides: Sep 2025-Jan 2026 = 44, 40, 50, 67, 90; Feb-Aug 2026 = 84, 84, 85, 108, 130, 108, 112.
- Ratio of ratios (RoR): homicide in the truce window, 291 observed vs 325.1 expected = **-10.5%**; after the truce, 711 vs 408.8 = **+73.9%**; extortion in the truce window, 446 vs 576.8 = **-22.7%**.
- All 32 rows of `results/estimaciones.csv` reproduce: spatial and temporal p-values, synthetic control (SC) estimates and SC p-values. The SC weights also match (Bogotá 0.44, Soacha 0.13, Pereira 0.12, Quibdó 0.10, ...).
- The exploratory z values reproduce: after-window z = **3.72**, p = 0.032; 12 largest donors 3.65, p = 0.077; truce-window z = -0.74.

## 2. Data audit: no fault in the data drives the results
- Municipality codes are 5 digits in every file, and department codes are 2. Dates are ISO with no time component. Only 1 extortion row is unassigned (code 08000).
- `cantidad`: 605 homicide rows have a value above 1 (maximum 38); every extortion row is 1. The July 2025 archive has 1,515 such rows, yet its totals are identical to today's. So the source has since split multi-victim rows into one row per victim. **Summing `cantidad` is correct; counting rows would not be.**
- Exact duplicate rows: 58,602 homicide rows (17%) and 34,021 extortion rows (25%). The data have no victim ID, so these are expected. The share in the metro area tracks volume (0.3-0.7), and nationally it holds at 0.24-0.27 in 2024-2026. There is no sign of a double load in 2026.
- Definition: for 2003-2024 the archive and today's data agree cell for cell (national, metro and donors). The November 2026 archive is identical to today's download (0 differing month×unit cells). **Correction (2026-12-15):** not exactly. In the national total, ten months between 2019 and 2022 differ by 1 to 3 homicides (`results/revision_final/c04_salida.txt`).
- Composition of the metro area's 2026 homicides is stable: 89% sicariato, 93% firearm, and all five municipalities rose. I found no change in the source that mimics the 2026 rise. This cannot be checked directly for 2026, because the archive ends in June 2025.
- **Recoding in January 2026:** nationally, SICARIATO falls from about 790 to about 600 a month while ATACADOS POR GAO rises from about 60 to about 200. The donors' sicariato share falls from 0.69 to 0.59; the metro area's stays at about 0.89.
- **Sep-Oct 2026 is incomplete:** national homicides in September are -19% year on year, and extortion in October is -49%.
- Late registration: one year on, January-June 2025 was revised up by +1.7% for the donors but only +0.5% for the metro area. That differential is small and cannot produce the rise.

## 3. Errors and weaknesses, most severe first
1. **Overlapping temporal placebos treated as independent** (`src/analisis.py:85-90`, `src/exploratorio.py:20-21`). Lag-1 autocorrelation is 0.90-0.94, so the effective number of placebos is about 2-4, not about 80. With non-overlapping windows:

   | Window | Reported p | p with non-overlapping windows | Number of windows |
   |---|---|---|---|
   | Truce, one-sided (drop) | 0.025 | 0.059 | 16 |
   | After, two-sided | 0.013 | 0.077 | 12 |

   With 12 windows, 0.077 is the smallest p-value possible. The after-window placebos also omit the 5-month gap; adding the gap changes little (p = 0.014).
2. **Pre-trend ignored** (`src/analisis.py:48-55`). Relative to the donors, the metro area was rising by +9.1% a year before the truce (quasi-Poisson z = 3.6), and the temporal placebos average +9.6% rather than 0. Allowing for that trend:

   | Window | Reported | Trend-adjusted | Range across pre-periods |
   |---|---|---|---|
   | Truce | -10.5% | -23.6% | +1.2% to -22.8% |
   | After | +73.9% | +42.5% | +50% to +97% |

   The short pre-period's -22.8% is largely regression to the mean from the late-2024 peak (84-92 homicides a month).
3. **Low power** (`src/analisis.py:42-45, 83`). 23 of the 30 donors have fewer than 15 homicides a month, against about 60 in the metro area, so the spatial placebos are wide. Under the plan's rule:
   - **Homicides: the minimum detectable drop is -41% at 50% power and -44% to -47% at 80% power.**
   - Extortion: -48% one-sided and -68% two-sided.
   - Even a drop the size of El Salvador's (about 40%) would have been borderline undetectable.
4. **The after-window result is fragile.** The spatial two-sided p is 0.097, that is 3/31, exactly at the cutoff. It fails with 35 donors (0.111), 50 donors (0.118), SC (0.161), the specification without urban peace processes (0.161) and the short pre-period (0.226). The one-sided p for a rise passes every time (0.032-0.062).
5. **Sicariato split contaminated by the 2026 recoding** (`src/analisis.py:109-111`). Comparing against the donors' total homicides instead, sicariato after the truce is +93.8%, not +111.1%. The non-sicariato estimate (-17.8%) is biased downward.
6. **The Sep-Oct 2026 rows are artifacts of incomplete data** (`src/analisis.py:20`): homicides +21.6%, extortion +26.5%. Do not interpret them.
7. **Extortion donors** (`src/analisis.py:105`) are ranked by extortion, but the plan's section 4 says by homicides. With the plan's donors: -22.1%, spatial p 0.194 / 0.355, SC p 0.194 one-sided (the project has 0.097, which would nominally pass).
8. **Extortion pre-period starts at a structural break.** Metro extortion went from 19.8 a month in 2021 to 107.8 in 2023. The truce estimate ranges from -21.7% to -30.3% across pre-periods starting in 2022-2023. The extrapolated trend (-54%) is not credible.
9. **The quarterly series for the rest of Atlántico** (`src/exploratorio.py:44`) puts September 2025 (a truce month) in 2025Q3, and 2026Q3-Q4 are incomplete.
10. **The z test is post hoc** (`src/exploratorio.py:17-31`). It has 3 variants and an RMS denominator around 0. Use it only as exploration.
11. **Multiplicity:** `estimaciones.csv` holds 192 p-values, of which 28 are at or below 0.10.

The SC pre-fit is not poor: the metro area ranks 3rd of 31 by pre-period RMSPE, with R² = 0.74. Its only clear residual is the late-2024 peak (+0.135).

**Decision rule:**
- Truce window: it fails the spatial test whether read one-sided (0.387) or two-sided (0.774). The verdict "not distinguishable" was applied correctly.
- After window: as the rule is written, it passes under either reading (spatial 0.097 two-sided / 0.032 one-sided; temporal 0.013). That pass is not robust (items 1 and 4).
- The plan does not say whether "most extreme 10%" is one- or two-sided. For the truce a one-sided test fits; for the after window, whose direction was not stated in advance, a two-sided test fits.

## 4. Verdicts on the four claims
- **(a) "The truce drop is not distinguishable from usual variation":** *Safe only with the power caveat.* The design cannot detect drops smaller than about 41-47%. Point estimates range from -3.5% to -23.6%, so a drop of 20-25% is fully compatible with the data. Do not write "no effect".
- **(b) "About 74% above what comparison cities imply, and unusual":** *Partly safe.* The rise is real and large: +67% against the national total excluding Atlántico, and larger than in every donor city and every earlier metro window. But give it as a range (about +42% to +74%; up to +97% depending on the pre-period). "Unusual" passes the plan's rule only narrowly and fails with SC and the robustness specifications. Do not attribute it causally to the end of the truce.
- **(c) "Extortion fell about 23%, not distinguishable":** *Safe as "about 20-30% fewer complaints, not distinguishable".* Add that the minimum detectable drop is about 48% or more, that these are complaints rather than crimes, and that the pre-period has a structural break.
- **(d) "The rest of Atlántico was already rising before the truce":** *Safe.* For January-August: 32, 31, 54 and 76 homicides in 2022-2025. January-August 2025 against 2022-23 gives a rate ratio of 1.97 (p < 0.001). The trend relative to donors is +23.5% a year (z = 3.1). Show the January-August figures, not the calendar quarters. The consequence is that the +112% "displacement" cannot be read as displacement.
