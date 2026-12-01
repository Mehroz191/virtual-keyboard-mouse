import time
import pyautogui

pyautogui.PAUSE = 0
pyautogui.FAILSAFE = True      # emergency brake: push the real mouse into a corner

ONE_SHOT = {"click", "left click", "right click", "zoom in", "zoom out"}   # "do it once" gestures


class Actions:
    def __init__(self, cursor, pretend=True, cooldown=0.6, scroll_every=0.1, scroll_amount=120):
        self.cursor = cursor               # the map from Lesson 3
        self.pretend = pretend             # True = only print, don't really click
        self.cooldown = cooldown           # wait at least 0.6 s between the same click
        self.scroll_every = scroll_every   # while scrolling, scroll every 0.1 s
        self.scroll_amount = scroll_amount # 120 = one "notch" of a mouse wheel on Windows
        self.last_time = {}                # when each click last happened
        self.last_scroll = 0

    def handle(self, gesture, changed, box, frame_w, frame_h):
        now = time.time()

        # ---------- POINTING: move the mouse ----------
        if gesture == "pointing" and box is not None:
            hand_x = (box[0] + box[2]) / 2
            hand_y = (box[1] + box[3]) / 2
            pos = self.cursor.update(hand_x, hand_y, frame_w, frame_h)
            if pos:
                pyautogui.moveTo(pos[0], pos[1])
            return None

        # ---------- "DO IT ONCE" gestures ----------
        if gesture in ONE_SHOT:
            if not changed:
                return None                                   # already did it: wait for a new gesture
            if now - self.last_time.get(gesture, 0) < self.cooldown:
                return None                                   # too soon after the last one
            self.last_time[gesture] = now

            if self.pretend:
                print("PRETEND:", gesture)
            elif gesture == "click":
                pyautogui.click()
            elif gesture == "left click":
                pyautogui.doubleClick()
            elif gesture == "right click":
                pyautogui.rightClick()
            elif gesture == "zoom in":
                pyautogui.hotkey("ctrl", "=")                 # Ctrl and = together: zoom in
            elif gesture == "zoom out":
                pyautogui.hotkey("ctrl", "-")                 # Ctrl and - together: zoom out
            return gesture

        # ---------- "KEEP DOING IT": scrolling ----------
        if gesture in ("scroll up", "scroll down"):
            if changed or now - self.last_scroll >= self.scroll_every:
                self.last_scroll = now
                amount = self.scroll_amount if gesture == "scroll up" else -self.scroll_amount
                if self.pretend:
                    print("PRETEND:", gesture)
                else:
                    pyautogui.scroll(amount)
                return gesture

        return None                                           # no hand, or nothing to do