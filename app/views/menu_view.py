import tkinter as tk


class MenuView:

    COR_FUNDO = '#080c0a'
    COR_PAINEL = '#0d1510'
    COR_VERDE = '#39ff88'
    COR_VERDE_ESCURO = '#143d27'
    COR_TEXTO = '#d8ffe6'
    COR_TEXTO_FRACO = '#6ea982'

    LOGO = r'''
 ___  _____    _    ____ ___    _    _
|_ _||  ___|  / \  / ___|_ _|  / \  | |
 | | | |_    / _ \| |    | |  / _ \ | |
 | | |  _|  / ___ \ |___ | | / ___ \| |___
|___||_|   /_/   \_\____|___/_/   \_\_____|
'''

    @classmethod
    def mostrar(cls):
        escolha = {'valor': '4'}
        janela = tk.Tk()
        janela.title('IFacial // Controle de Acesso')
        janela.geometry('720x570')
        janela.minsize(640, 530)
        janela.configure(bg=cls.COR_FUNDO)

        cls._centralizar(janela)

        def selecionar(valor):
            escolha['valor'] = valor
            janela.destroy()

        janela.protocol(
            'WM_DELETE_WINDOW',
            lambda: selecionar('4')
        )

        container = tk.Frame(
            janela,
            bg=cls.COR_FUNDO,
            padx=54,
            pady=32
        )
        container.pack(
            fill='both',
            expand=True
        )

        tk.Label(
            container,
            text=cls.LOGO,
            bg=cls.COR_FUNDO,
            fg=cls.COR_VERDE,
            font=('Consolas', 12, 'bold'),
            justify='left'
        ).pack(pady=(0, 2))

        tk.Label(
            container,
            text='[ SISTEMA DE CONTROLE DE ACESSO ]',
            bg=cls.COR_FUNDO,
            fg=cls.COR_TEXTO_FRACO,
            font=('Consolas', 10)
        ).pack(pady=(0, 24))

        tk.Frame(
            container,
            bg=cls.COR_VERDE_ESCURO,
            height=1
        ).pack(
            fill='x',
            pady=(0, 22)
        )

        opcoes = (
            ('1', 'CADASTRAR ALUNO'),
            ('2', 'INICIAR RECONHECIMENTO'),
            ('3', 'GERENCIAR ALUNOS'),
            ('4', 'SAIR DO SISTEMA')
        )

        primeiro_botao = None

        for numero, texto in opcoes:
            botao = cls._criar_botao(
                container,
                numero,
                texto,
                lambda valor=numero: selecionar(valor)
            )

            if primeiro_botao is None:
                primeiro_botao = botao

        tk.Label(
            container,
            text='Use o mouse ou as teclas [1] [2] [3] [4]',
            bg=cls.COR_FUNDO,
            fg=cls.COR_TEXTO_FRACO,
            font=('Consolas', 9)
        ).pack(side='bottom', pady=(20, 0))

        for numero, _ in opcoes:
            janela.bind(
                numero,
                lambda evento, valor=numero: selecionar(valor)
            )

        janela.bind(
            '<Escape>',
            lambda evento: selecionar('4')
        )

        if primeiro_botao is not None:
            primeiro_botao.focus_set()

        janela.mainloop()
        return escolha['valor']

    @classmethod
    def _criar_botao(
        cls,
        parent,
        numero,
        texto,
        comando
    ):
        borda = tk.Frame(
            parent,
            bg=cls.COR_VERDE_ESCURO,
            padx=1,
            pady=1
        )
        borda.pack(
            fill='x',
            pady=6
        )

        botao = tk.Button(
            borda,
            text=f'[{numero}]  {texto}',
            command=comando,
            anchor='w',
            padx=18,
            pady=11,
            bg=cls.COR_PAINEL,
            fg=cls.COR_TEXTO,
            activebackground=cls.COR_VERDE_ESCURO,
            activeforeground=cls.COR_VERDE,
            disabledforeground=cls.COR_TEXTO_FRACO,
            font=('Consolas', 11, 'bold'),
            relief='flat',
            borderwidth=0,
            cursor='hand2'
        )
        botao.pack(fill='x')

        def entrar(evento):
            borda.configure(bg=cls.COR_VERDE)
            botao.configure(
                bg=cls.COR_VERDE_ESCURO,
                fg=cls.COR_VERDE
            )

        def sair(evento):
            borda.configure(bg=cls.COR_VERDE_ESCURO)
            botao.configure(
                bg=cls.COR_PAINEL,
                fg=cls.COR_TEXTO
            )

        botao.bind('<Enter>', entrar)
        botao.bind('<Leave>', sair)
        return botao

    @staticmethod
    def _centralizar(janela):
        janela.update_idletasks()
        largura = 720
        altura = 570
        x = (janela.winfo_screenwidth() - largura) // 2
        y = (janela.winfo_screenheight() - altura) // 2
        janela.geometry(
            f'{largura}x{altura}+{x}+{y}'
        )
