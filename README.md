# 조이스틱 제스처 인식 (Arduino UNO Q)

조이스틱으로 한 동작을 k-NN으로 구분해, 결과에 따라 보드의 RGB LED 색과 서보모터 각도를 바꾸는 임베디드 프로젝트입니다.
센서 읽기와 모터 제어는 MCU(STM32)가, 동작 분류는 같은 보드의 리눅스(파이썬)가 맡습니다.

![시연](docs/images/demo.gif)

왼쪽은 App Lab의 예측 출력, 오른쪽은 실제 동작입니다. [전체 시연 영상 (27초, 소리 없음)](docs/demo.mp4)

## 한눈에 보기

| 항목 | 내용 |
|---|---|
| 목표 | 조이스틱 동작 3가지를 구분해 LED와 서보모터를 움직이기 |
| 데이터 | 직접 수집한 동작 120개 (학습 90개, 시험 30개) |
| 분류 | k-NN (k=5), scikit-learn 없이 numpy로 구현 |
| 결과 | 시험 동작 30개 중 30개 정답 (한 사람, 같은 날 측정) |
| 부품 | Arduino UNO Q, 조이스틱, 버튼, 서보모터 (RGB LED는 보드 내장) |
| 언어 | C++ (MCU), Python (리눅스) |

## 동작

버튼을 누른 채 조이스틱을 움직이고, 버튼을 떼면 분류합니다.

| 좌우 흔들기 | 위아래 흔들기 | 원 그리기 |
|:---:|:---:|:---:|
| ![좌우](docs/images/result-lr.jpg) | ![위아래](docs/images/result-ud.jpg) | ![원](docs/images/result-circle.jpg) |
| 빨강, 45도 | 초록, 90도 | 파랑, 135도 |

학습한 동작과 닮지 않은 입력은 "모름"으로 처리해 LED를 끄고, 0.5초보다 짧은 입력은 무시합니다.

![파이썬 출력](docs/images/predictions.png)

## 구조

```mermaid
flowchart LR
    J["조이스틱, 버튼"] --> M["MCU: STM32, C++"]
    M -- "20ms마다 x, y, 버튼" --> P["리눅스: 파이썬, k-NN"]
    P -- "분류 결과 번호" --> M
    M --> L["내장 RGB LED"]
    M --> S["서보모터"]
```

MCU와 리눅스는 Arduino RouterBridge의 `notify`로 값을 주고받습니다.

시간을 맞춰야 하는 일은 MCU에, 계산이 필요한 일은 리눅스에 맡겼습니다. MCU는 `delay()`로 멈추지 않고 `millis()`로 지난 시간을 확인해 20ms마다 값을 보냅니다.

```cpp
void loop() {
  if (millis() - lastSend >= 20) {  // 20ms마다, 초당 약 50번
    lastSend = millis();
    int x = analogRead(PIN_X);
    int y = analogRead(PIN_Y);
    int pressed = (digitalRead(PIN_BTN) == LOW) ? 1 : 0;
    Bridge.notify("joy", x, y, pressed);
  }
}
```

| 파일 | 역할 |
|---|---|
| [`sketch/sketch.ino`](sketch/sketch.ino) | 조이스틱과 버튼 읽기, LED와 서보 제어 |
| [`python/main.py`](python/main.py) | 동작 하나를 모아 저장하거나 분류하고, 결과를 MCU로 전송 |
| [`python/gesture.py`](python/gesture.py) | 특징 계산과 k-NN 분류 (numpy로 구현) |
| [`python/evaluate.py`](python/evaluate.py) | 정확도와 혼동 행렬 계산 |
| `data/`, `data_test/` | 직접 수집한 학습 데이터 90개, 시험 데이터 30개 |

## 회로도

![회로도](docs/circuit.svg)

## 분류 방법

버튼을 누르고 있던 동안의 값을 동작 하나로 보고, 세 단계로 분류합니다.

1. **특징:** 동작마다 길이가 다르므로 숫자 2개, 즉 x와 y가 흔들린 폭(표준편차)으로 줄입니다.
2. **분류:** 학습 데이터 중 가장 가까운 5개를 찾아 다수결로 정합니다.
3. **모름 처리:** 가장 가까운 데이터도 기준 거리(0.2)보다 멀면 "모름"으로 답합니다.

```python
def feature(samples):
    return np.std(np.array(samples), axis=0) / 512

def predict(samples, train_x, train_y):
    distance = np.linalg.norm(train_x - feature(samples), axis=1)
    nearest = np.argsort(distance)[:K]
    if distance[nearest[0]] > MAX_DIST:
        return None  # 학습한 동작과 닮지 않았다
    votes = [train_y[i] for i in nearest]
    return max(LABELS, key=votes.count)
```

아래 그래프는 수집한 동작 120개를 이 두 숫자로 나타낸 것입니다. 점 하나가 동작 하나입니다.

![동작별 x, y가 흔들린 폭](docs/images/features.png)

- 한 축만 크게 흔들리면 좌우나 위아래, 두 축이 모두 크면 원입니다.
- 좌우로 흔들 때 y가 변하는 것은 조이스틱 모듈이 90도 돌아간 방향으로 놓여 있기 때문으로 보입니다.
- 지금 데이터는 `if`문 기준값으로도 나눌 수 있습니다. k-NN은 기준값을 직접 정하지 않고, 모은 데이터로 분류합니다.

## 정확도

분류기를 확정한 뒤 새로 한 동작 30개로 측정했습니다. 이 데이터는 학습에 쓰지 않았습니다.

| 정답 \ 예측 | 좌우 | 위아래 | 원 | 모름 |
|---|:---:|:---:|:---:|:---:|
| 좌우 | 10 | 0 | 0 | 0 |
| 위아래 | 0 | 10 | 0 | 0 |
| 원 | 0 | 0 | 10 | 0 |

**30개 중 30개 정답.** 한 사람이 학습 데이터를 모은 날 바로 이어서 측정한 결과이므로, 다른 사람이나 다른 날에도 같은 정확도가 나온다는 뜻은 아닙니다.

## 문제 해결

### 조이스틱 값이 최댓값으로 튀는 문제

- **증상:** 손을 뗀 상태에서도 x와 y가 함께 최댓값(약 1021)으로 튀었습니다. 60초 동안 출력된 302줄 중 10줄에서 나타났습니다.
- **추정 원인:** 두 축이 동시에 전원 전압 쪽으로 올라가므로, 두 축이 함께 쓰는 GND 선의 접촉 불량을 의심했습니다.
- **결과:** 배선을 다시 연결하고 점검한 뒤에는 28초 동안 138줄 중 튄 값이 없었습니다. 이 상태를 확인하고 나서 학습 데이터를 모았습니다.

### 서보 제어 방식 선택

- **문제:** 이 보드의 `analogWrite`는 500Hz로 설정되어 있어, 보통 50Hz 신호를 쓰는 서보에 맞지 않았습니다.
- **비교:** `Servo` 라이브러리는 4µs마다 인터럽트를 걸어 소프트웨어로 신호를 만들고, `Arduino_HardwareServo`는 타이머의 하드웨어 PWM을 씁니다.
- **선택:** 조이스틱 읽기와 통신을 하는 동안에도 펄스가 흔들리지 않도록 하드웨어 PWM 방식을 골랐습니다.

### 특징 선택

- 처음에는 동작의 궤적을 점 32개로 맞춰 비교했는데, 같은 원이라도 시작 위치나 속도에 따라 값이 달라집니다.
- 흔들린 폭만 쓰는 방식으로 바꾸자, 학습 데이터 안에서 비교한 결과가 30개 중 26개에서 30개 정답으로 올랐습니다.

## 역할 구분

이 프로젝트는 AI 코딩 도구인 Claude Code를 사용해 만들었습니다. 코드는 1단계부터 Claude Code로 작성했습니다.

| 단계 | 직접 한 것 | Claude Code를 사용한 것 |
|---|---|---|
| 기획 | 주제와 부품 선정 | 단계별 일정과 구조 정리 |
| 하드웨어 | 조이스틱, 버튼, 서보모터 배선 | 회로도 작성 |
| 코드 | 외부 LED 대신 내장 LED를 쓰기로 결정 | C++와 파이썬 코드 작성, 서보 라이브러리 비교와 선택 |
| 데이터와 분류 | 학습 동작 90개, 시험 동작 30개 수집 | 특징과 k-NN 설정 비교, 정확도 계산 |
| 문제 해결 | 배선 재연결, 보드에서 값 확인 | 로그 분석과 원인 추정 |
| 확인과 문서 | LED와 서보 작동 확인, 시연 촬영 | README 작성, 영상과 사진 편집 |

## 한계와 개선할 점

- 흔들린 폭만 보므로 대각선 흔들기를 원과 구분하지 못합니다. x와 y의 상관관계 같은 특징을 추가하면 구분할 수 있을 것으로 봅니다.
- 조이스틱을 데이터를 모을 때와 같은 방향으로 놓아야 합니다.
- 여러 사람과 여러 날의 데이터로 다시 검증해야 합니다.

## 실행 방법

준비물: Arduino UNO Q, 조이스틱 모듈, 버튼, 서보모터, Arduino App Lab

1. 이 저장소를 보드의 `/home/arduino/ArduinoApps/joystick_gesture_ai`에 복사합니다.
2. 회로도대로 연결합니다. **조이스틱 VCC는 3.3V에 연결합니다.**
3. App Lab에서 앱을 실행합니다. 서보 라이브러리는 자동으로 설치됩니다.
4. LED와 서보가 차례로 움직이면 준비된 것입니다.

`python/main.py`의 `MODE`로 데이터 수집(`collect`), 채점(`test`), 분류(`run`)를 고릅니다.
정확도는 numpy가 설치된 컴퓨터에서 `python3 python/evaluate.py`로 다시 계산할 수 있습니다.

## 개발 환경

Arduino UNO Q (`arduino:zephyr` 1.1.0) · Arduino_RouterBridge 0.4.4 · Arduino_HardwareServo 0.0.1 · Python 3.13 · numpy · Claude Code
