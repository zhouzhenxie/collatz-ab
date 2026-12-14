# C · Interval counts and return words

[全部工作稿](../README.md)

| 稿件 | 主文件 | 阅读顺序 |
| --- | --- | --- |
| [C1 · 区间计数与有理步长](intervals.pdf) · 15 页 | [intervals.tex](intervals.tex) | 第 2 节在同一整数边界联合检验二进制前程与三进制历史。第 5 节将特定有理步长计数转到普通区间。 |
| [C2 · 返回词与联合逼近](returns.pdf) · 25 页 | [returns.tex](returns.tex) | 第 9 节比较返回词条件并给出两个符号例子。第 10 节同时估计两类移动目标和长游程。 |

## 联合计数证书

[检查器](check_joint.py)读取[三组向量](joint_trits.json)，每组检查 393,822 行，另核对九组指数和 4,608 个相位恒等式。运行结果见[参考输出](check_joint.txt)。[另九个脚本](background-checks/)检查前置命题中的有限算例。

在本目录执行下列命令，可重建向量并与所附证书逐字节比较。[生成器](generate_joint.py)接受一个新的输出文件名。

```sh
python3 -B check_joint.py | diff -u check_joint.txt -
out=$(mktemp -d)
python3 -B generate_joint.py "$out/joint_trits.json"
cmp joint_trits.json "$out/joint_trits.json"
```

这些计算检查有限不等式。涉及子空间定理的渐近估计仍依赖文中的证明。
