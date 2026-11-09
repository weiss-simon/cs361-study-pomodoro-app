# Pomodoro Study App

This is my CS361 project. It uses Python and Tkinter to help students study in blocks and keep a record of completed study sessions.

## Run

Install Python 3 with Tkinter. Open a terminal in this folder and run:

```
python main.py
```

On Windows, `py main.py` also works. On Linux, you may need to use `python3` and install your distribution's Tkinter package. No pip packages are required.

## Features

- Start, pause, and resume study and break timers.
- Start the break automatically when studying finishes.
- Start the next study session manually after the break.
- Change study time (1–120 whole minutes) and break time (1–60 whole minutes).
- Choose a 25/5 or 50/10 preset, then save it.
- View completed study sessions, newest first.
- Read optional Help instructions.

Settings stay locked while a timer is active or paused. Navigation does not stop the timer. Leaving Settings discards edits that were not saved.

Completed study sessions and settings are stored in `data/study_data.json` next to the code. Breaks and unfinished sessions are not added to history. Closing the app ends an unfinished timer. Keep the computer awake while using the timer.

If saving history fails, the app shows a retry button. Retry before closing, or the unsaved session will be lost. If the saved file cannot be read, the app shows an error and preserves it instead of replacing it.

## Files

- `main.py`: window, screens, and session transitions.
- `timer.py`: countdown and pause/resume logic.
- `study_data.py`: settings validation and local storage.
- `test_app.py`: automated logic tests using temporary data.
- `ASSIGNMENT_5_GUIDE.md`: testing, recording, and submission steps.

## Tests

```
python -m unittest -v
```

These tests do not open the window. Run the manual checks in the assignment guide as well.

## Later work

Daily goals, statistics, CSV export, study rooms, and the session-percentage microservice are planned for later milestones.
