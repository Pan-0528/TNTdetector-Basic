"""Small synthetic installation test. Does not use laboratory files."""
import gzip
from pathlib import Path
import random
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def run(work, mode, name, ok=True):
    args = ["bash", str(ROOT / "RunAll.sh"), "host.fa.gz", "element.gb", "test reads",
            str(mode), "18", name]
    p = subprocess.run(args, cwd=work, capture_output=True, text=True)
    if (p.returncode == 0) != ok:
        raise RuntimeError(p.stdout + p.stderr)


def check():
    rand = random.Random(34091)
    host = "".join(rand.choices("ACGT", k=12000))
    ins = "".join(rand.choices("ACGT", k=1400))
    cut = 4200
    with tempfile.TemporaryDirectory(prefix="basic test ") as tmp:
        work = Path(tmp)
        reads = work / "test reads"
        reads.mkdir()
        with gzip.open(work / "host.fa.gz", "wt") as f:
            f.write(">sim\n" + host)
        with (work / "element.gb").open("w") as f:
            f.write("LOCUS       mock 1400 bp DNA\nORIGIN\n")
            for i in range(0, len(ins), 60):
                chunk = ins[i:i+60].lower()
                f.write(f"{i+1} " + " ".join(chunk[j:j+10] for j in range(0, len(chunk), 10)) + "\n")
            f.write("//\n")
        for sample, seq, ext in [("positive", host[:cut] + ins + host[cut:], "fq"),
                                 ("negative", host, "fastq")]:
            for mate in [1, 2]:
                with gzip.open(reads / f"{sample}_{mate}.{ext}.gz", "wt") as f:
                    for i in range(12):
                        left = cut - 285 + i
                        fragment = seq[left:left+355]
                        read = fragment[:150] if mate == 1 else fragment[-150:].translate(
                            str.maketrans("ACGT", "TGCA"))[::-1]
                        f.write(f"@pair{i}\n{read}\n+\n{'I'*len(read)}\n")
        for mode in [0, 1]:
            folder = work / f"mode{mode}"
            run(work, mode, folder.name)
            if sorted(p.name for p in folder.iterdir()) != ["negative_sites.tsv", "positive_sites.tsv"]:
                raise RuntimeError("Unexpected set of result files")
            head = "#chr\tpos\tsupport"
            if (folder / "negative_sites.tsv").read_text().splitlines() != [head]:
                raise RuntimeError("Unexpected call in the negative control")
            lines = (folder / "positive_sites.tsv").read_text().splitlines()
            if len(lines) != 2 or lines[0] != head:
                raise RuntimeError(f"Expected one positive call: {lines}")
            chrom, pos, support = lines[1].split("\t")
            if chrom != "sim" or abs(int(pos)-cut) > 3 or int(support) < 5:
                raise RuntimeError(f"Unexpected site: {lines}")
            run(work, mode, folder.name, ok=False)
            print(f"PASS mode {mode}: {chrom}:{pos} support={support}; negative=0; overwrite blocked")
        (reads / "missing_1.fq.gz").write_bytes(b"test")
        run(work, 0, "incomplete", ok=False)
        if (work / "incomplete").exists():
            raise RuntimeError("Incomplete pair reached analysis")
        print("PASS incomplete input rejected")


if __name__ == "__main__":
    check()
