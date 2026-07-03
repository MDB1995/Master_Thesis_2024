import cv2
import numpy as np
import dlib
from scipy.spatial import distance as dist
import socket
import struct
from tensorflow.keras.models import load_model

# Load the model
model = load_model('Model/keras_model.h5')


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

    # Avoid division by zero
    if right_side_white == 0:
        horizontal_ratio = float('inf')  # Infinitely large if the right side has no white pixels
    else:
        horizontal_ratio = left_side_white / right_side_white

    if bottom_side_white == 0:
        vertical_ratio = float('inf')  # Infinitely large if the bottom side has no white pixels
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

def send_data(text, port, wp):
    letter_positions = {
        "Up": [0,0,-1], "up": [0,0,-1],  # Mapping "up" gaze to a command
        "Down": [0,0,1], "down": [0,0,1],  # Mapping "down" gaze to a command
        "Left": [0,-1,0], "left": [0,-1,0],  # Mapping "left" gaze to a command
        "Right": [0,1,0], "right": [0,1,0],  # Mapping "right" gaze to a command
        "Blink": [0,0,0]  # Mapping blinking to a command (customize as needed)
    }

    # Create a UDP socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    # Server address and port
    server_address = ('localhost', port)

    # Get the command from letter_positions; use a default value if not found
    command = letter_positions.get(text, [0, 0, 0])

    # Update wp with the command
    wp = [wp[i] + command[i] for i in range(3)]

    # Pack wp as three double-precision floats
    message = struct.pack('ddd', *wp)

    # Send the bytes over UDP
    sock.sendto(message, server_address)

    # Close the socket
    sock.close()
# Define a 3D destination waypoint (e.g., [3, 3, 3])
destination_wp = [3, 3, 3]  # Target waypoint to reach in 3D space (x, y, z)
current_wp = [0, 0, 0]  # Starting waypoint at the origin (0, 0, 0)
rewards = 0  # Initialize rewards

def send_data(text, wp):
    movement_map = {
        "left": (-1, 0, 0),
        "right": (1, 0, 0),
        "up": (0, 1, 0),
        "down": (0, -1, 0),
        "Blink": (0, 0, 1)  # Assuming blinking moves "forward" in the z-axis
    }

    # Get movement from the command and update current_wp
    movement = movement_map.get(text, (0, 0, 0))
    wp[0] += movement[0]
    wp[1] += movement[1]
    wp[2] += movement[2]

    # Check if the destination is reached
    global rewards
    if wp == destination_wp:
        rewards += 10  # Increment rewards
        print(f"Destination reached! Rewards: {rewards}")

    return wp


    return wp
# Initialize waypoint and port
wp = [0, 0, 0]  # Example starting waypoint
port = 25000  # Example port number

# Start video capture
cap = cv2.VideoCapture(0)
# Initialize blink state and waypoint variables
blink_detected = False  # This flag tracks whether a blink has been detected

# Main loop
while True:
    _, frame = cap.read()
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = detector(gray)

    for face in faces:
        landmarks = predictor(gray, face)

        # Calculate EAR for both eyes
        left_eye_region = np.array([(landmarks.part(point).x, landmarks.part(point).y) for point in range(36, 42)], np.int32)
        right_eye_region = np.array([(landmarks.part(point).x, landmarks.part(point).y) for point in range(42, 48)], np.int32)
        left_eye_ear = eye_aspect_ratio(left_eye_region)
        right_eye_ear = eye_aspect_ratio(right_eye_region)
        ear = (left_eye_ear + right_eye_ear) / 2.0

        # Detect blinking
        if ear < 0.21:
            print("Blinking")
            blink_detected = True  # Set the blink detected flag
        else:
            # Gaze direction detection only occurs if a blink was detected in the previous frame
            if blink_detected:
                left_gaze = calculate_gaze_direction(left_eye_region, gray)
                right_gaze = calculate_gaze_direction(right_eye_region, gray)
                if left_gaze == right_gaze:
                    print(f"Looking {left_gaze}")
                    current_wp = send_data(left_gaze, current_wp)  # Execute command based on gaze direction
                else:
                    print("Looking forward")
                blink_detected = False  # Reset blink detected flag after executing command

    cv2.imshow("Frame", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

# Visualization code follows here


from mpl_toolkits.mplot3d import Axes3D

# Assuming waypoints_history stores all waypoints visited including the origin and destination
waypoints_history = [(0, 0, 0), *zip(*[current_wp, destination_wp])]

fig = plt.figure()
ax = fig.add_subplot(111, projection='3d')

# Extract x, y, z coordinates for plotting
x_coords, y_coords, z_coords = zip(*waypoints_history)

# Plot the path
ax.plot(x_coords, y_coords, z_coords, marker='o', color='b', label="Path")

# Highlight the destination
ax.scatter(*destination_wp, color='red', s=100, label="Destination")

# Set labels and title
ax.set_xlabel('X-axis')
ax.set_ylabel('Y-axis')
ax.set_zlabel('Z-axis')
ax.set_title(f"3D Path to Destination with {rewards} Rewards")

plt.legend()
plt.show()
