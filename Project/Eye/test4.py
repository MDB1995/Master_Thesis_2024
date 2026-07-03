import cv2
import numpy as np
import dlib
from scipy.spatial import distance as dist
from tensorflow.keras.models import load_model
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D

# Load the model and set up the face detector and predictor
model = load_model('Model/keras_model.h5')
cap = cv2.VideoCapture(0)
detector = dlib.get_frontal_face_detector()
predictor = dlib.shape_predictor("shape_predictor_68_face_landmarks.dat")

def eye_aspect_ratio(eye):
    A = dist.euclidean(eye[1], eye[5])
    B = dist.euclidean(eye[2], eye[4])
    C = dist.euclidean(eye[0], eye[3])
    ear = (A + B) / (2.0 * C)
    return ear

def calculate_gaze_direction(eye_region, gray_frame):
    mask = np.zeros_like(gray_frame)
    cv2.fillPoly(mask, [eye_region], 255)
    eye = cv2.bitwise_and(gray_frame, gray_frame, mask=mask)
    min_x, max_x = np.min(eye_region[:, 0]), np.max(eye_region[:, 0])
    min_y, max_y = np.min(eye_region[:, 1]), np.max(eye_region[:, 1])
    gray_eye = eye[min_y:max_y, min_x:max_x]
    _, threshold_eye = cv2.threshold(gray_eye, 70, 255, cv2.THRESH_BINARY)
    height, width = threshold_eye.shape
    left_white = cv2.countNonZero(threshold_eye[:, :width//2])
    right_white = cv2.countNonZero(threshold_eye[:, width//2:])
    if right_white == 0:
        horizontal_ratio = float('inf')
    else:
        horizontal_ratio = left_white / right_white
    gaze_direction = ("left" if horizontal_ratio > 1.5 else
                      "right" if horizontal_ratio < 0.5 else
                      "forward")
    return gaze_direction

destination_wp = np.array([-1, 0, 0])
current_wp = np.array([0, 0, 0])
waypoints_history = [tuple(current_wp)]
blink_detected = False

def send_data(direction, wp):
    movement_map = {"left": np.array([-1, 0, 0]), "right": np.array([1, 0, 0]),
                    "up": np.array([0, 1, 0]), "down": np.array([0, -1, 0]),
                    "forward": np.array([0, 0, 1])}
    wp += movement_map.get(direction, np.array([0, 0, 0]))
    waypoints_history.append(tuple(wp))
    print(f"Direction: {direction}, New waypoint: {wp}")
    return wp

while True:
    ret, frame = cap.read()
    if not ret:
        break
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = detector(gray)
    for face in faces:
        landmarks = predictor(gray, face)
        left_eye_region = np.array([(landmarks.part(n).x, landmarks.part(n).y) for n in range(36, 42)], np.int32)
        right_eye_region = np.array([(landmarks.part(n).x, landmarks.part(n).y) for n in range(42, 48)], np.int32)
        ear = (eye_aspect_ratio(left_eye_region) + eye_aspect_ratio(right_eye_region)) / 2.0
        print(f"EAR calculated: {ear}")
        if ear < 0.21:
            blink_detected = True
            print("Blink detected")
        elif blink_detected:
            gaze_direction = calculate_gaze_direction(left_eye_region, gray)
            print(f"Gaze direction: {gaze_direction}")
            current_wp = send_data(gaze_direction, current_wp)
            blink_detected = False
        cv2.imshow("Frame", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

cap.release()
cv2.destroyAllWindows()

# Plotting the path
fig = plt.figure()
ax = fig.add_subplot(111, projection='3d')
x_coords, y_coords, z_coords = zip(*waypoints_history)
ax.plot(x_coords, y_coords, z_coords, marker='o', color='b', linestyle='-', label="Path")
ax.scatter(*destination_wp, color='red',s=100, label="Destination")
ax.set_xlabel('X-axis')
ax.set_ylabel('Y-axis')
ax.set_zlabel('Z-axis')
ax.set_title(f"3D Path to Destination with {rewards} Rewards")
plt.legend()
plt.show()
