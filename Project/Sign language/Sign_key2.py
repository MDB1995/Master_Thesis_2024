import cv2
import numpy as np
import mediapipe as mp
import pyglet
import time
import socket
import struct

# Load sound
sound = pyglet.media.load("blinking.mp3", streaming=False)

cap = cv2.VideoCapture(0)
board = np.ones((500, 500), np.uint8) * 255  # Set the board to white

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(static_image_mode=False, max_num_hands=1, min_detection_confidence=0.5)
mp_drawing = mp.solutions.drawing_utils

keys_set_1 = {0: "Up", 1: "^", 2: "rtl",
              3: "<", 4: "v", 5: ">",
              6: "Dn", 7: "X", 8: "H"}

def letter(letter_index, text):
    board[:] = 255  # Reset board to white
    cv2.putText(board, text, (10, 100), cv2.FONT_HERSHEY_PLAIN, 4, 0, 3)

def send_data(text, port, wp):
    letter_positions = {
        "Up": [0, 0, -1], "^": [1, 0, 0], "rtl": [0, 0, 0],
        "<": [0, -1, 0], "v": [-1, 0, 0], ">": [0, 1, 0],
        "Dn": [0, 0, 1], "X": [0, 0, 0], "H": [0, 0, -1]
    }

    # Create a UDP socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server_address = ('localhost', port)

    init_cmd = [0, 0, 0]
    command = letter_positions.get(text, init_cmd)

    wp = [wp[i] + command[i] for i in range(3)]
    if text in ["rtl", "H"]:
        wp = letter_positions.get(text)

    wp = wp + [0, 0, 0] + [0, 0, 0]
    message = struct.pack('9d', *wp)
    sock.sendto(message, server_address)
    sock.close()

    return wp

# Counters and variables
frames = 0
letter_index = 0
last_change_time = time.time()
wp = [0, 0, 0]
hand_detected = False
last_selected_letter = None  # Store the last selected letter

while True:
    ret, frame = cap.read()
    if not ret:  # Check if frame is empty
        continue  # Skip to the next iteration if frame is empty

    frames += 1

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    results = hands.process(frame)  # Use the frame for hand detection

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            # Use hand landmarks to control virtual keyboard
            # Example: Detecting hand gesture for controlling the virtual keyboard
            # You can implement your logic here based on hand landmarks

            # For demonstration, let's assume we use the position of the thumb tip (landmark index 4)
            # to control the letter selection
            thumb_tip = hand_landmarks.landmark[4]
            thumb_tip_x = int(thumb_tip.x * frame.shape[1])
            thumb_tip_y = int(thumb_tip.y * frame.shape[0])


            # Calculate the index of the letter based on thumb tip position
            letter_index = thumb_tip_x // (frame.shape[1] // len(keys_set_1))
            hand_detected = True

            # Send the selected letter to the server
            wp = send_data(keys_set_1[letter_index], 25000, wp)

            # Reset the timer for moving light
            last_change_time = time.time()

            # Store the last selected letter
            last_selected_letter = keys_set_1[letter_index]

    else:
        hand_detected = False

    if time.time() - last_change_time > 1:
        if hand_detected:
            # If hand is detected, select the last selected letter again
            letter_index = list(keys_set_1.keys())[list(keys_set_1.values()).index(last_selected_letter)]
        else:
            letter_index = (letter_index + 1) % len(keys_set_1)  # Move to the next letter
        last_change_time = time.time()  # Reset the timer

    if frames == len(keys_set_1):
        frames = 0

    if hand_detected:
        letter(letter_index, keys_set_1[letter_index])

    # Draw keyboard
    keyboard = np.zeros((600, 600, 3), np.uint8)
    for i in range(len(keys_set_1)):
        x = i % 3 * 200
        y = i // 3 * 200
        width = height = 200
        th = 3
        if i == letter_index:
            light = True
        else:
            light = False
        if light:
            cv2.rectangle(keyboard, (x + th, y + th), (x + width - th, y + height - th), (255, 255, 255), -1)
        else:
            cv2.rectangle(keyboard, (x + th, y + th), (x + width - th, y + height - th), (255, 0, 0), th)
        text = keys_set_1[i]
        text_size = cv2.getTextSize(text, cv2.FONT_HERSHEY_PLAIN, 10, 4)[0]
        text_x = int((width - text_size[0]) / 2) + x
        text_y = int((height + text_size[1]) / 2) + y
        cv2.putText(keyboard, text, (text_x, text_y), cv2.FONT_HERSHEY_PLAIN, 10, (255, 0, 0), 4)


    cv2.imshow("Frame", frame)
    cv2.imshow("Board", board)
    cv2.imshow("Keyboard", keyboard)
    key = cv2.waitKey(40)
    if key == 27:  # ASCII value of ESC
        break

cap.release()
cv2.destroyAllWindows()
