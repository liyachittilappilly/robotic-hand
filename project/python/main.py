import cv2
import mediapipe as mp
import serial
import time

# ---------------- SERIAL ----------------
arduino = serial.Serial("COM6", 9600, timeout=1)
time.sleep(2)

# Clear any garbage already in the serial buffer
arduino.reset_input_buffer()
arduino.reset_output_buffer()

# ---------------- MEDIAPIPE ----------------
mpHands = mp.solutions.hands
hands = mpHands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)

lastData = ""

while True:

    success, frame = cap.read()

    if not success:
        break

    # Mirror Camera
    frame = cv2.flip(frame, 1)

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    results = hands.process(rgb)

    if results.multi_hand_landmarks:

        hand = results.multi_hand_landmarks[0]

        draw.draw_landmarks(
            frame,
            hand,
            mpHands.HAND_CONNECTIONS
        )

        lm = hand.landmark

        fingers = [0, 0, 0, 0, 0]

        # ---------- THUMB ----------
        if lm[4].x > lm[3].x:
            fingers[0] = 1

        # ---------- INDEX ----------
        if lm[8].y < lm[6].y:
            fingers[1] = 1

        # ---------- MIDDLE ----------
        if lm[12].y < lm[10].y:
            fingers[2] = 1

        # ---------- RING ----------
        if lm[16].y < lm[14].y:
            fingers[3] = 1

        # ---------- PINKY ----------
        if lm[20].y < lm[18].y:
            fingers[4] = 1

        data = "".join(str(x) for x in fingers)

        # Send only if changed
        if data != lastData:
            arduino.write((data + "\n").encode())
            lastData = data

        cv2.putText(frame, "Thumb : " + str(fingers[0]), (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

        cv2.putText(frame, "Index : " + str(fingers[1]), (20, 70),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

        cv2.putText(frame, "Middle: " + str(fingers[2]), (20, 100),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

        cv2.putText(frame, "Ring  : " + str(fingers[3]), (20, 130),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

        cv2.putText(frame, "Pinky : " + str(fingers[4]), (20, 160),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

        cv2.putText(frame, "Data : " + data, (20, 210),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 0, 0), 2)

    else:
        cv2.putText(frame, "NO HAND DETECTED", (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

    cv2.imshow("Robotic Hand Control", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
arduino.close()
cv2.destroyAllWindows()