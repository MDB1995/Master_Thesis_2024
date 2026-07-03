import cv2
import numpy as np
import dlib
from scipy.spatial import distance as dist
from tensorflow.keras.models import load_model
import socket
import struct

# Load Dlib's face detector and eye predictor
detector = dlib.get_frontal_face_detector()
predictor = dlib.shape_predictor("shape_predictor_68_face_landmarks.dat")
#model = load_model("Model/keras_model.h5")  # Your trained model
model = load_model("Model 1/keras_model.h5")  # Your trained model

# Initialize UDP socket for sending data
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
server_address = ('localhost', 25000)

# Function to calculate Eye Aspect Ratio
def eye_aspect_ratio(eye_points):
    A = dist.euclidean(eye_points[1], eye_points[5])
    B = dist.euclidean(eye_points[2], eye_points[4])
    C = dist.euclidean(eye_points[0], eye_points[3])
    ear = (A + B) / (2.0 * C)
    return ear

# Function to preprocess eye images
def preprocess_eye(image):
    image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    image = cv2.resize(image, (224, 224))  # Size expected by the model
    image = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
    image = image / 255.0
    image = np.expand_dims(image, axis=0)
    return image

# Function to send movement data
def send_movement(command):
    movement_dict = {
        "up": [0, 0, -1], "down": [0, 0, 1],
        "left": [0, -1, 0], "right": [0, 1, 0],
        "blink": [0, 0, 0]  # Assuming blinking doesn't trigger a movement
    }
    movement = movement_dict.get(command.lower(), [0, 0, 0])
    message = struct.pack('ddd', *movement)
    sock.sendto(message, server_address)

# Start video capture
cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        print("Failed to grab frame")
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = detector(gray)

    for face in faces:
        landmarks = predictor(gray, face)

        # Extract eye regions for prediction
        left_eye_img = preprocess_eye(frame[max(0, landmarks.part(37).y - 5):landmarks.part(41).y + 5,
                                           max(0, landmarks.part(36).x - 5):landmarks.part(39).x + 5])
        right_eye_img = preprocess_eye(frame[max(0, landmarks.part(44).y - 5):landmarks.part(46).y + 5,
                                            max(0, landmarks.part(42).x - 5):landmarks.part(45).x + 5])

        # Predict gaze direction
        left_pred = model.predict(left_eye_img)
        right_pred = model.predict(right_eye_img)
        pred_label = np.argmax((left_pred + right_pred) / 2.0)  # Assuming classification model

        # Determine command from predicted label
        commands = {0: "up", 1: "down", 2: "left", 3: "right", 4: "blink"}
        command = commands.get(pred_label, "blink")  # Default to blink if uncertain

        # Send movement command based on prediction
        send_movement(command)

        print(f"Command Sent: {command}")

    cv2.imshow("Frame", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
sock.close()
