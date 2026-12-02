import cv2
import mediapipe as mp
from scipy.spatial import distance

mp_face_mesh = mp.solutions.face_mesh

LEFT_EYE = [33, 160, 158, 133, 153, 144]
RIGHT_EYE = [362, 385, 387, 263, 373, 380]

def calculate_ear(eye):
    A = distance.euclidean(eye[1], eye[5])
    B = distance.euclidean(eye[2], eye[4])
    C = distance.euclidean(eye[0], eye[3])
    return (A + B) / (2.0 * C)

def detect_ear(frame):

    h, w, _ = frame.shape

    with mp_face_mesh.FaceMesh(
        static_image_mode=False,
        max_num_faces=1,
        refine_landmarks=True
    ) as face_mesh:

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = face_mesh.process(rgb)

        if not results.multi_face_landmarks:
            return None

        landmarks = results.multi_face_landmarks[0].landmark

        left_eye = []
        right_eye = []

        for idx in LEFT_EYE:
            left_eye.append(
                (int(landmarks[idx].x * w),
                 int(landmarks[idx].y * h))
            )

        for idx in RIGHT_EYE:
            right_eye.append(
                (int(landmarks[idx].x * w),
                 int(landmarks[idx].y * h))
            )

        leftEAR = calculate_ear(left_eye)
        rightEAR = calculate_ear(right_eye)

        return round((leftEAR + rightEAR) / 2, 3)