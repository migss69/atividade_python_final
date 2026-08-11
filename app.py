from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
import requests

from config import Config
import database

app = Flask(__name__)
app.config.from_object(Config)
database.init_app(app)

STATUS_VALIDOS = ('pendente', 'andamento', 'concluida')


# ---------------------------------------------------------------------------
# Função auxiliar de segurança: garante que só usuário logado acesse a rota
# ---------------------------------------------------------------------------
def login_necessario(func):
    from functools import wraps

    @wraps(func)
    def wrapper(*args, **kwargs):
        if 'usuario_id' not in session:
            flash('Você precisa fazer login para acessar essa página.', 'warning')
            return redirect(url_for('login'))
        return func(*args, **kwargs)
    return wrapper


# ---------------------------------------------------------------------------
# Autenticação: registro, login, logout
# ---------------------------------------------------------------------------
@app.route('/')
def index():
    if 'usuario_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))


@app.route('/registro', methods=['GET', 'POST'])
def registro():
    if request.method == 'POST':
        nome = request.form.get('nome', '').strip()
        email = request.form.get('email', '').strip().lower()
        senha = request.form.get('senha', '')

        # Validação simples dos dados de entrada
        if not nome or not email or not senha:
            flash('Preencha todos os campos.', 'danger')
            return render_template('registro.html')

        if len(senha) < 4:
            flash('A senha precisa ter pelo menos 4 caracteres.', 'danger')
            return render_template('registro.html')

        db = database.get_db()
        usuario_existente = db.execute(
            'SELECT id FROM usuarios WHERE email = ?', (email,)
        ).fetchone()

        if usuario_existente:
            flash('Já existe uma conta com esse e-mail.', 'danger')
            return render_template('registro.html')

        senha_hash = generate_password_hash(senha)
        db.execute(
            'INSERT INTO usuarios (nome, email, senha) VALUES (?, ?, ?)',
            (nome, email, senha_hash)
        )
        db.commit()

        flash('Conta criada com sucesso! Faça login para continuar.', 'success')
        return redirect(url_for('login'))

    return render_template('registro.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        senha = request.form.get('senha', '')

        db = database.get_db()
        usuario = db.execute(
            'SELECT * FROM usuarios WHERE email = ?', (email,)
        ).fetchone()

        # check_password_hash compara a senha digitada com o hash salvo no banco
        if usuario is None or not check_password_hash(usuario['senha'], senha):
            flash('E-mail ou senha inválidos.', 'danger')
            return render_template('login.html')

        session.clear()
        session['usuario_id'] = usuario['id']
        session['usuario_nome'] = usuario['nome']
        flash(f'Bem-vindo(a), {usuario["nome"]}!', 'success')
        return redirect(url_for('dashboard'))

    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    flash('Você saiu da sua conta.', 'info')
    return redirect(url_for('login'))


# ---------------------------------------------------------------------------
# /dashboard -> painel principal com a lista de tarefas do usuário logado
# (rota pedida no item "CRUD de tarefas" do enunciado)
# ---------------------------------------------------------------------------
@app.route('/dashboard')
@login_necessario
def dashboard():
    db = database.get_db()

    # Frase motivacional vinda de uma API pública externa (item 4 do enunciado)
    frase = None
    try:
        resposta = requests.get('https://api.adviceslip.com/advice', timeout=3)
        if resposta.status_code == 200:
            frase = resposta.json().get('slip', {}).get('advice')
    except requests.exceptions.RequestException:
        # Se a API estiver fora do ar, a página continua funcionando normalmente
        frase = None

    tarefas = db.execute(
        'SELECT * FROM tarefas WHERE usuario_id = ? ORDER BY id DESC',
        (session['usuario_id'],)
    ).fetchall()

    return render_template('dashboard.html', tarefas=tarefas, frase=frase)


# ---------------------------------------------------------------------------
# API JSON: retorna as tarefas do usuário, com filtro opcional de status
# Usada pelo dropdown de filtro (item 8) sem precisar recarregar a página
# ---------------------------------------------------------------------------
@app.route('/api/tarefas', methods=['GET'])
@login_necessario
def api_listar_tarefas():
    status = request.args.get('status')
    db = database.get_db()

    if status and status in STATUS_VALIDOS:
        linhas = db.execute(
            'SELECT * FROM tarefas WHERE usuario_id = ? AND status = ? ORDER BY id DESC',
            (session['usuario_id'], status)
        ).fetchall()
    else:
        linhas = db.execute(
            'SELECT * FROM tarefas WHERE usuario_id = ? ORDER BY id DESC',
            (session['usuario_id'],)
        ).fetchall()

    tarefas = [dict(linha) for linha in linhas]
    return jsonify(tarefas)


# ---------------------------------------------------------------------------
# Desafio avançado: API REST completa de tarefas (JSON)
# ---------------------------------------------------------------------------
@app.route('/api/tarefas', methods=['POST'])
@login_necessario
def api_criar_tarefa():
    dados = request.get_json(silent=True) or request.form
    titulo = (dados.get('titulo') or '').strip()
    descricao = (dados.get('descricao') or '').strip()
    status = dados.get('status') or 'pendente'

    if not titulo:
        return jsonify({'erro': 'O título é obrigatório.'}), 400
    if status not in STATUS_VALIDOS:
        status = 'pendente'

    db = database.get_db()
    cursor = db.execute(
        'INSERT INTO tarefas (titulo, descricao, status, usuario_id) VALUES (?, ?, ?, ?)',
        (titulo, descricao, status, session['usuario_id'])
    )
    db.commit()

    nova = db.execute('SELECT * FROM tarefas WHERE id = ?', (cursor.lastrowid,)).fetchone()
    return jsonify(dict(nova)), 201


@app.route('/api/tarefas/<int:tarefa_id>', methods=['PUT', 'PATCH'])
@login_necessario
def api_atualizar_tarefa(tarefa_id):
    db = database.get_db()
    tarefa = db.execute(
        'SELECT * FROM tarefas WHERE id = ? AND usuario_id = ?',
        (tarefa_id, session['usuario_id'])
    ).fetchone()

    if tarefa is None:
        return jsonify({'erro': 'Tarefa não encontrada.'}), 404

    dados = request.get_json(silent=True) or request.form
    titulo = (dados.get('titulo') or tarefa['titulo']).strip()
    descricao = dados.get('descricao', tarefa['descricao'])
    status = dados.get('status', tarefa['status'])

    if status not in STATUS_VALIDOS:
        status = tarefa['status']

    db.execute(
        'UPDATE tarefas SET titulo = ?, descricao = ?, status = ? WHERE id = ?',
        (titulo, descricao, status, tarefa_id)
    )
    db.commit()

    atualizada = db.execute('SELECT * FROM tarefas WHERE id = ?', (tarefa_id,)).fetchone()
    return jsonify(dict(atualizada))


@app.route('/api/tarefas/<int:tarefa_id>', methods=['DELETE'])
@login_necessario
def api_excluir_tarefa(tarefa_id):
    db = database.get_db()
    tarefa = db.execute(
        'SELECT * FROM tarefas WHERE id = ? AND usuario_id = ?',
        (tarefa_id, session['usuario_id'])
    ).fetchone()

    if tarefa is None:
        return jsonify({'erro': 'Tarefa não encontrada.'}), 404

    db.execute('DELETE FROM tarefas WHERE id = ?', (tarefa_id,))
    db.commit()
    return jsonify({'mensagem': 'Tarefa excluída com sucesso.'})


# ---------------------------------------------------------------------------
# CRUD de tarefas via formulário (páginas HTML tradicionais)
# ---------------------------------------------------------------------------
@app.route('/nova_tarefa', methods=['GET', 'POST'])
@login_necessario
def nova_tarefa():
    if request.method == 'POST':
        titulo = request.form.get('titulo', '').strip()
        descricao = request.form.get('descricao', '').strip()
        status = request.form.get('status', 'pendente')

        if not titulo:
            flash('O título da tarefa é obrigatório.', 'danger')
            return render_template('form_tarefa.html', tarefa=None)

        if status not in STATUS_VALIDOS:
            status = 'pendente'

        db = database.get_db()
        db.execute(
            'INSERT INTO tarefas (titulo, descricao, status, usuario_id) VALUES (?, ?, ?, ?)',
            (titulo, descricao, status, session['usuario_id'])
        )
        db.commit()

        flash('Tarefa criada com sucesso!', 'success')
        return redirect(url_for('dashboard'))

    return render_template('form_tarefa.html', tarefa=None)


@app.route('/editar/<int:tarefa_id>', methods=['GET', 'POST'])
@login_necessario
def editar(tarefa_id):
    db = database.get_db()
    tarefa = db.execute(
        'SELECT * FROM tarefas WHERE id = ? AND usuario_id = ?',
        (tarefa_id, session['usuario_id'])
    ).fetchone()

    if tarefa is None:
        flash('Tarefa não encontrada.', 'danger')
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        titulo = request.form.get('titulo', '').strip()
        descricao = request.form.get('descricao', '').strip()
        status = request.form.get('status', tarefa['status'])

        if not titulo:
            flash('O título da tarefa é obrigatório.', 'danger')
            return render_template('form_tarefa.html', tarefa=tarefa)

        if status not in STATUS_VALIDOS:
            status = tarefa['status']

        db.execute(
            'UPDATE tarefas SET titulo = ?, descricao = ?, status = ? WHERE id = ?',
            (titulo, descricao, status, tarefa_id)
        )
        db.commit()

        flash('Tarefa atualizada com sucesso!', 'success')
        return redirect(url_for('dashboard'))

    return render_template('form_tarefa.html', tarefa=tarefa)


@app.route('/excluir/<int:tarefa_id>', methods=['POST'])
@login_necessario
def excluir(tarefa_id):
    db = database.get_db()
    tarefa = db.execute(
        'SELECT * FROM tarefas WHERE id = ? AND usuario_id = ?',
        (tarefa_id, session['usuario_id'])
    ).fetchone()

    if tarefa is None:
        flash('Tarefa não encontrada.', 'danger')
    else:
        db.execute('DELETE FROM tarefas WHERE id = ?', (tarefa_id,))
        db.commit()
        flash('Tarefa excluída.', 'info')

    return redirect(url_for('dashboard'))


@app.route('/concluir/<int:tarefa_id>', methods=['POST'])
@login_necessario
def concluir(tarefa_id):
    """Atalho para marcar rapidamente uma tarefa como concluída (ícone de check)."""
    db = database.get_db()
    tarefa = db.execute(
        'SELECT * FROM tarefas WHERE id = ? AND usuario_id = ?',
        (tarefa_id, session['usuario_id'])
    ).fetchone()

    if tarefa is None:
        flash('Tarefa não encontrada.', 'danger')
    else:
        db.execute('UPDATE tarefas SET status = ? WHERE id = ?', ('concluida', tarefa_id))
        db.commit()
        flash('Tarefa marcada como concluída!', 'success')

    return redirect(url_for('dashboard'))


# ---------------------------------------------------------------------------
# Página de progresso com gráficos (Chart.js) - item "Dashboard de Progresso"
# ---------------------------------------------------------------------------
@app.route('/progresso')
@login_necessario
def progresso():
    return render_template('progresso.html')


@app.route('/api/progresso')
@login_necessario
def api_progresso():
    db = database.get_db()
    linhas = db.execute(
        '''SELECT status, COUNT(*) as total
           FROM tarefas
           WHERE usuario_id = ?
           GROUP BY status''',
        (session['usuario_id'],)
    ).fetchall()

    contagem = {'pendente': 0, 'andamento': 0, 'concluida': 0}
    for linha in linhas:
        if linha['status'] in contagem:
            contagem[linha['status']] = linha['total']

    return jsonify(contagem)


if __name__ == '__main__':
    # DEBUG=True só para desenvolvimento local. Em produção, use o DEBUG=False
    # que já está configurado em config.py.
    app.run(debug=True)
