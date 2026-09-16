from app.services.aluno_service import (
    AlunoService
)

from app.services.gerenciamento_service import (
    GerenciamentoService
)

from app.views.gerenciamento_view import (
    GerenciamentoView
)


class GerenciamentoController:

    def iniciar(self):
        matricula = GerenciamentoView.solicitar_matricula()

        if matricula is None:
            return

        try:
            aluno = AlunoService.buscar_por_matricula(
                matricula
            )
        except Exception as erro:
            GerenciamentoView.mensagem(
                'Erro ao buscar aluno',
                f'Não foi possível consultar o banco.\n\n{erro}',
                erro=True
            )
            return

        if not aluno:
            GerenciamentoView.mensagem(
                'Aluno não encontrado',
                f'Nenhum aluno possui a matrícula {matricula}.',
                erro=True
            )
            return

        resposta = GerenciamentoView.editar_aluno(aluno)

        try:
            if resposta['acao'] == 'excluir':
                sucesso = GerenciamentoService.excluir(
                    matricula
                )
                GerenciamentoView.mensagem(
                    'Aluno excluído',
                    'O aluno e seus arquivos foram removidos.'
                    if sucesso else 'O aluno não foi encontrado.',
                    erro=not sucesso
                )

            elif resposta['acao'] == 'atualizar':
                GerenciamentoService.atualizar(
                    matricula,
                    resposta['nome'],
                    resposta['turma']
                )
                GerenciamentoView.mensagem(
                    'Aluno atualizado',
                    'Nome e turma foram atualizados com sucesso.'
                )
        except Exception as erro:
            GerenciamentoView.mensagem(
                'Erro no gerenciamento',
                f'Não foi possível concluir a operação.\n\n{erro}',
                erro=True
            )
