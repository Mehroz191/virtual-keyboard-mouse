import pyautogui

class CursorMap:
    def __init__(self, region=(0.20, 0.15, 0.80, 0.75), smoothing=0.35, deadzone=4):
        self.screen_w, self.screen_h = pyautogui.size()   # how big your screen is
        self.region = region          # the steering area (left, top, right, bottom), as fractions
        self.smoothing = smoothing    # move 35% of the way each time
        self.deadzone = deadzone      # ignore shakes smaller than 4 dots
        self.x = None                 # where the mouse is (smoothed)
        self.y = None
        self.last = None              # where we last really moved the mouse

    def update(self, hand_x, hand_y, frame_w, frame_h):
        left, top, right, bottom = self.region

        # 1. Where is the hand inside the steering area? (0 = left/top edge, 1 = right/bottom edge)
        nx = (hand_x / frame_w - left) / (right - left)
        ny = (hand_y / frame_h - top) / (bottom - top)
        nx = min(max(nx, 0), 1)       # don't go outside 0..1
        ny = min(max(ny, 0), 1)

        # 2. Stretch it to the screen (stay 1 dot away from the corners: that's the emergency brake zone)
        target_x = 1 + nx * (self.screen_w - 3)
        target_y = 1 + ny * (self.screen_h - 3)

        # 3. Smoothing: move only part of the way
        if self.x is None:
            self.x, self.y = target_x, target_y
        else:
            self.x += self.smoothing * (target_x - self.x)
            self.y += self.smoothing * (target_y - self.y)
        new = (int(self.x), int(self.y))

        # 4. Deadzone: if it only moved a tiny bit, don't bother
        if self.last and abs(new[0] - self.last[0]) < self.deadzone and abs(new[1] - self.last[1]) < self.deadzone:
            return None
        self.last = new
        return new

