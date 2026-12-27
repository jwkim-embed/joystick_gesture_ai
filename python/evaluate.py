# data로 학습하고 data_test로 정확도를 잰다. 실행: python3 python/evaluate.py
from pathlib import Path

import numpy as np

from gesture import LABELS, load, predict

ROOT = Path(__file__).resolve().parent.parent
train_x, train_y = load(ROOT / "data")
names = list(LABELS) + [None]
table = {label: [0] * len(names) for label in LABELS}

for label in LABELS:
    for path in sorted((ROOT / "data_test" / label).glob("*.csv")):
        samples = np.loadtxt(path, delimiter=",", skiprows=1)
        table[label][names.index(predict(samples, train_x, train_y))] += 1

total = sum(sum(row) for row in table.values())
correct = sum(table[label][names.index(label)] for label in LABELS)
print("정답\\예측", *[n or "모름" for n in names], sep="\t")
for label, row in table.items():
    print(label, *row, sep="\t")
if total:
    print(f"정확도: {correct}/{total} = {correct / total:.1%}")
