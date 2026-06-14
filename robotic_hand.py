import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
from mediapipe import Image, ImageFormat
import serial
import time

COM_PORT = 'COM3'
BAUD_RATE = 115200

try:
    arduino = serial.Serial(COM_PORT, BAUD_RATE, timeout=1)
    time.sleep(2)
    arduino.reset_input_buffer()
    arduino.reset_output_buffer()
    print("SUCCESS: Connected to Arduino on COM3")
except:
    print("ERROR: Could not connect.")
    arduino = None

base_options = python.BaseOptions(model_asset_path='hand_landmarker.task')
options = vision.HandLandmarkerOptions(base_options=base_options, num_hands=1)
detector = vision.HandLandmarker.create_from_options(options)

tipIds = [4, 8, 12, 16, 20]
cap = cv2.VideoCapture(0)
pTime = 0
last_send_time = 0
current_angles = [10, 10, 10, 10, 10]
SMOOTH = 0.4

print("System Active. Press q to quit.")

while True:
    success, img = cap.read()
    if not success:
        break

    img = cv2.flip(img, 1)
    imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    mp_image = Image(image_format=ImageFormat.SRGB, data=imgRGB)
    result = detector.detect(mp_image)

    target_angles = [10, 10, 10, 10, 10]

    if result.hand_landmarks:
        for idx, hand_landmarks in enumerate(result.hand_landmarks):
            h, w, c = img.shape
            lmList = [[i, int(lm.x * w), int(lm.y * h)] for i, lm in enumerate(hand_landmarks)]

            handedness = result.handedness[idx][0].category_name

            for point in lmList:
                cv2.circle(img, (point[1], point[2]), 4, (0, 255, 0), -1)

            fingers_curled = []
            if handedness == 'Right':
                fingers_curled.append(1 if lmList[tipIds[0]][1] > lmList[tipIds[0]-1][1] else 0)
            else:
                fingers_curled.append(1 if lmList[tipIds[0]][1] < lmList[tipIds[0]-1][1] else 0)

            for id in range(1, 5):
                fingers_curled.append(1 if lmList[tipIds[id]][2] > lmList[tipIds[id]-2][2] else 0)

            for i in range(5):
                target_angles[i] = 150 if fingers_curled[i] == 1 else 10

    for i in range(5):
        current_angles[i] = int(current_angles[i] + SMOOTH * (target_angles[i] - current_angles[i]))

    current_time = time.time()
    data_packet = "<{},{},{},{},{}>".format(*current_angles)
    if arduino and (current_time - last_send_time) >= 0.1:
        arduino.write((data_packet + "\n").encode())
        last_send_time = current_time

    cTime = time.time()
    fps = int(1 / (cTime - pTime)) if (cTime - pTime) > 0 else 0
    pTime = cTime

    cv2.rectangle(img, (10, 10), (320, 160), (0, 0, 0), cv2.FILLED)
    cv2.putText(img, "SYSTEM: ONLINE" if arduino else "SYSTEM: OFFLINE", (20, 40), cv2.FONT_HERSHEY_PLAIN, 1.5, (0, 255, 255), 2)
    cv2.putText(img, "FPS: " + str(fps), (20, 70), cv2.FONT_HERSHEY_PLAIN, 1.5, (255, 0, 0), 2)
    cv2.putText(img, "PACKET: " + data_packet, (20, 100), cv2.FONT_HERSHEY_PLAIN, 1.2, (0, 255, 0), 2)
    cv2.putText(img, "T:{} I:{} M:{} R:{} P:{}".format(*current_angles), (20, 130), cv2.FONT_HERSHEY_PLAIN, 1.2, (255, 255, 255), 2)

    cv2.imshow("Robotic Hand Telemetry", img)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

if arduino:
    arduino.close()
cap.release()
cv2.destroyAllWindows()