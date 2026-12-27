# 버튼을 누르고 있는 동안의 조이스틱 값을 동작 하나로 보고 저장하거나 분류한다.
import os
from datetime import datetime
from pathlib import Path

from arduino.app_utils import *

from gesture import LABELS, load, predict

# "collect": 학습 데이터 수집 / "test": 새 동작으로 채점 / "run": 분류만
MODE = "run"

ROOT = Path(__file__).resolve().parent.parent
SAVE_DIR = ROOT / ("data" if MODE == "collect" else "data_test")
GOAL = 30 if MODE == "collect" else 10  # 동작별 목표 횟수
MIN_SAMPLES = 25  # 0.5초(20ms x 25)보다 짧으면 실수로 보고 버린다

samples = []      # 지금 기록 중인 동작의 (x, y) 목록


def count(label):
    return len(list((SAVE_DIR / label).glob("*.csv")))


def next_label():
    # 가장 적게 모인 동작을 고른다. 세 동작이 번갈아 나온다.
    return min(LABELS, key=count)


def show_next():
    label = next_label()
    if count(label) >= GOAL:
        print(f"완료! 동작마다 {GOAL}회 이상 모았습니다.", flush=True)
    else:
        print(f"다음 동작: {LABELS[label]} ({count(label) + 1}/{GOAL})", flush=True)


def save(label):
    path = SAVE_DIR / label / f"{datetime.now():%Y%m%d_%H%M%S_%f}.csv"
    with open(path, "w") as f:
        f.write("x,y\n")
        for x, y in samples:
            f.write(f"{x},{y}\n")
        f.flush()
        os.fsync(f.fileno())  # 전원이 갑자기 꺼져도 남도록 바로 디스크에 쓴다
    print(f"저장: {label}/{path.name} (샘플 {len(samples)}개)", flush=True)


def on_gesture():
    if len(samples) < MIN_SAMPLES:
        print("너무 짧아서 무시했습니다.", flush=True)
        return
    if MODE != "collect":
        result = predict(samples, train_x, train_y)
        print(f"예측: {LABELS.get(result, '모름')}", flush=True)
        # MCU에 번호로 알린다: 좌우 1, 위아래 2, 원 3, 모름 0
        number = list(LABELS).index(result) + 1 if result else 0
        Bridge.notify("show", number)
    if MODE != "run" and count(next_label()) < GOAL:
        save(next_label())


def on_joy(x, y, pressed):
    if pressed:
        samples.append((x, y))
    elif samples:  # 방금 버튼을 뗐다 = 동작 하나가 끝났다
        on_gesture()
        samples.clear()
        if MODE != "run":
            show_next()


if MODE != "collect":
    train_x, train_y = load(ROOT / "data")
    print(f"학습 데이터 {len(train_y)}개를 읽었습니다.", flush=True)
if MODE != "run":
    for name in LABELS:
        (SAVE_DIR / name).mkdir(parents=True, exist_ok=True)
    show_next()
Bridge.provide("joy", on_joy)
App.run()
