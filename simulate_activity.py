import pyautogui
import time
import random
import sys

# Configuration
DURATION_SECONDS = 3600  # 1 hour
MIN_INTERVAL = 0.5       # Minimum seconds between actions
MAX_INTERVAL = 2.0       # Maximum seconds between actions

# Fail-safe: moving mouse to upper-left corner will abort the script
pyautogui.FAILSAFE = True

def main():
    
    start_time = time.time()
    screen_width, screen_height = pyautogui.size()
    
    # Safe keys to press (avoiding shortcuts like Cmd+Q, Alt+F4)
    keys = ['shift', 'ctrl', 'alt', 'left', 'right', 'up', 'down', 'space']
    
    try:
        while time.time() - start_time < DURATION_SECONDS:
            # 50% chance to move mouse, 50% chance to press a key
            if random.random() < 0.5:
                # Random coordinates
                x = random.randint(0, screen_width - 1)
                y = random.randint(0, screen_height - 1)
                
                # Move mouse (duration makes it look more human/smooth)
                move_duration = random.uniform(0.1, 0.5)
                pyautogui.moveTo(x, y, duration=move_duration)

            else:
                # Press a random key
                key = random.choice(keys)
                pyautogui.press(key)

            
            # Wait for a random interval
            time.sleep(random.uniform(MIN_INTERVAL, MAX_INTERVAL))
            
    except pyautogui.FailSafeException:
        pass
    except KeyboardInterrupt:
        pass
    


if __name__ == "__main__":
    main()
