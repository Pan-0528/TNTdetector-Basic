# 2022-09-28 · Dedicated site detector

> **Historical excerpts only · 历史代码节选，不可直接运行**  
> For analysis / 实际分析请使用 [TNTdetector Basic](https://github.com/Pan-0528/TNTdetector-Basic/releases/tag/basic-2023-05-15).

A dedicated driver gave each sample its own filename prefix. In the resequencing excerpt, the MAPQ < 30 exclusion was commented out.

**独立位点检测入口**　位点检测有了独立入口，文件加上样品前缀。重测序代码节选中，原先排除 MAPQ 低于 30 的判断已被注释掉。

The date identifies the development stage, not the publication date. The excerpts omit unrelated steps and use a placeholder for an external dependency. Read each block as selected lines, not a complete program.

日期表示开发阶段。以下为保留的比对、筛选和计数代码片段，省略了无关步骤，外部依赖路径使用占位符。

## Selected code · 代码节选

### TNTdetector.sh

```bash
# Historical excerpt, for comparison only. Not a complete program.
# index
bwa index -a is ${8}.ref.fa
bwa mem -t $7 ${8}.ref.fa $3 $4 | samtools sort -@ $7 -o ${8}.align.sorted.bam
samtools index ${8}.align.sorted.bam

# find useful reads.
samtools view ${8}.align.sorted.bam Exogenous > ${8}.Exogenous.sam
awk '{if ($7!="=") print $0}' ${8}.Exogenous.sam > ${8}.posible.sam
awk '{print $1}' ${8}.posible.sam | sort | uniq > ${8}.posible.id
java -jar <external-JAR> FilterSamReads \
       I=${8}.align.sorted.bam \
       O=${8}.posible.bam \
       READ_LIST_FILE=${8}.posible.id \
       FILTER=includeReadList
samtools view ${8}.posible.bam > ${8}.posible.sam
awk '{print $1}' ${8}.posible.sam | sort | uniq -c | awk '{if ($1 > 2) print $2}' > ${8}.useful.id
java -jar <external-JAR> FilterSamReads \
       I=${8}.posible.bam \
       O=${8}.useful.bam \
       READ_LIST_FILE=${8}.useful.id \
       FILTER=includeReadList
samtools sort -n -o ${8}.useful.sorted.bam -T sorting -@ $7 ${8}.useful.bam
samtools view ${8}.useful.sorted.bam > ${8}.useful.sam
awk '{if ($6~/H/ || $6~/S/) print $0}' ${8}.useful.sam  > t.sam
awk '{if ($3 != "Exogenous") print $0}' t.sam > ${8}.useful.thin.sam

python3 scripts/sites.NGS.py $8
python3 scripts/sites.py $8
```

### sites.py

```python
# Historical excerpt, for comparison only. Not a complete program.
mylist = []
while True:
    line = inputfile.readline()
    if not line:
        break
    t = line.split("\t")
    pos = t[3]
    flag = int(t[1])
    if flag%2!=1:
        continue
    MAPQ = t[4]
    if int(MAPQ) < 30:
        continue
    if re.match(r'^[0-9]*.H',t[5]) or re.match(r'^[0-9]*.S',t[5]):
        mylist.append(t[2]+"\t"+pos+"\n")
    else:
        num = re.findall("\d+\.?\d*", t[5])
        num = list(map(int,num))
        dpos = sum(num)-num[-1]
        bflag = bin(flag)
        if flag > 15:
            if bflag[-5] == "1":
                pos = str(int(t[3])+dpos)
            else:
                pos = str(int(t[3])+dpos)
        mylist.append(t[2]+"\t"+pos+"\n")

count={}
for item in mylist:
    itm = item.replace("\n","")
    itm = itm.split("\t")
    CHR = itm[0]
    POS = int(itm[1])
    n=0
    for i in range(POS-500,POS+500):
        if CHR+"\t"+str(i)+"\n" in count:
            n=1
            break
    if n==0:
        count[item]=1
    else:
        count[CHR+"\t"+str(i)+"\n"] += 1
```

### sites.NGS.py

```python
# Historical excerpt, for comparison only. Not a complete program.
mylist = []
while True:
    line = inputfile.readline()
    if not line:
        break
    t = line.split("\t")
    pos = t[3]
    flag = int(t[1])
    if flag%2!=1:
        continue
    MAPQ = t[4]
    #if int(MAPQ) < 30:
    #    continue
    if re.match(r'^[0-9]*.H',t[5]) or re.match(r'^[0-9]*.S',t[5]):
        mylist.append(t[2]+"\t"+pos+"\n")
    else:
        num = re.findall("\d+\.?\d*", t[5])
        num = list(map(int,num))
        dpos = sum(num)-num[-1]
        bflag = bin(flag)
        if flag > 15:
            if bflag[-5] == "1":
                pos = str(int(t[3])+dpos)
            else:
                pos = str(int(t[3])+dpos)
        mylist.append(t[2]+"\t"+pos+"\n")

count={}
for item in mylist:
    itm = item.replace("\n","")
    itm = itm.split("\t")
    CHR = itm[0]
    POS = int(itm[1])
    n=0
    for i in range(POS-500,POS+500):
        if CHR+"\t"+str(i)+"\n" in count:
            n=1
            break
    if n==0:
        count[item]=1
    else:
        count[CHR+"\t"+str(i)+"\n"] += 1
```
