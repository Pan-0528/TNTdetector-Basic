# TNTdetector Basic

**Candidate Tnt1 insertion sites from paired-end sequencing.** Use one sample or a directory of pairs. The two modes are targeted capture (`0`) and whole-genome resequencing (`1`).

[中文说明](README.zh-CN.md) · [Development milestones](HISTORY.md)

This is a detection-only reconstruction of the early workflow through the May 2023 batch interface. The historical tags preserve selected source excerpts, not original release dates. The runnable code is on `main`. The source tree includes no biological datasets.

## Development timeline · 开发历程

| Stage | What changed | Download |
|---|---|---|
| [2022-08-24](https://github.com/Pan-0528/TNTdetector-Basic/releases/tag/early-2022-08-24) | Paired-end prototype · 单样品双模式原型 | [Excerpts / 节选](https://github.com/Pan-0528/TNTdetector-Basic/releases/download/early-2022-08-24/TNTdetector-early-2022-08-24.zip) |
| [2022-08-25](https://github.com/Pan-0528/TNTdetector-Basic/releases/tag/early-2022-08-25) | Configurable threads and Python 3 · 可调线程与 Python 3 | [Excerpts / 节选](https://github.com/Pan-0528/TNTdetector-Basic/releases/download/early-2022-08-25/TNTdetector-early-2022-08-25.zip) |
| [2022-09-28](https://github.com/Pan-0528/TNTdetector-Basic/releases/tag/early-2022-09-28) | Dedicated site detector · 独立位点检测入口 | [Excerpts / 节选](https://github.com/Pan-0528/TNTdetector-Basic/releases/download/early-2022-09-28/TNTdetector-early-2022-09-28.zip) |
| [2023-05-15](https://github.com/Pan-0528/TNTdetector-Basic/releases/tag/basic-2023-05-15) | Single-sample and batch detection · 单样品与批量检测 | **[Run Basic / 可运行版](https://github.com/Pan-0528/TNTdetector-Basic/releases/download/basic-2023-05-15/TNTdetector-Basic.zip)** |

The dates identify archived milestones. The three 2022 entries are non-runnable excerpts. For analysis, use **Basic**.  
日期表示开发阶段。前三项仅展示历史代码节选，实际分析请下载基础版。

## Run a check

Use Bash, Python 3.10+ (standard library), BWA and SAMtools with `sort -n` support. Keep the software separate from sample files. From the software directory:

```bash
python3 tests/check.py
```

This test generates a mock host, an artificial element and two sets of paired reads in a temporary directory. Both modes should find one candidate near sim:4200 and none in the negative fixture. It also checks rejection of incomplete pairs and reuse of result paths. This is an installation test, not a measure of biological accuracy.

## Single sample

```bash
bash TNTdetector.sh host.fa.gz element.gb reads/A_1.fq.gz reads/A_2.fq.gz 0 18 A_sites.tsv
```

Arguments: host FASTA (plain or gzip), a single uncompressed GenBank record with ORIGIN, mate 1, mate 2, mode, threads, and a **new** result file in an existing directory. Use distinct contig names; `Exogenous` is reserved for the element. Sequence alphabet: A/C/G/T/N. Use paired FASTQ with consistent pair names.

## Batch

```bash
bash RunAll.sh host.fa.gz element.gb reads 1 18 calls
```

Arguments: host, element, input directory, mode, threads, **new** result directory. Supply matched `*_1.fq.gz` and `*_2.fq.gz` files or the analogous `.fastq.gz` pairs at the top level. Use one prefix per sample. Other names are not scanned. Check the reported number of pairs against the expected list. Process each assay type separately.

The driver runs samples sequentially. Each sample uses temporary space beside its result for the joint index and name-sorted alignments. Allow enough disk for the full alignment. Reduce the thread count if memory is limited. A failure stops the batch. Retry the unfinished inputs in a fresh directory.

## Reading a table

| Field | Meaning |
|---|---|
| `#chr` | Reference contig |
| `pos` | Approximate 1-based host coordinate of the first observation seeding the cluster |
| `support` | Count of contributing clipped host alignment records, not a count of independent molecules |

The early filter looks for a read name with more than two alignment records and an element alignment whose mate field differs from `=`. The program collects clipped host alignments in that group. It derives a candidate from the start or end of the host alignment. It assigns an observation to the first existing anchor in the historical search interval from position −500 through position +499, or starts a new cluster. Nearby insertions can merge; pair-only evidence may be missed.

The targeted mode requires host MAPQ ≥30 and ≥5 contributing alignments. Resequencing follows the September 2022 screen without a host MAPQ cutoff and reports clusters with ≥1 observation. Single-record calls are exploratory. A table with only the header means no candidate passed these filters. Confirm candidate sites independently.

## Scope of the reconstruction

The Basic edition reads the entire GenBank sequence, uses reference-consuming CIGAR operations for 1-based end positions, and groups records by query name with SAMtools. It uses fixed screening minima instead of a cohort-derived threshold, so one-site and empty samples are valid. The batch interface uses a dedicated result directory and an explicit site-only driver. Historical calls may differ. See [the chronological notes](HISTORY.md) for the distinction between source excerpts and the runnable edition.
