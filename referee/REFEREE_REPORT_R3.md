# Final referee report, round 3

## Summary

**Major revision required.** I recover the nominal elliptic switching solutions, the linear classifications of all 466 successful exact calculations, and the periods, three count pairs, clearance, flux behaviour and finite-test classes of all nine picks. The round-2 component error is fixed. On the supplied 221 verified rows in 195 binaries I independently obtain **146** sources entering the model flux interval, **12** spending at least half a period there and a maximum of **63.111%**.

Three findings prevent acceptance.

1. **128 / 18 / 99 / 10** is reproducible for **positive** fitted eccentricity estimates passing the stated one-sigma test. Gaia also fitted eccentricity for 11 sources with a zero estimate. Including these as fitted gives **139 / 20 / 108 / 10** on the same verified table.
2. The reported outer-start experiment uses the nearer crossing on 47 verified rows. Three further linearly stable rows classified LONG-LIVED survive all four copies from the advertised farther crossing. The inner comparison also changes eligibility.
3. Two of the 61 LONG-LIVED atlas entries fail the switching definition. Both are the claimed additions from the survival gap. The STABLE atlas and the nine picks survive this objection.

These are correctable classification and reporting problems. The existence evidence is strong. The restricted model, nominal elements, finite survival horizon and incomplete family search are explicit scope limits.

## Round-2 dispositions

| Round-2 item | Disposition | Evidence |
|---|---|---|
| FATAL 1, dark component | **Resolved** | All 221 scenario selections agree with Gaia component order. The former 144 becomes 146. |
| MAJOR 2, extrema and selection | **Resolved** for the supplied rows | All 14,934 geometric cuts agree, nine former false rejections are repaired, the added attempt is logged, and both flux scenarios are available. Eligibility as a switcher is a separate issue below. |
| MAJOR 3, observable and identity | **Partly resolved** | All 151 STABLE atlas and 221 verified count triples agree. Same-period adjacency works. LONG-LIVED counts, the actual start rule, marginal counts, signed itineraries and control multiplicity still need attention. |
| MAJOR 4, comparisons and claims | **Partly resolved** | The main historical table, attempt denominators and control loss range improve. S1, the evidence plot caption, universal closure language, gap result, eccentricity labels and habitability inference need correction. |
| MAJOR 5, build and evidence | **Partly resolved** | Deterministic final selection, integer flags and four times for all 466 successes are supported. The mass join still misassigns metadata, cache checks are incomplete and the sensitivity run lacks a reproducible driver. |
| MINOR 6, precision, presentation and references | **Partly resolved** | Two 6:8 rows, rounded precision language, hypothetical title, illustrative sky panels and bibliographic additions are supported. Remaining details are below. |

## Independent audit

There was no prior audit directory. I created [a fresh one](./_referee_audit/), used a local Python 3.14 venv from the pinned requirements, and ran foreground checks without importing or executing author programs. All Python invocations used `nice -n 15`. The sandbox denied setpriority, leaving effective nice 5. I also applied macOS background thread QoS, which succeeded. Numerical runs used single-thread limits. I used the authors' tabulated starts as guesses. I did not rebuild the full seed search or all-sky download, repeat every legacy survival run, or redo the supplementary IAS15, MEGNO and tilt demonstrations.

My [C++ integrator](./_referee_audit/flow.cpp) uses adaptive eighth-order Runge–Kutta with [DOP853 coefficients](./_referee_audit/gen.py). For displacements dᵢ from the primaries, g = Σ mᵢ/|dᵢ|³, ρ = 1 + e cos f and J(x,y) = (−y,x), I integrated

    q″ = −2Jq′ + (q − Σ mᵢ dᵢ/|dᵢ|³)/ρ
    δq″ = −2Jδq′ + [(1−g)I + 3Σ mᵢ dᵢdᵢᵀ/|dᵢ|⁵] δq/ρ
    z″ = [(1−g)/ρ − 1] z.

I [corrected x₀ and y′₀](./_referee_audit/dynamics.py) to y = x′ = 0 at Nπ, tested full closure and proper integer divisors separately, and computed reciprocal planar indices from tr M and tr M². At e = 0 I used tr M − 2 for the nontrivial index. Complex indices fail the linear test. Default tolerance was 2×10⁻¹⁴, step cap 0.025 rad. I [reflected a half orbit](./_referee_audit/measure.py) for periodic event measurements, with cubic Hermite interpolation, cap 0.00070 rad, repeated at 0.00018 for the picks and disputed atlas rows. I merged cyclic visits, integrated signed rotating angles and added in-lobe Δf for inertial angles before taking absolute values and floors. Directed exterior rays use [0,T). I used extrema of squared distances and flux and summed intervals between flux threshold crossings in unwrapped mean anomaly. The logs and CSVs retain zero-based exact indices and original atlas indices.

## Gaia, flux and reporting groups

[Direct HTTP log](./_referee_audit/http.log) records 15 HTTP 200 responses, including all three ESA TAP queries. For the 429 attempted sources plus HD 18195 I retrieved [896 orbits](./_referee_audit/nss_two_body_orbit.csv), [431 mass records](./_referee_audit/nss_masses.csv) and [430 magnitudes](./_referee_audit/gaia_source.csv). Matching the orbit type and period and separately matching the mass method recovers all 498 attempts' masses, orbital parameters and G values. Among verified IDs there are 406 orbit records and 169 IDs with multiple solutions. Integer mask 54606145481867265 is now correct for 462928965491807104. See [table checks](./_referee_audit/tables.log) and [method-specific join](./_referee_audit/verify.log).

The [Gaia mass model](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_non--single_stars/ssec_dm_nss_masses.html) defines the G ratio as F₂/F₁. I selected ORBITAL_* with both bounds zero, **54 rows in 43 sources**, of which **28 in 25** have Gaia m₂ > m₁. In those 28 cases B alone shines. Elsewhere in the dark subset A alone shines. All three model columns agree exactly with this selection. I used the frozen mass laws, 0.00465047 au per solar radius, a³ = (M₁+M₂)(P/365.25)² and dᵢ = a(1−e²)|dᵢ,rot|/ρ. A source qualifies if any one of its rows passes.

| Scenario on the 221 rows | Entering rows / sources | ≥ half rows / sources | Maximum |
|---|---:|---:|---:|
| Submitted model, recombined from tables | 162 / 146 | 12 / 12 | 0.631091 |
| Independent model trajectories | 162 / 146 | 12 / 12 | 0.631113 |
| Both lit, tables | 152 / 137 | 15 / 15 | 0.656477 |
| Both lit, independent | 152 / 137 | 15 / 15 | 0.656661 |
| Former smaller-star-dark assignment, tables | 160 / 144 | 12 / 12 | 0.631091 |

The recovered entrants are 1340746888388291328 (0.218980) and 2168493842042327296 (0.282488). Maximum model occupancy belongs to 3178581020892924160. The [independent tracks](./_referee_audit/physical.csv) give 0.00035558–13,103.6 Earth fluxes overall, up to 1,046.965 among entrants. Maximum fraction errors against the tables are 0.000236 model and 0.000324 both lit. No entry or half-period decisions change. The closest model fraction to half is 0.499683. No trajectory stays inside throughout.

Ten non-pick checks, selected to include extremes, a recovered entrant and the closest half-period boundary, are shown below. All ten distinct sources enter, two spend at least half a period inside and the maximum is 0.631113. The full-sample statistics above use all 221 rows.

| Exact row | Source | Table model fraction | Independent model fraction | Independent both lit |
|---:|---:|---:|---:|---:|
| 9 | 6614430578517324288 | 0.006524 | 0.006492 | 0.161082 |
| 41 | 1733227695750562944 | 0.099861 | 0.099718 | 0.099718 |
| 50 | 1340746888388291328 | 0.218966 | 0.218980 | 0.000000 |
| 104 | 449959744807704448 | 0.409718 | 0.409693 | 0.409693 |
| 139 | 509507095547683456 | 0.340260 | 0.340245 | 0.164023 |
| 191 | 5140699446673997952 | 0.168084 | 0.168053 | 0.168053 |
| 210 | 1202522814896190720 | 0.499676 | 0.499683 | 0.499683 |
| 277 | 5275720883317636864 | 0.411009 | 0.410927 | 0.410927 |
| 320 | 4985846084445429632 | 0.502463 | 0.502287 | 0.502287 |
| 440 | 3178581020892924160 | 0.631091 | 0.631113 | 0.631113 |

| Group on the submitted verified sample | Rows | Sources | <100 pc | Enter | ≥ half | Independent maximum |
|---|---:|---:|---:|---:|---:|---:|
| Positive fit, e − σₑ ≤ 0.02 | 128 | 128 | 18 | 99 | 10 | 0.605094 |
| Submitted zero or unfitted group | 73 | 47 | 4 | 34 | 0 | 0.433647 |
| Fitted e − σₑ > 0.02 | 20 | 20 | 2 | 13 | 2 | 0.631113 |
| Fitted zero estimates alone | 16 | 11 | 2 | 9 | 0 | 0.312961 |
| All fitted e − σₑ ≤ 0.02 | 144 | 139 | 20 | 108 | 10 | 0.605094 |
| Circular subtype alone | 57 | 36 | 2 | 25 | 0 | 0.433647 |

The last three rows unpack or reassign the first two. All three exported CSVs agree with script 18's partition. A11 explicitly puts exact zeros apart. That is a permissible post-result choice if labelled accurately. The [ESA orbit model](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_non--single_stars/ssec_dm_nss_two_body_orbit.html) identifies Circular as unfitted. All 16 zero-valued OrbitalAlternative rows have bit_index 262143 with eccentricity fitted and σₑ = 0.000606–0.011494. Conversely 31 of 57 Circular rows have positive catalogue numbers but no fitted e. Using zero for their dynamics is appropriate. REPORT's assertion that DR4 did not measure e throughout the 47-source group is false. The closest ROBUST pick has e = 0 ± 0.000606. Including fitted zeros makes 65074286452776448, row 458, a 10:10, the fitted-low group's loop leader.

Of the 128, **41** have nominal e > 0.02, including 4622452612382062208 at 0.103701 ± 0.090025. This is a one-sided consistency cut, with no implication of a tightly constrained low eccentricity. The nearest is 33.995 pc. The 61% example is correctly rounded at 0.605094 for 156986384725473152, e = 0.021107 ± 0.001931.

## Every pick at the nominal parameters

I used full precision from the matching exact row. Displayed μ and e are rounded. Counts are **inertial / rotating / directed rays** over the first joint return. Clearances are minimum dA/RA and dB/RB. S is the model range in Earth fluxes. Fractions are model / both lit. S-class denotes STABLE and LL denotes LONG-LIVED.

| Exact row and Gaia source | μ, e used | N, days | Counts | Class | A, B clearance | S range | Fractions |
|---|---|---|---|---|---|---|---|
| 175 · 6609340148918886144 | .360363225, .018166585 | 2, 109.453970 | 4:5 / 3:4 / 4:6 | S | 8.51194, 3.42592 | 2.9647–463.30 | 0 / 0 |
| 244 · 3882523343207286144 | .378894859, .010559376 | 2, 207.067430 | 4:5 / 3:4 / 4:6 | S | 9.02018, 3.01173 | 74.143–13103.60 | 0 / 0 |
| 482 · 6321530164167081344 | .483923624, .005765189 | 2, 431.920179 | 5:5 / 4:5 / 4:6 | S | 31.34761, 6.93155 | .03651–121.42 | .314506 / .656661 |
| 420 · 156986384725473152 | .454381683, .021106708 | 2, 1354.315248 | 4:5 / 3:4 / 4:6 | S | 44.56407, 12.74608 | .34439–98.417 | .605094 / .605094 |
| 92 · 2168493842042327296 | .305255064, 0 | 2, 14.533715 | 5:5 / 4:5 / 4:5 | S | 3.15938, 2.08262 | .27851–548.25 | .282488 / 0 |
| 342 · 790631156243014272 | .421885856, 0 | 4, 859.628826 | 10:10 / 6:9 / 8:12 | S | 17.79221, 5.32667 | 5.1011–1199.95 | 0 / 0 |
| 398 · 2378292068046417024 | .443210571, 0 | 4, 298.973186 | 10:10 / 6:9 / 8:12 | S | 10.91852, 3.12907 | .88632–175.03 | .064527 / 0 |
| 414 · 2892857222015436160 | .449458342, .022896112 | 2, 2787.492234 | 4:5 / 3:4 / 4:6 | LL | 70.63318, 20.46062 | .14295–40.201 | .360020 / .360020 |
| 66 · 903119407739469696 | .282486002, .108062742 | 2, 1542.962474 | 3:4 / 3:4 / 4:4 | S | 52.08077, 10.30261 | 1.1862–156.51 | 0 / 0 |

[Pick integrations](./_referee_audit/picks.csv) give maximum corrected closure 1.41×10⁻¹¹ and minimum proper-divisor mismatch 0.045106. The two 10:10 vertical traces are −1.998813 and −1.997509. Row 342 visits B,A,B,A with inertial magnitudes 5.98943, 5.00977, 5.97849, 5.00977. Row 414 has k = −0.245713 ± 0.222128i and tr Z = 0.920742. Its complex instability precludes STABLE even though all four copies reached 10,000 in my run. All 32 copies of the other eight picks reached 10,000 too. Rows 482 and 92 extinguish A, row 398 extinguishes B. The 66% for 482 is the both-lit alternative. The 61% headline is rounded to the nearest percent.

I [continued the nine node starts](./_referee_audit/connect.log) in μ then e with secant prediction and steps ≤0.0002. The largest endpoint coordinate difference is 1.36×10⁻⁹. Rows 66 and 356 (793381447137478144) go from N = 4 to 2. The endpoint claims hold. A converged corrector alone cannot establish a particular bifurcation. The rankings follow the coded pools. Five positive-low rows tie at n+m = 10 and six cleared STABLE ROBUST rows tie at 20. Row 414 is nearest of 14 eligible exact LL rows at 121.73 pc.

## Atlas, physical cuts and exact sample

[Atlas arithmetic](./_referee_audit/atlas.log) gives 720,771 stored rows, 477,048 lobe changers and 398,508 old survival classifications. There are 8,805 stored closures above 10⁻⁶. The 558 historical STABLE rows yield **358** with both S1 full-turn counts. The literal frozen run is unavailable. Of 371 historical N = 4 STABLE rows, 262 fail A8. They are the pool for the evidence plot in script 20. Calling that figure a FREEZE §3 comparison remains incorrect. A8, A9 and current STABLE totals are 215, 151, 151. The 151 occupy 114 coordinates, split 126/4/21 at N = 2/3/4 and 99/40/6/2/4 at e = 0/.02/.04/.06/.10. I recover the 54 inertial 5:5 and 47 inertial 4:5.

Script 16 processes 81,876 rows. It reduces 11,620 periods. The 78,540 gap and 374 borderline rows give 3,407 and 41 stored positives respectively. There are 5,963 gap visit failures. Script 16b filters closure and visit status. Its 277 inputs have no ties on the full representative sort within a key. I recover the 212 representatives and LL split 40 old, 19 borderline, 2 gap. These are **pipeline counts**. The two gap positives retained as LL fail the independent event test below.

I reconstructed all 14,934 matches from 520,519 clean sources. The [212 independent node tracks](./_referee_audit/nodes.csv) give the repaired dB/a = .003509760 at (.395,0,N2) and dA/a = .003481776 at (.405,0,N3). All geometric flags agree, with relative clearance differences below 2.1×10⁻⁷. There are 12,890 passes in 10,583 sources, 11,221 STABLE passes in 10,046. Comparing the old catalogue by source gives nine additions and no removals in the clearance counts. Source 339519505508260352 clears B by 2.16216 radii and row 275 is now logged lost in e. For 5275720883317636864, current row 277, I obtain 4.116794 radii and peak 1046.965. Minimum verified clearances are 2.230283 and 2.022461. No exact-STABLE row fails the physical cut.

I recover the ROBUST Boolean on all 14,934 rows. The 41 cleared STABLE ROBUST rows cover 28 sources. All are at e = 0, with no nonzero-e bracket. The N = 4 admission for 5615068856415839872 disappears, while a different eligible N = 2 solution remains. A 3:3 at 5903996086732461696 enters. My first continuation across neighbouring μ nodes failed for 12 of the 41 tests from a cold initial prediction. With a short predictor step and steps ≤0.0001, [all 41](./_referee_audit/adjacent.log) land within 1.01×10⁻⁹ of the same-N neighbour. This supports local identity for this subset. The code uses a seed key, apsis, class and N, which alone offer no general branch guarantee.

I recover 478 nearby cleared STABLE rows including 21 ROBUST, plus 20 farther ROBUST, hence **498 attempts in 429 sources**. Another 285 fail node clearance. Losses are 5 in μ and 27 in e. All 41 ROBUST successes are STABLE. The other 457 attempts give 425 successes with 186 STABLE, 14 LL, 225 UNSTABLE. The two rates are 43.76% per success and 40.70% per attempt. Six STABLE rows in five sources fail provenance, taking 227/200 to **221/195**. No duplicate is flagged. Sixteen periods reduce, 14 UNSTABLE and two STABLE. I confirm two verified 6:8 and ten 10:10.

[All 466 endpoints](./_referee_audit/allok.csv) pass my closure and divisor tests. Maximum closure at the supplied start is 4.65×10⁻⁸ or less. I get 230 linearly stable, including three LL. The exact driver does not save or enforce full closure after correction. The atlas test uses stored residuals, sometimes from a longer seed period. Eight LL starts exceed 10⁻⁶ in my tighter full-period propagation, up to 4.54×10⁻⁵. Re-shooting restores closure below 1.4×10⁻⁸ on all 212. Report settings and actual residuals.

All 221 verified rows retain linear stability on [tighter re-shooting](./_referee_audit/prec.csv). The largest planar change between my two settings is 2.17×10⁻⁵. The authors' fixed-start comparison gives 221/221 at 10⁻¹⁴ and 220/221 at 10⁻¹¹, maximum tight shift .001013. Re-shooting versus production can differ more, e.g. row 167 by .00791 in k₁. The round-2 referee's small changes compared two independently corrected runs. Clarify this distinction. Exact-only MARGINAL precedence is now clear.

## Observable and the LONG-LIVED catalogue

I recover all inertial, rotating and ray pairs for the 151 STABLE nodes and 221 verified exact rows. Exact row 41 gives Ross 4:5. The atlas gives 75 Ross 4:6 and 22 Ross 4:5, and 10:12 at μ = .42, e = .10 for the inertial 11:12. I find **108** verified margins within .01 turn versus 107 stored. [Finer events](./_referee_audit/fineflags.csv) move rows 68 and 367 inside (.009709 and .009698) and 216 outside (.010016). The closest is row 129 at .00002343. Exact LL row 143 has rotating B = 5.0000265 turns, giving 4:5 versus the tabulated 4:4. Lobe boundaries need interpolation even after fixing the section seam.

I find no fractional rotating return among 73 verified circular-model rows. At e = 0 I confirm the STABLE μ = .440, N = 3 primitive rotating period 1.5 and LL μ = .205, N = 3 and μ = .360, N = 4 primitive periods 1.5 and 4/3. Joint binary-phase periods remain valid.

**A new substantive failure in the retained atlas.** Of 61 LL nodes, 18 disagree in at least one pair, 11 inertial, 12 rotating and 13 rays, with overlap. They feed 414 catalogue rows. [Finer integrations](./_referee_audit/tightnodes.csv) preserve all my integer results for these 18, with maximum margin change below 6×10⁻¹². Two fail the rotating gate altogether. Each is circular, N = 4, f₀ = 0 and of gap origin.

| Atlas index, μ | Stored inertial / rotating / rays | Independent inertial / rotating / rays | Signed B turns, rotating / inertial | Nontrivial k |
|---|---|---|---|---:|
| 687890, .455 | 20:7 / 17:6 / 12:6 | 20:0 / 17:0 / 17:0 | .033608 / .178803 | 7877.42 |
| 467807, .025 | 3:8 / 2:6 / 4:7 | 9:0 / 6:0 / 6:0 | .019019 / .154761 | 50360.79 |

The third period of free propagation can be far from the periodic curve. At the supplied starts I measure maximum state mismatches at T, 2T, 3T of (1.02×10⁻⁵, .0631, .836) and (4.79×10⁻⁹, .000240, 1.088), respectively. The second passes even the first-period tolerance. Moving the ray window cannot suppress unstable growth. A symmetric half orbit, reflected and joined cyclically, avoids it. See [drift and refinement](./_referee_audit/extra.log) and [count comparisons](./_referee_audit/comparison.log).

Of the retained LL entries **59** pass my gate. Deleting only the two failures removes 47 candidate rows, 39 cleared, leaving **14,887 rows / 11,726 sources**, **12,851 cleared / 10,581 sources**. This subtraction cannot recover false negatives. Recount the upstream pool before asserting corrected totals. No STABLE-node exact attempt depends on these two entries.

## Starting phase changes the classification

The [two supplied runs](./_referee_audit/tables.log) have 498 versus 497 attempts. Matching by source, fundamental period and refined-distance key gives 465 common successes. Of these, 290 change x₀ by more than 10⁻⁶. Outer-file verified membership restricted to that common sample is **220 rows / 194 sources**, compared with **213 / 187**. The eighth difference from 221/195 is 5903996086732461696 at 220.84 pc, absent altogether from the inner file. This is an eligibility change. The seven class changes are rows 104, 139, 191, 214, 292, 303, 320. The nine recorded losses span **264.75–1927.99** periods. The published 1461 upper bound misses row 320. The positive-low inner file yields **122 / 17 / 94 / 9**.

For all seven, my independently shot opposite crossings agree with the [inner solutions](./_referee_audit/inner.csv) in x and y′ to within 1.9×10⁻¹². Recomputed k₁ differs by at most 3.7×10⁻⁶ between phases. Stored k₁ can differ by .00079. I ran [four offsets per start](./_referee_audit/surv.log) in order +x, −x, +y, −y, magnitude 10⁻⁶, tolerance 10⁻¹¹, cap .13 rad, ten-period chunks. Loss used the instantaneous-separation thresholds min rᵢ < .001 or both rᵢ > 5.

| Exact row, source | Outer (x, y′) | Inner (x, y′) | Outer times | Inner times in binary periods |
|---|---|---|---|---|
| 104, 449959744807704448 | 1.075514, .027293 | −.210931, 3.397221 | 4 × 10000 | 471.53, 320.26, 10000, 10000 |
| 191, 5140699446673997952 | 1.046241, −.006250 | −.265984, 3.182719 | 4 × 10000 | 748.81, 1233.91, 10000, 10000 |

All four losses crossed the small-distance threshold. The STABLE to LL changes reproduce. Exact loss times are sensitive. Equal coordinate offsets applied at different phases represent different perturbations.

**The advertised main start rule is not implemented generally.** Script 16b maximizes the smaller star distance only among available representatives after prioritizing origin. Script 17 perturbs the continued start without comparing its opposite. On **47 verified rows in 44 sources**, including 12 positive-low rows, the opposite crossing has larger minimum distance. All have even N so the opposite has the same binary phase. For pick 482 the distances to the nearer star are .11529 at x = −.368638 and .45605 at x = .972130.

I also found three linearly stable LL rows with the same issue, all distinct positive-low sources that pass clearance and provenance. My [near-start trials](./_referee_audit/extra.log) lose the +x and −x copies at 651.36 and 682.93 for 166 (4516942686337929984), 273.48 and 273.88 for 324 (5471522704263375616), and +x at 272.16 for 403 (4880892167656006784). All remaining copies survive. Their model fractions are .033609, 0 and .341504.

I [tested the farther crossing](./_referee_audit/outer.log) on all 50 affected eligible linearly stable rows. **200/200** copies reach 10,000. Holding eligibility and the other archived survivals fixed, this [sensitivity calculation](./_referee_audit/summary.log) gives **224 rows / 198 sources**, 148 entering, 12 at least half. With positive estimates the four headline numbers become **131 / 18 / 101 / 10**. Including fitted zeros gives **142 / 20 / 110 / 10**. These are conditional substitutions. They do not constitute a complete pipeline rerun. The manuscript must distinguish the actual representative-based experiment from a uniformly farther-start test.

## Control, priority and reproducibility

**CONTROL.md.** The live AstroSpectroSB1 mass and orbit give μ = .175379415, e = .089177073 and 2P = 202.726606 d. My [431 integrations](./_referee_audit/hd.csv) recover the same 38 switching records, three inertial 3:4 and two rotating 4:3. All 38 are linearly unstable, maximum index modulus per record 9.346–2.869×10⁶. I find 34 opposite-crossing pairs within 10⁻⁷ at the appropriate phase, including positives 332/428, leaving at most 397 curves and 37 switching curves. The control establishes existence under A8. The three inertial examples give rays 4:3, 3:3, 3:3 respectively. It does not identify the posted orbit.

The supplied 152 times span 1.226–187.717. Their pooled median is **6.411**. The 6.597 in script 13c is the median of 38 within-record medians. My [repeat](./_referee_audit/hd_times.csv) gives 1.226–293.794, pooled median 6.426, 68 small-distance and 84 escape losses. All are below 1,000. Round 2 used the same four offset directions. Numerical settings and the escape test differ. The nearby box gives 438 old UNSTABLE and 283 unclassified rows. The stable 3:4 at (.20,.10) is in the authors' atlas at index 503945. Keep the older validation block explicitly historical and remove “431 distinct” from the current instructions.

**PRIOR_ART.md.** I verified the [HD 18195](https://x.com/RossDynamicsLab/status/2131756205827932374) and [HD 52633](https://x.com/RossDynamicsLab/status/2131356572555391388) posts, the [published PRE entry](https://journals.aps.org/pre/abstract/10.1103/6jy8-bls1), and the section convention, eccentricity outlook and 2008 and 2025 conference references in [v3](https://arxiv.org/html/2606.29189v3). The ray convention follows Eq. (3). The added [Voyatzis](https://arxiv.org/abs/1704.00495), [Kwok and Nacozy](https://doi.org/10.1007/BF01228948), [Gao et al.](https://doi.org/10.1007/s11071-026-12604-7) and [Casoliva et al.](https://doi.org/10.2514/1.46856) identifications check out. [Two](./_referee_audit/prior.xml) [targeted arXiv searches](./_referee_audit/prior2.xml) turned up no matching systematic DR4 survey. I accept qualified novelty for this selected nominal mapping and elliptic examples. No exhaustive priority or family-identity conclusion follows.

**Build evidence.** Script 02 checks for the 256 named chunks, column sets and identical rows. The shipped orbit, mass and G caches cover every mapped ID. Script 07 still marks completion by orbit ID alone and selects the first mass row by source. Eleven mapped sources have multiple mass records. For **nine rows in seven sources** the first mass method differs from the adopted method. In exact attempts 468/469, source 5636691581507873408, ORBITAL_SB2 has live flag GA and bounds .500544–.591305. The attached ORBITAL_M1 metadata give A and 0–missing. Both attempts failed continuation. Verified model assignments are unaffected. The 498 method-matched mass pairs agree with ESA.

The exact successes have four stored times each. All 151 STABLE atlas nodes lack individual times, as disclosed. Integrator failures remain conflated with physical losses. The escape thresholds are in instantaneous separations, whereas REPORT uses a, also used for the semimajor axis. Script 13 retains the older visit routine for the control. There is no supplied inner-start reproduction command, full clean/cache comparison or fixed MEGNO initialization in script 08. The R2 archives are under `out/superseded_R2/`, with no `data/superseded_R2/` here. R1's response paths are stale too.

## Required fixes

- **MAJOR — Reporting groups.** Use the Gaia fit mask or explicitly label the positive-estimate cut and split fitted zeros from Circular. Update README, REPORT, pick labels, CSVs and comparisons consistently. Show the effect of the extra exclusion. State the one-sigma criterion in README.
- **MAJOR — Perturbation protocol.** Choose and document a reproducible phase convention. Compare actual exact crossings for the stated farther-start rule, freeze the sample for the paired run, publish the paired keys, offsets and causes of loss, and regenerate all affected totals and rankings. Separate the eligibility change and correct the loss range. Record the post-result choice in A11.
- **MAJOR — Periodic events.** Measure one converged cyclic orbit with interpolated events and publish signed visit lists and margins. Recheck the gap, borderline and inherited cohorts, flag failed or unresolved tracks, enforce and save full closure at the reported period, and regenerate the LL map and dependent products. Preserve the joint versus primitive period distinction.
- **MAJOR — Provenance and build.** Link mass metadata by the adopted solution, verify both caches together, reject ambiguous matches, and document a clean-versus-cached comparison of selected keys and numerical outputs. Supply a repeatable sensitivity driver, seed stochastic diagnostics and distinguish numerical censoring in new runs. Keep unavailable legacy evidence marked as such.
- **MAJOR — Physical interpretation.** Remove README's “Not habitable” and REPORT's conclusion of uninhabitability. Flux excursions in a conditional luminosity prescription establish only that no tested orbit remains continuously within the chosen interval. There is no thermal or climate calculation.
- **MINOR — Historical and control wording.** Give S1, correct the script 20 figure and README's frozen-run wording, call 720,771 stored rows, specify cleared STABLE-node follow-up throughout, and mark obsolete A8 coverage claims superseded. Label the control median and historical validation, retain phase aliases, correct archive paths and identify the relevant cohorts for precision comparisons. Keep sky orientations illustrative and define the component and apsidal convention if used quantitatively.

I find no outstanding FATAL defect in the restricted nominal existence result or the repaired conditional flux arithmetic. The principal remaining discrepancies affect which objects and atlas records the stated rules select.

VERDICT: REVISE
