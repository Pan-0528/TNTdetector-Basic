"""Common routines for the early site-only workflow (public reconstruction)."""
import gzip
import itertools
import os
from pathlib import Path
import re
import sys


def reference(host, element):
    """Write the host followed by the single element record to standard output."""
    with open(element, encoding="ascii") as stream:
        text = stream.read()
    if len(re.findall(r"(?m)^LOCUS\b", text)) > 1 or len(re.findall(r"(?m)^ORIGIN\b", text)) != 1:
        raise ValueError("expected one GenBank element record")
    seq = re.search(r"(?ms)^ORIGIN[^\n]*\n(.*?)^//", text)
    if not seq:
        raise ValueError("incomplete GenBank element record")
    dna = re.sub(r"[\s0-9]", "", seq[1]).upper()
    if not re.fullmatch("[ACGTN]+", dna):
        raise ValueError("expected non-empty element DNA (ACGTN)")
    declared = re.search(r"(?m)^LOCUS[^\n]*?\b(\d+)\s+bp\b", text)
    if declared and len(dna) != int(declared[1]):
        raise ValueError("GenBank length does not match sequence")
    names = set()
    opener = gzip.open if host.endswith(".gz") else open
    with opener(host, "rt", encoding="ascii") as stream:
        for line in stream:
            if line.startswith(">"):
                fields = line[1:].split()
                if not fields or fields[0] in names or fields[0] == "Exogenous":
                    raise ValueError("missing, repeated or reserved host contig ID")
                names.add(fields[0])
            elif line.strip() and not names:
                raise ValueError("expected a host FASTA file")
            sys.stdout.write(line.rstrip("\r\n") + "\n")
    if not names:
        raise ValueError("empty host reference")
    print(">Exogenous")
    for offset in range(0, len(dna), 60):
        print(dna[offset:offset + 60])


def positions(stream, mode):
    """Group name-sorted SAM records, retaining the historical record filter."""
    rows = (line.rstrip("\n").split("\t") for line in stream)
    for _, group in itertools.groupby(rows, key=lambda row: row[0]):
        records = list(group)
        if len(records) <= 2:
            continue
        if not any(row[2] == "Exogenous" and row[6] != "=" for row in records):
            continue
        for row in records:
            chrom, cigar = row[2], row[5]
            flag = int(row[1])
            if chrom in {"Exogenous", "*"} or flag & 4 or not flag & 1:
                continue
            if mode == "0" and int(row[4]) < 30:
                continue
            start = int(row[3])
            if re.match(r"^\d+[SH]", cigar):
                yield chrom, start
            elif re.search(r"\d+[SH]$", cigar):
                span = sum(int(n) for n in re.findall(r"(\d+)[MDN=X]", cigar))
                if span:
                    yield chrom, start + span - 1


def sites(stream, mode):
    # The early scripts seed a region with its first position. Distinct nearby
    # events can merge and a read name can contribute more than one alignment.
    count = {}
    for chrom, pos in positions(stream, mode):
        for i in range(pos - 500, pos + 500):
            if (chrom, i) in count:
                count[chrom, i] += 1
                break
        else:
            count[chrom, pos] = 1
    minimum = 5 if mode == "0" else 1
    print("#chr\tpos\tsupport")
    for (chrom, pos), n in sorted(count.items(), key=lambda x: (-x[1], x[0])):
        if n >= minimum:
            print(chrom, pos, n, sep="\t")


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "reference":
        reference(*sys.argv[2:])
    elif len(sys.argv) == 3 and sys.argv[1] == "sites" and sys.argv[2] in {"0", "1"}:
        sites(sys.stdin, sys.argv[2])
    else:
        sys.exit("Use TNTdetector.sh to run the analysis.")
