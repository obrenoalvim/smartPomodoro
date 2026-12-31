<div align="center">

<img src="logo.png" alt="Smart Pomodoro logo" width="160">

# Smart Pomodoro

**A Pomodoro timer that waits until you actually stop.**<br>
It detects real mouse and keyboard activity and only notifies you to take a break when you have stopped working.

[![CI](https://github.com/obrenoalvim/smartPomodoro/actions/workflows/ci.yml/badge.svg)](https://github.com/obrenoalvim/smartPomodoro/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux-lightgrey)](#installation)
[![GitHub stars](https://img.shields.io/github/stars/obrenoalvim/smartPomodoro?style=flat&logo=github&color=e5484d)](https://github.com/obrenoalvim/smartPomodoro/stargazers)

**English** · [Português](README.pt.md)

[How it works](#how-it-works) · [Installation](#installation) · [Usage](#usage) · [Configuration](#configuration) · [FAQ](#faq)

<img src=".github/social-preview.png" alt="smartPomodoro: A Pomodoro that knows when you are working." width="860">

</div>

---

Most Pomodoro apps interrupt you exactly when the timer ends. Smart Pomodoro waits until you actually stop, and credits the extra time you worked as a longer break.

## How it works

1. The 25-minute focus timer starts normally.
2. When it ends, the app checks whether you are still active.
3. If you are active, it switches to **Extension** mode, and the extra time accumulates.
4. After `N` seconds without input, the break notification appears.
5. The break is the base duration plus a bonus proportional to the extra time.

## Installation

### Windows

```bash
pip install pynput pystray Pillow
```

```bash
pythonw pomodoro_windows.py
```

### Linux / Ubuntu

```bash
pip install pynput pystray Pillow
sudo apt install python3-tk
python3 pomodoro_linux.py
```

> **pynput permissions (if it does not work):**
> ```bash
> sudo usermod -aG input $USER  # log out and back in afterwards
> ```

## Usage

- The app opens its window and a system tray icon
- Click the tray icon to show or hide the window
- Closing the window quits the app
- Click **⚙** to toggle settings
- The tray icon changes color by state:
  - 🔵 Focus
  - 🟠 Extension
  - 🟢 Break
  - ⚫ Paused

## Configuration

| Parameter | Default | Description |
|-----------|---------|-------------|
| `foco_minutos` | `25` | Focus duration in minutes |
| `descanso_base_minutos` | `5` | Base break duration in minutes |
| `inatividade_segundos` | `8` | Seconds without input to trigger the break |
| `fator_bonus` | `0.25` | Break bonus multiplier for extra time |
| `som_ativado` | `true` | Enable/disable the notification sound |

**Config is saved at:**
- Windows: `%APPDATA%\PomodoroInteligente\config.json`
- Linux: `~/.config/pomodoro_inteligente/config.json`

## Quick test

To validate the full flow without waiting 25 minutes:

1. Open the app
2. Click ⚙ and set **Foco (min)** to `0.1` (6 seconds)
3. Set **Inatividade (s)** to `3`
4. Click outside to save
5. Click **Resetar**
6. Wait 6 seconds and the timer reaches zero
7. Move the mouse to enter **Extension** mode (orange icon)
8. Stop for 3 seconds and the break window appears
9. Click **Começar descanso** and the break timer starts
10. Wait for the break to end and it returns to focus

---

## FAQ

**Does it log what I type?**
No. The mouse and keyboard listeners only update the time of the last activity. The app never records which keys you press or where you click.

**Why does the timer not stop at zero?**
That is the point. At zero the app checks whether you are still working. If you are, it enters Extension mode and counts the extra time toward a longer break.

**Which systems does it support?**
Windows and Linux, each with its own script (`pomodoro_windows.py` and `pomodoro_linux.py`).

**Where is my configuration stored?**
In `%APPDATA%\PomodoroInteligente\config.json` on Windows and `~/.config/pomodoro_inteligente/config.json` on Linux.

## More desktop tools by the same author

- [**claude-usage-tray**](https://github.com/obrenoalvim/claude-usage-tray): a Windows tray icon with your Claude Code 5-hour usage.
- [**win-mute**](https://github.com/obrenoalvim/win-mute): a PowerShell toolkit that turns off Windows AI, telemetry and bloatware.
- [**rigdeck**](https://github.com/obrenoalvim/rigdeck): a Stream Deck with no hardware, controlled from your phone.

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidelines. See also the [changelog](CHANGELOG.md).

## License

MIT, see [LICENSE](LICENSE).

---

<div align="center">

If Smart Pomodoro stopped interrupting your flow, a ⭐ helps other people find it.

<sub>**Topics:** pomodoro · pomodoro-timer · focus-timer · productivity · idle-detection · activity-detection · system-tray · pynput · pystray · python · windows · linux</sub>

</div>
