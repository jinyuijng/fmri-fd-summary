# fMRI FD Summary

Turn fMRIPrep confounds tables into a per-run motion summary with one command.
The script reads the existing `framewise_displacement` column and writes CSV
to standard output. It runs locally with Python 3.9+ and the standard library.

**中文简介** · 批量汇总 fMRI 每次扫描的头动指标。无需安装依赖，数据在本地处理。
工具只生成统计表，保留原始文件，不自动剔除时间点或受试者。

## Try it

Download or clone this repository, then run the synthetic example from its root.
On Windows, replace `python3` with `py -3`.

```sh
python3 fd_summary.py examples/demo_confounds.tsv
```

| Frames | Valid FD | Missing | Mean FD | Max FD | FD > 0.5 mm |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 5 | 4 | 1 | 0.400 mm | 0.700 mm | 1 (25.00%) |

The five demo values are `n/a`, 0.10, 0.50, 0.70 and 0.30 mm.
Only 0.70 exceeds the threshold. One of the four valid values gives 25%.

## Summarize multiple runs

```sh
python3 fd_summary.py --threshold 0.2 run1.tsv run2.tsv > motion.csv
```

Pass one or more tab-separated files with a header and one row per frame.
The output follows input order. The default threshold is 0.5 mm. Choose a
threshold appropriate for your analysis plan.

| CSV field | Meaning |
| --- | --- |
| `file` | Input path, which may include identifying information |
| `frames`, `valid`, `missing` | Total rows, numeric FD values and missing FD values |
| `mean_mm`, `max_mm` | Mean and maximum over valid FD values |
| `threshold_mm`, `above`, `above_pct` | Cutoff, count strictly above it and percentage of valid values above it |

Blank fields, `n/a`, `NA` and `NaN` count as missing, ignoring case.
A missing or duplicate FD column, malformed row, negative or infinite FD,
unrecognized text or a run with no valid FD stops the batch before CSV output.
Use a fresh output filename because shell redirection overwrites existing files.

## Tests and contributions

Run `python3 -m unittest -v`. For bug reports, include the Python version,
a minimal synthetic TSV and the expected output. Keep participant identifiers,
real scan files and private paths out of public issues and commits.

[MIT license](LICENSE)
