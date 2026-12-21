# nosql-helper

Hotkey (Ctrl+Alt) copies the active editor file, sends it to an LLM and puts the MongoDB code in the clipboard. Then Ctrl+V.

## Install on a new PC (Windows)

1. Install Python 3 (https://www.python.org/downloads/), tick "Add python.exe to PATH".
2. Install Git and GitHub CLI, then log in (the repo is private):
   ```powershell
   winget install Git.Git GitHub.cli
   gh auth login
   ```
3. Clone and install:
   ```powershell
   gh repo clone massoniwe/nosql-helper
   cd nosql-helper
   powershell -ExecutionPolicy Bypass -File install.ps1
   ```
   The script installs the dependencies, asks for the API key (saved to `secrets.ps1`, which is not in git) and creates the `NoSQL Helper` shortcut on the desktop.
4. Launch the shortcut (a minimized PowerShell window appears), open the task in VS Code, press Ctrl+Alt, wait for the high beep, press Ctrl+V.

## Settings

Env vars, set in `run.ps1`: `LLM_BASE_URL`, `LLM_MODEL`, `HELPER_HOTKEY` (default `ctrl+alt`), `HELPER_SELECT_ALL` (`0` = copy only the selection).

To stop: close the PowerShell window.
