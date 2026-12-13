#!/bin/zsh
# Watchdog-style driver: for each N, wait for its 11 seed files, then mu -> e -> survival. Logs in out/.
cd "$(dirname "$0")/.."
for N in 2 3 4; do
  while [ $(ls out/seeds/*_N${N}.parquet 2>/dev/null | wc -l) -lt 11 ]; do sleep 30; done
  echo "$(date) N=$N seeds done" >> out/pipeline.log
  nice -n 10 .venv/bin/python scripts/05_atlas.py mu $N > out/atlas_mu_N$N.log 2>&1 || echo "$(date) mu N=$N FAILED" >> out/pipeline.log
  nice -n 10 .venv/bin/python scripts/05_atlas.py e $N > out/atlas_e_N$N.log 2>&1 || echo "$(date) e N=$N FAILED" >> out/pipeline.log
  nice -n 10 .venv/bin/python scripts/06_survival.py _N$N > out/surv_N$N.log 2>&1 || echo "$(date) surv N=$N FAILED" >> out/pipeline.log
  echo "$(date) N=$N atlas done" >> out/pipeline.log
done
echo "$(date) ALL DONE" >> out/pipeline.log
