# Working papers · 13 份在研稿

These 13 English drafts from phases 29 and 30 contain 172 pages. The drafts share lemmas and some material appears in later manuscripts. The research used generative AI. The question of an infinite sequence of the two parity blocks from a single positive integer remains open.

在简化 Collatz 映射中，以 O、E 记录每步输入的奇偶性，令 A = OOOOEE、B = OOOOOEE。假定固定正整数起点能无限运行的命题均为条件结论。文稿包含重叠内容，有限算例不能替代一般证明。

| 目录与源码 | 研究主题 | 页数 |
| --- | --- | ---: |
| [A1–A4](appendix-A/INDEX.md) | 两态尾、重叠片段、切换位置、Hankel 阶 | 40 |
| [B1–B2](appendix-B/INDEX.md) | 共同目标、插值、周期和重复片段 | 33 |
| [C1–C2](appendix-C/INDEX.md) | 区间计数、返回词和联合逼近 | 40 |
| [D1–D2](appendix-D/INDEX.md) | 多个前缀的素数幂和进位数组的零分量 | 18 |
| [E1](appendix-E/INDEX.md) | 乘法独立底数中的数字计数，含 Davis 先行工作的更正 | 22 |
| [F1–F2](appendix-F/INDEX.md) | 同时消去增量与 Hankel 非奇异阶的间距 | 19 |

## Reproduction · 复算

From this directory, run the following commands with Python 3.12, GNU coreutils and assertions enabled. The 39 scripts are counted by path. Some tests are shared across papers. The [reference output](finite-checks.txt) records finite cases and numerical identities.

```sh
sha256sum --quiet -c SHA256SUMS
for f in $(find appendix-* -name 'check_*.py' | sort); do
    (cd "$(dirname "$f")" && python3 -B "$(basename "$f")") || exit 1
done
```

每组索引给出主 TeX 文件。在对应的主文件目录使用 Tectonic 0.17.0，输出另存，避免覆盖原文件。已缓存依赖时可加入 `--only-cached`。例如重编 C1 时，从本目录执行下列命令。

```sh
out=$(mktemp -d)
(cd appendix-C && tectonic --untrusted --outdir "$out" intervals.tex)
pdftotext -layout "$out/intervals.pdf" "$out/rebuilt.txt"
pdftotext -layout appendix-C/intervals.pdf - | diff -u "$out/rebuilt.txt" -
```

Font and typesetting versions can affect line breaks. All checks here concern the stated inputs and hypotheses.
