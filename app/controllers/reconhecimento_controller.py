from collections import deque
from concurrent.futures import ThreadPoolExecutor
from time import monotonic
import cv2

from app.services.aluno_service import (
    AlunoService
)

from app.services.face_service import (
    FaceService
)

from app.services.camera_service import (
    CameraService
)

from app.services.anti_spoofing_service import (
    AntiSpoofingService
)

from app.services.liberacao_service import (
    LiberacaoService
)

from app.services.arduino_service import (
    ArduinoService
)

from app.services.log_reconhecimento_service import (
    LogReconhecimentoService
)

from app.views.camera_view import (
    CameraView
)

from app.utils.interface import (
    desenhar_interface
)

from app.config.settings import (
    ANTI_SPOOFING_ATIVO,
    ANTI_SPOOFING_CONFIANCA_MINIMA,
    ANTI_SPOOFING_INTERVALO,
    ANTI_SPOOFING_MINIMO_REAIS,
    ANTI_SPOOFING_TAMANHO_JANELA,
    INTERVALO_DETECCAO,
    INTERVALO_RECONHECIMENTO,
    TEMPO_GRACA_CONTORNO,
    TEMPO_COOLDOWN,
    TEMPO_AUSENTE
)


TEMPO_AUSENCIA_PAINEL = 0.75


class ReconhecimentoController:

    def __init__(self):
        self.alunos = AlunoService.carregar_alunos()
        self.encodings_conhecidos = [aluno.encoding for aluno in self.alunos]
        self.camera = CameraService()
        self.arduino = ArduinoService()
        self.ultimos_acessos = {}
        self.matricula_ciclo_porta = None
        self.rostos_liberados = {}
        self.aluno = None
        self.status = False
        self.resultado = None
        self.face = None
        self.contorno = None
        self.ultima_deteccao = 0
        self.sessao = 0
        self.matricula_registrada_sessao = None
        self.ultima_validacao_exibida = None
        self.face_painel = None
        self.inicio_ausencia_painel = None
        self.amostras_prova_vida = deque(maxlen=ANTI_SPOOFING_TAMANHO_JANELA)
        self.prova_vida_aprovada = not ANTI_SPOOFING_ATIVO
        self.prova_vida_indisponivel = False
        self.mensagem_prova_vida = None

    def executar(self):
        with (
            ThreadPoolExecutor(1) as detector,
            ThreadPoolExecutor(1) as anti_spoofing,
            ThreadPoolExecutor(1) as validador,
        ):
            try:
                self.exibir_camera(detector, anti_spoofing, validador)
            finally:
                self.camera.liberar()
                self.arduino.fechar_conexao()
                CameraView.fechar()

    def exibir_camera(self, detector, anti_spoofing, validador):
        deteccao = prova_vida = validacao = None
        proxima_deteccao = proxima_prova_vida = proxima_validacao = 0

        while True:
            sucesso, frame = self.camera.ler_frame()
            if not sucesso:
                print('Erro ao acessar webcam')
                return

            agora = monotonic()
            self.processar_eventos_arduino(agora)
            if deteccao is not None and deteccao.done():
                mudou = self.atualizar_presenca(deteccao.result(), agora)
                if mudou:
                    proxima_validacao = agora
                deteccao = None

            if deteccao is None and agora >= proxima_deteccao:
                deteccao = detector.submit(FaceService.detectar, frame.copy())
                proxima_deteccao = agora + INTERVALO_DETECCAO

            if prova_vida is not None and prova_vida.done():
                sessao, resultado_prova_vida, frame_prova_vida = prova_vida.result()
                if sessao == self.sessao and self.face is not None:
                    self.aplicar_prova_vida(resultado_prova_vida)
                    if self.prova_vida_aprovada:
                        # A primeira identificacao usa exatamente o frame que
                        # completou a prova de vida, evitando uma troca entre
                        # a aprovacao e a comparacao facial.
                        validacao = validador.submit(
                            self.validar,
                            frame_prova_vida,
                            self.sessao,
                        )
                        proxima_validacao = agora + INTERVALO_RECONHECIMENTO
                prova_vida = None

            if (
                ANTI_SPOOFING_ATIVO
                and self.face is not None
                and not self.prova_vida_aprovada
                and not self.prova_vida_indisponivel
                and prova_vida is None
                and agora >= proxima_prova_vida
            ):
                prova_vida = anti_spoofing.submit(
                    self.verificar_prova_vida,
                    frame.copy(),
                    tuple(self.face),
                    self.sessao,
                )
                proxima_prova_vida = agora + ANTI_SPOOFING_INTERVALO

            if validacao is not None and validacao.done():
                sessao, aluno, resultado = validacao.result()
                if sessao == self.sessao and self.face is not None:
                    self.aplicar_validacao(aluno, resultado, agora)
                    if aluno is not None:
                        self.ultima_validacao_exibida = (aluno, self.status, self.resultado)
                validacao = None

            if (
                self.face is not None
                and self.prova_vida_aprovada
                and validacao is None
                and agora >= proxima_validacao
            ):
                validacao = validador.submit(self.validar, frame.copy(), self.sessao)
                proxima_validacao = agora + INTERVALO_RECONHECIMENTO

            if self.face is not None:
                self.contorno = tuple(
                    atual + 0.45 * (alvo - atual)
                    for atual, alvo in zip(self.contorno, self.face)
                )
            if self.face is None and agora - self.ultima_deteccao > TEMPO_GRACA_CONTORNO:
                self.contorno = None
            if (
                self.inicio_ausencia_painel is not None
                and agora - self.inicio_ausencia_painel >= TEMPO_AUSENCIA_PAINEL
            ):
                self.limpar_painel()
            contorno = tuple(map(round, self.contorno)) if self.contorno else None
            aluno_exibido, status_exibido, resultado_exibido = (
                self.ultima_validacao_exibida or (None, None, self.resultado)
            )
            if aluno_exibido is None and self.mensagem_prova_vida:
                resultado_exibido = {'mensagem': self.mensagem_prova_vida}
            tela = desenhar_interface(
                frame, contorno, aluno_exibido, status_exibido, resultado_exibido
            )
            CameraView.mostrar(tela)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                return
            try:
                if cv2.getWindowProperty('IFacial', cv2.WND_PROP_VISIBLE) < 1:
                    return
            except cv2.error:
                return

    def atualizar_presenca(self, faces, agora):
        face = faces[0] if len(faces) == 1 else None
        mudou = False
        if self.face is not None:
            top, right, bottom, left = self.face
            if face is None:
                mudou = True
            else:
                t, r, b, l = face
                mudou = min(right, r) <= max(left, l) or min(bottom, b) <= max(top, t)
        if mudou:
            self.sessao += 1
            self.matricula_registrada_sessao = None
            self.aluno = None
            self.status = False
            self.resultado = None
            self.reiniciar_prova_vida()
        self.atualizar_presenca_painel(faces, agora)
        if mudou and face is not None:
            self.contorno = None
        self.face = face

        if len(faces) > 1:
            self.contorno = None
            self.resultado = {'mensagem': 'APENAS UMA PESSOA POR VEZ'}
        elif face is not None:
            if self.contorno is None:
                self.contorno = face
            self.ultima_deteccao = agora
            if self.aluno is not None and self.aluno.matricula in self.rostos_liberados:
                self.rostos_liberados[self.aluno.matricula] = agora
            if self.aluno is None:
                self.resultado = None
        else:
            self.resultado = None

        self.rostos_liberados = {
            matricula: visto for matricula, visto in self.rostos_liberados.items()
            if agora - visto < TEMPO_AUSENTE
        }
        return mudou

    def reiniciar_prova_vida(self):
        self.amostras_prova_vida.clear()
        self.prova_vida_aprovada = not ANTI_SPOOFING_ATIVO
        self.prova_vida_indisponivel = False
        self.mensagem_prova_vida = None

    @staticmethod
    def verificar_prova_vida(frame, face, sessao):
        try:
            resultado = AntiSpoofingService.verificar(frame, face)
            return sessao, resultado, frame
        except Exception as erro:
            print(f'Falha na prova de vida ({type(erro).__name__}).')
            return sessao, {'erro': True}, frame

    def aplicar_prova_vida(self, resultado):
        if resultado.get('erro'):
            self.prova_vida_aprovada = False
            self.prova_vida_indisponivel = True
            self.mensagem_prova_vida = 'PROVA DE VIDA INDISPONIVEL'
            return

        amostra_real = (
            resultado['real']
            and resultado['confianca'] >= ANTI_SPOOFING_CONFIANCA_MINIMA
        )
        self.amostras_prova_vida.append(amostra_real)

        total = len(self.amostras_prova_vida)
        if total < ANTI_SPOOFING_TAMANHO_JANELA:
            self.mensagem_prova_vida = (
                f'VERIFICANDO PROVA DE VIDA {total}/{ANTI_SPOOFING_TAMANHO_JANELA}'
            )
            return

        quantidade_reais = sum(self.amostras_prova_vida)
        self.prova_vida_aprovada = quantidade_reais >= ANTI_SPOOFING_MINIMO_REAIS
        self.mensagem_prova_vida = (
            'PROVA DE VIDA APROVADA'
            if self.prova_vida_aprovada
            else 'FOTO OU TELA DETECTADA'
        )

    def limpar_painel(self):
        self.ultima_validacao_exibida = None
        self.face_painel = None
        self.inicio_ausencia_painel = None

    def atualizar_presenca_painel(self, faces, agora):
        if len(faces) > 1:
            self.limpar_painel()
            return
        if not faces:
            if self.face_painel is not None and self.inicio_ausencia_painel is None:
                self.inicio_ausencia_painel = agora
            return

        top, right, bottom, left = faces[0]
        if self.face_painel is not None:
            t, r, b, l = self.face_painel
            if min(right, r) <= max(left, l) or min(bottom, b) <= max(top, t):
                self.limpar_painel()
        self.face_painel = faces[0]
        self.inicio_ausencia_painel = None

    def validar(self, frame, sessao):
        try:
            faces, encodings = FaceService.processar_frame(frame)
            if len(faces) != 1 or not encodings:
                return sessao, None, None
            comparacoes, _, indice = FaceService.reconhecer(
                encodings[0], self.encodings_conhecidos
            )
            if indice is None or not comparacoes[indice]:
                return sessao, None, None
            aluno = self.alunos[indice]
            return sessao, aluno, LiberacaoService.aluno_pode_sair(aluno)
        except Exception as erro:
            print(f'Falha na validacao ({type(erro).__name__}).')
            return sessao, None, {'mensagem': 'VALIDACAO INDISPONIVEL'}

    def aplicar_validacao(self, aluno, resultado, agora):
        self.mensagem_prova_vida = None
        primeiro_reconhecimento = (
            aluno is not None
            and self.matricula_registrada_sessao != aluno.matricula
        )
        self.aluno = aluno
        self.resultado = resultado
        self.status = False
        if primeiro_reconhecimento:
            try:
                LogReconhecimentoService.registrar(aluno)
                self.matricula_registrada_sessao = aluno.matricula
            except Exception as erro:
                print(
                    'Aluno reconhecido, mas o evento nao foi registrado '
                    f'({type(erro).__name__}).'
                )

        if aluno is None or not resultado or not resultado.get('liberado', False):
            return

        matricula = aluno.matricula
        if matricula in self.rostos_liberados:
            self.rostos_liberados[matricula] = agora
            self.status = True
            return
        if agora - self.ultimos_acessos.get(matricula, float('-inf')) < TEMPO_COOLDOWN:
            return

        if self.iniciar_ciclo_porta(aluno):
            self.rostos_liberados[matricula] = agora
            self.status = True
        else:
            self.resultado = self.resultado_com_mensagem(
                resultado, 'PORTA EM USO' if self.arduino.conectado else 'ARDUINO DESCONECTADO'
            )

    def iniciar_ciclo_porta(self, aluno):
        if self.matricula_ciclo_porta is not None:
            return False

        if not self.arduino.abrir():
            return False

        self.matricula_ciclo_porta = aluno.matricula
        print(f'Comando ABRIR enviado para {aluno.nome}.')
        return True

    @staticmethod
    def resultado_com_mensagem(resultado, mensagem):
        resultado_exibicao = dict(resultado)
        resultado_exibicao['mensagem'] = mensagem
        return resultado_exibicao

    def processar_eventos_arduino(self, agora):
        for evento in self.arduino.ler_eventos():
            if evento == 'PORTA_ABERTA':
                print('Arduino confirmou: porta aberta.')

            elif evento == 'PORTA_FECHADA':
                matricula = self.matricula_ciclo_porta

                if matricula is not None:
                    # O cooldown começa somente quando o Arduino confirma que
                    # terminou de fechar a porta.
                    self.ultimos_acessos[matricula] = agora
                    print(
                        'Arduino confirmou: porta fechada. '
                        f'Cooldown iniciado para {matricula}.'
                    )

                self.matricula_ciclo_porta = None
