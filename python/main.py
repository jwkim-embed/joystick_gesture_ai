from arduino.app_utils import *

count = 0

def on_joy(x, y, pressed):
    global count
    count += 1
    if count % 10 == 0:  # 화면에는 10번 중 1번만 출력
        print(f"x={x} y={y} button={pressed}")

Bridge.provide("joy", on_joy)
App.run()