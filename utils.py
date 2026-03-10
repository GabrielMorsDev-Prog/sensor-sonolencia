import numpy as np
import cv2
import time
import threading
import os
import math

# CALCULO DE DISTANCIA EUCLIDIANA
def euclidean_distance(p1, p2):
    return np.linalg.norm(np.array(p1) - np.array(p2))

# EAR - EYE ASPECT RATIO
def calculate_ear(eye_points):
    """ eye_points: lista com 6 pontos de olho """
    A = euclidean_distance(eye_points[1], eye_points[5])
    B = euclidean_distance(eye_points[2], eye_points[4])
    C = euclidean_distance(eye_points[0], eye_points[3])

    ear = (A + B) / (2.0 * C)
    return ear

# MAR - MOUTH ASPECT RATIO
def calculate_mar(mouth_points):
    """ mouth_points: lista com 8 pontos da boca """
    A = euclidean_distance(mouth_points[1], mouth_points[7])
    B = euclidean_distance(mouth_points[2], mouth_points[6])
    C = euclidean_distance(mouth_points[3], mouth_points[5])
    D = euclidean_distance(mouth_points[0], mouth_points[4])

    mar = (A + B + C) / (3.0 * D)
    return mar

# ALARME SONORO
def play_alarm(sound_path="alarm.wav"):
    def alarm():
        # Verifica se o arquivo existe antes de tentar tocar
        if os.path.exists(sound_path):
            os.system(f"start {sound_path}") # Windows
        else:
            print("Arquivo de som não encontrado!")
            
    threading.Thread(target=alarm).start()


import math

def calculate_head_tilt(nose, chin):
    dx = chin[0] - nose[0]
    dy = chin[1] - nose[1]

    angle = math.degrees(math.atan2(dy, dx))
    return angle
