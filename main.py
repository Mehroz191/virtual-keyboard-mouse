import time
import tkinter as tk
import cv2
import pyautogui
from detector import Detector
from referee import Referee
from cursor_map import CursorMap
from actions import Actions
from keyboard_ui import Keyboard, ControlPanel

WINDOW = "Hands-free mouse"
HOLD_TO_START = 2.0       # hold pointing this many seconds to switch control ON

# ---------- Build all the parts ----------
detector = Detector()
referee = Referee()
# CHANGE 1: smaller steering area, so a small hand movement reaches the whole screen
actions = Actions(CursorMap(region=(0.30, 0.25, 0.70, 0.60)), pretend=False)
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

control_on = False        # starts PAUSED for safety
last_action = "-"
prev_time = time.time()
hold_start = None         # when you started holding pointing (while paused)


# ---------- The jobs the buttons and keys can do ----------
def toggle_control():
    global control_on, last_action, hold_start
    control_on = not control_on
    referee.reset()
    hold_start = None
    last_action = "control ON" if control_on else "paused"


def toggle_keyboard():
    if keyboard.winfo_viewable():
        keyboard.withdraw()
    else:
        keyboard.show()                     # CHANGE 2: always comes back in the same docked place


def quit_app():
    cap.release()
    cv2.destroyAllWindows()
    root.destroy()


# ---------- The windows ----------
root = tk.Tk()
root.withdraw()
keyboard = Keyboard(root)
keyboard.protocol("WM_DELETE_WINDOW", keyboard.withdraw)
keyboard.withdraw()
# CHANGE 3: the panel now has a third button, "Move keyboard"
panel = ControlPanel(root, on_pause=toggle_control, on_keyboard=toggle_keyboard, on_move=keyboard.move)
panel.protocol("WM_DELETE_WINDOW", quit_app)          # closing the panel quits the app


def write(img, text, y, color):
    cv2.putText(img, text, (10, y), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 4)
    cv2.putText(img, text, (10, y), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)


def step():
    global last_action, prev_time, hold_start

    ok, frame = cap.read()                                   # 1. LOOK
    if not ok:
        print("Camera not working")
        quit_app()
        return
    frame = cv2.flip(frame, 1)
    h, w = frame.shape[:2]

    label, conf, box = detector.detect(frame)                # 2. THINK
    stable, changed = referee.update(label)                  # 3. DOUBLE-CHECK

    # While paused, holding "pointing" for 2 seconds switches control on
    held = 0.0
    if not control_on:
        if stable == "pointing":
            if hold_start is None:
                hold_start = time.time()
            held = time.time() - hold_start
            if held >= HOLD_TO_START:
                toggle_control()
        else:
            hold_start = None

    if control_on:                                           # 4. ACT
        try:
            done = actions.handle(stable, changed, box, w, h)
            if done:
                last_action = done
        except pyautogui.FailSafeException:
            toggle_control()
            last_action = "EMERGENCY STOP"

    # 5. SHOW
    if box is not None:
        x1, y1, x2, y2 = map(int, box)
        cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 0, 0), 2)
        cv2.putText(frame, f"{label} {conf:.2f}", (x1, y1 - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 0), 2)
    left, top, right, bottom = actions.cursor.region
    cv2.rectangle(frame, (int(left * w), int(top * h)), (int(right * w), int(bottom * h)), (255, 255, 255), 1)

    now = time.time()
    fps = 1 / max(now - prev_time, 1e-6)
    prev_time = now
    if control_on:
        write(frame, "CONTROL: ON", 30, (0, 255, 0))
    elif hold_start is not None:
        write(frame, f"Keep pointing to start... {held:.1f} / {HOLD_TO_START:.0f} s", 30, (0, 255, 255))
    else:
        write(frame, "PAUSED - hold POINTING 2 s to start", 30, (0, 0, 255))
    write(frame, f"Gesture: {stable}", 60, (255, 255, 255))
    write(frame, f"Last action: {last_action}", 90, (0, 255, 255))
    write(frame, f"FPS: {fps:.0f}", h - 15, (255, 255, 255))

    small = cv2.resize(frame, (w * 3 // 4, h * 3 // 4))
    cv2.imshow(WINDOW, small)
    cv2.setWindowProperty(WINDOW, cv2.WND_PROP_TOPMOST, 1)

    # 6. BACKUP KEYS for you while testing (camera window must be active)
    key = cv2.waitKey(1) & 0xFF
    if key == ord("q"):
        quit_app()
        return
    if key == ord("p"):
        toggle_control()
    if key == ord("k"):
        toggle_keyboard()

    root.after(1, step)


root.after(1, step)
root.mainloop()