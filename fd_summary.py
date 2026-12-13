"""Summarize framewise displacement from one or more fMRIPrep TSV files."""
import argparse
import csv
import math
import statistics
import sys
from pathlib import Path

COLUMN = "framewise_displacement"
HEADER = ("file", "frames", "valid", "missing", "mean_mm", "max_mm",
          "threshold_mm", "above", "above_pct")


def summarize(path, threshold):
    values = []
    missing = 0
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, delimiter="\t")
        names = next(reader, [])
        if names.count(COLUMN) != 1:
            raise ValueError(f"{path}: expected exactly one {COLUMN} column")
        index = names.index(COLUMN)
        for row in reader:
            if len(row) != len(names):
                raise ValueError(f"{path}:{reader.line_num}: unexpected column count")
            raw = row[index].strip().lower()
            if raw in ("", "n/a", "na", "nan"):
                missing += 1
                continue
            try:
                value = float(raw)
                if not math.isfinite(value) or value < 0:
                    raise ValueError
            except ValueError:
                raise ValueError(f"{path}:{reader.line_num}: invalid FD {raw!r}") from None
            values.append(value)
    if not values:
        raise ValueError(f"{path}: no valid FD values")
    above = sum(value > threshold for value in values)
    return (str(path), len(values) + missing, len(values), missing,
            f"{statistics.mean(values):.6f}", f"{max(values):.6f}",
            threshold, above, f"{100 * above / len(values):.2f}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path, help="confounds TSV files")
    parser.add_argument("--threshold", type=float, default=0.5,
                        help="count FD strictly above this value in mm (default 0.5)")
    args = parser.parse_args(argv)
    if not math.isfinite(args.threshold) or args.threshold < 0:
        parser.error("threshold must be finite and nonnegative")
    try:
        rows = [summarize(path, args.threshold) for path in args.files]
    except (ValueError, OSError, csv.Error) as error:
        parser.error(str(error))
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(HEADER)
    writer.writerows(rows)


if __name__ == "__main__":
    main()
