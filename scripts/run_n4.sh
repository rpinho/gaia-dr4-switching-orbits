#!/bin/zsh
cd "$(dirname "$0")/.."
N=4
nice -n 10 .venv/bin/python scripts/05_atlas.py mu $N > out/atlas_mu_N$N.log 2>&1 || echo "$(date) mu N=$N FAILED" >> out/pipeline.log
nice -n 10 .venv/bin/python scripts/05_atlas.py e $N > out/atlas_e_N$N.log 2>&1 || echo "$(date) e N=$N FAILED" >> out/pipeline.log
nice -n 10 .venv/bin/python scripts/06_survival.py _N$N > out/surv_N$N.log 2>&1 || echo "$(date) surv N=$N FAILED" >> out/pipeline.log
echo "$(date) N=4 atlas done" >> out/pipeline.log
