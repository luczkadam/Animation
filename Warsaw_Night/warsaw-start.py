import os
import subprocess
import sys
import time
import pyautogui

pyautogui.PAUSE = 0.01

SCRIPT_NAME = "warsaw3.py"

START_DELAY = 1.5         # Pauza po kliknięciu Run
SCROLL_STEPS = 95         # Liczba kroków kółka myszy (szybki przelot ok. 4,5 s)
SCROLL_AMOUNT = -220      # Siła pojedynczego przewinięcia w dół
SCROLL_DELAY = 0.045      # Przerwa między krokami
START_OBS_WITH_F9 = True  # Zmień na False, jeśli nie używasz skrótu F9 w OBS


def open_file_in_vscode(file_path):
    """Otwiera wskazany plik w aktywnym oknie VS Code."""
    code_cmd = os.path.join(
        os.environ.get("LOCALAPPDATA", ""),
        "Programs",
        "Microsoft VS Code",
        "bin",
        "code.cmd",
    )
    if not os.path.exists(code_cmd):
        code_cmd = "code"

    creation_flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
    subprocess.run(
        [code_cmd, "-r", file_path],
        creationflags=creation_flags,
        check=False,
    )


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    target_script = os.path.join(base_dir, SCRIPT_NAME)

    if not os.path.exists(target_script):
        print(f"Nie znaleziono pliku: {target_script}")
        return

    time.sleep(START_DELAY)

    # 1. Przełączenie aktywnej karty na warsaw3.py
    open_file_in_vscode(target_script)
    time.sleep(0.7)

    # 2. Zamknięcie dolnego panelu terminala przez Paletę Poleceń
    pyautogui.hotkey("ctrl", "shift", "p")
    time.sleep(0.35)
    pyautogui.write("View: Close Panel", interval=0.015)
    time.sleep(0.25)
    pyautogui.press("enter")
    time.sleep(0.35)

    # 3. Kliknięcie bezpośrednio w lewą część edytora kodu (z dala od panelu Chat po prawej)
    screen_w, screen_h = pyautogui.size()
    editor_x = 300
    editor_y = screen_h // 2
    pyautogui.click(editor_x, editor_y)
    time.sleep(0.2)

    # 4. Skok na pierwszą linię i start nagrywania w OBS (F9)
    pyautogui.hotkey("ctrl", "home")
    time.sleep(0.25)
    if START_OBS_WITH_F9:
        pyautogui.press("f9")
        time.sleep(0.3)

    # 5. Szybkie, płynne przewijanie kodu kółkiem myszy do samego dołu
    for _ in range(SCROLL_STEPS):
        pyautogui.scroll(SCROLL_AMOUNT)
        time.sleep(SCROLL_DELAY)

    # 6. Schowanie kursora na skrajną prawą krawędź ekranu przed otwarciem animacji
    pyautogui.moveTo(screen_w - 10, screen_h // 2)
    time.sleep(0.25)

    # 7. Uruchomienie jednego okna animacji warsaw3.py bez okna konsoli
    creation_flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
    subprocess.Popen(
        [sys.executable, target_script],
        cwd=base_dir,
        creationflags=creation_flags,
    )


if __name__ == "__main__":
    main()