import os
import re
import sys
import threading
import time
import winsound

import keyboard
import pyperclip
import requests

HOTKEY = os.getenv("HELPER_HOTKEY", "shift+alt")
SELECT_ALL = os.getenv("HELPER_SELECT_ALL", "1") == "1"
API_KEY = os.getenv("LLM_API_KEY", "")
BASE_URL = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/")
MODEL = os.getenv("LLM_MODEL", "gpt-4o")

SYSTEM_PROMPT = (
    "You are an expert in MongoDB. The user sends a task description. "
    "Reply ONLY with the code that solves it (mongosh / JavaScript syntax: "
    "db.collection.find / aggregate / updateMany etc.). "
    "No explanations, no markdown fences. Brief comments in code are allowed."
)

busy = threading.Lock()


def beep(ok: bool) -> None:
    winsound.Beep(1200 if ok else 400, 120)


def wait_modifiers_released() -> None:
    deadline = time.time() + 3
    while time.time() < deadline and any(
        keyboard.is_pressed(k) for k in ("shift", "alt", "ctrl")
    ):
        time.sleep(0.02)
    time.sleep(0.05)


def grab_task() -> str:
    wait_modifiers_released()
    pyperclip.copy("")
    if SELECT_ALL:
        keyboard.send("ctrl+a")
        time.sleep(0.05)
    keyboard.send("ctrl+c")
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


if __name__ == "__main__":
    if not API_KEY:
        sys.exit("Set LLM_API_KEY environment variable first")
    keyboard.add_hotkey(HOTKEY, on_hotkey)
    print(f"Running. Hotkey: {HOTKEY}. Ctrl+C to exit.")
    keyboard.wait()
