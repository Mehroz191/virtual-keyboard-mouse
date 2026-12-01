import os
import shutil
import cv2

NAMES = ["pointing", "click", "right click", "left click",
         "zoom in", "zoom out", "scroll up", "scroll down"]
IMG, LBL, BIN = "my_data/images", "my_data/labels", "my_data/deleted"
os.makedirs(BIN, exist_ok=True)

files = sorted(os.listdir(IMG))      # sorted by name, so all photos of one gesture come together
i = 0

while 0 <= i < len(files):
    f = files[i]
    stem = os.path.splitext(f)[0]
    img = cv2.imread(os.path.join(IMG, f))
    h, w = img.shape[:2]
    label_path = os.path.join(LBL, stem + ".txt")
    parts = open(label_path).read().split() if os.path.exists(label_path) else []

    if parts:                                            # a gesture photo: draw its box
        c = int(parts[0])
        cx, cy, bw, bh = map(float, parts[1:5])
        x1, y1 = int((cx - bw / 2) * w), int((cy - bh / 2) * h)
        x2, y2 = int((cx + bw / 2) * w), int((cy + bh / 2) * h)
        cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 3)
        cv2.putText(img, NAMES[c], (x1, max(y1 - 10, 20)), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
    else:                                                # a background photo
        cv2.putText(img, "no hand (background)", (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)

    cv2.putText(img, f"{i + 1}/{len(files)}   SPACE=keep  X=delete  B=back  Q=quit",
                (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 4)
    cv2.putText(img, f"{i + 1}/{len(files)}   SPACE=keep  X=delete  B=back  Q=quit",
                (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    cv2.imshow("Review photos", img)
    key = cv2.waitKey(0) & 0xFF                          # wait until you press a key

    if key == ord("x"):                                  # delete = move to the 'deleted' folder
        shutil.move(os.path.join(IMG, f), os.path.join(BIN, f))
        if os.path.exists(label_path):
            shutil.move(label_path, os.path.join(BIN, stem + ".txt"))
        files.pop(i)                                     # don't move i: the next photo slides into place
    elif key == ord("b"):
        i = max(0, i - 1)
    elif key == ord("q"):
        break
    else:
        i += 1

cv2.destroyAllWindows()

# Count what's left for each gesture
counts = {n: 0 for n in NAMES}
background = 0
for f in os.listdir(LBL):
    parts = open(os.path.join(LBL, f)).read().split()
    if parts:
        counts[NAMES[int(parts[0])]] += 1
    else:
        background += 1
print("Photos left per gesture:")
for n, c in counts.items():
    print(f"  {n:12s} {c}")
print(f"  {'background':12s} {background}")