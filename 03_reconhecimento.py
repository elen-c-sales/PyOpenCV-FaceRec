import cv2
import numpy as np
import json
import os

# --- Carregar Mapeamento de Nomes ---
ARQUIVO_DB = "usuarios.json"
names = {} # Dicionário vazio

if os.path.exists(ARQUIVO_DB):
    with open(ARQUIVO_DB, 'r') as f:
        dados = json.load(f)
        # Inverte o dicionário: Queremos ID -> Nome (ex: {1: "Elen"})
        names = {v: k for k, v in dados.items()}
else:
    print("[ALERTA] Arquivo de usuários não encontrado. Apenas IDs serão mostrados.")

# --- Configuração do Reconhecedor ---
recognizer = cv2.face.LBPHFaceRecognizer_create()
recognizer.read('trainer.yml')
faceCascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

font = cv2.FONT_HERSHEY_SIMPLEX
cam = cv2.VideoCapture(0)
cam.set(3, 640)
cam.set(4, 480)

minW = 0.1*cam.get(3)
minH = 0.1*cam.get(4)

print("[INFO] Iniciando reconhecimento...")

while True:
    ret, img = cam.read()
    img = cv2.flip(img, 1)
    gray = cv2.cvtColor(img,cv2.COLOR_BGR2GRAY)

    faces = faceCascade.detectMultiScale(gray, 1.2, 5, minSize=(int(minW), int(minH)))

    for(x,y,w,h) in faces:
        cv2.rectangle(img, (x,y), (x+w,y+h), (0,255,0), 2)
        
        id, confidence = recognizer.predict(gray[y:y+h,x:x+w])

        # Verifica a confiança (0 é perfeito, acima de 100 é ruim)
        if (confidence < 100):
            # Busca o nome no dicionário pelo ID, se não achar, põe "Indefinido"
            id_name = names.get(id, f"ID:{id}")
            confidence_text = f"  {round(100 - confidence)}%"
        else:
            id_name = "Desconhecido"
            confidence_text = f"  {round(100 - confidence)}%"
        
        cv2.putText(img, str(id_name), (x+5,y-5), font, 1, (255,255,255), 2)
        cv2.putText(img, str(confidence_text), (x+5,y+h-5), font, 1, (255,255,0), 1)  

    cv2.imshow('camera',img) 

    k = cv2.waitKey(10) & 0xff 
    if k == 27: # ESC
        break

cam.release()
cv2.destroyAllWindows()