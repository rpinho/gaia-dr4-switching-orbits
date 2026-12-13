# Response to referee report, round 3 (final round)

Thank you. Round 3 found no outstanding FATAL defect, so under the agreed process this is the release version. We still made
the corrections below (amendment A11b) and regenerated every table, pick and figure. We did not run another referee round:
the changes below have not been independently re-audited.

## Reporting groups
- Groups now follow Gaia's fit mask: e is unfitted only for subtype Circular. Zero estimates with an uncertainty are fitted and
  enter the 1-sigma test. The headline becomes 142 binaries: 20 within 100 pc, 110 entering the model interval, 10 for at
  least half a period. That differs from your 139/20/108/10 because the verified table itself changed (next point).
- REPORT says the earlier positive-estimate rule gave 128, and README states the 1-sigma criterion.

## Perturbation protocol
- 17_exact_A10.py now computes both symmetry-line crossings of every orbit (start, and half a period later). It classifies
  survival from the crossing farther from both stars, and runs the other crossing with the same offsets in the same driver
  (alt_* columns, paired keys by row).
- 95 of 466 rows use the half-period crossing. Verified rows: 224 in 198 binaries. 209 rows (183 binaries) are STABLE from
  both crossings. 14 lose 1-2 copies from the nearer crossing, between 12 and 2,640 periods, and one has no usable second
  crossing.
- The superseded inner-start file is not shipped. This is recorded as a post-result choice in A11b.

## Periodic events
- prop_visits2 resets to the exact start at each period boundary, so counts are taken on the periodic curve. Your two failures
  (atlas 687890 and 467807) now give 20:0 / 17:0 / 17:0 and 9:0 / 6:0 / 6:0 and are dropped.
- LONG-LIVED nodes go to 59. The catalog has 14,887 rows / 11,726 sources, with 12,851 cleared / 10,581 sources, as you
  computed. All 151 STABLE nodes and their counts are unchanged.
- Not done: signed visit lists are not published as a table.

## Provenance and build
- Mass metadata are joined on the adopted combination method. Ambiguous source-and-method matches are rejected (none
  occurred).
- Not done: a documented clean-versus-cached rebuild.

## Interpretation and wording
- The "Not habitable" heading and REPORT's uninhabitability inference are removed. The text now says no tested orbit stays
  within the interval under a conditional luminosity prescription, with no climate calculation.
- S1 is given (358 of 558), and the A8 evidence figure is labelled as the historical pre-A8 pipeline.
- REPORT now says "720,771 stored rows" and "cleared STABLE-node follow-up", and labels the control median as the median of
  per-record medians.

## Confirmation pass (after release of v1.0.0)
A clean-room check (referee/CONFIRM_REPORT_R3.md) reproduced all headline counts and found stale derived products: the family
table and map legend, one subtotal and one label. They are fixed in v1.0.1 (amendment A11c).
