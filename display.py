import cv2
import numpy as np

def draw_status(frame, state):
    height, width, _ = frame.shape

    # ==========================
    # DEFINIÇÃO DE CORES
    # ==========================
    if "PERIGO" in state:
        color = (0, 0, 255)  # Vermelho
    elif "Alerta" in state:
        color = (0, 255, 255)  # Amarelo
    else:
        color = (0, 200, 0)  # Verde

    # ==========================
    # FUNDO SEMI-TRANSPARENTE
    # ==========================
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (width, 80), (0, 0, 0), -1)
    alpha = 0.6
    cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0, frame)

    # ==========================
    # TEXTO PRINCIPAL
    # ==========================
    cv2.putText(
        frame,
        state,
        (30, 55),
        cv2.FONT_HERSHEY_DUPLEX,
        1.2,
        color,
        2,
        cv2.LINE_AA
    )

    return frame