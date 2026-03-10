import time
from utils import calculate_ear, calculate_mar, calculate_head_tilt, play_alarm


class FatigueDetector:
    def __init__(self):

        # ==========================
        # HEAD TILT (cabeça caindo)
        # ==========================
        self.HEAD_TILT_THRESHOLD = 15
        self.HEAD_CONSEC_FRAMES = 15
        self.head_counter = 0

        # ==========================
        # LIMIARES
        # ==========================
        self.EAR_THRESHOLD = 0.20
        self.MAR_THRESHOLD = 0.40

        self.EAR_CONSEC_FRAMES = 20
        self.MAR_CONSEC_FRAMES = 8

        # Contadores
        self.eye_closed_counter = 0
        self.yawn_counter = 0

        # Estado
        self.state = "Apto para dirigir"

        # Controle de alarme
        self.alarm_on = False

    def update(self, left_eye, right_eye, mouth, nose, chin):
        """
        Atualiza estado baseado nos pontos extraídos.
        """

        # ==========================
        # HEAD TILT
        # ==========================
        head_angle = calculate_head_tilt(nose, chin)
        print(f"Head angle: {head_angle:.2f}")

        if head_angle > self.HEAD_TILT_THRESHOLD:
            self.head_counter += 1
        else:
            self.head_counter = 0

        # ==========================
        # EAR
        # ==========================
        left_ear = calculate_ear(left_eye)
        right_ear = calculate_ear(right_eye)
        ear = (left_ear + right_ear) / 2.0

        # ==========================
        # MAR
        # ==========================
        mar = calculate_mar(mouth)
        print(f"MAR: {mar:.2f}")

        if ear < self.EAR_THRESHOLD:
            self.eye_closed_counter += 1
        else:
            self.eye_closed_counter = 0

        if mar > self.MAR_THRESHOLD:
            self.yawn_counter += 1
        else:
            self.yawn_counter = 0

        # ==========================
        # DEFINIÇÃO DE ESTADO
        # ==========================
        if self.head_counter >= self.HEAD_CONSEC_FRAMES:
            self.state = "PERIGO: Cabeca caindo"
            if not self.alarm_on:
                play_alarm()
                self.alarm_on = True

        elif self.eye_closed_counter >= self.EAR_CONSEC_FRAMES:
            self.state = "PERIGO: Sonolencia"
            if not self.alarm_on:
                play_alarm()
                self.alarm_on = True

        elif self.yawn_counter >= self.MAR_CONSEC_FRAMES:
            self.state = "Alerta: Cansaco"

        else:
            self.state = "Apto para dirigir"
            self.alarm_on = False

        return self.state, ear, mar
