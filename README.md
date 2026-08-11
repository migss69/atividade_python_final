# Painel de Controle de Tarefas — Flask

Projeto desenvolvido atendendo ao enunciado da atividade "Painel de Controle de Tarefas" (Flask + SQLite).

## Como rodar

```bash
# 1. Crie e ative um ambiente virtual (recomendado)
python -m venv venv
venv\Scripts\activate      # Windows
source venv/bin/activate   # Linux/Mac

# 2. Instale as dependências
pip install -r requirements.txt

# 3. Rode a aplicação
python app.py
```

Acesse em: http://127.0.0.1:5000

O banco `banco.db` (SQLite) é criado automaticamente na primeira execução.

## Estrutura

```
painel_tarefas/
├── app.py                 -> rotas e lógica da aplicação
├── database.py             -> conexão e funções auxiliares do SQLite
├── config.py                -> configurações (SECRET_KEY, DEBUG, etc.)
├── requirements.txt
├── templates/
│   ├── base.html            -> layout com menu, Bootstrap e modo escuro
│   ├── login.html / registro.html
│   ├── dashboard.html       -> lista de tarefas + filtro por status
│   ├── form_tarefa.html     -> formulário de criar/editar
│   ├── progresso.html       -> página com gráficos Chart.js
│   └── partials/_lista_tarefas.html
└── static/
    ├── css/style.css        -> cores dos cards por status + modo escuro
    └── js/
        ├── dark_mode.js     -> modo escuro com localStorage
        ├── filtro.js        -> filtro de tarefas via fetch (sem recarregar)
        └── dashboard_chart.js -> gráficos de barras/pizza
```

## Sobre a rota /dashboard (observação importante)

O enunciado usa `/dashboard` para duas coisas diferentes:
- No item "CRUD de tarefas": `/dashboard` como a página que **lista as tarefas do usuário**.
- No item "Dashboard de Progresso": uma página adicional `/dashboard` com **gráficos**.

Como as duas coisas não podem ter a mesma rota, resolvi da seguinte forma:
- `/dashboard` → lista de tarefas do usuário (como pede o item do CRUD, que é mais específico sobre o nome da rota).
- `/progresso` → página com os gráficos de Chart.js (item "Dashboard de Progresso").
- `/api/progresso` → rota Flask que retorna os dados em JSON, consumidos pelo `dashboard_chart.js`.

Se o professor exigir literalmente `/dashboard` para a página de gráficos, é só trocar
`@app.route('/progresso')` por `@app.route('/dashboard')` em `app.py` e renomear a rota
de listagem de tarefas para outra coisa (ex: `/painel`) — é uma troca de 2 linhas.

## Checklist do que foi implementado

- [x] Estrutura modular (app.py, templates/, static/)
- [x] Banco SQLite com tabelas `usuarios` e `tarefas`
- [x] Login, registro e logout com sessão (`session` do Flask)
- [x] Senhas com hash (`werkzeug.security`)
- [x] CRUD completo de tarefas (`/nova_tarefa`, `/editar/<id>`, `/excluir/<id>`)
- [x] Integração com API externa (frase motivacional em `/dashboard`)
- [x] Bootstrap 5 + ícones do Bootstrap
- [x] Filtro de tarefas por status via dropdown + fetch (`/api/tarefas`)
- [x] Cores dos cards por status (amarelo/azul/verde)
- [x] Modo escuro com persistência em `localStorage`
- [x] Página de progresso com Chart.js (barras e pizza), dados vindos de `/api/progresso`
- [x] Desafio avançado: API REST completa (`GET/POST/PUT/DELETE` em `/api/tarefas`)
- [x] `SECRET_KEY` configurada e `DEBUG=False` por padrão
