import pyautogui
import time

pyautogui.FAILSAFE = False

time.sleep(3)
while True:
    pyautogui.press('w')
    pyautogui.press('tab')