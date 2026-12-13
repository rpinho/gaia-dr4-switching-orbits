You are an independent checker. The package in your current working directory (`./`) was revised after a final referee
round (`referee/REFEREE_REPORT_R3.md`); the authors' answer is `referee/RESPONSE_R3.md` and the changes are amendment A11b in
AMENDMENTS.md. You have no other context. This is a SHORT confirmation pass, not a new review: do not raise new scientific
questions beyond the items below.

## Execution discipline
1. Work only inside `./`. Do not read or list anything outside `./`. Put every temporary script in `./_confirm_audit/`.
2. Use a venv in `./_confirm_audit/` from `requirements.txt` if needed. Run Python with `nice -n 15`, at most 4 processes,
   under 8 GB RAM, each integration a few minutes at most. You may read and run the authors' code here, since the task is to
   confirm it does what it says; for item 3 also use your own integrator on at least 3 rows.

## Check, with numbers
1. Each A11b item (1-5) and each claim in RESPONSE_R3.md: is it implemented in `scripts/` as stated? Cite file and line.
2. Recompute from the shipped tables (out/exact_checks_A10.parquet, out/verified_A10.parquet, out/verified_*.csv,
   data/prov_cache*.parquet): verified rows 224 / binaries 198; headline group 142 binaries, 20 within 100 pc, 110 entering
   the model HZ, 10 at least half, max 61%; circular by assumption 36; higher e 20; 209 rows / 183 binaries STABLE from both
   crossings; 131 headline binaries STABLE from both. Confirm the group rule matches Gaia's fit mask (Circular subtype =
   unfitted; zero estimate with sigma = fitted) against the provenance values.
3. Atlas: confirm atlas nodes 687890 and 467807 fail switching under the current counting, and that 59 LONG-LIVED and 151
   STABLE nodes are in out/atlas_SL_A10.parquet. On 3 verified rows, confirm the farther-crossing start and its half-period
   relation with your own integrator.
4. Check README.md, REPORT.md, CITATION.cff and LAUNCH_FACTS.md quote these numbers consistently, and flag any stale number
   left from the earlier rule (128 / 18 / 99 / 221 / 195 / 61 LONG-LIVED etc.) that is presented as current.

## Output
Write `CONFIRM_REPORT.md` in `./`: each check with numbers, a list of discrepancies each marked MAJOR / MINOR, and a final line
that is exactly `CONFIRM: PASS` or `CONFIRM: FAIL`.
