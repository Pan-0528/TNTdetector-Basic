# 2022-08-25 · Configurable threads and Python 3

> **Historical excerpts only · 历史代码节选，不可直接运行**  
> For analysis / 实际分析请使用 [TNTdetector Basic](https://github.com/Pan-0528/TNTdetector-Basic/releases/tag/basic-2023-05-15).

The seventh argument set the thread count for alignment and sorting. Both detection routines were called with Python 3.

**可调线程与 Python 3**　比对和排序的线程数从固定的 20 改为由第七个参数指定，两条检测路径均改用 Python 3。

The date identifies the development stage, not the publication date. The excerpts omit unrelated steps and use a placeholder for an external dependency. Read each block as selected lines, not a complete program.

日期表示开发阶段。以下为保留的比对、筛选和计数代码片段，省略了无关步骤，外部依赖路径使用占位符。

## Selected code · 代码节选

### tdna.sh

```bash
# Historical excerpt, for comparison only. Not a complete program.
# index
bwa index -a is ref.fa
bwa mem -t $7 ref.fa $3 $4 | samtools sort -@ $7 -o align.sorted.bam
samtools index align.sorted.bam

# find useful reads.
samtools view align.sorted.bam Exogenous > Exogenous.sam
awk '{if ($7!="=") print $0}' Exogenous.sam > posible.sam
awk '{print $1}' posible.sam | sort | uniq > posible.id
java -jar <external-JAR> FilterSamReads \
       I=align.sorted.bam \
       O=posible.bam \
       READ_LIST_FILE=posible.id \
       FILTER=includeReadList
samtools view posible.bam > posible.sam
awk '{print $1}' posible.sam | sort | uniq -c | awk '{if ($1 > 2) print $2}' > useful.id
java -jar <external-JAR> FilterSamReads \
       I=posible.bam \
       O=useful.bam \
       READ_LIST_FILE=useful.id \
       FILTER=includeReadList
samtools sort -n -o useful.sorted.bam -T sorting -@ $7 useful.bam
samtools view useful.sorted.bam > useful.sam
awk '{if ($6~/H/ || $6~/S/) print $0}' useful.sam  > t.sam
awk '{if ($3 != "Exogenous") print $0}' t.sam > useful.thin.sam

python3 scripts/sites.NGS.py
python3 scripts/sites.py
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
