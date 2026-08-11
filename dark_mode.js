// Controla o modo escuro do painel e salva a preferência do usuário
// no localStorage para persistir ao recarregar a página.

document.addEventListener('DOMContentLoaded', function () {
    const botao = document.getElementById('btnModoEscuro');

    // Aplica o modo salvo assim que a página carrega
    const modoSalvo = localStorage.getItem('modoEscuro') === 'ativado';
    if (modoSalvo) {
        document.body.classList.add('modo-escuro', 'bg-dark', 'text-light');
    }

    if (botao) {
        botao.addEventListener('click', function () {
            document.body.classList.toggle('modo-escuro');
            document.body.classList.toggle('bg-dark');
            document.body.classList.toggle('text-light');

            const ativado = document.body.classList.contains('modo-escuro');
            localStorage.setItem('modoEscuro', ativado ? 'ativado' : 'desativado');
        });
    }
});
