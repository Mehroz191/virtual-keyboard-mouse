import os
import random
import time
import cv2

# The 8 gestures, in the SAME order as the brain knows them (0 to 7)
GESTURES = ["pointing", "click", "right click", "left click",
            "zoom in", "zoom out", "scroll up", "scroll down"]

HOW_TO = {
    "pointing":    "index finger + thumb open, other fingers closed",
    "click":       "point index finger, rest of hand closed",
    "right click": "index + middle finger open, others + thumb closed",
    "left click":  "index (or middle) finger open with the thumb",
    "zoom in":     "make a C shape with thumb and index finger",
    "zoom out":    "make an O with BOTH hands (thumbs + index fingers)",
    "scroll up":   "open hand",
    "scroll down": "fist",
}

ROUNDS = 6               # how many box positions per gesture
PHOTOS_PER_ROUND = 10    # photos taken each round
GAP = 0.3                # seconds between photos
BACKGROUND_ROUNDS = 3    # rounds of photos with NO hand (teaches "a head is not a gesture")

os.makedirs("my_data/images", exist_ok=True)
os.makedirs("my_data/labels", exist_ok=True)
FONT = cv2.FONT_HERSHEY_SIMPLEX
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)


def read():
    ok, frame = cap.read()
    if not ok:
        raise SystemExit("Camera not working")
    return cv2.flip(frame, 1)          # mirror, exactly like in the app


def random_box(w, h):
    """A box at a random place and size, so we get near/far/left/right photos."""
    bh = random.uniform(0.40, 0.75) * h          # box height: 40% to 75% of the picture
    bw = bh * random.uniform(0.85, 1.25)         # box width: about as wide as it is tall
    bw = min(bw, 0.9 * w)
    x1 = random.uniform(0.03 * w, w - bw - 0.03 * w)
    y1 = random.uniform(0.03 * h, h - bh - 0.03 * h)
    return int(x1), int(y1), int(x1 + bw), int(y1 + bh)


def show(frame, box, lines, color):
    view = frame.copy()                          # draw on a COPY, so saved photos stay clean
    if box:
        cv2.rectangle(view, box[:2], box[2:], color, 3)
    for i, text in enumerate(lines):
        cv2.putText(view, text, (10, 30 + 30 * i), FONT, 0.65, (0, 0, 0), 4)   # black outline
        cv2.putText(view, text, (10, 30 + 30 * i), FONT, 0.65, color, 2)
    cv2.imshow("Photo taker", view)
    return cv2.waitKey(1) & 0xFF


def save(frame, box, class_id, name):
    h, w = frame.shape[:2]
    fname = f"{name.replace(' ', '_')}_{time.time():.3f}".replace(".", "_")
    cv2.imwrite(f"my_data/images/{fname}.jpg", frame)
    with open(f"my_data/labels/{fname}.txt", "w") as f:
        if box is not None:                      # background photos get an EMPTY label file
            x1, y1, x2, y2 = box
            # YOLO label: class  centre_x  centre_y  width  height   (all as fractions 0..1)
            f.write(f"{class_id} {(x1 + x2) / 2 / w:.6f} {(y1 + y2) / 2 / h:.6f} "
                    f"{(x2 - x1) / w:.6f} {(y2 - y1) / h:.6f}\n")


def run_task(class_id, name, rounds, task_no, total):
    for r in range(rounds):
        frame = read()
        h, w = frame.shape[:2]
        box = None if class_id is None else random_box(w, h)
        title = f"{task_no}/{total}: {name.upper()}   round {r + 1}/{rounds}"
        tip = "Move your hand OUT of the picture" if class_id is None else HOW_TO[name]

        # 1. Wait until you're ready
        while True:
            key = show(read(), box, [title, tip,
                                     "Fill the box with your hand" if box else "",
                                     "SPACE = start   S = skip gesture   Q = quit"], (0, 255, 255))
            if key == ord(" "):
                break
            if key == ord("s"):
                return True
            if key == ord("q"):
                return False

        # 2. Short countdown so you can get your hand in place
        end = time.time() + 1.5
        while time.time() < end:
            show(read(), box, [title, f"Get ready... {end - time.time():.1f}"], (0, 165, 255))

        # 3. Take the photos
        for n in range(PHOTOS_PER_ROUND):
            frame = read()
            save(frame, box, class_id, name)
            next_time = time.time() + GAP
            while time.time() < next_time:
                show(read(), box, [title, f"Photo {n + 1}/{PHOTOS_PER_ROUND}",
                                   "Tilt / turn your hand a little!" if box else "Move around a bit"],
                     (0, 255, 0))
    return True


total = len(GESTURES) + 1
for i, g in enumerate(GESTURES):
    if not run_task(i, g, ROUNDS, i + 1, total):
        break
else:
    run_task(None, "no hand (background)", BACKGROUND_ROUNDS, total, total)

cap.release()
cv2.destroyAllWindows()
print("Done! Photos saved:", len(os.listdir("my_data/images")))