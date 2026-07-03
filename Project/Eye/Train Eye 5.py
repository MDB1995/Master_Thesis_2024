import cv2
import numpy as np
import dlib
from scipy.spatial import distance as dist
from tensorflow.keras.models import load_model
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D

# Load the model
model = load_model('Model/keras_model.h5')
cap = cv2.VideoCapture(0)

# Initialize the detector and predictor
detector = dlib.get_frontal_face_detector()
predictor = dlib.shape_predictor("shape_predictor_68_face_landmarks.dat")


# Function to calculate the Eye Aspect Ratio (EAR)
def eye_aspect_ratio(eye):
    A = dist.euclidean(eye[1], eye[5])
    B = dist.euclidean(eye[2], eye[4])
    C = dist.euclidean(eye[0], eye[3])
    ear = (A + B) / (2.0 * C)
    return ear

# Function to calculate the gaze direction
def calculate_gaze_direction(eye_region, gray_frame):
    mask = np.zeros_like(gray_frame)
    cv2.fillPoly(mask, [eye_region], 255)
    eye = cv2.bitwise_and(gray_frame, gray_frame, mask=mask)

    min_x = np.min(eye_region[:, 0])
    max_x = np.max(eye_region[:, 0])
    min_y = np.min(eye_region[:, 1])
    max_y = np.max(eye_region[:, 1])

    gray_eye = eye[min_y:max_y, min_x:max_x]
    _, threshold_eye = cv2.threshold(gray_eye, 70, 255, cv2.THRESH_BINARY)

    height, width = threshold_eye.shape
    left_side_white = cv2.countNonZero(threshold_eye[0: height, 0: int(width / 2)])
    right_side_white = cv2.countNonZero(threshold_eye[0: height, int(width / 2): width])
    top_side_white = cv2.countNonZero(threshold_eye[0: int(height / 2), 0: width])
    bottom_side_white = cv2.countNonZero(threshold_eye[int(height / 2): height, 0: width])

    if right_side_white == 0:
        horizontal_ratio = float('inf')
    else:
        horizontal_ratio = left_side_white / right_side_white

    if bottom_side_white == 0:
        vertical_ratio = float('inf')
    else:
        vertical_ratio = top_side_white / bottom_side_white

    if horizontal_ratio > 1.5:
        gaze_direction = "left"
    elif horizontal_ratio < 0.5:
        gaze_direction = "right"
    elif vertical_ratio > 1.5:
        gaze_direction = "up"
    elif vertical_ratio < 0.5:
        gaze_direction = "down"
    else:
        gaze_direction = "forward"

    return gaze_direction

destination_wp = [0, 0, 1]  # Target waypoint to reach in 3D space (x, y, z)
current_wp = [0, 0, 0]  # Starting waypoint at the origin (0, 0, 0)
rewards = 0  # Initialize rewards
waypoints_history = [tuple(current_wp)]  # Initialize waypoints history
blink_detected = False

def send_data(text, wp):
    global rewards, waypoints_history, current_wp  # Updated to modify these globals directly

    movement_map = {
        "left": (-1, 0, 0),
        "right": (1, 0, 0),
        "up": (0, 1, 0),
        "down": (0, -1, 0),
        "Blink": (0, 0, 1)  # Assuming blinking moves "forward" in the z-axis
    }

    # Update current_wp based on movement
    movement = movement_map.get(text, (0, 0, 0))
    current_wp = [current_wp[i] + movement[i] for i in range(3)]

    # For simplicity, give a reward for any movement
    movement_reward = 1
    rewards += movement_reward
    print(f"Moved {text}. New waypoint: {current_wp}. Current reward: {rewards}")

    waypoints_history.append(tuple(current_wp))  # Update waypoints history

    # Check if the destination is reached
    if current_wp == destination_wp:
        destination_reward = 10  # Larger reward for reaching the destination
        rewards += destination_reward
        print(f"Destination reached! Additional reward: {destination_reward}. Total rewards: {rewards}")
        return True  # Return True indicating the destination is reached

    return False  # Return False indicating the destination is not yet reached

# Main loop
destination_reached = False

while not destination_reached:
    _, frame = cap.read()
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = detector(gray)
    print(f"Faces detected: {len(faces)}")
    for face in faces:
        landmarks = predictor(gray, face)

        left_eye_region = np.array([(landmarks.part(point).x, landmarks.part(point).y) for point in range(36, 42)], np.int32)
        right_eye_region = np.array([(landmarks.part(point).x, landmarks.part(point).y) for point in range(42, 48)], np.int32)

        left_eye_ear = eye_aspect_ratio(left_eye_region)
        right_eye_ear = eye_aspect_ratio(right_eye_region)

        ear = (left_eye_ear + right_eye_ear) / 2.0
        # Calculate EAR for both eyes, detect blink...
        if ear < 0.21:
            blink_detected = True
        else:
            if blink_detected:
                left_gaze = calculate_gaze_direction(left_eye_region, gray)
                right_gaze = calculate_gaze_direction(right_eye_region, gray)
                if left_gaze == right_gaze:
                    print(f"Looking {left_gaze}")
                    destination_reached, current_wp = send_data(left_gaze, current_wp)
                else:
                    print("Looking forward")
                blink_detected = False

        # if blink_detected:
        #     gaze_direction = calculate_gaze_direction([...], gray)  # Placeholder for actual calculation
        #     # Update based on actual gaze direction and blink detection
        #     destination_reached = send_data(gaze_direction, current_wp)
        #     blink_detected = False  # Reset blink detection

    if destination_reached:
        print("Task completed successfully. Exiting...")
        break

    cv2.imshow("Frame", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Cleanup
cap.release()
cv2.destroyAllWindows()

# Visualization of the path
fig = plt.figure()
ax = fig.add_subplot(111, projection='3d')
x_coords, y_coords, z_coords = zip(*waypoints_history)
ax.plot(x_coords, y_coords, z_coords, marker='o', color='b', label="Path")
ax.scatter(*destination_wp, color='red', s=100, label="Destination")
ax.set_xlabel('X-axis')
ax.set_ylabel('Y-axis')
ax.set_zlabel('Z-axis')
ax.set_title(f"3D Path to Destination with {rewards} Rewards")
plt.legend()
plt.show()
