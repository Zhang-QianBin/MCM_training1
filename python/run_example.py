"""读取仓库里的演示数据，检查 Python 的文件路径和计算结果。"""

import csv
from pathlib import Path
from statistics import mean


def main():
    root = Path(__file__).resolve().parents[1]
    with (root / "data" / "sample.csv").open(encoding="utf-8-sig", newline="") as file:
        values = [float(row["value"]) for row in csv.DictReader(file)]
    print(f"n = {len(values)}, mean = {mean(values):.2f}")


if __name__ == "__main__":
    main()
