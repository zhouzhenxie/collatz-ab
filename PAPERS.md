# Collatz A/B 论文索引 · Manuscript index

在简化 Collatz 映射中，奇数取 $(3x+1)/2$，偶数取 $x/2$。用 O 和 E 表示每步输入的奇偶性，两个字块为 **A = OOOOEE** 和 **B = OOOOOEE**。九篇稿件都未解决同一正整数起点能否连续走完无穷多个 A/B 块的问题。

The shortcut Collatz map sends odd inputs to $(3x+1)/2$ and even inputs to $x/2$. The blocks **A = OOOOEE** and **B = OOOOOEE** record the parity of successive inputs. Whether a single positive integer can generate an infinite sequence of these blocks remains open in this collection.

九篇稿件均披露了生成式 AI 的使用，均未经独立人工同行评议。  
All nine manuscripts disclose the use of generative AI. None has undergone independent human peer review.

## 署名修订稿 · Revised manuscripts

P01 和 P08 的复算程序和使用说明分别见 [P01 附件](papers/P01/anc/README.txt)和 [P08 附件](papers/P08/anc/README.txt)。  
See the two supplements for the scope of the computational checks.

| 编号 · Files | 主要结果与条件 | Main result and scope |
| --- | --- | --- |
| **[P01](https://github.com/zhouzhenxie/sharp-additive-uniqueness-on-expanding-affine-paths-and-two-collatz-parity-blocks)**<br>[PDF](papers/P01/P01.pdf) · [TeX](papers/P01/main.tex) | **扩张仿射路径上的加法唯一性**<br>同一 A/B 路径上，足够高的边界值组成的 144 项和唯一确定其多重集，145 项可出现不同表示。允许重复取项。任意高度已证至六项，七项仍未定。 | **Sharp additive uniqueness on expanding affine paths and two Collatz parity blocks**<br>On one A/B path, a sum of 144 sufficiently large boundary values determines the multiset of summands. Collisions occur at 145. At arbitrary heights, uniqueness holds through six terms and remains open at seven. |
| **[P08](https://github.com/zhouzhenxie/linear-combinations-of-translations-on-collatz-block-paths)**<br>[PDF](papers/P08/P08.pdf) · [TeX](papers/P08/main.tex) | **平移和的稀疏约束与常值区间**<br>在长度 $L,\ldots,L+h$ 上，用整数系数消去起点和，使平移和恒为 $(0,1)$ 内的值。对两字母概率均为正的独立同分布随机词，记 $d$ 为满足条件的最小末项下标。当 $h\to\infty$ 且 $h=o(L^{2/3})$ 时，$d/h$ 依概率趋于 1。 | **Linear combinations of translations on Collatz block paths: Sparse constraints and the cost of constancy**<br>Integer coefficients cancel the starting states and keep the translation sum constant in $(0,1)$ over lengths $L,\ldots,L+h$. For i.i.d. letters with both probabilities positive, the least possible last index divided by $h$ converges to 1 in probability as $h\to\infty$ with $h=o(L^{2/3})$. |

## 合并草稿 · Consolidated drafts

| 编号 · Files | 主要结果与条件 | Main result and scope |
| --- | --- | --- |
| **[P02](https://github.com/zhouzhenxie/a-finite-search-for-the-longest-initial-runs-of-two-expanding-collatz-blocks)**<br>[PDF](papers/P02/P02.pdf) · [TeX](papers/P02/main.tex) | **有限范围内的最长初始段**<br>起点在 1 至 $10^{110}$ 之间时，穷举得到最长初始段为 67 块，恰有四个起点达到。仅复验这四个起点只能确认下界。 | **A finite search for the longest initial runs of two expanding Collatz blocks**<br>For positive starts up to $10^{110}$, the search reports a maximum of 67 blocks, attained by four starts. Checking the witnesses alone establishes only the lower bound. |
| **[P03](https://github.com/zhouzhenxie/branching-and-overlap-bounds-for-carry-arrays-of-two-collatz-blocks)**<br>[PDF](papers/P03/P03.pdf) · [TeX](papers/P03/main.tex) | **进位数组的分叉与重叠**<br>假设有一条固定的无限正整数路径。对任意固定的 $\delta>0$，在 $T$ 前开始且长度至少为 $\delta T$ 的标记区间，跨所有根计重的总长至多为 $(0.1322+o(1))T$。 | **Branching and overlap bounds for carry arrays of two Collatz blocks**<br>On a hypothetical fixed infinite positive path, marked intervals starting before $T$ with length at least $\delta T$ have total length at most $(0.1322+o(1))T$, counting multiplicity across all roots. The cutoff $\delta>0$ is fixed. |
| **[P04](https://github.com/zhouzhenxie/initial-heights-repeated-factors-and-switch-positions-on-two-collatz-blocks)**<br>[PDF](papers/P04/P04.pdf) · [TeX](papers/P04/main.tex) | **初值高度、重复词与切换位置**<br>用两个非空 A/B 词合法拼接，若较长词长为 $D\ge24$ 且总长至少为 $10D$ 块，则初值大于 $2^{5.4D}$。该界不适用于单字母切换。 | **Initial heights, repeated factors and switch positions on two Collatz blocks**<br>A legal concatenation of two nonempty words with longer length $D\ge24$ and total length at least $10D$ blocks requires a start above $2^{5.4D}$. The estimate does not cover switches between single letters. |
| **[P05](https://github.com/zhouzhenxie/repeated-digit-factors-and-dictionary-costs-in-several-bases)**<br>[PDF](papers/P05/P05.pdf) · [TeX](papers/P05/main.tex) | **多进制重复片段与字典成本**<br>给定 $r$ 个两两互素的进制，至少一种可保留同一整数的 $1-1/r^2-o(1)$ 比例的数字区间，使等长片段的两两汉明距离超过固定阈值。该比例最优，按所有长度合计，未给出有效起点。 | **Repeated digit factors and dictionary costs in several bases**<br>In at least one of $r$ fixed pairwise coprime bases, a sharp fraction $1-1/r^2-o(1)$ of all digit intervals can be retained with equal-length strings separated beyond a fixed Hamming radius. The count pools all lengths. No effective threshold is given. |
| **[P06](https://github.com/zhouzhenxie/visits-to-perfect-powers-on-collatz-paths-with-varying-exponents)**<br>[PDF](papers/P06/P06.pdf) · [TeX](papers/P06/main.tex) | **变指数完全幂与有理偏移**<br>从奇数 $y$ 开始，一般正 Collatz 轨道的前 $N$ 个奇数项中，不同完全幂的个数为 $O(W/\ln(2W))$，其中 $W=N+\ln y$。重复出现的同一数值只计一次。 | **Visits to perfect powers on Collatz paths with varying exponents**<br>Among the first $N$ odd terms of any positive Collatz trajectory with first odd term $y$, at most $O(W/\ln(2W))$ distinct values are perfect powers, where $W=N+\ln y$. A repeated value counts once. |
| **[P07](https://github.com/zhouzhenxie/multiplicative-rank-and-height-on-collatz-trajectories)**<br>[PDF](papers/P07/P07.pdf) · [TeX](papers/P07/main.tex) | **乘法秩与轨道高度**<br>从奇数状态中除尽指定有限素数集（含 2 和 3）中的素因子后，若所得值同属一个乘法群陪集，令 $r$ 为群的秩加所删素数个数。周期峰值 $Y$ 满足 $\ln Y\le(\sqrt{2\ln 3}+o(1))r\sqrt{\ln r}$。有限轨道需要峰值前有足够多步。 | **Multiplicative rank and height on Collatz trajectories**<br>Suppose the odd states lie in one multiplicative coset after removing all factors from a finite set of primes containing 2 and 3. Let $r$ be the group rank plus the number of removed primes. The cycle maximum $Y$ satisfies $\ln Y\le(\sqrt{2\ln 3}+o(1))r\sqrt{\ln r}$. Finite trajectories require enough steps before the peak. |
| **[P09](https://github.com/zhouzhenxie/constant-translation-sums-for-two-collatz-blocks)**<br>[PDF](papers/P09/P09.pdf) · [TeX](papers/P09/main.tex) | **常值平移和、周期延拓与 Hankel 非奇异阶**<br>整数系数向量的首末非零下标为 0 和 $D\ge1$。若平移和在连续 $h+1$ 个长度上恒定，且 $h+D\ge(D+1)(D+2)/2$，则相应有限词可周期延拓。延拓只保证符号周期性。 | **Constant translation sums for two Collatz blocks. Periodic extensions and gaps between nonsingular Hankel orders**<br>For integer coefficients with first and last nonzero indices 0 and $D\ge1$, constancy over $h+1$ consecutive lengths forces a periodic extension when $h+D\ge(D+1)(D+2)/2$. This extends the symbolic word only. |

## 旧稿对应关系 · Earlier manuscripts

原七个选题沿用 P01–P07 编号。下表列出另 13 份工作稿中哪些内容进入了本合集。  
The seven original topics retain their numbers P01–P07. The table traces material from the 13 additional working papers.

| 工作稿 · Earlier IDs | 去向 · Where to read |
| --- | --- |
| C2 | P03 · 返回词与移动目标 / Return words and moving targets |
| A3 | P04 · 切换位置 / Switch positions |
| B1, D1, F1 | P08 · 构造、下标界与素因子估计 / Constructions, index bounds and prime-factor estimates |
| B2 | P08 · 覆盖估计 / Covering estimates · P09 · 周期延拓 / Periodic extensions |
| A4, F2 | P09 · 递推与 Hankel 非奇异阶 / Recurrences and nonsingular Hankel orders |
| A1, A2, C1, D2, E1 | 未收入九篇合稿 / Outside this collection |
