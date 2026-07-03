import cv2
import numpy as np
import math
import socket
import struct
from cvzone.HandTrackingModule import HandDetector
from cvzone.ClassificationModule import Classifier
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D

# Setup plot
plt.ion()  # Turn on the interactive mode for live updates
fig = plt.figure()
ax = fig.add_subplot(111, projection='3d')
ax.set_xlim([-10, 10])
ax.set_ylim([-10, 10])
ax.set_zlim([-10, 10])
ax.set_xlabel('X Position')
ax.set_ylabel('Y Position')
ax.set_zlabel('Z Position')

# Initialize camera and models
cap = cv2.VideoCapture(0)
detector = HandDetector(maxHands=1)
classifier = Classifier("Model/keras_model.h5", "Model/labels.txt")

# Define constants and labels
offset = 20
imgSize = 300
labels = ["Up", "Down", "Left", "Right", "Front", "Back", "Land", "Hover"]
wp = [0, 0, 0]  # Position vector (x, y, z)

def send_data(label, port, wp):
    command_dict = {
        "Up": [0, 0, 1], "Down": [0, 0, -1],
        "Left": [-1, 0, 0], "Right": [1, 0, 0],
        "Front": [0, 1, 0], "Back": [0, -1, 0],
        "Land": [0, 0, 0], "Hover": [0, 0, 0]
    }
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server_address = ('localhost', port)
    command = command_dict.get(label, [0, 0, 0])
    wp = [wp[i] + command[i] for i in range(3)]
    message = struct.pack('ddd', *wp)
    sock.sendto(message, server_address)
    sock.close()
    return wp

while True:
    success, img = cap.read()
    if not success:
        print("Failed to grab frame")
        break

    hands, img = detector.findHands(img)  # Process the frame
    if hands:
        hand = hands[0]
        x, y, w, h = hand['bbox']
        imgCrop = img[y-offset:y+h+offset, x-offset:x+w+offset]
        aspectRatio = h / w

        if aspectRatio > 1:
            k = imgSize / h
            wCal = math.ceil(k * w)
            imgResize = cv2.resize(imgCrop, (wCal, imgSize))
            wGap = math.ceil((imgSize-wCal) / 2)
            imgWhite = np.ones((imgSize, imgSize, 3), np.uint8) * 255
            imgWhite[:, wGap:wCal+wGap] = imgResize
        else:
            k = imgSize / w
            hCal = math.ceil(k * h)
            imgResize = cv2.resize(imgCrop, (imgSize, hCal))
            hGap = math.ceil((imgSize-hCal) / 2)
            imgWhite = np.ones((imgSize, imgSize, 3), np.uint8) * 255
            imgWhite[hGap:hCal+hGap, :] = imgResize

        prediction, index = classifier.getPrediction(imgWhite, draw=False)
        if prediction is not None:
            wp = send_data(labels[index], 25000, wp)
            ax.scatter(wp[0], wp[1], wp[2], c='r', marker='o')
            plt.draw()
            plt.pause(0.01)

    # Display the processed frame
    cv2.imshow("Hand Tracking", img)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
plt.close()
