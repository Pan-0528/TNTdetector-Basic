#!/bin/bash
set -euo pipefail
if [[ $# != 7 ]]; then
  echo "Usage: bash TNTdetector.sh HOST.fa[.gz] ELEMENT.gb R1 R2 0|1 THREADS NEW_TABLE" >&2
  exit 2
fi
host=$1
element=$2
r1=$3
r2=$4
mode=$5
threads=$6
table=$7
[[ $mode =~ ^[01]$ && $threads =~ ^[1-9][0-9]*$ ]] || { echo "Invalid mode or threads" >&2; exit 2; }
for f in "$host" "$element" "$r1" "$r2"; do
  [[ -f $f && -r $f && -s $f ]] || { echo "Missing, empty or unreadable: $f" >&2; exit 2; }
done
[[ ! $r1 -ef $r2 ]] || { echo "The two mates must differ" >&2; exit 2; }
[[ ! -e $table && ! -L $table ]] || { echo "Will not overwrite: $table" >&2; exit 2; }
helper="$(dirname "$0")/scripts/basic.py"
work=$(mktemp -d "$(dirname "$table")/.tnt-basic.XXXXXXXX")
trap 'rm -rf -- "$work"' EXIT
python3 "$helper" reference "$host" "$element" > "$work/reference.fa"
bwa index "$work/reference.fa"
bwa mem -t "$threads" "$work/reference.fa" "$r1" "$r2" |
  samtools sort -n -@ "$threads" -m 256M -T "$work/sort" -o "$work/byname.bam" -
samtools view "$work/byname.bam" |
  python3 "$helper" sites "$mode" > "$work/sites.tsv"
# Publish only the completed table, without replacing an existing file.
python3 -c 'import shutil, sys
with open(sys.argv[1], "rb") as src, open(sys.argv[2], "xb") as dest:
    shutil.copyfileobj(src, dest)' "$work/sites.tsv" "$table"
echo "Completed: $table"
