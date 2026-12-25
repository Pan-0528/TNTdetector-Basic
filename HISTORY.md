# TNTdetector · Development archive / 开发历程

## [2022-08-24 · Paired-end prototype](https://github.com/Pan-0528/TNTdetector-Basic/tree/early-2022-08-24)

A single sample was processed at a time. The driver selected a capture or resequencing routine and used a fixed 20 threads.

一次处理一份双端测序样品，按数据类型选择探针捕获或重测序检测程序。比对与排序固定使用 20 个线程。

## [2022-08-25 · Configurable threads and Python 3](README.md)

The seventh argument set the thread count for alignment and sorting. Both detection routines were called with Python 3.

比对和排序的线程数从固定的 20 改为由第七个参数指定，两条检测路径均改用 Python 3。

---

For the runnable batch workflow / 可运行的批处理版本：[TNTdetector Basic](https://github.com/Pan-0528/TNTdetector-Basic/releases/tag/basic-2023-05-15).
