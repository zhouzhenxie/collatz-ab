# Versions and corrections · 版本与勘误

[Paper index](../PAPERS.md) · [Historical index](../history/README.md) · [Verification](VERIFICATION.md)

## Which version to read

- **P01 and P08.** Use the signed [P01](../papers/P01/P01.pdf) and [P08](../papers/P08/P08.pdf). The [earlier P01](../history/first-consolidation/P01/P01.pdf) and [earlier P08](../history/first-consolidation/P08/P08.pdf) are retained for version comparisons. The seven other consolidated manuscripts retain their original draft labels. The table of contents in the combined volume uses physical page numbers. Within each paper, the printed numbering starts again.
- **P04 and P08.** The reference to Lemma 5.1 in [P04](../papers/P04/copycost.tex) points to the earlier P08. The copy case now appears in [P08, Lemma 6.1](../papers/P08/copycost.tex), alongside a rational endpoint condition. The revised argument credits related work in [Weaver, Sections 5–8](https://rstation.ai/problems/collatz/papers/173). The two arguments overlap.
- **P03.** For the progression estimate used in one conditional corollary see [bandsteps](../history/collatz-switching-bandsteps.pdf), Corollary 7.3. Other earlier arguments are in [divisors](../history/collatz-switching-divisors.pdf), [relations](../history/collatz-switching-relations.pdf) and [spines](../history/collatz-switching-spines.pdf).
- **Interval counts.** Replace the original intervals note with [revision 2](../history/collatz-switching-intervals-r2.pdf). The [erratum](../history/collatz-switching-intervals-r2-erratum.md) corrects the dimension factor in Lemma 2.1 to $10^6\cdot2^{2d}$ and explains the effects on subsequent estimates. See the [revised source](../history/collatz-switching-intervals-r2-source.zip).
- **Digit changes.** The phase 28 digit-counting manuscript was superseded by [E1](../working-papers/appendix-E/E1-digits.pdf). The near-quadratic exponent for the total count already follows from [Davis's reciprocal bound](https://itsdavis.com/solved-conjectures/results/erdos-1146-expansion/reciprocals/). [Appendix E](../working-papers/appendix-E/INDEX.md) retracts the earlier novelty assessment. Priority for the remaining refinements is unresolved. The phase 28 eighth topic and the current P08 are different works.
- **Earlier manuscripts.** Several drafts share arguments and include repeated lemmas for readability. The historical index lists them by phase.

## 中文速查

1. P01 和 P08 请用 `papers/` 下的署名修订版。P04 引用旧 P08 引理 5.1 的地方，现对应新版引理 6.1 中的重复片段情形。两稿的相关证明有重合。
2. 旧区间计数稿引理 2.1 的维数因子有误。请连同上面的第二版和勘误阅读。
3. 第 28 阶段“第八选题”是数字计数。现合集 P08 研究平移和。数字计数以在研稿 E1 为准，其中近二次指数可由 Davis 的先行工作推出，其他细化的优先权仍需核实。
4. 旧稿按阶段归档。有限检验不能替代渐近证明，也无法单独排除同一正整数的无限运行。

## Archive provenance · 归档范围

The collection preserves the nine manuscripts and their computational supplements, 13 working papers, 153 historical PDFs, two earlier consolidated versions and 38 archives of mathematical sources and data. The working papers have updated navigation and five have revised title pages. The supplements use relative paths for reproducible checks.

The [phase 18 certificate](../history/collatz-switching-phase18-certificates.zip) is the same file distributed with the standalone P02 repository. Its checksum lists and the replay program refer to the current package. The search arguments, recorded hits and counters are unchanged. The [early evidence archive](../history/collatz-stage-evidence.zip) includes the 40-block computation and its checksums in `SHA256-STAGE.txt`.

P02 的总仓库与单篇仓库使用同一份搜索证书。现行证书的 SHA-256 为

```text
0ce58d8322571ce07d2609fd61f51d26d0e0a3eb59323de1b4c148355235d523
```
