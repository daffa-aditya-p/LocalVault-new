import cv2
import mediapipe as mp
import pyautogui
import math
import time

# ================= CONFIG =================
CAM_W, CAM_H = 480, 360      # jangan gede-gede
SMOOTHING = 6               # makin gede makin halus
CLICK_DELAY = 0.7           # anti double click
# =========================================

pyautogui.FAILSAFE = False
screen_w, screen_h = pyautogui.size()

# mediapipe hands (IMPORT AMAN)
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.6,
    min_tracking_confidence=0.6
)
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAM_W)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAM_H)

prev_x, prev_y = 0, 0
last_click = 0


def dist(a, b):
    return math.hypot(a.x - b.x, a.y - b.y)


while True:
    ok, frame = cap.read()
    if not ok:
        break

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    res = hands.process(rgb)

    if res.multi_hand_landmarks:
        hand = res.multi_hand_landmarks[0]
        lm = hand.landmark

        # ===== GERAK CURSOR (telunjuk) =====
        ix, iy = lm[8].x, lm[8].y
        tx = ix * screen_w
        ty = iy * screen_h

        cx = prev_x + (tx - prev_x) / SMOOTHING
        cy = prev_y + (ty - prev_y) / SMOOTHING

        pyautogui.moveTo(cx, cy)
        prev_x, prev_y = cx, cy

        # ===== GESTURE =====
        thumb_tip = lm[4]
        middle_mcp = lm[9]
        ring_tip = lm[16]
        pinky_tip = lm[20]

        thumb_closed = dist(thumb_tip, middle_mcp) < 0.045
        ring_open = dist(ring_tip, middle_mcp) > 0.075
        pinky_open = dist(pinky_tip, middle_mcp) > 0.075

        now = time.time()

        # LEFT CLICK
        if thumb_closed and now - last_click > CLICK_DELAY:
            pyautogui.click(button='left')
            last_click = now

        # RIGHT CLICK
        elif ring_open and pinky_open and now - last_click > CLICK_DELAY:
            pyautogui.click(button='right')
            last_click = now

        mp_draw.draw_landmarks(frame, hand, mp_hands.HAND_CONNECTIONS)

    cv2.imshow("Air Mouse - Q to Quit", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

