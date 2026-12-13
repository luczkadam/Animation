import ctypes
import os
import subprocess
import sys
import time

# --- USTAWIENIA PRZEWIJANIA ---
DELAY_START = 3.0       # czas (w sek.) na ukrycie terminala (Ctrl + J) po starcie
SCROLL_DURATION = 10.0  # jak długo (w sek.) kod ma płynnie lecieć w dół
SCROLL_SPEED = 18       # prędkość przewijania (większa liczba = szybciej)
PAUSE_BEFORE_RUN = 0.5  # pauza po zatrzymaniu kodu przed startem animacji

MOUSEEVENTF_WHEEL = 0x0800


def smooth_scroll_down(duration, speed):
    sw = ctypes.windll.user32.GetSystemMetrics(0)
    sh = ctypes.windll.user32.GetSystemMetrics(1)

    # Kursor z prawej strony na połowie wysokości (z dala od dolnego paska zadań)
    ctypes.windll.user32.SetCursorPos(int(sw * 0.85), sh // 2)

    end_time = time.time() + duration
    while time.time() < end_time:
        ctypes.windll.user32.mouse_event(MOUSEEVENTF_WHEEL, 0, 0, -speed, 0)
        time.sleep(0.016)  # odświeżanie co ~16 ms (60 kl./s)

    # Przesunięcie kursora na prawą krawędź w połowie wysokości (nigdy na dół ekranu)
    ctypes.windll.user32.SetCursorPos(sw - 5, sh // 2)


if __name__ == "__main__":
    # 1. Odliczanie na schowanie dolnego panelu terminala
    time.sleep(DELAY_START)

    # 2. Płynne przewinięcie kodu w dół
    smooth_scroll_down(SCROLL_DURATION, SCROLL_SPEED)

    # 3. Chwila przerwy i automatyczne uruchomienie rolka.py
    time.sleep(PAUSE_BEFORE_RUN)
    rolka_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rolka.py")
    subprocess.Popen([sys.executable, rolka_path])
