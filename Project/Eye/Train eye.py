import cv2
import numpy as np
import dlib
from scipy.spatial import distance as dist

# Load Dlib's face detector and landmark predictor
detector = dlib.get_frontal_face_detector()
predictor = dlib.shape_predictor("shape_predictor_68_face_landmarks.dat")

# Function to calculate Eye Aspect Ratio (EAR)
def eye_aspect_ratio(eye):
    A = dist.euclidean(eye[1], eye[5])
    B = dist.euclidean(eye[2], eye[4])
    C = dist.euclidean(eye[0], eye[3])
    ear = (A + B) / (2.0 * C)
    return ear

# Function to get the eye region
def get_eye_region(landmarks, eye_points):
    region = np.array([(landmarks.part(point).x, landmarks.part(point).y) for point in eye_points], np.int32)
    return region

# Function to calculate gaze direction
def calculate_gaze_direction(eye_region, gray_frame):
    # Mask for the eye region
    height, width = gray_frame.shape
    mask = np.zeros((height, width), dtype=np.uint8)
    cv2.polylines(mask, [eye_region], True, 255, 2)
    cv2.fillPoly(mask, [eye_region], 255)

    # Extract the eye from the frame
    eye = cv2.bitwise_and(gray_frame, gray_frame, mask=mask)

    # Find the bounding box of the eye region
    min_x = np.min(eye_region[:, 0])
    max_x = np.max(eye_region[:, 0])
    min_y = np.min(eye_region[:, 1])
    max_y = np.max(eye_region[:, 1])

    # Crop the eye image out of the frame
    cropped_eye = eye[min_y:max_y, min_x:max_x]

    # Apply binary threshold
    _, threshold_eye = cv2.threshold(cropped_eye, 70, 255, cv2.THRESH_BINARY)

    # Split the eye image into left and right halves
    height, width = threshold_eye.shape
    left_half = threshold_eye[0:height, 0:int(width / 2)]
    right_half = threshold_eye[0:height, int(width / 2):width]

    # Calculate the white pixel count in each half
    left_white = cv2.countNonZero(left_half)
    right_white = cv2.countNonZero(right_half)

    # Determine the direction based on the white pixel ratio
    if left_white < right_white:
        gaze_direction = "right"
    else:
        gaze_direction = "left"

    return gaze_direction

# Video capture
cap = cv2.VideoCapture(0)
EAR_THRESHOLD = 0.21  # Threshold for EAR to detect blinks, adjust based on your needs
CONSEC_FRAMES_FOR_BLINK = 3  # Number of consecutive frames with low EAR to consider as a blink
blink_frames = 0

while True:
    _, frame = cap.read()
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = detector(gray)

    for face in faces:
        landmarks = predictor(gray, face)

        # Extract eye regions and calculate EAR for both eyes
        left_eye_pts = np.array([(landmarks.part(n).x, landmarks.part(n).y) for n in range(36, 42)])
        right_eye_pts = np.array([(landmarks.part(n).x, landmarks.part(n).y) for n in range(42, 48)])
        left_EAR = eye_aspect_ratio(left_eye_pts)
        right_EAR = eye_aspect_ratio(right_eye_pts)
        ear = (left_EAR + right_EAR) / 2.0

        # Check for blinks
        if ear < EAR_THRESHOLD:
            blink_frames += 1
            if blink_frames >= CONSEC_FRAMES_FOR_BLINK:
                print("Blink Detected")
        else:
            blink_frames = 0

        # Calculate gaze direction for both eyes and decide on the dominant direction
        left_eye_region = get_eye_region(landmarks, range(36, 42))
        right_eye_region = get_eye_region(landmarks, range(42, 48))
        left_gaze = calculate_gaze_direction(left_eye_region, gray)
        right_gaze = calculate_gaze_direction(right_eye_region, gray)

        if left_gaze == "left" and right_gaze == "left":
            print("Looking Left")
        elif left_gaze == "right" and right_gaze == "right":
            print("Looking Right")
        # Optionally, handle straight gaze or conflicting directions

    cv2.imshow("Frame", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
