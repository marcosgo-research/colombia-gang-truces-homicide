# Independent verification of the v2 truce analysis (commit f9cdfa4)

All code in this folder was written from scratch. It reads `data/raw/*.csv` and imports nothing from `src/`. The sha256 values of the raw files match `SOURCES.md`.
- Scripts: `base.py`, then `r01` (reproduction), `r02` (attacks), `r03` (onsets triggered by violence), `r04` (dates and end), `r05` (per-city ranks), `r06` (the earlier Barranquilla ceasefires).
- Outputs: `r0*_salida.txt` and the matching CSVs.

## 1. Reproduction: exact match
- **Start:** -45.3%. Exact enumeration of all 26,970 ordered donor triples gives a one-sided p of 0.0053 and a two-sided p of 0.0069; the Monte Carlo values were 0.006 and 0.008.
  - Per city: Buenaventura -69.9% (20 homicides observed), Quibdó -33.5% (42), Barranquilla -18.3% (291).
- **End:** +35.6%, two-sided p 0.139.
- **Without Buenaventura:** -26.3%, p 0.111 one-sided and 0.200 two-sided.
- **12-month window:** -20.8%, p 0.083.
- **Extortion:** -17.6%, p 0.131 one-sided and 0.443 two-sided, using homicide-ranked donors as `src/treguas.py` does. With extortion-ranked donors it is -17.2%, p 0.104.

## 2. Problems, most severe first
1. **The pooled test says less than the headline implies** (`src/treguas.py:67`). It rejects "no effect in any of the three cities", not "each truce worked".
   - Fisher ranks among the 32 cities at each date: Buenaventura 2/32 (p 0.062), Quibdó 4/32 (0.125), Barranquilla 8/32 (0.25).
   - Barranquilla alone is ordinary variation. The pooled result is carried by Buenaventura: without it, -26%, p 0.11.
2. **A firmly dated end was left out** (`docs/plan_investigacion.md:63`). Buenaventura's first truce broke when a spokesperson disappeared on 9 April 2023 (Blu Radio, Pares, Publimetro).
   - In April-July 2023 (before the second truce of 4 August 2023), homicides were +313% against the last 5 truce months (rank 1/32).
   - Adding this episode moves the end effect to +79%, two-sided p 0.004.
   - Ends are also endogenous: violence was already rising before the formal end (Buenaventura in January 2025: 15 homicides, and the mayor asked for help on 25 January; Barranquilla in January 2026: 90). Do not read the end effect causally.
3. **The 2025 truce is not Barranquilla's first** (`docs/plan_investigacion.md:67,70`). The leaders of both gangs announced a ceasefire for 4-11 August 2023, and Los Costeños announced another for 13 December 2023 to 31 January 2024 (El Heraldo).
   - Applying the plan's "first truce" rule: Barranquilla +4% and pooled -40.8% (p 0.010).
   - Using the December 2023 ceasefire: Barranquilla +11% and pooled -39.4% (p 0.016).
   - I found no source for the 29 August 2025 adhesion of Los Pepes.
4. **Renewed truces show nothing.** With a 24-month pre-period, the later onsets (Buenaventura 2023-09, Quibdó 2025-01, Aburrá) give -4.1%, p 0.40. Buenaventura's second onset is +11%, or +48% only with a 12-month pre-period (`results/treguas_v2.csv` row 4).
   - The six onsets together with a 24-month pre-period give -27.6% (p 0.022).
   - The "first truce" rule was fixed after the plan's authors had seen the treated cities' quarterly totals (`docs/plan_investigacion.md:55`).
5. **Fade-out.** By window length: 2 months -59%, 5 months -45%, 9 months -24% (p 0.059), 12 months -21% (p 0.083).
   - Part of this is mechanical: the 12-month windows include months after a truce ended (Buenaventura after April 2023; Barranquilla after January 2026, +24%).
   - Over each truce's full time in force (Buenaventura October 2022-March 2023, Quibdó January 2023-August 2024, Barranquilla September 2025-January 2026), the estimate is -43.3%, p 0.006, with Quibdó at -23%.
6. **Regression to the mean and pre-trends are modest, not fatal.**
   - Against the donors, Buenaventura fell about 27% in April-August 2022, before the truce. A fake onset 6 months earlier gives Buenaventura -22% and a pooled -13% (p 0.22). The truce drop itself is abrupt: 15 homicides in August, then 1 in September.
   - The 24-month pre-periods contain earlier peaks: Quibdó in January-June 2022 and Barranquilla in September 2024-February 2025. With a 6-month pre-period the pooled estimate is -34.3% (p 0.036).
   - I also simulated onsets at any month from 2017 to 2026 in donors of similar size with a similar 6-month trajectory and peak. The placebo mean is -7% (trajectories persist rather than revert). Adjusting for trajectory gives -38% (Buenaventura -64%, Quibdó -24%, Barranquilla -15%), p < 0.001.
   - Using only placebo onsets that follow a peak gives p 0.0035.
   - The fake-date-5 check (`src/treguas_robustez.py:15`) puts September 2022, already a truce month, in its window.
7. **Minor points.**
   - The robustness checks hold:
     - Donor eligibility thresholds from 3 to 15 homicides a month: -43.9% to -45.4%.
     - Dropping one donor at a time: -44.7% to -45.9%, p ≤ 0.006.
     - Poisson-standardised statistic: p 0.0001. Size-stratified placebos: p 0.0007.
   - National ceasefires make the test conservative. Exposed donors supply the most extreme placebos (Tibú -73%, Tumaco -62%); without the 12 exposed donors, -45.3%. Only Bogotá and Cali are comparable in size to Barranquilla.
   - The random-number generator is shared across calls (`src/treguas.py:49`); exact enumeration avoids this.

## 3. Dates checked
| Event | Verdict | Sources |
|---|---|---|
| Buenaventura start, September 2022 | Confirmed (exact day unclear; September 2022 had 1 homicide) | Al Jazeera 26/12/2022, Pares |
| Buenaventura 1st truce breaks, 9 April 2023 | Confirmed, and omitted from the analysis | Blu Radio, Publimetro 10/4/2023, Pares |
| Buenaventura second truce, 4 August 2023 | Confirmed | Pares, Radio Nacional 10/8/2023, Caracol |
| Buenaventura end, 4-5 February 2025 | Confirmed | Pares, Noticias RCN, Cambio 2/2025 |
| Quibdó start, 16 December 2022 (unilateral) | Confirmed | El Tiempo 16/12/2022, LeaPaz, Blu Radio |
| Quibdó end, 2 September 2024 (lifted to fight the Clan del Golfo) | Confirmed | LeaPaz, El Espectador |
| Quibdó second truce, 13 December 2024 to 31 March 2025 | Confirmed | RTVC 13/12/2024, Blu Radio, LeaPaz |
| Barranquilla, 29 August 2025 | Not confirmed as Los Pepes' adhesion. Los Costeños announced a unilateral ceasefire on 27 August, covering 23 August-30 September | El Heraldo 27/8/2025, Semana, Zona Cero |
| Barranquilla signing, 2 October 2025 | Confirmed | Publimetro 3/10/2025, Vanguardia 3/10/2025 |
| Barranquilla end, 20 January 2026 (no extension) | Confirmed | El Tiempo 20/1/2026, Radio Nacional, Zona Cero |

- Omitted truces: Barranquilla's ceasefires of August 2023 and December 2023. I found no gang truce in Cali, Cúcuta, Tuluá, Santa Marta or Cartagena.
- About half of the sources were read in full; the rest were checked only through search snippets.

## 4. What can be claimed
Across the first truces in the three cities, homicides fell more than in comparison cities in the first five months. Estimates range from -34% to -49% depending on the pre-period and the trajectory adjustment. Buenaventura carries the result; Barranquilla alone does not differ from the comparison cities, renewed truces show no drop, and the end effect is uncertain.
