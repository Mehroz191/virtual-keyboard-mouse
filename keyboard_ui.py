import ctypes
import tkinter as tk
import pyautogui

ROWS = ["1234567890", "qwertyuiop", "asdfghjkl", "zxcvbnm,."]
BACKGROUND = "#1b1e25"
KEY_COLOR = "#2b2f3a"
FLASH_COLOR = "#3fa34d"


def make_no_activate(window):
    """Ask Windows: 'never make this window the active one', so typing goes to the app behind it."""
    GWL_EXSTYLE, WS_EX_NOACTIVATE = -20, 0x08000000
    user32 = ctypes.windll.user32
    hwnd = user32.GetParent(window.winfo_id())
    style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
    user32.SetWindowLongW(hwnd, GWL_EXSTYLE, style | WS_EX_NOACTIVATE)


def flash(window, lbl):
    """Green flash + beep, so you know the button was pressed."""
    lbl.configure(bg=FLASH_COLOR)
    window.after(150, lambda: lbl.configure(bg=KEY_COLOR))
    window.bell()


# ======================= THE ON-SCREEN KEYBOARD =======================
class Keyboard(tk.Toplevel):
    def __init__(self, root):
        super().__init__(root)
        self.title("Virtual keyboard")
        self.configure(bg=BACKGROUND)
        self.attributes("-topmost", True)
        self.shift = False
        self.where = "bottom"            # NEW: the keyboard docks at the bottom (or top) of the screen

        for row in ROWS:
            line = tk.Frame(self, bg=BACKGROUND)
            line.pack(fill="both", expand=True)
            for ch in row:
                self.make_key(line, ch.upper(), ch)

        line = tk.Frame(self, bg=BACKGROUND)
        line.pack(fill="both", expand=True)
        self.shift_key = self.make_key(line, "Shift", "shift")
        self.make_key(line, "Space", "space", width=3)
        self.make_key(line, "Back", "backspace")
        self.make_key(line, "Enter", "enter")

        self.dock()
        self.after(200, lambda: make_no_activate(self))

    # ---------- NEW: where the keyboard sits ----------
    def dock(self):
        screen_w, screen_h = self.winfo_screenwidth(), self.winfo_screenheight()
        w, h = int(screen_w * 0.6), int(screen_h * 0.32)
        x = (screen_w - w) // 2                                  # centred left-to-right
        y = screen_h - h - 80 if self.where == "bottom" else 20  # bottom (above the taskbar) or top
        self.geometry(f"{w}x{h}+{x}+{y}")

    def show(self):
        self.deiconify()
        self.dock()                      # always come back to the same place

    def move(self):
        self.where = "top" if self.where == "bottom" else "bottom"   # flip
        self.dock()

    # ---------- keys ----------
    def make_key(self, parent, text, key, width=1):
        lbl = tk.Label(parent, text=text, font=("Segoe UI", 14, "bold"),
                       bg=KEY_COLOR, fg="white", width=3 * width, height=1)
        lbl.pack(side="left", fill="both", expand=True, padx=3, pady=3)
        lbl.bind("<Button-1>", lambda event: self.press(key, lbl))
        return lbl

    def press(self, key, lbl):
        flash(self, lbl)
        if key == "shift":
            self.shift = not self.shift
            self.shift_key.configure(text="SHIFT ON" if self.shift else "Shift")
        elif len(key) == 1:
            pyautogui.write(key.upper() if self.shift else key)
            self.shift = False
            self.shift_key.configure(text="Shift")
        else:
            pyautogui.press(key)


# ======================= THE CONTROL PANEL =======================
class ControlPanel(tk.Toplevel):
    """A small window with big buttons you can press with the click gesture."""

    def __init__(self, root, on_pause, on_keyboard, on_move):
        super().__init__(root)
        self.title("Controls")
        self.configure(bg=BACKGROUND)
        self.attributes("-topmost", True)
        screen_w, screen_h = self.winfo_screenwidth(), self.winfo_screenheight()
        self.geometry(f"240x240+{screen_w - 260}+{(screen_h - 240) // 2}")   # right edge, middle height
        self.make_button("Pause control", on_pause)
        self.make_button("Keyboard", on_keyboard)
        self.make_button("Move keyboard", on_move)                            # NEW button
        self.after(200, lambda: make_no_activate(self))

    def make_button(self, text, action):
        lbl = tk.Label(self, text=text, font=("Segoe UI", 14, "bold"),
                       bg=KEY_COLOR, fg="white", height=2)
        lbl.pack(fill="both", expand=True, padx=6, pady=6)

        def clicked(event):
            flash(self, lbl)
            action()

        lbl.bind("<Button-1>", clicked)


if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()
    kb = Keyboard(root)
    kb.protocol("WM_DELETE_WINDOW", root.destroy)
    root.mainloop()