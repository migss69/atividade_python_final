// Busca os dados de progresso (contagem de tarefas por status) na rota
// Flask /api/progresso e desenha os gráficos de barras e pizza com Chart.js.

document.addEventListener('DOMContentLoaded', async function () {
    try {
        const resposta = await fetch('/api/progresso');
        const dados = await resposta.json();

        const rotulos = ['Pendente', 'Em andamento', 'Concluída'];
        const valores = [dados.pendente, dados.andamento, dados.concluida];
        const cores = ['#ffc107', '#0d6efd', '#198754'];

        const ctxBarras = document.getElementById('graficoBarras');
        new Chart(ctxBarras, {
            type: 'bar',
            data: {
                labels: rotulos,
                datasets: [{
                    label: 'Quantidade de tarefas',
                    data: valores,
                    backgroundColor: cores
                }]
            },
            options: {
                responsive: true,
                scales: { y: { beginAtZero: true, ticks: { stepSize: 1 } } }
            }
        });

        const ctxPizza = document.getElementById('graficoPizza');
        new Chart(ctxPizza, {
            type: 'pie',
            data: {
                labels: rotulos,
                datasets: [{
                    data: valores,
                    backgroundColor: cores
                }]
            },
            options: { responsive: true }
        });

    } catch (erro) {
        console.error('Erro ao carregar dados de progresso:', erro);
    }
});
