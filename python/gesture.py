# 조이스틱 동작을 구분하는 k-NN 분류기
from pathlib import Path

import numpy as np

LABELS = {"lr": "좌우 흔들기", "ud": "위아래 흔들기", "circle": "원 그리기"}
K = 5           # 가장 가까운 학습 데이터 5개의 다수결
MAX_DIST = 0.2  # 가장 가까운 데이터도 이보다 멀면 "모름"


def feature(samples):
    # 동작 하나를 숫자 2개로 줄인다: x가 흔들린 폭, y가 흔들린 폭 (표준편차)
    # 값의 범위가 0~1023이므로 512로 나눠 0~1 정도로 맞춘다.
    return np.std(np.array(samples), axis=0) / 512


def load(folder):
    features, labels = [], []
    for label in LABELS:
        for path in sorted((Path(folder) / label).glob("*.csv")):
            samples = np.loadtxt(path, delimiter=",", skiprows=1)
            features.append(feature(samples))
            labels.append(label)
    return np.array(features), labels


def predict(samples, train_x, train_y):
    distance = np.linalg.norm(train_x - feature(samples), axis=1)
    nearest = np.argsort(distance)[:K]
    if distance[nearest[0]] > MAX_DIST:
        return None  # 학습한 동작과 닮지 않았다
    votes = [train_y[i] for i in nearest]
    return max(LABELS, key=votes.count)
