# E1 · Digit changes and prescribed words

[全部工作稿](../README.md) · [数字计数修订稿，22 页](E1-digits.pdf) · [TeX 入口](src/digitmass_paper.tex)

## 更正与先行工作

本稿取代第 28 阶段的数字计数稿。Cinna Davis 的[倒数估计式 (1)–(3)](https://itsdavis.com/solved-conjectures/results/erdos-1146-expansion/reciprocals/)已控制乘法独立底数下整串数字中相邻变化次数加一的倒数和。应用柯西不等式即可得到总变化次数的近二次指数。因此撤回早期稿对此指数的新颖性判断。Davis 的[总述](https://itsdavis.com/solved-conjectures/results/erdos-1146-expansion/)还讨论低位窗口，具体对照见[正文说明](src/davis.tex)。

The near-quadratic exponent for the aggregate over whole numerals follows from Davis's reciprocal estimate. Priority for the refinements below remains unresolved.

## 条件与范围

- 第 8 节估计指数方框中的格点数，要求中心对应的值与整数保持正距离。
- 第 9 节允许有界行扰动和有界指数间隔，保留行值至少为 $B^{2L}$ 的条件。指定词的出现次数按所有行合计，未给出逐行频率律。
- 第 10 节沿用 Davis 的倒数方法，在以高位为锚点且乘子为任意正实数的窗口中，估计每行通过的剩余检验次数加一的倒数之和。[定理 10.1](src/leading.tex)并未给出每个指定词的逐行估计。

[三个检查脚本](checks/)只覆盖前置部分的有限计算。第 10 节的子空间定理应用、例外尺度和嵌套区间论证不在脚本的验证范围内。
