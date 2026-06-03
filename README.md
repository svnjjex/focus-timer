# Focus Timer

A Pomodoro-style CLI timer with session stats.

## Usage

```bash
# Default: 25-min work + 5-min break
python timer.py

# Custom durations
python timer.py --work 50 --break 10

# Show today's and all-time stats
python timer.py --stats
```

## How it works

- Runs work and break countdowns with a live progress bar
- Saves each completed work session to `sessions.json`
- Press **Ctrl+C** during a break (or at the session-end prompt) to quit and see your stats

## Requirements

Python 3.7+, no external dependencies.
