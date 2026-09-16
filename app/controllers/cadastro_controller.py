from app.services.cadastro_service import (
    CadastroService
)

from app.views.cadastro_view import (
    CadastroView
)


class CadastroController:

    @staticmethod
    def executar():
        dados = CadastroView.coletar_dados()

        if dados is None:
            return

        try:
            sucesso, mensagem = CadastroService.cadastrar(
                dados['matricula'],
                dados['nome'],
                dados['turma'],
                dados['caminho_imagem']
            )
            CadastroView.mensagem(
                'Cadastro de aluno',
                mensagem,
                erro=not sucesso
            )
        except Exception as erro:
            CadastroView.mensagem(
                'Erro no cadastro',
                f'Não foi possível cadastrar o aluno.\n\n{erro}',
                erro=True
            )
