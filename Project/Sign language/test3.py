import numpy as np
import time
import cv2
from cvzone.HandTrackingModule import HandDetector
from cvzone.ClassificationModule import Classifier
import numpy as np
import math
import tensorflow.keras
import pyglet
import time
import socket
import struct

cap = cv2.VideoCapture(0)
detector = HandDetector(maxHands=1)
classifier= Classifier("Model/keras_model.h5", "Model/labels.txt")
offset = 20
imgSize = 300
#folder ="Data/A"
#folder ="Data/S"
#folder ="Data/D"
#folder ="Data/W"
#folder ="Data/L"
#folder ="Data/H"
#folder ="Data/Down"
counter = 0
labels =["Up", "Down", "Left", "Right", "Front", "Back", "Land", "Hover"]
wp = [0,0,0]

def printt(labels):
    letter_positions = {
    "Up": [0,0,-1], "Front": [1,0,0], "Launch": [0,0,0],
    "Right": [0,-1,0], "Back": [-1,0,0], "Left": [0,1,0],
    "Down": [0,0,1], "X": [0,0,0], "Hover": [0,0,-1]
}
    p = letter_positions.get(labels)
    print(type(p))

def send_data(labels,port,wp):
    letter_positions = {
    "Up": [0,0,-1], "Front": [1,0,0], "Launch": [0,0,0],
    "Right": [0,-1,0], "Back": [-1,0,0], "Left": [0,1,0],
    "Down": [0,0,1], "X": [0,0,0], "Hover": [0,0,-1]
}
        # Create a UDP socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    # Server address and port
    server_address = ('localhost', port)

    init_cmd = [0, 0, 0]
    # Attempt to get the command from letter_positions; use a default value if not found
    command = letter_positions.get(labels,init_cmd )

    # Update wp with the command; since wp starts as init_wp, it's always defined here
    wp = [wp[i] + command[i] for i in range(3)]
    if labels == "L":
        wp = letter_positions.get(labels)
    if labels == "H":
        wp = letter_positions.get(labels)

    # Pack wp as three double-precision floats
    message = struct.pack('ddd', *wp)

    # Send the bytes over UDP
    sock.sendto(message, server_address)

    # Close the socket
    sock.close()

    return wp


while True:
    SignOutput=0
    success, img = cap.read()
    imgOutput = img.copy()
    hands, img = detector.findHands(img)
    if hands:
        hand = hands[0]
        x, y, w, h = hand['bbox']
        imgWhite = np.ones((imgSize, imgSize, 3), np.uint8)*255
        imgCrop = img[y-offset:y+h+offset, x-offset:x+w+offset]
        imgCropShape = imgCrop.shape

        aspectRatio = h/w
        if aspectRatio>1:
            k = imgSize/h
            wCal = math.ceil(k*w)
            imgResize = cv2.resize(imgCrop,(wCal, imgSize))
            imgResizeShape = imgResize.shape
            wGap = math.ceil((imgSize-wCal)/2)
            imgWhite[:,wGap:wCal+wGap] = imgResize
            prediction, index = classifier.getPrediction(imgWhite, draw=False)
            print(prediction, index)
            SignOutput = 1
            #time.sleep(1)

        else:
            k = imgSize/w
            hCal = math.ceil(k*h)
            imgResize = cv2.resize(imgCrop,(imgSize, hCal))
            imgResizeShape = imgResize.shape
            hGap = math.ceil((imgSize-hCal)/2)
            imgWhite[hGap:hCal+hGap, :] = imgResize
            prediction, index = classifier.getPrediction(imgWhite, draw=False)
            SignOutput=1

        cv2.putText(imgOutput, labels[index], (x,y-20), cv2.FONT_HERSHEY_PLAIN, 2, (255,0,255), 2)
        cv2.rectangle(imgOutput,(x-offset,y-offset), (x+w+offset,y+h+offset),(255,0,255), 4)
        cv2.imshow("ImageCrop", imgCrop)
        cv2.imshow("ImageWhite", imgWhite)
    cv2.imshow("Image", imgOutput)



    cv2.waitKey(1)
    # Inside your while loop, after getting a prediction:
    if SignOutput == 1:
    # Get the label text corresponding to the prediction
        label_text = labels[index]
    # Now pass this label text instead of the whole labels list
        wp = send_data(label_text, 25000, wp)
        # print(wp)
        # time.sleep(2)


cap.release()
cv2.destroyAllWindows()


# Placeholder function for a path planning algorithm
def plan_path(current_position, target_position):
    # This is a simple straight-line path planning for illustrative purposes
    vector = np.array(target_position) - np.array(current_position)
    distance = np.linalg.norm(vector)
    steps = int(distance)
    step_vector = vector / steps if steps != 0 else vector
    path = [current_position + step_vector * i for i in range(1, steps + 1)]
    return path

# Update your main loop to use path planning
target_position = [10, 10, 10]  # Example target position
path = plan_path(wp, target_position)

for point in path:
    wp = send_data("Move", 25000, point)  # Assuming "Move" is a recognized command
    print(f"Moving to waypoint {point}")
    time.sleep(1)  # Wait for the drone to reach the position

# When close enough to the target, initiate landing
wp = send_data("Land", 25000, target_position)
print("Landing initiated.")
