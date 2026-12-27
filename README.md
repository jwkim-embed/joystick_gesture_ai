# Joystick_gesture_ai

Arduino UNO Q에서 조이스틱 동작 3개를 AI로 구분해 보드 내장 RGB LED와 서보모터를 움직이는 프로젝트입니다.

## 현재 상태

- [x] 1단계: 조이스틱·버튼 값을 읽어 파이썬으로 전달 (초당 약 50번)
- [x] 배선 안정화, 가운데 값 확인
- [x] 2단계: 학습 데이터 90개 수집, k-NN 분류기 작성
- [x] 학습에 쓰지 않은 새 데이터 30개로 측정: 30/30 정답 (한 사람, 같은 날)
- [x] 3단계: 분류 결과로 내장 LED 작동
- [x] 3단계: 분류 결과로 서보 작동
- [ ] 시연 영상, 포트폴리오

## 회로도

![회로도](docs/circuit.svg)

## 구조

- `sketch/sketch.ino`: MCU에서 조이스틱(A2, A3)과 버튼(D2)을 읽어 `Bridge.notify`로 전송
- `python/main.py`: 리눅스 쪽에서 값을 받아 저장하거나 분류
- `python/gesture.py`: k-NN 분류기
- `python/evaluate.py`: 정확도 측정
