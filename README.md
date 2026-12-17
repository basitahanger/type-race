# TYPE//RACE

**Test your speed. Improve your accuracy.**

TYPE//RACE is a desktop typing speed test built with Python and Tkinter. A random passage appears, you press **Start Test**, and you have 60 seconds to type it. The app measures your words per minute (WPM), accuracy, correct and incorrect characters, and time taken.

## Features

- 12 different passages, chosen at random (never the same one twice in a row)
- 60-second countdown timer that keeps the window responsive
- Live colored feedback: correct characters in magenta, mistakes highlighted, next character underlined
- Live statistics: time left, WPM, accuracy, correct and incorrect characters
- Passage progress bar
- Results panel with final WPM, accuracy, character counts and time taken
- Typing is locked before the test starts and after it ends; pasting is blocked
- Reset to retry the same passage, or try another passage
- Soft pink / magenta / charcoal design (`#F4D4E6`, `#CC498F`, `#202020`)

## Technologies used

- Python 3.8 or newer
- Tkinter (included with Python, no `pip install` needed)
- Standard library only (`time`, `random`)

## Project structure

```text
type-race/
├── main.py           # window, UI, timer, typing checks, calculations, results
├── passages.py       # the typing passages and get_random_passage()
├── README.md
├── requirements.txt  # no external packages (explains why)
├── .gitignore
└── assets/
    └── README.md     # reserved for icons, fonts, screenshots
```

## Installation

1. Install Python 3 from <https://www.python.org/downloads/>. On Windows, tick **"Add Python to PATH"** and keep **tcl/tk and IDLE** selected in the installer.
2. Open a terminal in the `type-race` folder.
3. Create a virtual environment (optional but recommended):

**Git Bash (Windows)**

```bash
python -m venv .venv
source .venv/Scripts/activate
```

**PowerShell (Windows)**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell says scripts are disabled, run this once and try again:

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

There is nothing to install with pip. `requirements.txt` only documents that.

## How to run

```bash
python main.py
```

(Use `python3 main.py` on macOS / Linux.)

## How WPM and accuracy are calculated

**WPM** uses the standard rule that one "word" is 5 characters:

```text
wpm = (correct_characters / 5) / elapsed_minutes
```

**Accuracy** is the share of typed characters that were correct:

```text
accuracy = (correct_characters / total_typed_characters) * 100
```

- A character is correct only if it matches the target character at the same position.
- Characters you have not reached yet are not counted as errors.
- If no time has passed or nothing has been typed, the result is 0 (no division by zero).
- Accuracy is based on the text currently in the box, so a mistake you fix with Backspace is no longer counted.

## How the `after()` timer works

Tkinter windows run an event loop, so you must never use `time.sleep()` in a GUI. It would freeze the window. Instead, TYPE//RACE uses `root.after(milliseconds, function)`, which asks Tkinter to call a function later while the window stays responsive.

1. `start_test()` records `time.monotonic()` as the start time and calls `update_timer()`.
2. `update_timer()` works out the real elapsed time from timestamps. `after()` is not perfectly exact, so the app never assumes a callback arrived on time.
3. If time remains, `update_timer()` schedules itself again with `after()` and stores the returned id in `self.timer_id`. It ticks every 200 ms so the countdown and the timeout feel accurate.
4. When time runs out, or the passage is completed, `finish_test()` stops the loop.
5. `cancel_timer()` calls `after_cancel(self.timer_id)`, so reset and finish never leave an old callback behind.
6. `start_test()` ignores clicks while a test is already running, so two timer loops can never exist at once.

## Ideas to extend it

- Add a difficulty or time-limit selector (change `TIME_LIMIT_SECONDS`)
- Save a best score to a file
- Add more passages in `passages.py`
