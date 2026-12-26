# Joystick_jesture_ai

Arduino UNO Q에서 조이스틱 동작 3개를 AI로 구분해 3색 LED와 서보모터를 움직이는 프로젝트입니다.

## 현재 상태

- [x] 1단계: 조이스틱·버튼 값을 읽어 파이썬으로 전달 (초당 약 50번)
- [ ] 값이 가끔 튀는 문제 해결, 방향별 값 측정
- [ ] 2단계: 동작 데이터 수집, 분류 모델 학습
- [ ] 3단계: 분류 결과로 LED·서보 작동

## 구조

- `sketch/sketch.ino`: MCU에서 조이스틱(A2, A3)과 버튼(D2)을 읽어 `Bridge.notify`로 전송
- `python/main.py`: 리눅스 쪽에서 값을 받아 출력
