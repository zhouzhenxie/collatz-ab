# Collatz A/B · Two expanding parity blocks

[**Nine manuscripts · 九篇合订本**](Collatz-AB-nine-papers.pdf)　[中英论文索引 · Paper index](PAPERS.md)　[更正 · Corrections](docs/VERSIONS.md)

**Open question.** Can one positive integer generate infinitely many consecutive blocks chosen from A and B? The papers give partial results. They do not resolve this question or the Collatz conjecture.

**研究问题仍开放。** 是否存在一个正整数起点，能连续走完无穷多个 A 或 B 块？任意给定的有限块串都能找到合法起点，困难在于让同一个整数对所有前缀都有效。

For the shortcut Collatz map, record the parity of the input before each step. Write O for an odd input, which maps to $(3x+1)/2$, and E for an even input, which maps to $x/2$. A block is legal only if every input has the indicated parity. The last output may be even.

| Block | Inputs | Legal starts | Output |
| --- | --- | --- | --- |
| A | OOOOEE | $x\equiv15\pmod{64}$ | $(81x+65)/64$ |
| B | OOOOOEE | $x\equiv95\pmod{128}$ | $(243x+211)/128$ |

For example, $15\to23\to35\to53\to80\to40\to20$ completes A. The next input is even, so this start produces exactly one block.

## Manuscripts and code · 论文与代码

The title opens the independent repository. Each includes a PDF, the TeX sources, a verification program, supporting data and a checksum list. P01 and P08 are revised manuscripts by Zhouzhen Xie. The other seven are drafts. All nine disclose AI assistance and await independent human peer review.

点击英文题名进入对应的独立仓库，内含原稿、TeX、核验程序、配套数据和校验清单。九篇论文均披露了生成式 AI 的使用，尚未经过独立人工同行评议。

| 编号 | Paper and code · 论文与代码 | PDF |
| --- | --- | --- |
| P01 | [Sharp additive uniqueness on expanding affine paths and two Collatz parity blocks](https://github.com/zhouzhenxie/sharp-additive-uniqueness-on-expanding-affine-paths-and-two-collatz-parity-blocks) | [PDF](https://github.com/zhouzhenxie/sharp-additive-uniqueness-on-expanding-affine-paths-and-two-collatz-parity-blocks/blob/main/P01.pdf) |
| P02 | [A finite search for the longest initial runs of two expanding Collatz blocks](https://github.com/zhouzhenxie/a-finite-search-for-the-longest-initial-runs-of-two-expanding-collatz-blocks) | [PDF](https://github.com/zhouzhenxie/a-finite-search-for-the-longest-initial-runs-of-two-expanding-collatz-blocks/blob/main/P02.pdf) |
| P03 | [Branching and overlap bounds for carry arrays of two Collatz blocks](https://github.com/zhouzhenxie/branching-and-overlap-bounds-for-carry-arrays-of-two-collatz-blocks) | [PDF](https://github.com/zhouzhenxie/branching-and-overlap-bounds-for-carry-arrays-of-two-collatz-blocks/blob/main/P03.pdf) |
| P04 | [Initial heights, repeated factors and switch positions on two Collatz blocks](https://github.com/zhouzhenxie/initial-heights-repeated-factors-and-switch-positions-on-two-collatz-blocks) | [PDF](https://github.com/zhouzhenxie/initial-heights-repeated-factors-and-switch-positions-on-two-collatz-blocks/blob/main/P04.pdf) |
| P05 | [Repeated digit factors and dictionary costs in several bases](https://github.com/zhouzhenxie/repeated-digit-factors-and-dictionary-costs-in-several-bases) | [PDF](https://github.com/zhouzhenxie/repeated-digit-factors-and-dictionary-costs-in-several-bases/blob/main/P05.pdf) |
| P06 | [Visits to perfect powers on Collatz paths with varying exponents](https://github.com/zhouzhenxie/visits-to-perfect-powers-on-collatz-paths-with-varying-exponents) | [PDF](https://github.com/zhouzhenxie/visits-to-perfect-powers-on-collatz-paths-with-varying-exponents/blob/main/P06.pdf) |
| P07 | [Multiplicative rank and height on Collatz trajectories](https://github.com/zhouzhenxie/multiplicative-rank-and-height-on-collatz-trajectories) | [PDF](https://github.com/zhouzhenxie/multiplicative-rank-and-height-on-collatz-trajectories/blob/main/P07.pdf) |
| P08 | [Linear combinations of translations on Collatz block paths: Sparse constraints and the cost of constancy](https://github.com/zhouzhenxie/linear-combinations-of-translations-on-collatz-block-paths) | [PDF](https://github.com/zhouzhenxie/linear-combinations-of-translations-on-collatz-block-paths/blob/main/P08.pdf) |
| P09 | [Constant translation sums for two Collatz blocks. Periodic extensions and gaps between nonsingular Hankel orders](https://github.com/zhouzhenxie/constant-translation-sums-for-two-collatz-blocks) | [PDF](https://github.com/zhouzhenxie/constant-translation-sums-for-two-collatz-blocks/blob/main/P09.pdf) |

## Reproduction · 复算

After downloading one paper repository, run these commands from its root with Python 3.12 and assertions enabled.

```sh
sha256sum -c SHA256SUMS --quiet
python3 -B verify_paper.py
```

This runs bounded checks. Full searches are documented separately where needed. In particular, P02 replays recorded hits without repeating either exhaustive search.
