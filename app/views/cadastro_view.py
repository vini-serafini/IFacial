import os
import tkinter as tk

from tkinter import filedialog, messagebox

from app.views.menu_view import MenuView


class CadastroView:

    @classmethod
    def coletar_dados(cls):
        resposta = {'dados': None}
        janela = tk.Tk()
        janela.title('IFacial // Cadastrar aluno')
        janela.geometry('680x570')
        janela.resizable(False, False)
        janela.configure(bg=MenuView.COR_FUNDO)
        cls._centralizar(janela, 680, 570)

        matricula = tk.StringVar()
        nome = tk.StringVar()
        turma = tk.StringVar()
        caminho_imagem = tk.StringVar()
        nome_imagem = tk.StringVar(value='Nenhuma imagem selecionada')

        container = tk.Frame(
            janela,
            bg=MenuView.COR_FUNDO,
            padx=58,
            pady=38
        )
        container.pack(fill='both', expand=True)

        tk.Label(
            container,
            text='> CADASTRAR ALUNO',
            bg=MenuView.COR_FUNDO,
            fg=MenuView.COR_VERDE,
            font=('Consolas', 18, 'bold')
        ).pack(anchor='w', pady=(0, 6))

        tk.Label(
            container,
            text='Preencha os dados e selecione uma foto com um único rosto.',
            bg=MenuView.COR_FUNDO,
            fg=MenuView.COR_TEXTO_FRACO,
            font=('Consolas', 10)
        ).pack(anchor='w', pady=(0, 25))

        entrada_matricula = cls._campo(
            container,
            'MATRÍCULA',
            matricula
        )
        cls._campo(container, 'NOME COMPLETO', nome)
        cls._campo(container, 'TURMA (1A, 1B, 2A...)', turma)

        tk.Label(
            container,
            text='FOTO DO ALUNO',
            bg=MenuView.COR_FUNDO,
            fg=MenuView.COR_TEXTO_FRACO,
            font=('Consolas', 9, 'bold')
        ).pack(anchor='w', pady=(10, 5))

        linha_foto = tk.Frame(container, bg=MenuView.COR_FUNDO)
        linha_foto.pack(fill='x')

        tk.Label(
            linha_foto,
            textvariable=nome_imagem,
            anchor='w',
            bg=MenuView.COR_PAINEL,
            fg=MenuView.COR_TEXTO,
            font=('Consolas', 9),
            padx=12,
            pady=10
        ).pack(side='left', fill='x', expand=True)

        def selecionar_imagem():
            caminho = filedialog.askopenfilename(
                parent=janela,
                title='Selecione a foto do aluno',
                filetypes=[
                    ('Imagens', '*.jpg *.jpeg *.png'),
                    ('Todos os arquivos', '*.*')
                ]
            )

            if caminho:
                caminho_imagem.set(caminho)
                nome_imagem.set(os.path.basename(caminho))

        tk.Button(
            linha_foto,
            text='PROCURAR',
            command=selecionar_imagem,
            bg=MenuView.COR_VERDE_ESCURO,
            fg=MenuView.COR_VERDE,
            activebackground=MenuView.COR_VERDE,
            activeforeground=MenuView.COR_FUNDO,
            font=('Consolas', 9, 'bold'),
            relief='flat',
            padx=16,
            pady=10,
            cursor='hand2'
        ).pack(side='right', padx=(8, 0))

        botoes = tk.Frame(container, bg=MenuView.COR_FUNDO)
        botoes.pack(fill='x', pady=(28, 0))

        def confirmar():
            dados = {
                'matricula': matricula.get().strip(),
                'nome': nome.get().strip(),
                'turma': turma.get().strip().upper(),
                'caminho_imagem': caminho_imagem.get()
            }

            if not all(dados.values()):
                messagebox.showwarning(
                    'Dados incompletos',
                    'Preencha todos os campos e selecione uma foto.',
                    parent=janela
                )
                return

            resposta['dados'] = dados
            janela.destroy()

        cls._botao(
            botoes,
            'CANCELAR',
            janela.destroy,
            destaque=False
        ).pack(side='left')
        cls._botao(
            botoes,
            'CADASTRAR',
            confirmar,
            destaque=True
        ).pack(side='right')

        janela.bind('<Escape>', lambda evento: janela.destroy())
        janela.bind('<Return>', lambda evento: confirmar())
        entrada_matricula.focus_set()
        janela.mainloop()

        return resposta['dados']

    @staticmethod
    def _campo(parent, rotulo, variavel):
        tk.Label(
            parent,
            text=rotulo,
            bg=MenuView.COR_FUNDO,
            fg=MenuView.COR_TEXTO_FRACO,
            font=('Consolas', 9, 'bold')
        ).pack(anchor='w', pady=(7, 5))

        entrada = tk.Entry(
            parent,
            textvariable=variavel,
            bg=MenuView.COR_PAINEL,
            fg=MenuView.COR_TEXTO,
            insertbackground=MenuView.COR_VERDE,
            selectbackground=MenuView.COR_VERDE_ESCURO,
            font=('Consolas', 11),
            relief='flat',
            borderwidth=0
        )
        entrada.pack(fill='x', ipady=10)
        return entrada

    @staticmethod
    def _botao(parent, texto, comando, destaque):
        return tk.Button(
            parent,
            text=texto,
            command=comando,
            bg=(
                MenuView.COR_VERDE_ESCURO
                if destaque else MenuView.COR_PAINEL
            ),
            fg=(
                MenuView.COR_VERDE
                if destaque else MenuView.COR_TEXTO_FRACO
            ),
            activebackground=MenuView.COR_VERDE,
            activeforeground=MenuView.COR_FUNDO,
            font=('Consolas', 10, 'bold'),
            relief='flat',
            padx=22,
            pady=10,
            cursor='hand2'
        )

    @staticmethod
    def mensagem(titulo, texto, erro=False):
        janela = tk.Tk()
        janela.withdraw()

        if erro:
            messagebox.showerror(titulo, texto, parent=janela)
        else:
            messagebox.showinfo(titulo, texto, parent=janela)

        janela.destroy()

    @staticmethod
    def _centralizar(janela, largura, altura):
        janela.update_idletasks()
        x = (janela.winfo_screenwidth() - largura) // 2
        y = (janela.winfo_screenheight() - altura) // 2
        janela.geometry(f'{largura}x{altura}+{x}+{y}')
