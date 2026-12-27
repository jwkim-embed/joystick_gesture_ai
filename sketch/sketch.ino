#include "Arduino_RouterBridge.h"
#include <Arduino_HardwareServo.h>

const int PIN_X = A2;
const int PIN_Y = A3;
const int PIN_BTN = 2;
const int PIN_LED[3] = {LED4_R, LED4_G, LED4_B};  // 보드 내장 RGB LED 4번
const int PIN_SERVO = 6;
const int ANGLE[3] = {45, 90, 135};  // 좌우, 위아래, 원

HardwareServo servo;

unsigned long lastSend = 0;

// 1 = 좌우(빨강, 45도), 2 = 위아래(초록, 90도), 3 = 원(파랑, 135도)
// 0 = 모름(LED는 끄고 서보는 그대로 둔다)
void show(int number) {
  for (int i = 0; i < 3; i++) {
    digitalWrite(PIN_LED[i], number == i + 1 ? LOW : HIGH);  // LOW일 때 켜진다
  }
  if (number >= 1 && number <= 3) {
    servo.write(ANGLE[number - 1]);
  }
}

void setup() {
  pinMode(PIN_BTN, INPUT_PULLUP);  // 안 누르면 HIGH, 누르면 LOW
  for (int i = 0; i < 3; i++) {
    pinMode(PIN_LED[i], OUTPUT);
  }
  servo.attach(PIN_SERVO);
  for (int n = 1; n <= 3; n++) {  // LED와 서보 확인: 45도 → 90도 → 135도
    show(n);
    delay(1000);
  }
  show(0);

  Bridge.begin();
  Bridge.provide_safe("show", show);  // 파이썬이 보낸 분류 결과를 받는다
}

void loop() {
  if (millis() - lastSend >= 20) {  // 20ms마다, 초당 약 50번
    lastSend = millis();
    int x = analogRead(PIN_X);
    int y = analogRead(PIN_Y);
    int pressed = (digitalRead(PIN_BTN) == LOW) ? 1 : 0;
    Bridge.notify("joy", x, y, pressed);
  }
}
