import json
import os

ARQUIVO_DB = "usuarios.json"

def carregar_usuarios():
    if not os.path.exists(ARQUIVO_DB):
        return {}
    
    try:
        with open(ARQUIVO_DB, 'r') as f:
            return json.load(f)
    except json.JSONDecodeError:
        # Se o arquivo existir mas estiver vazio ou corrompido, 
        # retorna um dicionário vazio e segue a vida.
        return {}

def salvar_usuarios(usuarios):
    with open(ARQUIVO_DB, 'w') as f:
        json.dump(usuarios, f, indent=4)

print("--- CADASTRO FACIAL ---")
nome = input("Digite o nome da pessoa para cadastrar: ").strip()

usuarios = carregar_usuarios()

if nome in usuarios:
    print(f"\n[AVISO] '{nome}' já existe com o ID {usuarios[nome]}.")
else:
    # Gera um novo ID (pega o maior ID existente e soma 1, ou começa do 1)
    novo_id = 1
    if usuarios:
        novo_id = max(usuarios.values()) + 1
    
    usuarios[nome] = novo_id
    salvar_usuarios(usuarios)
    print(f"\n[SUCESSO] '{nome}' cadastrado com o ID {novo_id}.")
    print("Agora execute o arquivo 01_coleta.py")