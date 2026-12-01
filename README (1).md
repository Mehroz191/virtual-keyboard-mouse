# Virtual keyboard and mouse with hand gestures

Control a Windows computer with hand gestures in front of an ordinary webcam. A YOLOv8 model that we trained recognises 8 hand gestures, and the app turns them into mouse movement, clicks, scrolling, zooming and typing on an on-screen keyboard. No physical mouse or keyboard is needed, not even to start or pause it.

This was my final year project at UET Peshawar, built for people who find a normal mouse and keyboard hard to use. Our paper was published in IJIST (ICTIS 2025 special issue): "AI Vision for Health Care: Virtual Keyboard and Mouse Empowering Partially Disabled Patients".

![Demo of the app](assets/demo.gif)

Full demo video (73 s): [assets/Hands-free_Mouse_Demo.mp4](assets/Hands-free_Mouse_Demo.mp4)

## Features

- Cursor control: point with your index finger and the cursor follows your hand.
- Safe start: control stays paused until you hold the pointing gesture for 2 seconds, so random hand movements do nothing.
- Clicks: left click, double click and right click (which opens the normal right-click menu).
- Scrolling and zooming on any page.
- On-screen keyboard: point at a key and use the click gesture to type. It types into whichever app you selected last, and can be moved between the bottom and the top of the screen.
- Control panel: a small always-on-top window with Pause control, Keyboard and Move keyboard buttons, all pressed with gestures.
- Live feedback: the camera window shows the control state, the detected gesture and its confidence, the last action and the FPS.

## Gestures

| Gesture | Action |
|---|---|
| Pointing (held 2 s while paused) | switch control on |
| Pointing | move the cursor |
| Click | left click (also presses on-screen keys and panel buttons) |
| Left click | double click |
| Right click | right click |
| Scroll up (open hand) | scroll up while held |
| Scroll down (fist) | scroll down while held |
| Zoom in | Ctrl + = |
| Zoom out | Ctrl + - |

## How it works

```mermaid
flowchart LR
    A[Webcam frame] --> B[YOLOv8 detector<br/>gesture + box + confidence]
    B --> C[Referee<br/>3 of last 5 frames agree]
    C --> D{Control on?}
    D -- no --> E[Wait for 2 s<br/>pointing gesture]
    D -- yes --> F[Actions<br/>move / click / scroll / zoom]
    F --> G[Mouse and keyboard<br/>via PyAutoGUI]
```

- `detector.py` runs the YOLOv8n model on each frame and keeps the most confident detection. Each gesture can have its own confidence threshold, because some gestures are harder for the model than others.
- `referee.py` keeps the last 5 answers and only accepts a gesture when at least 3 of them agree, so a single wrong frame can't click anything.
- `cursor_map.py` maps a rectangle in the middle of the camera picture onto the whole screen, using the centre of the hand's box, with smoothing and a small dead zone so the cursor glides instead of shaking.
- `actions.py` does the clicking and scrolling. Clicks and zoom fire once when the gesture starts, with a cooldown. Scrolling repeats while the gesture is held. The cursor only moves during pointing, so clicks land where you aimed.
- `keyboard_ui.py` has the on-screen keyboard and the control panel (Tkinter). Both use a Windows setting that stops them taking focus, so key presses go to the app you were using.
- `main.py` joins everything. Tkinter's main loop calls one camera step every millisecond, so the camera and the windows run together without threads.

## What I changed in the rebuild

The model was trained during the FYP, but the part that connected it to the mouse and keyboard didn't work reliably, so I rebuilt the app from scratch. Testing the new version showed where the problems were:

- The original model was trained mostly on hands in front of a green background. On my webcam in a normal room it missed most gestures: on my own test photos it found only about 1 in 6 hands (recall 0.175).
- Single wrong frames were common, and when switching between gestures the model often saw nothing for a moment.
- Zoom in was rarely detected above 50% confidence, and low thresholds made the model detect my head as a gesture.
- Starting, pausing and opening the keyboard needed a real mouse and keyboard, which defeats the purpose for the people the project is for.

What I did about it:

- added a referee (majority vote over the last 5 frames), so a single wrong frame can't click anything
- gave hard gestures their own confidence thresholds (zoom in 0.25, click 0.3, the rest 0.5), which kept the head false positives out
- separated one-shot actions (clicks, zoom) from held actions (scrolling), with cooldowns, and froze the cursor during clicks
- added a steering area with smoothing and a dead zone, so the whole screen is reachable without the hand leaving the camera
- made it fully hands-free: hold pointing for 2 seconds to start, a control panel operated by gestures, and an on-screen keyboard that doesn't steal focus
- fine-tuned the model on 484 photos of my own hand, which raised mAP@50 on my test photos from 0.152 to 0.963
- fixed setup problems on Windows: pinned OpenCV below version 5, switched off PyTorch's oneDNN backend (it crashed on my laptop) and used the DirectShow camera driver

## Results

Original model, YOLOv8n trained from scratch for 200 epochs on an open-source dataset plus our own photos:

| Split | mAP@50 | mAP@50-95 |
|---|---|---|
| Validation | 0.991 | 0.939 |
| Test (from the paper) | 0.986 | 0.914 |

Most of that dataset has plain green backgrounds, and on my real webcam the model missed many gestures. So I collected 484 photos of my own hand with `tools/capture_photos.py`, which draws a box at a random position and size, asks for a gesture and writes the YOLO label automatically. I then fine-tuned the model on Google Colab with the first 10 layers frozen, so it kept what it had already learned.

On 80 held-out photos of my hand (one whole capture round per gesture was kept out of training):

| Model | mAP@50 | Recall |
|---|---|---|
| Original | 0.152 | 0.175 |
| Fine-tuned | 0.963 | 0.887 |

Two caveats. The test photos come from the same room and day as the training photos, so this measures "better in my setup", not general robustness. And my labels are slightly looser boxes than the original model draws, which makes the original look somewhat worse than it really is. In live use the improvement was still clear.

The app runs at about 9 to 13 FPS on my laptop CPU.

## Tech stack

- Python 3.11
- Ultralytics YOLOv8 (PyTorch): gesture detection
- OpenCV: webcam capture and the camera window
- PyAutoGUI: mouse movement, clicks, scrolling, zoom and key presses
- Tkinter: control panel and on-screen keyboard
- Google Colab (T4 GPU): training and fine-tuning

## Installation

Windows only, because the keyboard uses a Windows setting and the camera uses the DirectShow driver. You need a webcam and Anaconda (or Miniconda).

Download or clone this repository, open Anaconda Prompt in its folder, then run:

```
conda create -n gesture python=3.11 -y
conda activate gesture
pip install -r requirements.txt
```

## Usage

```
python main.py
```

1. The camera window opens with the message "PAUSED - hold POINTING 2 s to start", and the control panel appears on the right of the screen.
2. Hold the pointing gesture for 2 seconds. The status changes to "CONTROL: ON".
3. Use the gestures from the table above. To type, first click (with the gesture) into the box you want to type in, then open the keyboard and click the keys.
4. Press Pause control to pause. Hold pointing for 2 seconds again to restart.
5. Close the control panel to quit.

Emergency stop: push the real mouse into a corner of the screen and control pauses. While testing, you can also click the camera window and use the keys P (pause), K (keyboard) and Q (quit).

Tips for best results:

- Sit about an arm's length from the camera, with your whole hand in view.
- Use good, even lighting.
- Keep your hand inside the white rectangle in the camera window. That area is mapped to the whole screen.

To collect your own photos and fine-tune the model, run `python tools/capture_photos.py`, check the photos with `python tools/review_photos.py`, then follow `training/fine_tune.ipynb` on Google Colab.

## Project structure

```
├── main.py              starts the app
├── detector.py          YOLOv8 model, per-gesture confidence thresholds
├── referee.py           majority vote over recent frames
├── cursor_map.py        hand position to screen position, smoothing
├── actions.py           clicks, scrolling, zoom
├── keyboard_ui.py       on-screen keyboard and control panel
├── requirements.txt
├── models/
│   ├── best.pt          original model
│   └── best_v2.pt       fine-tuned on my hand (used by the app)
├── tools/
│   ├── capture_photos.py
│   └── review_photos.py
├── training/            training and fine-tuning notebooks
├── docs/                training result plots
└── assets/              demo GIF and video
```

## Limitations

- Right click is still the weakest gesture, and some hand angles are not recognised yet.
- The fine-tuned model has mostly seen my hand in my room, so other people and places may need more photos.
- Windows only.

## Future work

- Dwell click: hold the cursor still over a key or button for a second to click, with no click gesture needed
- More training photos from different people, rooms and lighting
- Drag and drop, and custom gestures each user can assign to actions
- Packaging as a one-click installer

## Authors

Sabeen Zulfiqar, Ahad Abbas and Mehroz, supervised by Engr. Muhammad Farooq, Department of Electrical Engineering, University of Engineering and Technology, Peshawar. App rebuild and fine-tuning by Mehroz.

- LinkedIn: [linkedin.com/in/mehroz-khan-77341a167](https://www.linkedin.com/in/mehroz-khan-77341a167)
- Email: mehrozkhan473@gmail.com
