// Filtra as tarefas por status consumindo a rota /api/tarefas via fetch().
// A página não recarrega: apenas a lista de cards é atualizada.

document.addEventListener('DOMContentLoaded', function () {
    const seletor = document.getElementById('filtroStatus');
    const lista = document.getElementById('listaTarefas');

    if (!seletor || !lista) return;

    const rotulos = {
        pendente: 'pendente',
        andamento: 'em andamento',
        concluida: 'concluída'
    };

    function criarCardTarefa(tarefa) {
        const col = document.createElement('div');
        col.className = 'col-md-4';

        const botaoConcluir = tarefa.status !== 'concluida' ? `
            <form method="POST" action="/concluir/${tarefa.id}">
                <button class="btn btn-sm btn-success" title="Concluir">
                    <i class="bi bi-check-lg"></i>
                </button>
            </form>` : '';

        col.innerHTML = `
            <div class="card card-tarefa status-${tarefa.status} h-100 shadow-sm">
                <div class="card-body">
                    <h5 class="card-title"></h5>
                    <p class="card-text"></p>
                    <span class="badge status-badge-${tarefa.status} mb-2">
                        ${rotulos[tarefa.status] || tarefa.status}
                    </span>
                    <div class="d-flex gap-2 mt-2">
                        ${botaoConcluir}
                        <a href="/editar/${tarefa.id}" class="btn btn-sm btn-warning" title="Editar">
                            <i class="bi bi-pencil-fill"></i>
                        </a>
                        <form method="POST" action="/excluir/${tarefa.id}">
                            <button class="btn btn-sm btn-danger" title="Excluir">
                                <i class="bi bi-trash-fill"></i>
                            </button>
                        </form>
                    </div>
                </div>
            </div>`;

        // Usamos textContent para título/descrição para evitar problemas de HTML/XSS
        col.querySelector('.card-title').textContent = tarefa.titulo;
        col.querySelector('.card-text').textContent = tarefa.descricao || 'Sem descrição.';

        return col;
    }

    async function carregarTarefas(status) {
        const url = status ? `/api/tarefas?status=${encodeURIComponent(status)}` : '/api/tarefas';

        try {
            const resposta = await fetch(url);
            const tarefas = await resposta.json();

            lista.innerHTML = '';

            if (tarefas.length === 0) {
                lista.innerHTML = '<p class="text-muted">Nenhuma tarefa encontrada para esse filtro.</p>';
                return;
            }

            tarefas.forEach(tarefa => lista.appendChild(criarCardTarefa(tarefa)));
        } catch (erro) {
            console.error('Erro ao buscar tarefas:', erro);
        }
    }

    seletor.addEventListener('change', function () {
        carregarTarefas(seletor.value);
    });
});
