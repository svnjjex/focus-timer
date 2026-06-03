"""
Focus Timer — Pomodoro-style CLI timer with session stats.

Usage:
  python timer.py              # 25-min work + 5-min break (default)
  python timer.py --work 50 --break 10
  python timer.py --stats      # show today's and all-time stats
"""

import argparse
import json
import sys
import time
from datetime import date, datetime
from pathlib import Path

STATS_FILE = Path(__file__).parent / "sessions.json"
BAR_WIDTH = 40


# ── terminal helpers ──────────────────────────────────────────────────────────

def color(text: str, code: int) -> str:
    return f"\033[{code}m{text}\033[0m"

def red(t):    return color(t, 31)
def green(t):  return color(t, 32)
def yellow(t): return color(t, 33)
def cyan(t):   return color(t, 36)
def bold(t):   return color(t, 1)


def progress_bar(elapsed: int, total: int) -> str:
    filled = int(BAR_WIDTH * elapsed / total)
    bar = "█" * filled + "░" * (BAR_WIDTH - filled)
    pct = int(100 * elapsed / total)
    return f"[{bar}] {pct:3d}%"


def countdown(label: str, minutes: int, color_fn) -> None:
    total = minutes * 60
    print()
    try:
        for elapsed in range(total + 1):
            remaining = total - elapsed
            m, s = divmod(remaining, 60)
            bar = progress_bar(elapsed, total)
            line = f"  {color_fn(label)}  {bold(f'{m:02d}:{s:02d}')}  {bar}"
            print(f"\r{line}", end="", flush=True)
            if elapsed < total:
                time.sleep(1)
    except KeyboardInterrupt:
        print(f"\n\n  {yellow('Timer interrupted.')}")
        raise
    print()  # newline after bar completes


# ── stats ─────────────────────────────────────────────────────────────────────

def load_stats() -> dict:
    if STATS_FILE.exists():
        with open(STATS_FILE) as f:
            return json.load(f)
    return {"sessions": []}


def save_session(work_minutes: int) -> None:
    data = load_stats()
    data["sessions"].append({
        "date": date.today().isoformat(),
        "ts": datetime.now().isoformat(timespec="seconds"),
        "work_minutes": work_minutes,
    })
    with open(STATS_FILE, "w") as f:
        json.dump(data, f, indent=2)


def show_stats() -> None:
    data = load_stats()
    sessions = data["sessions"]
    if not sessions:
        print(yellow("  No sessions recorded yet. Run a timer first!"))
        return

    today = date.today().isoformat()
    today_sessions = [s for s in sessions if s["date"] == today]
    today_mins = sum(s["work_minutes"] for s in today_sessions)

    total_sessions = len(sessions)
    total_mins = sum(s["work_minutes"] for s in sessions)

    print()
    print(bold("  ── Focus Stats ──────────────────────"))
    print(f"  Today            {green(str(len(today_sessions)))} session(s)  "
          f"{green(str(today_mins))} min focused")
    print(f"  All time         {cyan(str(total_sessions))} session(s)  "
          f"{cyan(str(total_mins))} min focused  "
          f"({cyan(f'{total_mins // 60}h {total_mins % 60}m')})")

    # last 5 sessions
    print()
    print(bold("  ── Recent Sessions ──────────────────"))
    for s in reversed(sessions[-5:]):
        print(f"  {s['ts']}   {s['work_minutes']} min")
    print()


# ── main ──────────────────────────────────────────────────────────────────────

def run(work: int, break_: int) -> None:
    print()
    print(bold(f"  🍅  Focus Timer  —  {work}min work / {break_}min break"))
    print(f"  {yellow('Ctrl+C')} to quit at any time.\n")

    session = 0
    while True:
        session += 1
        print(f"  {bold(f'Session {session}')}  starting…")

        try:
            countdown("FOCUS", work, green)
        except KeyboardInterrupt:
            print(yellow("  Quitting without saving.\n"))
            sys.exit(0)

        save_session(work)
        print(f"  {green('✓')} Session saved! ({work} min)")

        try:
            countdown("BREAK ", break_, cyan)
        except KeyboardInterrupt:
            print(yellow("  Break skipped.\n"))
            sys.exit(0)

        print(f"\n  {bold('Break over!')} Press Enter for another round, or Ctrl+C to quit.")
        try:
            input()
        except (KeyboardInterrupt, EOFError):
            print(yellow("\n  Done for now. Great work!\n"))
            show_stats()
            sys.exit(0)


def main() -> None:
    parser = argparse.ArgumentParser(description="Pomodoro focus timer with session stats.")
    parser.add_argument("--work",   type=int, default=25, metavar="MIN", help="Work duration in minutes (default 25)")
    parser.add_argument("--break",  type=int, default=5,  metavar="MIN", help="Break duration in minutes (default 5)",
                        dest="break_")
    parser.add_argument("--stats",  action="store_true", help="Show session stats and exit")
    args = parser.parse_args()

    if args.stats:
        show_stats()
    else:
        run(args.work, args.break_)


if __name__ == "__main__":
    main()
