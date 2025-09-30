import mediapipe
import cv2 as cv
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
from draw import draw_landmarks_on_image
import numpy as np
import pyautogui



base_options = python.BaseOptions(model_asset_path='hand_landmarker.task')
options = vision.HandLandmarkerOptions(base_options=base_options,
                                       num_hands=1)
detector = vision.HandLandmarker.create_from_options(options)


def calc_distance(landmark1,landmark2):
    point1 = np.array([landmark1.x, landmark1.y, landmark1.z])
    point2 = np.array([landmark2.x, landmark2.y, landmark2.z])
    distance = np.linalg.norm(point1 - point2)
    return distance

def is_hand_open(detection_results,current_state):
    if detection_results  and detection_result.hand_landmarks:
        landmarks = detection_result.hand_landmarks[0]         
        thumb_tip = landmarks[4]
        pinky_tip = landmarks[8]
        # palm = landmarks[0]
        # middle_tip = landmarks[9]

        # hand_size = calc_distance(palm,middle_tip)
        thumb_pinky_dis = calc_distance(thumb_tip,pinky_tip)

        threshold = 0.05
        is_open = thumb_pinky_dis > threshold
        # is_open = thumb_pinky_dis > (hand_size * threshold)
        should_press = is_open and not current_state
        return is_open, should_press 
    else:
         return current_state, False

cap = cv.VideoCapture(0)
current_state = False
while True:
    ret, frame = cap.read()
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame)
    detection_result = detector.detect(mp_image)
    new_state,should_press = is_hand_open(detection_result,current_state=current_state)
    current_state = new_state
    annotated_image = draw_landmarks_on_image(mp_image.numpy_view(), detection_result)
    image_r = cv.cvtColor(annotated_image, cv.COLOR_RGB2BGR)
    cv.imshow('hand land_marks',image_r)
    if should_press:
        pyautogui.press('space')

    if cv.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()    
cv.destroyAllWindows()




