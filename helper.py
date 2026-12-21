import ctypes
import os
import re
import sys
import threading
import time
import winsound

import pyperclip
import requests

HOTKEY = os.getenv("HELPER_HOTKEY", "ctrl+alt")
SELECT_ALL = os.getenv("HELPER_SELECT_ALL", "1") == "1"
API_KEY = os.getenv("LLM_API_KEY", "")
BASE_URL = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/")
MODEL = os.getenv("LLM_MODEL", "gpt-4o")

SYSTEM_PROMPT = (
    "You are an expert in MongoDB. The user sends the full contents of their "
    "editor file: a task description and possibly existing code (data setup, "
    "schemas, earlier solutions). Use the exact collection, field, variable and "
    "function names and the code style that already appear in the file; do not "
    "invent new names and do not repeat code that already exists. "
    "Reply ONLY with the new code that solves the task (mongosh / JavaScript "
    "syntax: db.collection.find / aggregate / updateMany etc.). "
    "No explanations, no markdown fences. Brief comments in code are allowed."
)

busy = threading.Lock()


def beep(ok: bool) -> None:
    winsound.Beep(1200 if ok else 400, 120)


def wait_modifiers_released() -> None:
    deadline = time.time() + 3
    user32 = ctypes.windll.user32
    while time.time() < deadline and any(
        user32.GetAsyncKeyState(k) & 0x8000 for k in (0x10, 0x11, 0x12)
    ):
        time.sleep(0.02)
    time.sleep(0.05)


def key_event(vk: int, up: bool = False) -> None:
    ctypes.windll.user32.keybd_event(vk, 0, 2 if up else 0, 0)


def tap(*vks: int) -> None:
    for vk in vks:
        key_event(vk)
    for vk in reversed(vks):
        key_event(vk, up=True)
    time.sleep(0.03)


def grab_task() -> str:
    # unassigned key tapped while Alt is held: stops VS Code from focusing the menu bar on Alt release
    tap(0xFF)
    wait_modifiers_released()
    pyperclip.copy("")
    if SELECT_ALL:
        tap(0x11, ord("A"))
        time.sleep(0.05)
    tap(0x11, ord("C"))
    if SELECT_ALL:
        # drop the select-all so Ctrl+V appends instead of replacing the file
        tap(0x11, 0x23)
    for _ in range(20):
        time.sleep(0.05)
        text = pyperclip.paste()
        if text:
            return text
    return ""


def ask_llm(task: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/chat/completions",
        headers={"Authorization": f"Bearer {API_KEY}"},
        json={
            "model": MODEL,
            "temperature": 0,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": task},
            ],
        },
        timeout=60,
    )
    resp.raise_for_status()
    answer = resp.json()["choices"][0]["message"]["content"].strip()
    match = re.search(r"```[a-zA-Z]*\n(.*?)```", answer, re.S)
    return match.group(1).strip() if match else answer


def run() -> None:
    if not busy.acquire(blocking=False):
        return
    try:
        old = pyperclip.paste()
        task = grab_task()
        if not task.strip():
            print("Nothing was copied from the active window", file=sys.stderr)
            pyperclip.copy(old)
            beep(False)
            return
        print(f"Task grabbed ({len(task)} chars), asking {MODEL}...")
        code = ask_llm(task)
        pyperclip.copy(code)
        print("Done, answer is in clipboard:\n" + code)
        beep(True)
    except Exception as e:
        print("Error:", e, file=sys.stderr)
        beep(False)
    finally:
        busy.release()


def on_hotkey() -> None:
    threading.Thread(target=run, daemon=True).start()


VK = {"shift": 0x10, "ctrl": 0x11, "alt": 0x12, "space": 0x20}


def vk_code(name: str) -> int:
    if name in VK:
        return VK[name]
    if len(name) == 1:
        return ord(name.upper())
    raise ValueError(f"Unknown key in hotkey: {name}")


def poll_hotkey(combo: str) -> None:
    keys = [vk_code(k.strip()) for k in combo.lower().split("+")]
    user32 = ctypes.windll.user32
    was_down = False
    while True:
        down = all(user32.GetAsyncKeyState(k) & 0x8000 for k in keys)
        if down and not was_down:
            print("Hotkey pressed")
            on_hotkey()
        was_down = down
        time.sleep(0.02)


if __name__ == "__main__":
    if not API_KEY:
        sys.exit("Set LLM_API_KEY environment variable first")
    print(f"Running. Hotkey: {HOTKEY}. Ctrl+C to exit.")
    try:
        poll_hotkey(HOTKEY)
    except KeyboardInterrupt:
        pass
