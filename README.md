# nosql-helper

Hotkey (Ctrl+Alt) copies the active editor file, sends it to an LLM and puts the MongoDB code in the clipboard. Then Ctrl+V.

## One-line install (Windows, PowerShell)

Public repo:
```powershell
irm https://raw.githubusercontent.com/massoniwe/nosql-helper/main/bootstrap.ps1 | iex
```
Private repo (needs `gh auth login` once):
```powershell
(gh api repos/massoniwe/nosql-helper/contents/bootstrap.ps1 -H "Accept: application/vnd.github.raw") -join "`n" | iex
```
It installs Python if missing, downloads the project to `%USERPROFILE%\nosql-helper`, asks for the API key and creates the desktop shortcut.

## Install on a new PC manually (Windows)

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
4. Launch the shortcut (a PowerShell window appears, two short beeps mean it is running), open the task in VS Code, press Ctrl+Alt, wait for the high beep, press Ctrl+V.

## Settings

Env vars, set in `run.ps1`: `LLM_BASE_URL`, `LLM_MODEL`, `HELPER_HOTKEY` (default `ctrl+alt`), `HELPER_SELECT_ALL` (`0` = copy only the selection).

To stop: close the PowerShell window.
