import sqlite3
from flask import g
from config import Config


def get_db():
    """
    Retorna a conexão com o banco SQLite.
    Usamos o objeto 'g' do Flask para reaproveitar a mesma conexão
    durante uma única requisição (evita abrir/fechar conexão toda hora).
    """
    if 'db' not in g:
        g.db = sqlite3.connect(Config.DATABASE)
        # Faz as consultas retornarem "linhas" que podem ser acessadas
        # tanto por índice quanto por nome de coluna (ex: linha['nome'])
        g.db.row_factory = sqlite3.Row
        # Garante que as chaves estrangeiras (FOREIGN KEY) sejam respeitadas
        g.db.execute('PRAGMA foreign_keys = ON')
    return g.db


def close_db(e=None):
    """Fecha a conexão com o banco ao final da requisição."""
    db = g.pop('db', None)
    if db is not None:
        db.close()


def init_db():
    """Cria as tabelas do banco caso ainda não existam."""
    db = get_db()

    db.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            senha TEXT NOT NULL
        )
    ''')

    db.execute('''
        CREATE TABLE IF NOT EXISTS tarefas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo TEXT NOT NULL,
            descricao TEXT,
            status TEXT NOT NULL DEFAULT 'pendente',
            usuario_id INTEGER NOT NULL,
            FOREIGN KEY (usuario_id) REFERENCES usuarios (id)
        )
    ''')

    db.commit()


def init_app(app):
    """Registra as funções acima no ciclo de vida da aplicação Flask."""
    app.teardown_appcontext(close_db)
    with app.app_context():
        init_db()
