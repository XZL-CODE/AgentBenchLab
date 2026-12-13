# From the repository root: bash lab/final.sh
set -eu
export TMPDIR="$PWD/lab" PYTHONDONTWRITEBYTECODE=1
python lab/restore.py
mkdir -p lab/rerun
for rival in samples/sanbing samples/tanchi lab/flow lab/field lab/wide; do
    seeds=1001-1030
    case "$rival" in lab/field|lab/wide) seeds=1001-1060;; esac
    python arena.py bot "$rival" --seeds "$seeds" --jobs 4 --json "lab/rerun/final-${rival##*/}.json"
done
python lab/summary.py lab/rerun
