import time
import threading
import cv2
import mediapipe as mp
import pyautogui

pyautogui.FAILSAFE = False
SCREEN_W, SCREEN_H = pyautogui.size()

_RUNNING = False
_THREAD = None
_CAP = None


def _air_mouse_loop():
    global _RUNNING, _CAP
    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(
        max_num_hands=1,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.6,
    )
    # Windows DirectShow (CAP_DSHOW) camera ni chala fast ga ON/OFF chesthundi
    _CAP = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    prev_x, prev_y = 0, 0
    smooth = 5
    last_click = 0

    try:
        while _RUNNING and _CAP is not None and _CAP.isOpened():
            ret, frame = _CAP.read()
            if not ret:
                break
            frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            res = hands.process(rgb)

            if res.multi_hand_landmarks:
                lm = res.multi_hand_landmarks[0].landmark
                idx = lm[8]   # Index finger tip
                thb = lm[4]   # Thumb tip
                mid = lm[12]  # Middle finger tip

                # Move mouse smoothly with index finger
                target_x = int(idx.x * SCREEN_W)
                target_y = int(idx.y * SCREEN_H)
                curr_x = prev_x + (target_x - prev_x) / smooth
                curr_y = prev_y + (target_y - prev_y) / smooth
                pyautogui.moveTo(curr_x, curr_y)
                prev_x, prev_y = curr_x, curr_y

                # Pinch (Index + Thumb) = Left Click
                dist = ((idx.x - thb.x) ** 2 + (idx.y - thb.y) ** 2) ** 0.5
                if dist < 0.04 and (time.time() - last_click) > 0.6:
                    pyautogui.click()
                    last_click = time.time()

                # Index + Middle tip close & above wrist = Scroll
                if abs(idx.y - mid.y) < 0.05 and mid.y < lm[10].y:
                    if idx.y < 0.4:
                        pyautogui.scroll(60)
                    elif idx.y > 0.6:
                        pyautogui.scroll(-60)

            cv2.putText(
                frame,
                "JARVIS Air Mouse (Q to quit)",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 255),
                2,
            )
            cv2.imshow("JARVIS Air Mouse", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        _RUNNING = False
        if _CAP is not None:
            _CAP.release()
            _CAP = None
        hands.close()
        cv2.destroyAllWindows()


def start_air_mouse() -> bool:
    global _RUNNING, _THREAD
    if _RUNNING:
        return True
    _RUNNING = True
    _THREAD = threading.Thread(target=_air_mouse_loop, daemon=True)
    _THREAD.start()
    return True


def stop_air_mouse():
    global _RUNNING, _CAP
    _RUNNING = False
    if _THREAD is not None and _THREAD.is_alive():
        _THREAD.join(timeout=1.5)
    if _CAP is not None:
        try:
            _CAP.release()
        except Exception:
            pass
        _CAP = None
    cv2.destroyAllWindows()