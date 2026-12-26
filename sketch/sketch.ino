#include "Arduino_RouterBridge.h"

const int PIN_X = A2;
const int PIN_Y = A3;
const int PIN_BTN = 2;

unsigned long lastSend = 0;

void setup() {
  pinMode(PIN_BTN, INPUT_PULLUP);  // 안 누르면 HIGH, 누르면 LOW
  Bridge.begin();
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