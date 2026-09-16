import tkinter as tk

from tkinter import messagebox

from app.views.cadastro_view import CadastroView
from app.views.menu_view import MenuView


class GerenciamentoView:

    @classmethod
    def solicitar_matricula(cls):
        resposta = {'matricula': None}
        janela = tk.Tk()
        janela.title('IFacial // Gerenciar alunos')
        janela.geometry('590x330')
        janela.resizable(False, False)
        janela.configure(bg=MenuView.COR_FUNDO)
        CadastroView._centralizar(janela, 590, 330)

        container = tk.Frame(
            janela,
            bg=MenuView.COR_FUNDO,
            padx=54,
            pady=40
        )
        container.pack(fill='both', expand=True)

        tk.Label(
            container,
            text='> LOCALIZAR ALUNO',
            bg=MenuView.COR_FUNDO,
            fg=MenuView.COR_VERDE,
            font=('Consolas', 18, 'bold')
        ).pack(anchor='w', pady=(0, 8))

        matricula = tk.StringVar()
        entrada = CadastroView._campo(
            container,
            'DIGITE A MATRÍCULA',
            matricula
        )

        botoes = tk.Frame(container, bg=MenuView.COR_FUNDO)
        botoes.pack(fill='x', pady=(28, 0))

        def buscar():
            valor = matricula.get().strip()

            if not valor:
                messagebox.showwarning(
                    'Matrícula necessária',
                    'Digite a matrícula do aluno.',
                    parent=janela
                )
                return

            resposta['matricula'] = valor
            janela.destroy()

        CadastroView._botao(
            botoes,
            'VOLTAR',
            janela.destroy,
            destaque=False
        ).pack(side='left')
        CadastroView._botao(
            botoes,
            'BUSCAR',
            buscar,
            destaque=True
        ).pack(side='right')

        janela.bind('<Escape>', lambda evento: janela.destroy())
        janela.bind('<Return>', lambda evento: buscar())
        entrada.focus_set()
        janela.mainloop()
        return resposta['matricula']

    @classmethod
    def editar_aluno(cls, aluno):
        resposta = {'acao': None, 'nome': None, 'turma': None}
        janela = tk.Tk()
        janela.title('IFacial // Dados do aluno')
        janela.geometry('650x470')
        janela.resizable(False, False)
        janela.configure(bg=MenuView.COR_FUNDO)
        CadastroView._centralizar(janela, 650, 470)

        container = tk.Frame(
            janela,
            bg=MenuView.COR_FUNDO,
            padx=54,
            pady=38
        )
        container.pack(fill='both', expand=True)

        tk.Label(
            container,
            text='> DADOS DO ALUNO',
            bg=MenuView.COR_FUNDO,
            fg=MenuView.COR_VERDE,
            font=('Consolas', 18, 'bold')
        ).pack(anchor='w', pady=(0, 14))

        matricula = tk.StringVar(value=str(aluno['matricula']))
        nome = tk.StringVar(value=aluno['nome'])
        turma = tk.StringVar(value=aluno['turma'])

        entrada_matricula = CadastroView._campo(
            container,
            'MATRÍCULA',
            matricula
        )
        entrada_matricula.configure(
            state='disabled',
            disabledbackground=MenuView.COR_PAINEL,
            disabledforeground=MenuView.COR_TEXTO_FRACO
        )
        CadastroView._campo(container, 'NOME COMPLETO', nome)
        CadastroView._campo(container, 'TURMA', turma)

        botoes = tk.Frame(container, bg=MenuView.COR_FUNDO)
        botoes.pack(fill='x', pady=(30, 0))

        def atualizar():
            novo_nome = nome.get().strip()
            nova_turma = turma.get().strip().upper()

            if not novo_nome or not nova_turma:
                messagebox.showwarning(
                    'Dados incompletos',
                    'Nome e turma são obrigatórios.',
                    parent=janela
                )
                return

            resposta.update({
                'acao': 'atualizar',
                'nome': novo_nome,
                'turma': nova_turma
            })
            janela.destroy()

        def excluir():
            confirmou = messagebox.askyesno(
                'Excluir aluno',
                f'Deseja excluir permanentemente {aluno["nome"]}?',
                icon='warning',
                parent=janela
            )

            if confirmou:
                resposta['acao'] = 'excluir'
                janela.destroy()

        CadastroView._botao(
            botoes,
            'EXCLUIR',
            excluir,
            destaque=False
        ).pack(side='left')
        CadastroView._botao(
            botoes,
            'VOLTAR',
            janela.destroy,
            destaque=False
        ).pack(side='left', padx=(10, 0))
        CadastroView._botao(
            botoes,
            'SALVAR',
            atualizar,
            destaque=True
        ).pack(side='right')

        janela.bind('<Escape>', lambda evento: janela.destroy())
        janela.bind('<Return>', lambda evento: atualizar())
        janela.mainloop()
        return resposta

    @staticmethod
    def mensagem(titulo, texto, erro=False):
        CadastroView.mensagem(titulo, texto, erro)
