# TNTdetector Basic · Development milestones

This Git history is a curated reconstruction. Dates refer to archived files. The early tags contain selected historical lines for comparison only. Use the Basic tag on main for the runnable package.

日期为留存文件的时间线索，不代表原始发布或提交日期。前三个标签仅为早期代码节选。可运行版本见主分支。

## early-2022-08-24 · Paired-end prototype

An early single-sample driver selected one of two site routines. The original thread count was 20. / 单样品原型，按数据类型选择检测入口，固定 20 线程。

Selected historical lines from `TDNA/tdna.sh`, not an executable block:

```bash
bwa mem -t 20 ref.fa $3 $4 | samtools sort -@ 20 -o align.sorted.bam
python scripts/sites.NGS.py
python scripts/sites.py
```

## early-2022-08-25 · Configurable threads

A seventh argument set the thread count and the driver used Python 3 for site detection. / 线程数可由用户指定，位点检测改用 Python 3。

Selected historical lines from `tdna.sh`, not an executable block:

```bash
bwa mem -t $7 ref.fa $3 $4 | samtools sort -@ $7 -o align.sorted.bam
python3 scripts/sites.NGS.py
python3 scripts/sites.py
```

## early-2022-09-28 · Separate site-only entry point

The dedicated site driver used per-sample prefixes. Its resequencing routine did not impose the earlier host MAPQ threshold. / 独立检测入口使用样品前缀，重测序筛查放宽了宿主比对质量门槛。

Selected historical lines from `TNTdetector.sh`, not an executable block:

```bash
bwa mem -t $7 ${8}.ref.fa $3 $4 | samtools sort -@ $7 -o ${8}.align.sorted.bam
python3 scripts/sites.NGS.py $8
python3 scripts/sites.py $8
```

## basic-2023-05-15 · Site-only batch workflow

Batch discovery paired samples in a directory. The runnable Basic edition adapts that interface for site detection only. / 批处理阶段。Basic 单独连接位点检测入口。

Selected historical lines from `RunAll.sh`, not an executable block:

```bash
reference=$1
tdna=$2
inputPath=$3
Suffix=".fq.gz"
gff3=$4
NGS=$5
threads=$6

for name in $inputPath"/"*"1"$Suffix 
do
sampleName="${name/$Suffix/}"
sampleName=${sampleName%?}
sampleNameWithoutPath="${sampleName/$inputPath}"
```
