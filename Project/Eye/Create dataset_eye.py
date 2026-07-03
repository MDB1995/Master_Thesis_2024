import cv2
import dlib
import numpy as np
import time
from scipy.spatial import distance as dist

# Initialize video capture and the facial landmark predictor
cap = cv2.VideoCapture(0)
detector = dlib.get_frontal_face_detector()
predictor = dlib.shape_predictor("shape_predictor_68_face_landmarks.dat")

# Function to calculate Eye Aspect Ratio (EAR)
def eye_aspect_ratio(eye):
    # Calculate the euclidean distances between the vertical eye landmarks
    A = dist.euclidean(eye[1], eye[5])
    B = dist.euclidean(eye[2], eye[4])

    # Calculate the euclidean distance between the horizontal eye landmark
    C = dist.euclidean(eye[0], eye[3])

    # Compute the eye aspect ratio
    ear = (A + B) / (2.0 * C)

    return ear


# Specify folders for each category
folders = {
  #  "forward": "Data/Forward",
    "left": "Data/Left",
    "right": "Data/Right",
    "up": "Data/Up",
    "down": "Data/Down"
}

counter = 0
#category = "forward"  # Default category
#category = "left"
#category = "right"
#category = "up"
category = "down"

while True:
    success, img = cap.read()
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    faces = detector(gray)

    # Correction in the landmark points extraction for eye_aspect_ratio calculation

    for face in faces:
        landmarks = predictor(gray, face)

        # Correctly extract the landmarks for left and right eyes
        left_eye_pts = np.array([(landmarks.part(n).x, landmarks.part(n).y) for n in range(36, 42)], dtype=np.int32)
        right_eye_pts = np.array([(landmarks.part(n).x, landmarks.part(n).y) for n in range(42, 48)], dtype=np.int32)

        # Now, you can calculate the EAR correctly
        left_eye_ear = eye_aspect_ratio(left_eye_pts)
        right_eye_ear = eye_aspect_ratio(right_eye_pts)


        # Gaze direction classification logic here
        # For simplicity, this example will not include the full gaze detection logic
        # You can classify the gaze direction based on EAR or other gaze detection techniques

    cv2.imshow("Image", img)
    key = cv2.waitKey(1)

    if key == ord("s"):
        counter += 1
        # Save image to the corresponding folder based on the category
        cv2.imwrite(f'{folders[category]}/Image_{time.time()}.jpg', img)
        print(f"Image saved to {folders[category]}, count: {counter}")

    # Update 'category' based on detected gaze direction
    # category = "left", "right", "up", "down", or "forward"

cap.release()
cv2.destroyAllWindows()
