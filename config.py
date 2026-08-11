import os

# Pasta base do projeto
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class Config:
    # Chave secreta usada pelo Flask para proteger a sessão (cookies, login, etc.)
    # Em produção, o ideal é pegar essa chave de uma variável de ambiente,
    # e nunca deixar uma chave "fraca" e visível no código.
    SECRET_KEY = os.environ.get('SECRET_KEY', 'troque-esta-chave-antes-de-colocar-em-producao')

    # DEBUG=False é o recomendado para produção (evita vazar informações sensíveis
    # em caso de erro). Deixamos False aqui e ligamos True só na hora de rodar
    # localmente, lá no final do app.py (if __name__ == "__main__").
    DEBUG = False

    # Caminho do banco SQLite
    DATABASE = os.path.join(BASE_DIR, 'banco.db')
