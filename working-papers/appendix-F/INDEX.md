# F · Translation sums and gaps between Hankel orders

[全部工作稿](../README.md)

## F1 · 同一组系数可同时消去哪些增量

[英文稿，14 页](F1-synchronization.pdf) · [TeX 入口](src/synchronization.tex) · [稀疏构造](src/sparse.tex)

定理 2.1 对充分长的有限合法路径也适用。在文中的起点、最短长度与路径长度条件下，任选 $q$ 个长度，都能用同一个整数向量同时消去对应增量。其非零项最多为 $q+3$ 个，各处的平移和都严格介于 0 与 1 之间，但不同长度上的值可以不同。

命题 3.5 在固定窗口宽度下给出正上自然密度结论，未得到正下密度或有界间距。定理 5.3 研究比例宽度窗口需要的最大下标，上界用到 [B1 第 5 节](../appendix-B/B1-targets.pdf)。

## F2 · 相邻 Hankel 非奇异阶之间的零区间

[英文稿，5 页](F2-Hankel.pdf) · [TeX 入口](src/orders.tex) · [零区间定理](src/zero.tex)

第 2 节纳入 [A4](../appendix-A/hankel/hankel_orders.pdf) 的前置分析。定理 2.2 假定沿某列相邻非奇异阶 $n<m$ 的间距至少为 $\delta n$，并对前 $3n$ 项的 B 计数施加次线性偏差条件。由此可构造整数向量，使边界和为零，且平移和在 $0\le k<m$ 时全为零，在 $k=m$ 时非零。这两项假设并未在任意路径上得到保证。

[五个检查脚本](checks/)验证稀疏构造的有限样本、常数及矩阵恒等式。编译两份入口文件时生成的文件名分别为 `synchronization.pdf` 和 `orders.pdf`。
