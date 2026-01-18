import cv2
import os
import json

# --- Configuração do Banco de Dados ---
ARQUIVO_DB = "usuarios.json"

if not os.path.exists(ARQUIVO_DB):
    print("[ERRO] Arquivo 'usuarios.json' não encontrado!")
    print("Execute o '00_cadastro.py' primeiro.")
    exit()

with open(ARQUIVO_DB, 'r') as f:
    usuarios = json.load(f)

# --- Entrada do Usuário ---
print("\nUsuários cadastrados:", list(usuarios.keys()))
nome_input = input("Digite o nome da pessoa para capturar fotos: ").strip()

if nome_input not in usuarios:
    print(f"[ERRO] Usuário '{nome_input}' não encontrado. Cadastre-o primeiro.")
    exit()

face_id = usuarios[nome_input] # Recupera o ID numérico automaticamente
print(f"\n[INFO] Iniciando captura para {nome_input} (ID: {face_id})")

# --- Início da Captura (Código padrão) ---
if not os.path.exists('dataset'):
    os.makedirs('dataset')

cam = cv2.VideoCapture(0)
cam.set(3, 640) 
cam.set(4, 480) 

face_detector = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

count = 0
print("\n [INFO] Olhe para a câmera...")

while(True):
    ret, img = cam.read()
    img = cv2.flip(img, 1) 
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    faces = face_detector.detectMultiScale(gray, 1.3, 5)

    for (x,y,w,h) in faces:
        cv2.rectangle(img, (x,y), (x+w,y+h), (255,0,0), 2)     
        count += 1
        # Salva usando o ID numérico que recuperamos do JSON
        cv2.imwrite(f"dataset/User.{face_id}.{count}.jpg", gray[y:y+h,x:x+w])
        cv2.imshow('image', img)

    k = cv2.waitKey(100) & 0xff 
    if k == 27: 
        break
    elif count >= 30: 
         break

print(f"\n [INFO] 30 fotos capturadas para {nome_input}.")
cam.release()
cv2.destroyAllWindows()