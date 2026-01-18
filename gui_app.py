import customtkinter as ctk
import cv2
import os
import json
import numpy as np
from PIL import Image, ImageTk
import tkinter as tk
from tkinter import messagebox

# Configuração de Tema
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class FaceRecApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Sistema de Reconhecimento Facial")
        self.geometry("900x600")

        # Configuração do Grid
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Variáveis Globais
        self.usuarios_db = "usuarios.json"
        self.dataset_dir = "dataset"
        self.trainer_file = "trainer.yml"
        self.cap = None
        self.running_camera = False
        self.current_mode = None # 'coleta' ou 'reconhecimento'
        
        # --- Sidebar ---
        self.sidebar_frame = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(5, weight=1)

        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="Face Rec System", font=ctk.CTkFont(size=20, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))

        self.btn_home = ctk.CTkButton(self.sidebar_frame, text="Início", command=self.show_home_frame)
        self.btn_home.grid(row=1, column=0, padx=20, pady=10)

        self.btn_cadastro = ctk.CTkButton(self.sidebar_frame, text="Cadastro", command=self.show_cadastro_frame)
        self.btn_cadastro.grid(row=2, column=0, padx=20, pady=10)

        self.btn_coleta = ctk.CTkButton(self.sidebar_frame, text="Coleta de Faces", command=self.show_coleta_frame)
        self.btn_coleta.grid(row=3, column=0, padx=20, pady=10)

        self.btn_treino = ctk.CTkButton(self.sidebar_frame, text="Treinamento", command=self.show_treino_frame)
        self.btn_treino.grid(row=4, column=0, padx=20, pady=10)

        self.btn_reconhecimento = ctk.CTkButton(self.sidebar_frame, text="Reconhecimento", command=self.show_reconhecimento_frame)
        self.btn_reconhecimento.grid(row=5, column=0, padx=20, pady=10, sticky="n")

        # --- Frames ---
        self.home_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.cadastro_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.coleta_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.treino_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.reconhecimento_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")

        # Configurar Frames
        self.setup_home_frame()
        self.setup_cadastro_frame()
        self.setup_coleta_frame()
        self.setup_treino_frame()
        self.setup_reconhecimento_frame()

        # Iniciar no Home
        self.select_frame_by_name("home")

    def select_frame_by_name(self, name):
        # Parar câmera se estiver rodando ao mudar de aba
        self.stop_camera()

        # Esconder todos
        self.home_frame.grid_forget()
        self.cadastro_frame.grid_forget()
        self.coleta_frame.grid_forget()
        self.treino_frame.grid_forget()
        self.reconhecimento_frame.grid_forget()

        # Mostrar o selecionado
        if name == "home":
            self.home_frame.grid(row=0, column=1, sticky="nsew")
        elif name == "cadastro":
            self.cadastro_frame.grid(row=0, column=1, sticky="nsew")
        elif name == "coleta":
            self.update_user_dropdown()
            self.coleta_frame.grid(row=0, column=1, sticky="nsew")
        elif name == "treino":
            self.treino_frame.grid(row=0, column=1, sticky="nsew")
        elif name == "reconhecimento":
            self.reconhecimento_frame.grid(row=0, column=1, sticky="nsew")

    def show_home_frame(self):
        self.select_frame_by_name("home")
    
    def show_cadastro_frame(self):
        self.select_frame_by_name("cadastro")

    def show_coleta_frame(self):
        self.select_frame_by_name("coleta")

    def show_treino_frame(self):
        self.select_frame_by_name("treino")

    def show_reconhecimento_frame(self):
        self.select_frame_by_name("reconhecimento")

    # --- SETUP FRAMES ---

    def setup_home_frame(self):
        label = ctk.CTkLabel(self.home_frame, text="Bem-vindo ao Sistema de Reconhecimento Facial", font=ctk.CTkFont(size=24, weight="bold"))
        label.pack(pady=40)
        
        info = ctk.CTkLabel(self.home_frame, text="Utilize o menu lateral para navegar entre as funções:\n\n1. Cadastre um usuário.\n2. Colete as fotos do rosto.\n3. Treine o modelo.\n4. Execute o reconhecimento.", font=ctk.CTkFont(size=16))
        info.pack(pady=20)

    def setup_cadastro_frame(self):
        label = ctk.CTkLabel(self.cadastro_frame, text="Cadastro de Usuário", font=ctk.CTkFont(size=24, weight="bold"))
        label.pack(pady=20)

        self.entry_nome = ctk.CTkEntry(self.cadastro_frame, placeholder_text="Digite o nome do usuário")
        self.entry_nome.pack(pady=20)

        btn_salvar = ctk.CTkButton(self.cadastro_frame, text="Salvar Usuário", command=self.cadastrar_usuario)
        btn_salvar.pack(pady=10)
        
        self.lbl_status_cadastro = ctk.CTkLabel(self.cadastro_frame, text="")
        self.lbl_status_cadastro.pack(pady=10)

    def setup_coleta_frame(self):
        label = ctk.CTkLabel(self.coleta_frame, text="Coleta de Faces", font=ctk.CTkFont(size=24, weight="bold"))
        label.pack(pady=10)

        self.user_option_menu = ctk.CTkOptionMenu(self.coleta_frame, values=["Selecione um usuário"])
        self.user_option_menu.pack(pady=10)

        self.btn_iniciar_coleta = ctk.CTkButton(self.coleta_frame, text="Iniciar Coleta (30 fotos)", command=self.iniciar_coleta)
        self.btn_iniciar_coleta.pack(pady=10)

        self.lbl_video_coleta = ctk.CTkLabel(self.coleta_frame, text="")
        self.lbl_video_coleta.pack(pady=10, expand=True)
        
        self.lbl_status_coleta = ctk.CTkLabel(self.coleta_frame, text="")
        self.lbl_status_coleta.pack(pady=5)

    def setup_treino_frame(self):
        label = ctk.CTkLabel(self.treino_frame, text="Treinamento do Modelo", font=ctk.CTkFont(size=24, weight="bold"))
        label.pack(pady=40)

        btn_treinar = ctk.CTkButton(self.treino_frame, text="Iniciar Treinamento", command=self.treinar_modelo, height=50, width=200)
        btn_treinar.pack(pady=20)
        
        self.lbl_status_treino = ctk.CTkLabel(self.treino_frame, text="O treinamento pode levar alguns segundos.", text_color="gray")
        self.lbl_status_treino.pack(pady=20)

    def setup_reconhecimento_frame(self):
        label = ctk.CTkLabel(self.reconhecimento_frame, text="Reconhecimento em Tempo Real", font=ctk.CTkFont(size=24, weight="bold"))
        label.pack(pady=10)

        self.btn_iniciar_rec = ctk.CTkButton(self.reconhecimento_frame, text="Iniciar Câmera", command=self.iniciar_reconhecimento)
        self.btn_iniciar_rec.pack(pady=10)
        
        self.btn_parar_rec = ctk.CTkButton(self.reconhecimento_frame, text="Parar Câmera", command=self.stop_camera, fg_color="red", hover_color="darkred")
        self.btn_parar_rec.pack(pady=5)

        self.lbl_video_rec = ctk.CTkLabel(self.reconhecimento_frame, text="")
        self.lbl_video_rec.pack(pady=10, expand=True)

    # --- LÓGICA DE NEGÓCIO ---

    def carregar_usuarios(self):
        if not os.path.exists(self.usuarios_db):
            return {}
        try:
            with open(self.usuarios_db, 'r') as f:
                return json.load(f)
        except:
            return {}

    def salvar_usuarios(self, usuarios):
        with open(self.usuarios_db, 'w') as f:
            json.dump(usuarios, f, indent=4)

    def cadastrar_usuario(self):
        nome = self.entry_nome.get().strip()
        if not nome:
            self.lbl_status_cadastro.configure(text="Nome inválido!", text_color="red")
            return

        usuarios = self.carregar_usuarios()
        if nome in usuarios:
            self.lbl_status_cadastro.configure(text=f"Erro: '{nome}' já existe!", text_color="red")
        else:
            novo_id = 1
            if usuarios:
                novo_id = max(usuarios.values()) + 1
            
            usuarios[nome] = novo_id
            self.salvar_usuarios(usuarios)
            self.lbl_status_cadastro.configure(text=f"Sucesso: '{nome}' cadastrado com ID {novo_id}.", text_color="green")
            self.entry_nome.delete(0, 'end')

    def update_user_dropdown(self):
        usuarios = self.carregar_usuarios()
        names = list(usuarios.keys())
        if names:
            self.user_option_menu.configure(values=names)
            self.user_option_menu.set(names[0])
        else:
            self.user_option_menu.configure(values=["Nenhum usuário"])
            self.user_option_menu.set("Nenhum usuário")

    def stop_camera(self):
        self.running_camera = False
        if self.cap is not None:
            self.cap.release()
            self.cap = None
        # Limpar labels de vídeo
        self.lbl_video_coleta.configure(image=None, text="")
        self.lbl_video_rec.configure(image=None, text="")

    # --- COLETA ---
    def iniciar_coleta(self):
        nome = self.user_option_menu.get()
        if nome == "Nenhum usuário" or nome == "Selecione um usuário":
            messagebox.showwarning("Aviso", "Selecione um usuário válido!")
            return
        
        usuarios = self.carregar_usuarios()
        self.face_id = usuarios[nome]
        self.count_pics = 0
        self.total_pics = 30
        
        self.face_detector = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        
        if not os.path.exists(self.dataset_dir):
            os.makedirs(self.dataset_dir)
            
        self.start_camera_loop(mode='coleta')

    # --- TREINAMENTO ---
    def getImagesAndLabels(self, path):
        detector = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
        imagePaths = [os.path.join(path, f) for f in os.listdir(path) if not f.startswith('.')]     
        faceSamples=[]
        ids = []

        for imagePath in imagePaths:
            try:
                PIL_img = Image.open(imagePath).convert('L')
                img_numpy = np.array(PIL_img,'uint8')
                id = int(os.path.split(imagePath)[-1].split(".")[1])
                faces = detector.detectMultiScale(img_numpy)
                for (x,y,w,h) in faces:
                    faceSamples.append(img_numpy[y:y+h,x:x+w])
                    ids.append(id)
            except Exception as e:
                print(f"Erro ao ler {imagePath}: {e}")
        return faceSamples, ids

    def treinar_modelo(self):
        self.lbl_status_treino.configure(text="Treinando... Aguarde.", text_color="orange")
        self.update_idletasks() # Forçar atualização da UI
        
        try:
            recognizer = cv2.face.LBPHFaceRecognizer_create()
            faces, ids = self.getImagesAndLabels(self.dataset_dir)
            
            if len(ids) == 0:
                self.lbl_status_treino.configure(text="Erro: Nenhuma face encontrada no dataset.", text_color="red")
                return

            recognizer.train(faces, np.array(ids))
            recognizer.write(self.trainer_file)
            self.lbl_status_treino.configure(text=f"Sucesso! {len(np.unique(ids))} faces treinadas.", text_color="green")
        except Exception as e:
            self.lbl_status_treino.configure(text=f"Erro no treinamento: {str(e)}", text_color="red")

    # --- RECONHECIMENTO ---
    def iniciar_reconhecimento(self):
        if not os.path.exists(self.trainer_file):
            messagebox.showerror("Erro", "Modelo de treino não encontrado! Treine o modelo primeiro.")
            return

        self.recognizer = cv2.face.LBPHFaceRecognizer_create()
        self.recognizer.read(self.trainer_file)
        self.faceCascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
        
        # Carregar nomes
        usuarios = self.carregar_usuarios()
        self.names = {v: k for k, v in usuarios.items()}

        self.font = cv2.FONT_HERSHEY_SIMPLEX
        self.start_camera_loop(mode='reconhecimento')

    # --- LOOP DA CÂMERA ---
    def start_camera_loop(self, mode):
        self.stop_camera() # Garante que não tem outra rodando
        self.cap = cv2.VideoCapture(0)
        self.cap.set(3, 640)
        self.cap.set(4, 480)
        self.minW = 0.1 * self.cap.get(3)
        self.minH = 0.1 * self.cap.get(4)
        
        self.running_camera = True
        self.current_mode = mode
        self.video_loop()

    def video_loop(self):
        if not self.running_camera:
            return
        
        ret, frame = self.cap.read()
        if ret:
            frame = cv2.flip(frame, 1)
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            if self.current_mode == 'coleta':
                faces = self.face_detector.detectMultiScale(gray, 1.3, 5)
                for (x,y,w,h) in faces:
                    cv2.rectangle(frame, (x,y), (x+w,y+h), (255,0,0), 2)
                    
                    if self.count_pics < self.total_pics:
                        self.count_pics += 1
                        cv2.imwrite(f"{self.dataset_dir}/User.{self.face_id}.{self.count_pics}.jpg", gray[y:y+h,x:x+w])
                        self.lbl_status_coleta.configure(text=f"Capturando: {self.count_pics}/{self.total_pics}")
                    else:
                        self.lbl_status_coleta.configure(text="Coleta Concluída!", text_color="green")
                        self.stop_camera()
                        messagebox.showinfo("Sucesso", "Coleta finalizada!")
                        return

            elif self.current_mode == 'reconhecimento':
                faces = self.faceCascade.detectMultiScale(gray, 1.2, 5, minSize=(int(self.minW), int(self.minH)))
                for(x,y,w,h) in faces:
                    cv2.rectangle(frame, (x,y), (x+w,y+h), (0,255,0), 2)
                    id, confidence = self.recognizer.predict(gray[y:y+h,x:x+w])
                    
                    if (confidence < 100):
                        id_name = self.names.get(id, f"ID:{id}")
                        confidence_text = f"  {round(100 - confidence)}%"
                    else:
                        id_name = "Desconhecido"
                        confidence_text = f"  {round(100 - confidence)}%"
                    
                    cv2.putText(frame, str(id_name), (x+5,y-5), self.font, 1, (255,255,255), 2)
                    cv2.putText(frame, str(confidence_text), (x+5,y+h-5), self.font, 1, (255,255,0), 1)

            # Converter para imagem Tkinter
            img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img_pil = Image.fromarray(img_rgb)
            img_tk = ImageTk.PhotoImage(image=img_pil)

            # Atualizar Label correto
            if self.current_mode == 'coleta':
                self.lbl_video_coleta.configure(image=img_tk, text="")
                self.lbl_video_coleta.image = img_tk
            elif self.current_mode == 'reconhecimento':
                self.lbl_video_rec.configure(image=img_tk, text="")
                self.lbl_video_rec.image = img_tk
        
        # Agendar próximo frame (10ms)
        self.after(10, self.video_loop)

if __name__ == "__main__":
    app = FaceRecApp()
    app.mainloop()
