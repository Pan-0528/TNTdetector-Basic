#!/bin/bash
set -euo pipefail
if [[ $# != 6 ]]; then
  echo "Usage: bash RunAll.sh HOST.fa[.gz] ELEMENT.gb READ_DIR 0|1 THREADS NEW_RESULT_DIR" >&2
  exit 2
fi
[[ -d $3 && $4 =~ ^[01]$ && $5 =~ ^[1-9][0-9]*$ ]] || { echo "Invalid directory, mode or threads" >&2; exit 2; }
shopt -s nullglob
first=("$3"/*_1.fq.gz "$3"/*_1.fastq.gz)
second=("$3"/*_2.fq.gz "$3"/*_2.fastq.gz)
if (( ${#first[@]} == 0 || ${#first[@]} != ${#second[@]} )); then
  echo "Expected matched *_1 and *_2 pairs ending in .fq.gz or .fastq.gz" >&2
  exit 2
fi
for f in "${first[@]}"; do
  suffix=${f##*_1.}
  stem=${f%_1.*}
  [[ -s $f && -s ${stem}_2.$suffix && -n ${stem##*/} ]] || { echo "Incomplete input: $f" >&2; exit 2; }
  if [[ -e ${stem}_1.fq.gz && -e ${stem}_1.fastq.gz ]]; then
    echo "Duplicate sample prefix: $stem" >&2
    exit 2
  fi
done
mkdir -- "$6"
for f in "${first[@]}"; do
  stem=${f%_1.*}
  bash "$(dirname "$0")/TNTdetector.sh" "$1" "$2" "$f" "${stem}_2.${f##*_1.}" "$4" "$5" "$6/${stem##*/}_sites.tsv"
done
echo "Completed pairs: ${#first[@]}"
