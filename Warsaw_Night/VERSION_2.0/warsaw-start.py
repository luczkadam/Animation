import ctypes
from ctypes import wintypes
import os
import subprocess
import sys
import time
import pyautogui

SCRIPT_NAME = "warsaw3.py"

COUNTDOWN_SECONDS = 4.0   # Czas na wciśnięcie Ctrl+J po uruchomieniu skryptu
SCROLL_LINES = 475        # Liczba linii do przewinięcia (cały plik warsaw3.py)
SCROLL_DELAY = 0.014      # Prędkość przewijania (cały przelot trwa ok. 7 s)
START_OBS_WITH_F9 = False # Zmień na True tylko wtedy, gdy OBS nie nagrywa jeszcze przed startem

# --- Natywna obsługa klawiatury Windows ze sprzętowym scan code ---
user32 = ctypes.WinDLL("user32", use_last_error=True)

INPUT_KEYBOARD = 1
KEYEVENTF_EXTENDEDKEY = 0x0001
KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_UNICODE = 0x0004
MAPVK_VK_TO_VSC = 0

VK_CONTROL = 0x11
VK_RETURN = 0x0D
VK_HOME = 0x24
VK_DOWN = 0x28
VK_P = 0x50
VK_F9 = 0x78

ULONG_PTR = ctypes.c_ulonglong if ctypes.sizeof(ctypes.c_void_p) == 8 else ctypes.c_ulong


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [
        ("dx", wintypes.LONG),
        ("dy", wintypes.LONG),
        ("mouseData", wintypes.DWORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ULONG_PTR),
    ]


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk", wintypes.WORD),
        ("wScan", wintypes.WORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ULONG_PTR),
    ]


class HARDWAREINPUT(ctypes.Structure):
    _fields_ = [
        ("uMsg", wintypes.DWORD),
        ("wParamL", wintypes.WORD),
        ("wParamH", wintypes.WORD),
    ]


class _INPUT_UNION(ctypes.Union):
    _fields_ = [
        ("mi", MOUSEINPUT),
        ("ki", KEYBDINPUT),
        ("hi", HARDWAREINPUT),
    ]


class INPUT(ctypes.Structure):
    _fields_ = [
        ("type", wintypes.DWORD),
        ("union", _INPUT_UNION),
    ]


def send_vk(vk, extended=False, key_up=False):
    scan = user32.MapVirtualKeyW(vk, MAPVK_VK_TO_VSC)
    flags = 0
    if extended:
        flags |= KEYEVENTF_EXTENDEDKEY
    if key_up:
        flags |= KEYEVENTF_KEYUP
    inp = INPUT(
        type=INPUT_KEYBOARD,
        union=_INPUT_UNION(
            ki=KEYBDINPUT(wVk=vk, wScan=scan, dwFlags=flags, time=0, dwExtraInfo=0)
        ),
    )
    user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(INPUT))


def tap_vk(vk, extended=False):
    send_vk(vk, extended=extended, key_up=False)
    time.sleep(0.01)
    send_vk(vk, extended=extended, key_up=True)


def tap_combo(*vks_with_ext):
    for vk, ext in vks_with_ext:
        send_vk(vk, extended=ext, key_up=False)
        time.sleep(0.015)
    for vk, ext in reversed(vks_with_ext):
        send_vk(vk, extended=ext, key_up=True)
        time.sleep(0.015)


def type_unicode(text, interval=0.02):
    for ch in text:
        code = ord(ch)
        down = INPUT(
            type=INPUT_KEYBOARD,
            union=_INPUT_UNION(
                ki=KEYBDINPUT(wVk=0, wScan=code, dwFlags=KEYEVENTF_UNICODE, time=0, dwExtraInfo=0)
            ),
        )
        up = INPUT(
            type=INPUT_KEYBOARD,
            union=_INPUT_UNION(
                ki=KEYBDINPUT(
                    wVk=0,
                    wScan=code,
                    dwFlags=KEYEVENTF_UNICODE | KEYEVENTF_KEYUP,
                    time=0,
                    dwExtraInfo=0,
                )
            ),
        )
        user32.SendInput(1, ctypes.byref(down), ctypes.sizeof(INPUT))
        time.sleep(0.005)
        user32.SendInput(1, ctypes.byref(up), ctypes.sizeof(INPUT))
        time.sleep(interval)


def get_active_window_title():
    hwnd = user32.GetForegroundWindow()
    length = user32.GetWindowTextLengthW(hwnd)
    buf = ctypes.create_unicode_buffer(length + 1)
    user32.GetWindowTextW(hwnd, buf, length + 1)
    return buf.value


def get_clean_env():
    env = os.environ.copy()
    for key in list(env.keys()):
        if key.startswith(("VSCODE_", "TERM")):
            env.pop(key, None)
    return env


def spawn_detached(cmd, cwd):
    flags = 0
    if os.name == "nt":
        flags = (
            subprocess.DETACHED_PROCESS
            | subprocess.CREATE_NEW_PROCESS_GROUP
            | subprocess.CREATE_NO_WINDOW
        )
    subprocess.Popen(
        cmd,
        cwd=cwd,
        env=get_clean_env(),
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=flags,
        close_fds=True,
    )


def run_worker(base_dir, target_script):
    # Czas na wciśnięcie Ctrl+J (terminal jest już bezczynny, więc nie wróci)
    time.sleep(COUNTDOWN_SECONDS)
    screen_w, screen_h = pyautogui.size()

    # 1. Jeśli aktywna jest inna karta niż warsaw3.py, przełącz na warsaw3.py
    if SCRIPT_NAME.lower() not in get_active_window_title().lower():
        tap_combo((VK_CONTROL, False), (VK_P, False))
        time.sleep(0.35)
        type_unicode(SCRIPT_NAME, interval=0.02)
        time.sleep(0.25)
        tap_vk(VK_RETURN)
        time.sleep(0.7)

    # 2. Kliknięcie w obszar kodu po lewej (x=260), aby edytor przejął fokus klawiatury
    pyautogui.click(260, 300)
    time.sleep(0.15)

    # 3. Skok na samą górę pliku (Ctrl + Home) i odsunięcie kursora poza kadr
    tap_combo((VK_CONTROL, False), (VK_HOME, True))
    pyautogui.moveTo(screen_w - 5, screen_h // 2)
    time.sleep(0.25)

    # 4. Opcjonalny start nagrywania w OBS (F9)
    if START_OBS_WITH_F9:
        tap_vk(VK_F9)
        time.sleep(0.3)

    # 5. Płynne przewijanie widoku edytora od 1. do ostatniej linii (Ctrl + Down)
    send_vk(VK_CONTROL, extended=False, key_up=False)
    time.sleep(0.02)
    try:
        for _ in range(SCROLL_LINES):
            tap_vk(VK_DOWN, extended=True)
            time.sleep(SCROLL_DELAY)
    finally:
        send_vk(VK_CONTROL, extended=False, key_up=True)

    time.sleep(0.3)

    # 6. Uruchomienie animacji warsaw3.py w czystym oknie bez konsoli
    python_exe = sys.executable
    if os.name == "nt":
        pythonw_exe = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
        if os.path.exists(pythonw_exe):
            python_exe = pythonw_exe

    spawn_detached([python_exe, target_script], base_dir)


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    target_script = os.path.join(base_dir, SCRIPT_NAME)

    if not os.path.exists(target_script):
        print(f"Nie znaleziono pliku: {target_script}")
        return

    if "--worker" not in sys.argv:
        pythonw_exe = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
        if not os.path.exists(pythonw_exe):
            pythonw_exe = sys.executable

        spawn_detached([pythonw_exe, os.path.abspath(__file__), "--worker"], base_dir)
        print("Wciśnij Ctrl+J — start za 4 s...")
        return

    run_worker(base_dir, target_script)


if __name__ == "__main__":
    main()
