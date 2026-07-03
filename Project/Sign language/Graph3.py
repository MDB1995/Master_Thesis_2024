import cv2
import numpy as np
import math
import socket
import struct
from cvzone.HandTrackingModule import HandDetector
from cvzone.ClassificationModule import Classifier
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D

# Initialize camera and models
camera_index = 0  # Adjust this if your camera index is different
cap = cv2.VideoCapture(camera_index)
if not cap.isOpened():
    print("Unable to access the camera")
else:
    print("Successfully accessed the camera")

detector = HandDetector(maxHands=1)
classifier = Classifier("Model/keras_model.h5", "Model/labels.txt")

# Setup plot
plt.ion()
fig, ax = plt.subplots(subplot_kw={"projection": "3d"})
ax.set_xlim([-10, 10])
ax.set_ylim([-10, 10])
ax.set_zlim([-10, 10])
ax.set_xlabel('X Position')
ax.set_ylabel('Y Position')
ax.set_zlabel('Z Position')

# Define constants and labels
offset = 20
imgSize = 300
labels = ["Up", "Down", "Left", "Right", "Front", "Back", "Land", "Hover"]
wp = [0, 0, 0]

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
    success, img = cap.read()
    if not success:
        print("Failed to grab frame")
        continue  # Skip this iteration and try to grab a new frame

    hands, img = detector.findHands(img)
    if hands:
        hand = hands[0]
        x, y, w, h = hand['bbox']
        imgCrop = img[y-offset:y+h+offset, x-offset:x+w+offset]
        aspectRatio = h / w

        # Processing the crop based on aspect ratio
        imgWhite = np.ones((imgSize, imgSize, 3), np.uint8) * 255
        if aspectRatio > 1:
            k = imgSize / h
            wCal = math.ceil(k * w)
            imgResize = cv2.resize(imgCrop, (wCal, imgSize))
            wGap = math.ceil((imgSize - wCal) / 2)
            imgWhite[:, wGap:wCal + wGap] = imgResize
        else:
            k = imgSize / w
            hCal = math.ceil(k * h)
            imgResize = cv2.resize(imgCrop, (imgSize, hCal))
            hGap = math.ceil((imgSize - hCal) / 2)
            imgWhite[hGap:hCal + hGap, :] = imgResize

        prediction, index = classifier.getPrediction(imgWhite, draw=False)
        if prediction is not None:
            wp = send_data(labels[index], 25000, wp)
            ax.scatter(wp[0], wp[1], wp[2], c='r', marker='o')
            plt.draw()
            plt.pause(0.01)

    # Display the image using OpenCV
    cv2.imshow("Hand Tracking", img)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
plt.close()
