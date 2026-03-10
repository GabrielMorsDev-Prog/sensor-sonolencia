import cv2
import mediapipe as mp

class FaceDetector:
    def __init__(self):
        self.face_mesh = mp.solutions.face_mesh.FaceMesh(
    static_image_mode=False,
    max_num_faces=1,
    refine_landmarks=False,  # ← AQUI
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)
        
        
    def detect(self, frame):
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(rgb_frame)

        if results.multi_face_landmarks:
            return results.multi_face_landmarks[0]
        
        return None
    
    def extract_eye_mouth_points(self, face_landmarks, frame_shape):
        h, w, _ = frame_shape

        LEFT_EYE = [33, 160, 158, 133, 153, 144]
        RIGHT_EYE = [362, 385, 387, 263, 373, 380]
        MOUTH = [78, 81, 13, 311, 308, 402, 14, 178]

        NOSE = 1
        CHIN = 152

        left_eye = []
        right_eye = []
        mouth = []

        for idx in LEFT_EYE:
            x = int(face_landmarks.landmark[idx].x * w)
            y = int(face_landmarks.landmark[idx].y * h)
            left_eye.append((x, y))

        for idx in RIGHT_EYE:
            x = int(face_landmarks.landmark[idx].x * w)
            y = int(face_landmarks.landmark[idx].y * h)
            right_eye.append((x, y))

        for idx in MOUTH:
            x = int(face_landmarks.landmark[idx].x * w)
            y = int(face_landmarks.landmark[idx].y * h)
            mouth.append((x, y))

        nose = (int(face_landmarks.landmark[NOSE].x * w),
                int(face_landmarks.landmark[NOSE].y * h))

        chin = (int(face_landmarks.landmark[CHIN].x * w),
                int(face_landmarks.landmark[CHIN].y * h))

        return left_eye, right_eye, mouth, nose, chin
