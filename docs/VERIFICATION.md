# Reproducing the checks · 复算指南

Start in the repository root. The release checks used Linux, CPython 3.12.3, Tectonic 0.17.0 and Poppler 24.02.0. Keep Python assertions enabled. The test and archive checks use the Python standard library.

## Fast checks

```sh
sha256sum -c SHA256SUMS --quiet
python3 -B verify_archives.py
python3 -B verify.py --tests-only
```

The root manifest covers the distributed files except itself. The second command checks ZIP integrity and 4,902 SHA-256 entries in 57 manifests inside the 38 historical packages, including nested archives. Checksums of repeated files can appear in several manifests. These checks establish data integrity only.

The last command runs 48 entry points. Each of P01 and P08 counts as one entry point even when it calls multiple scripts. See the [build and replay results](checks/papers.txt). The Python executable is shown as `python3` throughout. To isolate a paper, run its checker from the repository root.

| Manuscript | Command | Scope |
| --- | --- | --- |
| P01 | `python3 -B papers/P01/anc/verify.py records` | Archived checkpoints, first edges and component manifests. No new exhaustive traversal. |
| P02 | `python3 -B papers/P02/checks/replay.py` | Two sets of recorded hits, weighted partitions, witness trajectories, minima within the recorded ranges and intersections. |
| P08 | `python3 -B papers/P08/anc/verify.py` | Runs 12 finite scripts and compares their combined output to the supplied transcript. |
| Other consolidated drafts | `python3 -B verify.py --tests-only` | Includes the scripts under each draft's checks directory. |

### Longer computations

The [P01 supplement](../papers/P01/anc/README.txt) explains the compiler, arithmetic and memory requirements. The `short`, `smoke` and `full` modes run progressively larger computations. The full mode can take hours. Use the following commands separately as needed.

```sh
cd papers/P01/anc
python3 -B verify.py short
python3 -B verify.py smoke
python3 -B verify.py full --workers 4
```

The two checks on supports of size at most eight use a common grid generator. Arbitrary-height seven-term uniqueness is still open.

P02 has a separate, much larger search. The [phase 18 archive](../history/collatz-switching-phase18-certificates.zip) includes two primary archives and a second implementation in the directory named `second`. Extract the archives before following their individual README files. The root verifier only replays existing data. The four caps yield 660 recorded hits for each implementation and 655 distinct starting values across the caps. The 67-block witnesses establish attainability. Completeness of the enumeration is a separate part of the upper-bound argument.

## Rebuilding the PDFs

```sh
python3 -B verify.py --build-only
```

This compiles each paper from `main.tex` in a temporary output directory, checks the TeX logs and compares `pdftotext -layout` output to the bundled PDF. All 201 body pages matched on the test system. Other font or typesetting versions can change line breaks. With Tectonic resources already cached, `python3 -B verify.py --offline` runs both compilation and finite checks offline.

To assemble the collected volume from the nine bundled PDFs, run `python3 -B build_volume.py`. This optional step uses pypdf 6.21.4, ReportLab 4.4.9, Pillow 13.0.0, Poppler and the Noto Sans and Noto Serif fonts under `/usr/share/fonts/truetype/noto/`. Output goes to `build/`. The [volume check](checks/volume.json) covers all 201 body pages, the contents page, 134 bookmarks, 9 contents links, 545 internal links and 77 external links. URI targets were compared to the source documents. Live web availability was not tested. The script also compares each rendered body page with the source at thumbnail resolution.

## Working papers

Run the commands in the [working-paper guide](../working-papers/README.md) from its directory. The [reference output](../working-papers/finite-checks.txt) covers 39 scripts counted by path, including shared checks. These are bounded tests of particular claims.

## 怎样解读复算结果

- 九篇合稿的 48 个检查入口、13 份在研稿的 39 个脚本和早期档案的校验清单分开计数。它们的内容存在重叠。
- P01 的默认程序复验归档记录。完整分区搜索需另行运行。七项和的一般情形没有解决。
- P02 本次核实的是已有命中记录、轨迹和交集。复查最长的四个例子能说明至少能走 67 块。排除更长轨迹还需要穷举的完整性。
- P08 的 12 个脚本与参考输出相同。有限样本不能推出概率极限，也不能代替子空间定理的证明。所有这些检查都没有解决无限切换猜想。
