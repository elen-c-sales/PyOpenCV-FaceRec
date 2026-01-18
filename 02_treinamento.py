import cv2
import numpy as np
from PIL import Image
import os

path = 'dataset'

recognizer = cv2.face.LBPHFaceRecognizer_create()
detector = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

def getImagesAndLabels(path):
    imagePaths = [os.path.join(path,f) for f in os.listdir(path)]     
    faceSamples=[]
    ids = []

    for imagePath in imagePaths:
        # Converte para escala de cinza
        PIL_img = Image.open(imagePath).convert('L') 
        img_numpy = np.array(PIL_img,'uint8')

        # Extrai o ID do nome do arquivo (User.1.1.jpg)
        id = int(os.path.split(imagePath)[-1].split(".")[1])
        
        faces = detector.detectMultiScale(img_numpy)
        
        for (x,y,w,h) in faces:
            faceSamples.append(img_numpy[y:y+h,x:x+w])
            ids.append(id)

    return faceSamples,ids

print ("\n [INFO] Treinando faces. Aguarde alguns segundos...")
faces, ids = getImagesAndLabels(path)
recognizer.train(faces, np.array(ids))

# Salva o modelo treinado
recognizer.write('trainer.yml') 

print(f"\n [INFO] {len(np.unique(ids))} faces treinadas. Arquivo 'trainer.yml' criado.")