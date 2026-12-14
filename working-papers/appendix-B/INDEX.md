# B · Common and repeated targets

[全部工作稿](../README.md)

| 稿件 | 主文件 | 阅读顺序 |
| --- | --- | --- |
| [B1 · 共同目标与素因子](B1-targets.pdf) · 22 页 | [B1-targets.tex](src/B1-targets.tex) | 第 4 节讨论插值和词分离，第 5 节给出边界和为零的构造，第 6 节讨论素因子限制。 |
| [B2 · 重复目标与周期](B2-repetitions.pdf) · 11 页 | [B2-repetitions.tex](src/B2-repetitions.tex) | 第 2 节估计几段复制区间的成本，第 3 节讨论同一组系数的递推和周期，第 4 节给出联合估计。 |

B2 第 3.3 节末的例子允许有限路径和零目标。需要严格正目标时，另见 [F1](../appendix-F/F1-synchronization.pdf)。无限路径上的推论都以存在这样的路径为前提。

[四个检查脚本](checks/)对应插值、整数关系、递推和重复片段。进入该目录后分别用 `python3 -B` 运行，参照[预期输出](checks/results.txt)核对结果。
