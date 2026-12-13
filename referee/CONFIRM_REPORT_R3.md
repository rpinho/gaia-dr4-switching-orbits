# A11b confirmation after referee round 3

**All requested headline numbers reproduce.** The final atlas excludes both failed nodes. The release still presents both as switching in the family table, and the atlas map still says 61 LONG-LIVED. These products contradict the regeneration claim in `referee/RESPONSE_R3.md:3–5`.

## Discrepancies

1. **MAJOR — Stale atlas products.** `out/families.csv:46,65` retain 467807 and 687890 with their old counts. The file sums to 151 STABLE and **61** LONG-LIVED across 67 family keys. Grouping the final atlas by N, fid and f0 gives 151 and **59** across 62 keys. The legend in `out/fig_atlas_map.png` also says **61**. Both products are presented as current in `README.md:60` and `REPORT.md:98`. The generator reads the correct final table (`scripts/10_summary.py:7–17,21–29`). Regenerate both products from that table.
2. **MINOR — Higher-e subtotal.** `REPORT.md:144` gives **17** binaries STABLE from both crossings. The correct number is **16**. Of 20, three are LONG-LIVED at the other crossing and one has no result (`out/verified_higher_e.csv:18–21`, exact rows 66, 29, 104 and 28). The corrected sum is 131 + 36 + 16 = **183**, as stated at `REPORT.md:157`.
3. **MINOR — Intermediate table still uses earlier counts.** `out/atlas_a10_all.parquet` marks both rejected nodes as switching LONG-LIVED. Current script 16 calls the revised counter before assigning survival classes and writing this table (`scripts/16_survival_gap_A10.py:23–33,55–67`). Script 16b repairs the final selection. The intermediate file cannot represent a full rerun of current script 16.
4. **MINOR — Control median label.** `LAUNCH_FACTS.md:15` puts “median 6.6” alongside the individual copy lifetimes. The pooled median is 6.411. The 6.597 value is the median of 38 per-record medians, correctly labelled in `REPORT.md:105–107` and `scripts/13c_control_survival_A8.py:13–17`.

## A11b and response checks

The R3 verdict was REVISE with no outstanding FATAL defect (`referee/REFEREE_REPORT_R3.md:175–177`). The checks below address the release contents. A further review round or build history cannot be inferred from code.

1. **Cyclic counting** (`AMENDMENTS.md:158–161`, response 23–27). `scripts/ertbp.py:327–351,378–408,417–422` clips steps to period boundaries, restores the initial state, and requires at least one rotating turn around each star. `scripts/16b_dedupe_A10.py:14–36` selects 212 representatives from 277 eligible rows, recounts and drops exactly the two below. Both had status 0, gap origin, N = 4 and e = 0.

   | Atlas index | μ | Inertial | Rotating | Directed rays | Switching |
   |---|---:|---:|---:|---:|---|
   | 687890 | 0.455 | 20:0 | 17:0 | 17:0 | No |
   | 467807 | 0.025 | 9:0 | 6:0 | 6:0 | No |

   Eleven LONG-LIVED inertial pairs change, nine retained plus two dropped. The final `out/atlas_SL_A10.parquet` has **151 STABLE and 59 LONG-LIVED** (40 inherited, 19 borderline). Disabling just the boundary reset and clipping to reconstruct A11 with its half-open ray window reproduced all three count pairs for all 151 STABLE nodes. No signed visit table is exported, as disclosed.

2. **Crossings** (`AMENDMENTS.md:162–165`, response 14–20). `scripts/17_exact_A10.py:50–85,90–101` propagates to f₀ + πN, checks |y| and |x′| below 10⁻⁶, then maximizes the distance to the nearer star. Both starts use the same four offsets (±x and ±y, magnitude 10⁻⁶, `scripts/ertbp.py:225–243`). Results are paired on the same exact row. The choice is marked post-result. The former inner-start file named in `referee/RESPONSE_R2.md:35–37` is absent.

   Of 466 successes, 95 select half-period and 371 select f₀. There are 465 usable pairs. The sole exception is verified row 66, source 903119407739469696. Reclassifying from the stored times and linear flags gives 209 verified rows STABLE at both starts, 14 LONG-LIVED at the nearer start and one unpaired. Six rows lose one copy and eight lose two. The 22 losses span 11.510–2,638.154 binary periods, consistent with the approximate 12–2,640 quoted.

3. **Fit groups and picks** (`AMENDMENTS.md:166–167`, response 8–11). `scripts/07_catalog.py:142–147` matches orbit type and period. `scripts/17_exact_A10.py:93–95` sets Circular dynamics to zero. `scripts/18_picks_A10.py:10–27,30–47` uses non-Circular with uncertainty and e − σₑ ≤ 0.02, writes the groups and labels all three ROBUST picks “e = 0”. All nine selections match `out/picks_A10.csv`, the animation configuration and the report table (`scripts/18_picks_A10.py:67–85,92–95`, `scripts/18b_report_table.py:3–12`, `REPORT.md:184–192`). Row 458 is the 10:10 headline loop leader. Both precision lists cover all 224 verified rows (`scripts/19_precision_A10.py:17–26`).

4. **Mass metadata** (`AMENDMENTS.md:168`, response 30–32). `scripts/07_catalog.py:148–155` excludes ambiguous mass records before a left join by source and adopted method. All 11,737 cache keys are unique. Flag, m1_ref and both bounds agree on all 14,887 mapped rows and 498 attempts. Rows 468–469 now have ORBITAL_SB2, GA and 0.500544–0.591305. No documented clean-versus-cached comparison was found, as disclosed.
5. **Historical figure and interpretation** (`AMENDMENTS.md:169`, response 35–39). The title of `out/fig_A8_evidence.png` says historical pre-A8, as coded in `scripts/20_fig_A8_evidence.py:6–9,19–21`. Four examples come from 262 N=4 failures. S1 gives 358 of 558 (`scripts/search.py:56–62`, `REPORT.md:77–83`). The four atlas files total 720,771 stored rows (`REPORT.md:89–91`). Cleared STABLE-node follow-up is explicit at `REPORT.md:125–127,223`. `README.md:29–32` and `REPORT.md:65–69,165–174` limit the finding to conditional flux with no climate calculation. Zero verified rows stay inside throughout.

## Recomputed tables

The catalog has **14,887 rows / 11,726 binaries**, with **12,851 / 10,581** cleared and **11,221 / 10,046** cleared STABLE-node matches (`scripts/07_catalog.py:92–97,107–122,140–159`). Of 498 attempts in 429 binaries, 5 fail in μ and 27 in e. The 466 successes give 230 STABLE, 11 LONG-LIVED and 225 UNSTABLE. Six provenance exclusions and zero duplicates leave 224 verified rows. Every selected exact row matches `out/verified_A10.parquet` and all 33 fields in each of the three CSV exports agree.

Counts use distinct source IDs satisfying each condition on at least one row. I recombined model fractions from the both-lit and single-star columns, using Gaia component order. Entry means a positive fraction and half means ≥0.5 (`scripts/ertbp.py:489–508`, `scripts/17_exact_A10.py:102–116`).

| Group | Rows | Binaries | <100 pc | Enter | ≥ half | Maximum | Both STABLE rows / binaries |
|---|---:|---:|---:|---:|---:|---:|---:|
| Headline | 147 | 142 | 20 | 110 | 10 | 60.5076% | 136 / 131 |
| Circular by assumption | 57 | 36 | 2 | 25 | 0 | 43.3668% | 57 / 36 |
| Higher e | 20 | 20 | 2 | 13 | 2 | 63.1091% | 16 / 16 |
| All verified | 224 | 198 | 24 | 148 | 12 | 63.1091% | 209 / 183 |

All 224 adopted solutions uniquely match `data/prov_cache.parquet` by source, type and period. Subtype, e, uncertainty and orbit flags agree. Exactly the 57 Circular rows lack σₑ, including 31 with positive catalog e. All 16 fitted zeros in 11 binaries are OrbitalAlternative with σₑ of 0.0006056–0.0114943. The cache has no literal `bit_index` field, so this confirms the requested fit rule against subtype and uncertainty. The headline maximum is source 156986384725473152, rounding to **61%**.

The archived R3 table gives 221 / 195, including 47 rows in 44 binaries now selecting the half-period start. Its positive-only headline was 128 / 18 / 99 / 10 and including fitted zeros gives 139 / 20 / 108 / 10. Rows 166, 324 and 403 move from LONG-LIVED to STABLE, adding three binaries and two entrants. The current positive-only result would be 131 / 18 / 101 / 10.

## Independent half-period check

I integrated the planar equations from the supplied exact states using modified midpoint with Richardson extrapolation, independently of the authors’ propagator. All five rows have N = 2, so half a joint period advances f by 2π. Distances are in instantaneous separation units. The residual is max(|y|, |x′|) at the half-period endpoint.

| Exact row | Start distance | Half distance | Half x | Half y′ | Residual | Farther start |
|---|---:|---:|---:|---:|---:|---|
| 166 | 0.098775 | 0.407563 | 1.050715499 | −0.002121432 | 2.04e−10 | Half |
| 324 | 0.125843 | 0.422259 | 1.010379724 | −0.098775239 | 8.79e−11 | Half |
| 403 | 0.117674 | 0.443464 | 0.996830626 | −0.120438274 | 7.19e−11 | Half |
| 104 | 0.383124 | 0.096679 | −0.210930586 | 3.397220949 | 5.39e−9 | Original |
| 482 | 0.115285 | 0.456053 | 0.972129710 | −0.133745474 | 6.00e−11 | Half |

All five choices and phases agree. Halving the step cap from 0.04 to 0.02 rad and tightening tolerance from 2e−13 to 2e−14 changed endpoint components by less than 1e−11. The maximum difference from a saved half-start x or y′ was below 4.6e−11.

## Release text and scope

`README.md:20–32`, `REPORT.md:77–91,119–159,165–174,240–241`, `CITATION.cff:9–12` and `LAUNCH_FACTS.md:11–15,20` agree on the requested totals wherever quoted, subject to the subtotal above. None of the four texts presents the old 128 / 18 / 99, 221 / 195 or 61 LONG-LIVED as current. The 128 at `REPORT.md:148` is explicitly historical. The linked family table and map are the exceptions.

Audit scripts and logs are in `_confirm_audit/`. The sandbox denied priority changes despite every Python invocation using `nice -n 15`. The local venv could not fetch pinned packages. I used single-process standard-library checks, a local Parquet reader cross-checked against the CSVs, and the authors’ counting functions with a small vector adapter. Survival checks used the stored times. I did not repeat the 10,000-period runs or rebuild the survey.

CONFIRM: FAIL
