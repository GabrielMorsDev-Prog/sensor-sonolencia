import cv2
import math
import time
import winsound
import threading
import random
import csv
import os
from face_detection import FaceDetector
from ultralytics import YOLO
from display import draw_status

# --- FUNÇÃO DE REGISTRO COM FOTO ---
def registrar_evento(tipo_alerta, frame_para_foto):
    pasta = "ocorrencias"
    if not os.path.exists(pasta):
        os.makedirs(pasta)
    
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    data_hora_log = time.strftime("%Y-%m-%d %H:%M:%S")
    nome_foto = f"{pasta}/{timestamp}_{tipo_alerta.replace(' ', '_')}.jpg"
    
    cv2.imwrite(nome_foto, frame_para_foto)
    
    arquivo_log = "historico_monitoramento.csv"
    try:
        with open(arquivo_log, mode='a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([data_hora_log, tipo_alerta, nome_foto])
    except: pass

# --- CONFIGURAÇÕES DE ALARME ---
def tocar_alarme():
    try: winsound.Beep(2500, 400)
    except: pass

def disparar_som():
    threading.Thread(target=tocar_alarme, daemon=True).start()

def draw_modern_alert(img, text, pos, color):
    try:
        x, y = pos
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.6
        thickness = 2
        (text_w, text_h), _ = cv2.getTextSize(text, font, font_scale, thickness)
        overlay = img.copy()
        bg_x1, bg_y1 = x - 10, y - text_h - 15
        bg_x2, bg_y2 = x + text_w + 20, y + 12
        cv2.rectangle(overlay, (bg_x1, bg_y1), (bg_x2, bg_y2), (25, 25, 25), -1) 
        cv2.addWeighted(overlay, 0.7, img, 0.3, 0, img)
        cv2.rectangle(img, (bg_x1, bg_y1), (bg_x1 + 5, bg_y2), color, -1)
        cv2.putText(img, text, (x + 12, y), font, font_scale, (255, 255, 255), thickness, cv2.LINE_AA)
    except: pass

# --- PARÂMETROS ---
EYE_TIME_THRESHOLD = 0.6
EAR_SENSITIVITY = 0.18 # Ajustado para o boné
MAR_SENSITIVITY = 0.45
HEAD_DROP_THRESHOLD = 0.28 
PONTOS_CLEAN = [152, 234, 454, 33, 133, 159, 145, 362, 263, 386, 374, 61, 291, 1, 4]

# --- ESTADOS INICIAIS ---
mouth_start_time = eye_start_time = None
ultimo_som_alarme = frame_count = alert_head_counter = alert_phone_counter = 0
base_queixo_y = celular_box = None
intervalo_entre_bips = 0.8
ja_registrou_fadiga = ja_registrou_celular = ja_registrou_cabeca = ja_registrou_olhos = False

face_detector = FaceDetector()
modelo_celular = YOLO("yolov8n.pt")
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

print("Sistema Reiniciado com Visual Completo. Pressione 'Q' para sair.")

try:
    while True:
        ret, frame = cap.read()
        if not ret or frame is None: continue

        frame = cv2.resize(frame, (640, 480))
        h, w, _ = frame.shape
        frame_count += 1
        
        alerta_ativo_agora = False
        mensagens_alerta = [] 

        # 1. DETECÇÃO DE CELULAR
        if frame_count % 8 == 0:
            try:
                resultados = modelo_celular.predict(frame, conf=0.45, imgsz=320, verbose=False)
                celular_box = None
                for r in resultados:
                    for box in r.boxes:
                        if int(box.cls[0]) == 67:
                            alert_phone_counter = 20
                            celular_box = [int(c) for c in box.xyxy[0].tolist()]
                            if not ja_registrou_celular:
                                registrar_evento("Uso de Celular", frame)
                                ja_registrou_celular = True
            except: pass

        if alert_phone_counter > 0:
            alerta_ativo_agora = True
            mensagens_alerta.append(("PERIGO: CELULAR!", (0, 0, 255)))
            alert_phone_counter -= 1
            if celular_box: # Efeito visual dos pontos amarelos no celular
                x1, y1, x2, y2 = celular_box
                for _ in range(5):
                    cv2.circle(frame, (random.randint(x1, x2), random.randint(y1, y2)), 2, (0, 255, 255), -1)
        else: ja_registrou_celular = False

        # 2. DETECÇÃO DE FACE E HUD
        face_landmarks = face_detector.detect(frame)
        if face_landmarks:
            try:
                # Desenha os pontos HUD (Cianos)
                for idx in PONTOS_CLEAN:
                    lm = face_landmarks.landmark[idx]
                    cv2.circle(frame, (int(lm.x * w), int(lm.y * h)), 2, (255, 255, 0), -1)

                data = face_detector.extract_eye_mouth_points(face_landmarks, frame.shape)
                if data:
                    left_eye, right_eye, mouth, nose_pts, _ = data
                    
                    # --- BOCEJO ---
                    mar = math.dist(mouth[2], mouth[6]) / math.dist(mouth[0], mouth[4])
                    esta_bocejando = False
                    if mar > MAR_SENSITIVITY:
                        if mouth_start_time is None: mouth_start_time = time.time()
                        elif time.time() - mouth_start_time > 0.8:
                            alerta_ativo_agora = True
                            esta_bocejando = True
                            mensagens_alerta.append(("ALERTA: BOCEJO!", (0, 255, 255)))
                            if not ja_registrou_fadiga:
                                registrar_evento("Fadiga - Bocejo", frame)
                                ja_registrou_fadiga = True
                    else:
                        mouth_start_time = None
                        ja_registrou_fadiga = False

                    # --- CABEÇA (ÂNCORE DO NARIZ PARA BONÉ) ---
                    p_nariz = face_landmarks.landmark[1]
                    p_queixo = face_landmarks.landmark[152]
                    dist_ref = abs(p_queixo.y - p_nariz.y)
                    
                    if base_queixo_y is None: base_queixo_y = p_queixo.y
                    
                    if not esta_bocejando:
                        if p_queixo.y > base_queixo_y + (dist_ref * HEAD_DROP_THRESHOLD):
                            alert_head_counter = 20
                            if not ja_registrou_cabeca:
                                registrar_evento("Distracao - Cabeca Baixa", frame)
                                ja_registrou_cabeca = True
                        else:
                            base_queixo_y = base_queixo_y * 0.99 + p_queixo.y * 0.01
                            ja_registrou_cabeca = False
                    
                    if alert_head_counter > 0:
                        alerta_ativo_agora = True
                        mensagens_alerta.append(("OLHAR NA ESTRADA!", (0, 165, 255)))
                        alert_head_counter -= 1

                    # --- OLHOS ---
                    ear = (math.dist(left_eye[1], left_eye[5]) + math.dist(left_eye[2], left_eye[4])) / (2 * math.dist(left_eye[0], left_eye[3]))
                    if ear < EAR_SENSITIVITY:
                        if eye_start_time is None: eye_start_time = time.time()
                        elif time.time() - eye_start_time > EYE_TIME_THRESHOLD:
                            alerta_ativo_agora = True
                            mensagens_alerta.append(("PERIGO: OLHOS FECHADOS!", (0, 0, 255)))
                            if not ja_registrou_olhos:
                                registrar_evento("Fadiga - Olhos Fechados", frame)
                                ja_registrou_olhos = True
                    else:
                        eye_start_time = None
                        ja_registrou_olhos = False
            except: pass

        # 3. RENDERIZAÇÃO FINAL
        if alerta_ativo_agora:
            cv2.rectangle(frame, (0, 0), (w, h), (0, 0, 255), 5)
            if time.time() - ultimo_som_alarme > intervalo_entre_bips:
                disparar_som()
                ultimo_som_alarme = time.time()
            for i, (msg, cor) in enumerate(mensagens_alerta):
                draw_modern_alert(frame, msg, (30, 80 + (i * 50)), cor)
        
        cv2.imshow("Driver Monitoring", draw_status(frame, "PERIGO" if alerta_ativo_agora else "NORMAL"))
        if cv2.waitKey(1) & 0xFF == ord('q'): break

except KeyboardInterrupt:
    print("\nEncerrando...")
finally:
    cap.release()
    cv2.destroyAllWindows()