import gspread
import time
import unicodedata

from datetime import datetime

from oauth2client.service_account import (
    ServiceAccountCredentials
)

from app.config.settings import (
    TEMPO_CACHE_PLANILHA
)

print("Aqui é o liberacao_serivice")
class LiberacaoService:

    @staticmethod
    def normalizar_aula(texto):
        # NFKC transforma, por exemplo, o caractere romano Unicode "Ⅰ" em "I".
        texto = unicodedata.normalize(
            'NFKC',
            str(texto)
        )

        # split/join também remove espaços invisíveis comuns, quebras de linha
        # e sequências de espaços trazidas das células da planilha.
        return ' '.join(
            texto.upper().split()
        )

    # =========================================================
    # CONFIGURAÇÕES
    # =========================================================

    ABAS = {
        "1a": "1º Ano A 2026",
        "1b": "1º Ano B 2026",
        "2a": "2º Ano A 2026",
        "2b": "2º Ano B 2026",
        "3a": "3º Ano A 2026",
        "3b": "3º Ano B 2026"
    }

    # =========================================================
    # PERÍODO DAS TURMAS
    # =========================================================

    url_plan = (
        "https://docs.google.com/spreadsheets/d/1f5NuQ4r3w2LaxlZ0dxjqyYvPIv-Yg2W0uXfxKte1xMw/edit?gid=268787651#gid=268787651"
    )

    cred = "credencial.json"

    # =========================================================
    # LINHAS
    # =========================================================

    LINHAS_AULAS = [
        3,
        4,
        5,
        7,
        8,
        10,
        11,
        12,
        14,
        15
    ]

    # =========================================================
    # HORÁRIOS
    # =========================================================

    HORARIOS = {

        1: ("07:45", "08:30"),
        2: ("08:30", "09:15"),
        3: ("09:15", "10:00"),
        4: ("10:15", "11:00"),
        5: ("11:00", "11:45"),

        6: ("13:00", "13:45"),
        7: ("13:45", "14:30"),
        8: ("14:30", "15:15"),
        9: ("15:30", "16:15"),
        10: ("16:15", "17:00")
    }

    # =========================================================
    # PALAVRAS QUE LIBERAM
    # =========================================================

    plv_lib = [
        "AULA VAGA",
        "REUNIÃO",
        "REUNIAO",
        "CONSELHO",
        "SEM AULA",
        "",
        "Programação I",
        "PROGRAMAÇÃO I",
        "Programação II",
        "PROGRAMAÇÃO II",
        "Projetos/AA"
        #"GEOGRAFIA (GEO.)",
        #"L. PORTUGUESA",
        #"OPT. FIS / PROD. TEX"
    ]

    # =========================================================
    # GOOGLE SHEETS
    # =========================================================

    scope = [
        "https://spreadsheets.google.com/feeds",
        "https://www.googleapis.com/auth/drive"
    ]

    creds = (
        ServiceAccountCredentials
        .from_json_keyfile_name(
            cred,
            scope
        )
    )

    client = gspread.authorize(
        creds
    )

    client.set_timeout((3, 5))
    planilha = None

    @classmethod
    def abrir_planilha(cls):
        if cls.planilha is None:
            cls.planilha = cls.client.open_by_url(cls.url_plan)
        return cls.planilha

    _cache_dados = {}

    @staticmethod
    def _carregar_dados(turma):
        agora = time.monotonic()
        cache = LiberacaoService._cache_dados.get(turma)

        if cache is not None:
            criado_em, dados = cache

            if agora - criado_em < TEMPO_CACHE_PLANILHA:
                return dados

        aba = LiberacaoService.abrir_planilha().worksheet(
            LiberacaoService.ABAS[turma]
        )
        dados = aba.get_all_values()
        LiberacaoService._cache_dados[turma] = (
            agora,
            dados
        )

        return dados

    # =========================================================
    # LIBERAÇÃO
    # =========================================================

    @staticmethod
    def aluno_pode_sair(aluno):

        print("ENTROU aluno_pode_sair")
        print("Aluno:", aluno.nome)

        turma = aluno.turma.lower()

        linhas = (
            LiberacaoService
            .LINHAS_AULAS
        )

        horarios = (
            LiberacaoService
            .HORARIOS
        )

        # =====================================================
        # ABRIR ABA
        # =====================================================

        dados = LiberacaoService._carregar_dados(
            turma
        )
        print("Planilha carregada (cache de 60 segundos)")

        # =====================================================
        # DATA
        # =====================================================

        hoje = (
            datetime.now()
            .strftime("%d/%m")
        )
        print("Data atual:", hoje)

        # hoje = "28/05"

        cabecalho = dados[2]

        ultimo_valor = ""

        for i in range(len(cabecalho)):

            if cabecalho[i] != "":

                ultimo_valor = cabecalho[i]

            else:

                cabecalho[i] = ultimo_valor

        # =====================================================
        # COLUNA DO DIA
        # =====================================================

        col_dia = None

        for i, valor in enumerate(
            cabecalho
        ):

            texto = valor.strip()

            if hoje in texto:

                col_dia = i
                break

        print("Coluna encontrada:", col_dia)
        if col_dia is None:

            return {
                "liberado": False,
                "erro": "Data não encontrada"
            }

        # =====================================================
        # HORÁRIO ATUAL
        # =====================================================

        agora = datetime.now().time()

        #agora = datetime.strptime(
         #   "15:40",
          #  "%H:%M"
           # ).time()

        print("Horario atual:", agora)

        intervalos = [

            ("10:00", "10:15"),

            ("11:45", "13:00"),

            ("15:15", "15:30")
        ]

        for inicio, fim in intervalos:

            h_inicio = datetime.strptime(
                inicio,
                "%H:%M"
            ).time()

            h_fim = datetime.strptime(
                fim,
                "%H:%M"
            ).time()

            if h_inicio <= agora <= h_fim:
                return {

                    "liberado": False,

                    "status": "INTERVALO"
                }

       

        # =====================================================
        # PERÍODO JÁ TERMINOU
        # =====================================================

        hora_final_dia = datetime.strptime(
            "17:00",
            "%H:%M"
        ).time()

        if agora > hora_final_dia:

            return {

                "liberado": True,

                "nome": aluno.nome,

                "turma": aluno.turma,

                "data": hoje,

                "horario": agora.strftime(
                    "%H:%M"
                ),

                "status": "FIM_PERIODO"
            }

        # =====================================================
        # DESCOBRIR AULA ATUAL
        # =====================================================

        n_al_agr = None

        for n_al, horario in (
            LiberacaoService
            .HORARIOS.items()
        ):

            inicio = (
                datetime.strptime(
                    horario[0],
                    "%H:%M"
                ).time()
            )

            fim = (
                datetime.strptime(
                    horario[1],
                    "%H:%M"
                ).time()
            )

            if inicio <= agora <= fim:

                n_al_agr = n_al
                break

        print("Aula atual:", n_al_agr)
        if n_al_agr is None:

            return {

                "liberado": False,

                "status": "INTERVALO"
            }

        # =====================================================
        # MATÉRIA ATUAL
        # =====================================================

        i_lin = (
            n_al_agr - 1
        )

        l_al_agr = (
            LiberacaoService
            .LINHAS_AULAS[i_lin]
        )
        print("Linha da aula:", l_al_agr)

        materia_atual = (
            dados[
                l_al_agr
            ][
                col_dia
            ]
            .strip()
        )

        print("Materia atual:", materia_atual)

        # =====================================================
        # AULAS RESTANTES
        # =====================================================

        al_rest = []

        for lin_idx in (
            LiberacaoService
            .LINHAS_AULAS[i_lin:]
        ):

            linha = dados[lin_idx]

            if col_dia < len(linha):

                aula = LiberacaoService.normalizar_aula(
                    linha[col_dia]
                )

                al_rest.append(
                    aula
                )

        # =====================================================
        # VERIFICAR LIBERAÇÃO
        # =====================================================

        liberado = True
        aula_bloqueadora = None
        palavras_liberadas = {
            LiberacaoService.normalizar_aula(aula)
            for aula in LiberacaoService.plv_lib
        }

        for aula in al_rest:

            if (
                aula
                not in
                palavras_liberadas
            ):

                liberado = False
                aula_bloqueadora = aula
                break

        # =====================================================
        # RETORNO
        # =====================================================

        print("====Debug====")
        print("Aluno", aluno.nome)
        print("Liberado", liberado)
        print("Aula atual", n_al_agr)
        print("Materia atual", materia_atual)
        print("Aulas Restantes", al_rest)
        print("Aula que bloqueou", repr(aula_bloqueadora))
        print("=======================\n")


        return {

            "liberado": liberado,

            "nome": aluno.nome,

            "turma": aluno.turma,

            "data": hoje,

            "horario": agora.strftime(
                "%H:%M"
            ),

            "aula_atual": (
                n_al_agr
            ),

            "materia_atual": (
                materia_atual
            ),

            "aulas_restantes": (
                al_rest
            ),

            "aula_bloqueadora": (
                aula_bloqueadora
            )
        }
