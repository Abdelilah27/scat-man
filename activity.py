#!/usr/bin/env python3
"""
Humanized Activity Script
=========================
Three parallel behaviors:
  1. Continuous humanized mouse movement (small offsets, Bézier-like easing)
  2. Every 60 s → type a random word (5-20 lowercase letters only)
  3. Timed sequence of Cmd+Arrow keyboard shortcuts

Usage:
  python3 activity.py              # run for real
  python3 activity.py --dry-run    # print actions instead of executing
"""

import pyautogui
import random
import string
import threading
import time
import sys

# ──────────────────────────────────────────────
# Configuration
# ──────────────────────────────────────────────
pyautogui.FAILSAFE = True  # move mouse to top-left corner to abort

DRY_RUN = "--dry-run" in sys.argv

# ──────────────────────────────────────────────
# Command schedule  (wait_seconds, action_description, action_callable)
# ──────────────────────────────────────────────
COMMAND_SCHEDULE = [
    # Step 1 – wait 3 min then Cmd+→
    (3 * 60, "Cmd + Right Arrow"),
    # Step 2 – wait 3 min then Cmd+→
    (3 * 60, "Cmd + Right Arrow"),
    # Step 3 – wait 3 min then Cmd+→
    (3 * 60, "Cmd + Right Arrow"),
    # Step 4 – wait 3 min then Cmd+↑
    (3 * 60, "Cmd + Up Arrow"),
    # Step 5 – wait 1 min then Cmd+→
    (1 * 60, "Cmd + Right Arrow"),
    # Step 6 – wait 1 min then Cmd+↓
    (1 * 60, "Cmd + Down Arrow"),
    # Step 7 – wait 3 min then Cmd+→
    (3 * 60, "Cmd + Right Arrow"),
    # Step 8 – wait 3 min then Cmd+→
    (3 * 60, "Cmd + Right Arrow"),
    # Step 9 – wait 3 min then 6× Cmd+← (each 3 s apart)
    (3 * 60, "6x Cmd + Left Arrow (3s apart)"),
]

# Map description → actual key combo(s)
def execute_command(description: str):
    """Execute a macOS keyboard shortcut based on description."""
    if DRY_RUN:
        print(f"  [DRY-RUN] Would execute: {description}")
        return

    if description == "Cmd + Right Arrow":
        pyautogui.hotkey("command", "right")
    elif description == "Cmd + Up Arrow":
        pyautogui.hotkey("command", "up")
    elif description == "Cmd + Down Arrow":
        pyautogui.hotkey("command", "down")
    elif description == "Cmd + Left Arrow":
        pyautogui.hotkey("command", "left")
    elif description == "6x Cmd + Left Arrow (3s apart)":
        for i in range(6):
            pyautogui.hotkey("command", "left")
            print(f"    ↳ Cmd+←  ({i+1}/6)")
            if i < 5:
                time.sleep(3)
    else:
        print(f"  ⚠ Unknown command: {description}")


# ──────────────────────────────────────────────
# Shared stop event
# ──────────────────────────────────────────────
stop_event = threading.Event()


# ──────────────────────────────────────────────
# Thread 1: Humanized Mouse Movement
# ──────────────────────────────────────────────
def mouse_movement_loop():
    """Move the mouse by small random offsets to look human."""
    screen_w, screen_h = pyautogui.size()

    while not stop_event.is_set():
        # Small offset: ±5–50 px on each axis
        dx = random.randint(-50, 50)
        dy = random.randint(-50, 50)

        # Keep within screen bounds
        cur_x, cur_y = pyautogui.position()
        new_x = max(5, min(screen_w - 5, cur_x + dx))
        new_y = max(5, min(screen_h - 5, cur_y + dy))

        duration = random.uniform(0.2, 0.8)

        if DRY_RUN:
            print(f"  [DRY-RUN] Mouse move to ({new_x}, {new_y}) over {duration:.2f}s")
        else:
            pyautogui.moveTo(new_x, new_y, duration=duration, tween=pyautogui.easeInOutQuad)

        # Wait 2–5 s between moves; occasionally pause longer (idle moment)
        if random.random() < 0.15:
            pause = random.uniform(8, 12)
        else:
            pause = random.uniform(2, 5)

        # Use stop_event.wait so we can exit promptly
        stop_event.wait(timeout=pause)


# ──────────────────────────────────────────────
# Thread 2: Random Word Typing (every 60 s)
# ──────────────────────────────────────────────
def typing_loop():
    """Every 60 seconds, press 'shift' a random number of times (1-15)."""
    while not stop_event.is_set():
        # Wait 60 seconds (interruptible)
        stop_event.wait(timeout=60)
        if stop_event.is_set():
            break

        count = random.randint(1, 15)

        if DRY_RUN:
            print(f"  [DRY-RUN] Would press 'shift' x{count}")
        else:
            for i in range(count):
                pyautogui.press('shift')
                time.sleep(random.uniform(0.05, 0.15))
            print(f"  ⌨ Pressed 'shift' x{count}")


# ──────────────────────────────────────────────
# Thread 3 (main): Command Sequence
# ──────────────────────────────────────────────
def command_sequence():
    """Execute the timed command schedule, then signal stop."""
    for step_num, (wait_secs, description) in enumerate(COMMAND_SCHEDULE, start=1):
        mins = wait_secs / 60
        print(f"\n⏳ Step {step_num}/9 — waiting {mins:.0f} min before: {description}")

        # Interruptible wait
        stop_event.wait(timeout=wait_secs)
        if stop_event.is_set():
            print("  (aborted)")
            return

        print(f"▶ Executing: {description}")
        execute_command(description)

    print("\n✅ Command sequence complete.")


# ──────────────────────────────────────────────
# Main
# ──────────────────────────────────────────────
def main():
    mode_label = "DRY-RUN" if DRY_RUN else "LIVE"
    print(f"{'='*50}")
    print(f"  Humanized Activity Script  [{mode_label}]")
    print(f"{'='*50}")
    print("Move mouse to top-left corner to trigger fail-safe.\n")

    # Start background threads
    mouse_thread = threading.Thread(target=mouse_movement_loop, daemon=True)
    typing_thread = threading.Thread(target=typing_loop, daemon=True)

    mouse_thread.start()
    typing_thread.start()

    try:
        # Run command sequence on main thread (so Ctrl+C works)
        command_sequence()
    except (KeyboardInterrupt, pyautogui.FailSafeException) as e:
        print(f"\n🛑 Stopped: {e}")
    finally:
        stop_event.set()
        mouse_thread.join(timeout=2)
        typing_thread.join(timeout=2)
        print("Done. All threads stopped.")


if __name__ == "__main__":
    main()
