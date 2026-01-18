import argparse
import subprocess
import sys
import os

# Definição dos nomes dos seus arquivos
SCRIPTS = {
    "novo": "00_cadastro.py",
    "coleta": "01_coleta.py",
    "treino": "02_treinamento.py",
    "run": "03_reconhecimento.py"
}

def executar_script(script_name):
    """Executa o script Python correspondente em um subprocesso."""
    arquivo = SCRIPTS.get(script_name)
    
    if not os.path.exists(arquivo):
        print(f"[ERRO] O arquivo '{arquivo}' não foi encontrado.")
        return

    print(f"--- Iniciando módulo: {script_name.upper()} ---")
    try:
        # Chama o python do mesmo ambiente virtual atual
        subprocess.run([sys.executable, arquivo], check=True)
    except subprocess.CalledProcessError:
        print(f"\n[ERRO] Ocorreu um erro ao executar {arquivo}.")
    except KeyboardInterrupt:
        print("\n[INFO] Operação interrompida pelo usuário.")

def main():
    parser = argparse.ArgumentParser(
        description="CLI do Projeto PyOpenCV-FaceRec",
        usage="python main.py [comando]",
        epilog="Exemplo: python main.py run"
    )

    subparsers = parser.add_subparsers(dest="comando", help="Comandos disponíveis")

    # Comando: novo (Cadastro)
    subparsers.add_parser('novo', help='Cadastra um novo usuário no banco JSON')

    # Comando: coleta (Captura de fotos)
    subparsers.add_parser('coleta', help='Captura fotos para o dataset')

    # Comando: treino (Treinamento do modelo)
    subparsers.add_parser('treino', help='Treina o algoritmo com as fotos coletadas')

    # Comando: run (Reconhecimento)
    subparsers.add_parser('run', help='Inicia o reconhecimento facial em tempo real')

    # Parse dos argumentos
    args = parser.parse_args()

    # Se nenhum argumento for passado, mostra o help
    if args.comando is None:
        parser.print_help()
    else:
        executar_script(args.comando)

if __name__ == "__main__":
    main()