# Collatz A/B · Two expanding parity blocks

[**Nine manuscripts · 九篇合订本**](Collatz-AB-nine-papers.pdf)　[中英论文索引 · Paper index](PAPERS.md)　[复算 · Reproduction](docs/VERIFICATION.md)　[更正 · Corrections](docs/VERSIONS.md)

**Open question.** Can one positive integer generate infinitely many consecutive blocks chosen from A and B? The papers give partial results. They do not resolve this question or the Collatz conjecture.

**研究问题仍开放。** 是否存在一个正整数起点，能连续走完无穷多个 A 或 B 块？任意给定的有限块串都能找到合法起点，困难在于让同一个整数对所有前缀都有效。

For the shortcut Collatz map, record the parity of the input before each step. Write O for an odd input, which maps to $(3x+1)/2$, and E for an even input, which maps to $x/2$. A block is legal only if every input has the indicated parity. The last output may be even.

| Block | Inputs | Legal starts | Output |
| --- | --- | --- | --- |
| A | OOOOEE | $x\equiv15\pmod{64}$ | $(81x+65)/64$ |
| B | OOOOOEE | $x\equiv95\pmod{128}$ | $(243x+211)/128$ |

For example, $15\to23\to35\to53\to80\to40\to20$ completes A. The next input is even, so this start produces exactly one block.

## Individual repositories · 单篇论文与代码

Each title links to a separate repository containing the manuscript, its TeX source, the verification code, checksums and instructions. The PDF links open the copies in this collection.

点击英文题名进入单篇独立仓库，下载配套源码、程序与复算材料。右栏提供总仓库中的 PDF 和源文件。

| ID | Paper and code · 论文与代码 | This collection · 本合集 |
| --- | --- | --- |
| P01 | [Sharp additive uniqueness on expanding affine paths and two Collatz parity blocks](https://github.com/zhouzhenxie/sharp-additive-uniqueness-on-expanding-affine-paths-and-two-collatz-parity-blocks) | [PDF](papers/P01/P01.pdf) · [TeX](papers/P01/main.tex) |
| P02 | [A finite search for the longest initial runs of two expanding Collatz blocks](https://github.com/zhouzhenxie/a-finite-search-for-the-longest-initial-runs-of-two-expanding-collatz-blocks) | [PDF](papers/P02/P02.pdf) · [TeX](papers/P02/main.tex) |
| P03 | [Branching and overlap bounds for carry arrays of two Collatz blocks](https://github.com/zhouzhenxie/branching-and-overlap-bounds-for-carry-arrays-of-two-collatz-blocks) | [PDF](papers/P03/P03.pdf) · [TeX](papers/P03/main.tex) |
| P04 | [Initial heights, repeated factors and switch positions on two Collatz blocks](https://github.com/zhouzhenxie/initial-heights-repeated-factors-and-switch-positions-on-two-collatz-blocks) | [PDF](papers/P04/P04.pdf) · [TeX](papers/P04/main.tex) |
| P05 | [Repeated digit factors and dictionary costs in several bases](https://github.com/zhouzhenxie/repeated-digit-factors-and-dictionary-costs-in-several-bases) | [PDF](papers/P05/P05.pdf) · [TeX](papers/P05/main.tex) |
| P06 | [Visits to perfect powers on Collatz paths with varying exponents](https://github.com/zhouzhenxie/visits-to-perfect-powers-on-collatz-paths-with-varying-exponents) | [PDF](papers/P06/P06.pdf) · [TeX](papers/P06/main.tex) |
| P07 | [Multiplicative rank and height on Collatz trajectories](https://github.com/zhouzhenxie/multiplicative-rank-and-height-on-collatz-trajectories) | [PDF](papers/P07/P07.pdf) · [TeX](papers/P07/main.tex) |
| P08 | [Linear combinations of translations on Collatz block paths: Sparse constraints and the cost of constancy](https://github.com/zhouzhenxie/linear-combinations-of-translations-on-collatz-block-paths) | [PDF](papers/P08/P08.pdf) · [TeX](papers/P08/main.tex) |
| P09 | [Constant translation sums for two Collatz blocks. Periodic extensions and gaps between nonsingular Hankel orders](https://github.com/zhouzhenxie/constant-translation-sums-for-two-collatz-blocks) | [PDF](papers/P09/P09.pdf) · [TeX](papers/P09/main.tex) |

每篇稿件的 PDF、TeX 入口和复算程序放在同一个编号目录中。合订本含一页可点击目录和 201 页原文。P01 和 P08 为署名修订稿，其余七篇保留合稿时的草稿标记。各篇均说明了生成式 AI 的使用，尚未经过独立人工同行评议。

P01 and P08 are revised manuscripts by Zhouzhen Xie. The other seven are drafts. All nine disclose the use of generative AI. The mathematical arguments and the priority of the results still require independent human review.

## Checks and scope · 验证范围

Run from the repository root with Python 3.12 and assertions enabled.

```sh
sha256sum -c SHA256SUMS --quiet
python3 -B verify_archives.py
python3 -B verify.py --tests-only
```

The short run checks finite examples and archived records. For P02 it replays 660 records representing 655 distinct starts. Verifying the four 67-block witnesses establishes a lower bound. The upper bound requires completeness of the searches. See [verification instructions](docs/VERIFICATION.md) for the longer checks, dependencies and logs.

## Earlier work · 历史版本

- [13 working papers · 13 份在研稿](working-papers/README.md) cover phases 29–30. [The crosswalk](PAPERS.md) shows which parts entered the nine manuscripts.
- [Historical papers, code and certificates · 历史文稿与计算证书](history/README.md) cover earlier phases. Many documents overlap or have been superseded. See [version notes](docs/VERSIONS.md) before citing them.

When citing a result, include the paper number, title, theorem or section and Git commit. This collection is a research archive. No repository-wide reuse license has been selected.
