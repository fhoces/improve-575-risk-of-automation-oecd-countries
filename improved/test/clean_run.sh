#!/bin/sh
# Run from a clean copy and compare with the outputs on file; then check that a missing input stops the run.
# Usage: sh test/clean_run.sh <inputs folder>
set -e
D=$(mktemp -d); cp -R code test "$D"/; mkdir "$D/out"
python3 -I "$D/code/run_all.py" "$1" "$D/out" > "$D/log.txt" 2>&1
for f in countries.tsv runs.tsv checks.txt coefficients_model_A.tsv; do cmp "$D/out/$f" "out/$f" && echo "$f same"; done
python3 -I "$D/code/run_all.py" "$D/no-inputs" "$D/out2" 2>&1 | tail -1
rm -rf "$D"
