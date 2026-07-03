import cv2
import numpy as np
import dlib
from math import hypot
import pyglet
import time
import socket
import struct
import matlab.engine

# import threading
# from call_m import run_matlab_script_from_path

# # Define a function to run your MATLAB script in a separate thread
# def run_matlab_in_thread(script_name, script_directory):
#     run_matlab_script_from_path(script_name, script_directory)
#
# # Start the MATLAB script in a separate thread
#
script= "starling_launcher"
dir = "E:\Pycharm\myenv\Thesis\Starling\Starling_Simulink"
#
# matlab_thread = threading.Thread(target=run_matlab_in_thread, args=(script, dir))
# matlab_thread.start()


#load sunds
sound = pyglet.media.load("blinking.mp3", streaming= False)

cap = cv2.VideoCapture(0)
board = np.zeros((500,500), np.uint8)
# board[:] = 255

detector = dlib.get_frontal_face_detector()
predictor = dlib.shape_predictor("shape_predictor_68_face_landmarks.dat")

# Keyboard = np.zeros((600, 1000,3), np.uint8)
Keyboard = np.zeros((600, 600,3), np.uint8)
keys_set_1 = {0: "Up", 1: "^", 2: "rtl",
              3: "<", 4: "v", 5: ">",
              6: "Dn", 7: "X", 8: "H"}


# keys_set_1 = {0: "Q", 1: "W", 2: "E", 3: "R", 4: "T",
#               5: "A", 6: "S", 7: "D", 8: "F", 9:"G",
#               10: "Z", 11: "X", 12: "C", 13: "V", 14: "B"}

# letter_positions = {
#     "Q": (1,0,-1.5), "W": (1,0,-2), "E": (1,0,-0.5), "R": (0,1,-0.7),
#     "T": (1,0,-0.8), "A": (0,1,-1.7), "S": (1,0,-1.9), "D": (0,1,-1.9),
#     "F": (0,0,-0.8), "G": (0,1,-0.4), "Z": (0,1,-2), "X": (1,0,-1.7),
#     "C": (1,0,-2.5), "V": (0,1,-2.5), "B": (0,1,-3)}

def letter(letter_index, text, letter_light):
    if letter_index == 0:
        x = 0
        y = 0

    elif letter_index ==1:
        x = 200
        y = 0
    elif letter_index ==2:

        x = 400
        y = 0
    # elif letter_index ==3:
    #     x = 600
    #     y = 0
    # elif letter_index ==4:
    #     x = 800
    #     y = 0
    elif letter_index ==3:
        x = 0
        y = 200
    elif letter_index ==4:
        x = 200
        y = 200
    elif letter_index ==5:
        x = 400
        y = 200
    # elif letter_index ==8:
    #     x = 600
    #     y = 200
    # elif letter_index ==9:
    #     x = 800
    #     y = 200
    elif letter_index ==6:
        x = 0
        y = 400
    elif letter_index ==7:
        x = 200
        y = 400
    elif letter_index ==8:
        x = 400
        y = 400
    # elif letter_index ==13:
    #     x = 600
    #     y = 400
    # elif letter_index ==14:
    #     x = 800
    #     y = 400
    # elif letter_index ==15:
    #     x = 0
    #     y = 600
    # elif letter_index ==16:
    #     x = 200
    #     y = 600
    # elif letter_index ==17:
    #     x = 400
    #     y = 600
    # elif letter_index ==18:
    #     x = 600
    #     y = 600
    # elif letter_index ==19:
    #     x = 800
    #     y = 600
    # elif letter_index ==20:
    #     x = 0
    #     y = 800
    # elif letter_index ==21:
    #     x = 200
    #     y = 800
    # elif letter_index ==22:
    #     x = 400
    #     y = 800
    # elif letter_index ==23:
    #     x = 600
    #     y = 800
    # elif letter_index ==24:
    #     x = 800
    #     y = 800

    width = 200
    height = 200
    th = 3

    if letter_light is True:
        cv2.rectangle(Keyboard, (x + th,y+ th), (x+width-th,y+height-th), (255,255,255),-1)
    else:
        cv2.rectangle(Keyboard, (x + th,y+ th), (x+width-th,y+height-th), (255,0,0),th)

#Text setting
    font_letter = cv2.FONT_HERSHEY_PLAIN
    font_scale = 10
    font_th = 4
    text_size = cv2.getTextSize(text, font_letter, font_scale, font_th)[0]
    width_text, height_text = text_size[0], text_size[1]
    text_x = int((width - width_text) / 2) + x
    text_y = int((height + height_text) / 2) + y
    cv2. putText(Keyboard, text, (text_x,text_y), font_letter, font_scale, (255, 0, 0), font_th)

def midpoint(p1, p2):
    return int ((p1.x + p2.x)/2), int ((p1.y + p2.y)/2)

font = cv2.FONT_HERSHEY_PLAIN

def printt(text):
    letter_positions = {
    "Up": [0,0,-1], "^": [1,0,0], "L": [0,0,0],
    "<": [0,-1,0], "v": [-1,0,0], ">": [0,1,0],
    "Dn": [0,0,1], "X": [0,0,0], "C": [0,0,-1]
}
    p = letter_positions.get(text)
    print(type(p))

def send_data(text,port,wp):
    letter_positions = {
    "Up": [0,0,-1], "^": [1,0,0], "rtl": [0,0,0],
    "<": [0,-1,0], "v": [-1,0,0], ">": [0,1,0],
    "Dn": [0,0,1], "X": [0,0,0], "H": [0,0,-1]
}
#     letter_positions = {
#     "Q": [1,0,-1.5], "W": [1,0,-2], "E": [1,0,-0.5], "R": [0,1,-0.7],
#     "T": [1,0,-0.8], "A": [0,1,-1.7], "S": [1,0,-1.9], "D": [0,1,-1.9],
#     "F": [0,0,-0.8], "G": [0,1,-0.4], "Z": [0,1,-2], "X": [0,0,0],
#     "C": [1,0,-2.5], "V": [0,1,-2.5], "B": [0,1,-3]
# }
        # Create a UDP socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    # Server address and port
    server_address = ('localhost', port)

    init_cmd = [0, 0, 0]
    # Attempt to get the command from letter_positions; use a default value if not found
    command = letter_positions.get(text,init_cmd )

    # Update wp with the command; since wp starts as init_wp, it's always defined here
    wp = [wp[i] + command[i] for i in range(3)]
    if text == "rtl":
        wp = letter_positions.get(text)
    if text == "H":
        wp = letter_positions.get(text)

    # Pack wp as three double-precision floats
    message = struct.pack('ddd', *wp)

    # Send the bytes over UDP
    sock.sendto(message, server_address)

    # Close the socket
    sock.close()

    return wp


def get_mouth_opening_ratio(mouth_points, facial_landmarks):
    top_lip_points = [facial_landmarks.part(point).y for point in mouth_points[:6]]
    bottom_lip_points = [facial_landmarks.part(point).y for point in mouth_points[6:12]]

    top_lip = sum(top_lip_points) / len(top_lip_points)
    bottom_lip = sum(bottom_lip_points) / len(bottom_lip_points)

    mouth_opening = abs(top_lip - bottom_lip)
    return mouth_opening

def get_blinking_ratio(eye_points, facial_landmarks):

        left_point = (facial_landmarks.part(eye_points[0]).x, facial_landmarks.part(eye_points[0]).y)
        right_point = (facial_landmarks.part(eye_points[3]).x, facial_landmarks.part(eye_points[3]).y)
        center_top = midpoint(facial_landmarks.part(eye_points[1]), facial_landmarks.part(eye_points[2]))
        center_bottom = midpoint(facial_landmarks.part(eye_points[5]), facial_landmarks.part(eye_points[4]))

        hor_line_length = hypot((left_point[0] - right_point[0]), (left_point[1] - right_point[1]))
        ver_line_length = hypot((center_top[0] - center_bottom[0]), (center_top[1] - center_bottom[1]))

        ratio = hor_line_length/ver_line_length
        return ratio

def get_gaze_ratio(eye_points, facial_landmarks):
    left_eye_region = np.array([(facial_landmarks.part(eye_points[0]).x, facial_landmarks.part(eye_points[0]).y),
                                    (facial_landmarks.part(eye_points[1]).x, facial_landmarks.part(eye_points[1]).y),
                                    (facial_landmarks.part(eye_points[2]).x, facial_landmarks.part(eye_points[2]).y),
                                    (facial_landmarks.part(eye_points[3]).x, facial_landmarks.part(eye_points[3]).y),
                                    (facial_landmarks.part(eye_points[4]).x, facial_landmarks.part(eye_points[4]).y),
                                    (facial_landmarks.part(eye_points[5]).x, facial_landmarks.part(eye_points[5]).y)], np.int32)


    height, width, _ = frame.shape
    mask =np.zeros((height, width), np.uint8)
    cv2.polylines(mask, [left_eye_region], True, 255, 2)
    cv2.fillPoly(mask, [left_eye_region], 255)
    eye = cv2.bitwise_and(gray, gray, mask=mask)

    min_x = np.min(left_eye_region[:,0])
    max_x = np.max(left_eye_region[:,0])
    min_y = np.min(left_eye_region[:,1])
    max_y = np.max(left_eye_region[:,1])

    gray_eye = eye[min_y : max_y, min_x : max_x]
    _, threshold_eye = cv2.threshold(gray_eye, 70, 255, cv2.THRESH_BINARY)
    height, width = threshold_eye.shape
    left_side_threshold = threshold_eye[0: height, 0: int(width/2)]
    left_side_white = cv2.countNonZero(left_side_threshold)
    right_side_threshold = threshold_eye[0: height, int(width/2): width]
    right_side_white = cv2.countNonZero(right_side_threshold)

    if left_side_white == 0:
        gaze_ratio = 1
    elif right_side_white == 0:
        gaze_ratio = 5
    else:
        gaze_ratio = left_side_white/right_side_white
    return gaze_ratio

#Counters
frames = 0
letter_index = 0
blinking_frames=0
text = ""
wp = [0,0,0]

while True:

    blinked = 0
    _, frame = cap.read()
    cv2.resize(frame, None, fx=0.5, fy=0.5)
    Keyboard[:] = (0,0,0)
    frames += 1
    new_frame = np.zeros ((500,500, 3), np.uint8)
    gray =cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    active_letter = keys_set_1[letter_index]

    faces = detector(gray)
    for face in faces:
        x, y = face.left(), face.top()
        x1, y1 = face.right(), face.bottom()


        landmarks = predictor(gray, face)

        #Detect blinking
        left_eye_ratio = get_blinking_ratio([36, 37, 38, 39, 40, 41], landmarks)
        righ_eye_ratio = get_blinking_ratio([42, 43, 44, 45, 46, 47], landmarks)
        blinking_ratio = (left_eye_ratio + righ_eye_ratio) /2



        if blinking_ratio>5.7:
            cv2.putText(frame, "BLINKING", (50,150), font, 4, (255,0,0), thickness=3)
            blinking_frames += 1
            frames -= 1

            if blinking_frames == 5:
                if text:
                    # text = ""
                    text=active_letter
                    sound.play()
                    time.sleep(1)
                    blinked = 1
                    # active_letter = ""
                else:
                    text=active_letter
                    sound.play()
                    time.sleep(1)
                    blinked = 1
                    # active_letter = ""

        else:
            blinking_frames = 0
        #Gaze detection

        gaze_ratio_left_eye = get_gaze_ratio([36, 37, 38, 39, 40, 41], landmarks)
        gaze_ratio_right_eye = get_gaze_ratio([42, 43, 44, 45, 46, 47], landmarks)

        gaze_ratio = (gaze_ratio_right_eye + gaze_ratio_left_eye) / 2

        # if gaze_ratio<=1:
        #     # cv2.putText(frame, "Right", (50, 100), font, 2, (0, 0, 255), 3)
        #     # new_frame[:] = (0,0,255)
        #     right_sound.play()
        #     time.sleep(2)
        #
        # else:
        #     left_sound.play()
        #     time.sleep(2)
        #     # new_frame[:] = (255,0,0)
        #     # cv2.putText(frame, "Left", (50, 100), font, 2, (0, 0, 255), 3)



# # Inside the main loop, after face landmarks detection
#         mouth_opening_ratio = get_mouth_opening_ratio([48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59], landmarks)
#
# # Define a threshold for mouth opening
#         MOUTH_OPENING_THRESHOLD = 18  # Adjust this value based on your requirement
#
#         if mouth_opening_ratio > MOUTH_OPENING_THRESHOLD:
#             cv2.putText(frame, "Mouth OPEN", (50, 200), font, 2, (0, 255, 0), 3)
#         else:
#             cv2.putText(frame, "Mouth CLOSED", (50, 200), font, 2, (0, 255, 0), 3)

    # if frames == 15:
    #     letter_index += 1
    #     frames = 0
    # if letter_index == 15:
    #     letter_index = 0
    if frames == len(keys_set_1):
        letter_index += 1
        frames = 0
    if letter_index == len(keys_set_1):
        letter_index = 0

    # for i in range(15):
    #     if i == letter_index:
    #         light = True
    #     else:
    #         light = False
    #     letter(i, keys_set_1[i], light)
    for i in range(len(keys_set_1)):
        if i == letter_index:
            light = True
        else:
            light = False
        letter(i, keys_set_1[i], light)

    board[:] = 240
    # board = (255,255,244)
    cv2.putText(board, text, (10,100), font, 4, 0, 3)
    #print(text)

#Showing Direction

    cv2.imshow("Frame", frame)
    cv2.imshow("Virtual Keyboard", Keyboard)
    cv2.imshow("Board", board)
    key = cv2.waitKey(40)
    if key == 27:  # ASCII value of ESC
        break  # Make sure this line is correctly indented within the 'while True' loop

    # printt(text)
# End of While loop
    if blinked == 1:
        wp = send_data(text,25000,wp)



cap.release()
cv2.destroyAllWindows()

