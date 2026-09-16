import time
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

from app.services.liberacao_service import (
    LiberacaoService
)

from app.services.arduino_service import (
    ArduinoService
)

from app.views.camera_view import (
    CameraView
)

from app.utils.interface import (
    desenhar_interface
)

from app.config.settings import (
    TEMPO_COOLDOWN,
    TEMPO_AUSENTE
)


class ReconhecimentoController:

    def __init__(self):

        self.ultimo_resultado = None

        self.alunos = (
            AlunoService.carregar_alunos()
        )

        self.encodings_conhecidos = [
            aluno.encoding
            for aluno in self.alunos
        ]

        self.camera = CameraService()
        self.arduino = ArduinoService()

        # ==========================
        # CONTROLE
        # ==========================

        self.ultimos_acessos = {}

        self.rostos_presentes = {}

        self.ultimo_frame_visto = {}

        # Guarda o resultado enquanto o mesmo rosto continua diante da câmera.
        # Sem isso, a regra escolar era recalculada em todos os frames.
        self.resultados_presentes = {}

        # Somente um ciclo mecânico pode existir por vez.
        self.matricula_ciclo_porta = None

        # ==========================
        # INTERFACE
        # ==========================

        self.ultimo_aluno = None

        self.ultima_face = None

        self.ultimo_status = False

    # ==========================
    # EXECUTAR
    # ==========================

    def executar(self):
        while True:

            sucesso, frame = (
                self.camera.ler_frame()
            )

            if not sucesso:

                print(
                    'Erro ao acessar webcam'
                )

                break

            agora = time.time()
            self.processar_eventos_arduino(agora)

            # ==========================
            # PROCESSAR FRAME
            # ==========================

            (
                faces,
                encodings
            ) = FaceService.processar_frame(
                frame
            )

            # ==========================
            # RESET
            # ==========================

            self.ultimo_aluno = None
            self.ultima_face = None
            self.ultimo_status = False
            self.ultimo_resultado = None

            # Por segurança, não tenta identificar nem liberar ninguém quando
            # mais de uma pessoa aparece diante da câmera.
            if len(faces) > 1:
                self.ultimo_resultado = {
                    'mensagem': 'APENAS UMA PESSOA POR VEZ'
                }
                encodings = []

            # ==========================
            # PROCESSAR ROSTOS
            # ==========================

            for encoding, face in zip(
                encodings,
                faces
            ):
                (
                    comparacoes,
                    distancias,
                    melhor_indice
                ) = FaceService.reconhecer(
                    encoding,
                    self.encodings_conhecidos
                )

                if melhor_indice is None:
                    self.ultimo_aluno = None
                    self.ultima_face = face
                    self.ultimo_status = False
                    self.ultimo_resultado = None
                    continue

                if comparacoes[melhor_indice]:
                    aluno = self.alunos[melhor_indice]

                    (
                        liberado,
                        resultado
                    ) = self.processar_aluno(
                        aluno,
                        agora
                    )

                    self.ultimo_aluno = aluno
                    self.ultima_face = face
                    self.ultimo_status = liberado
                    self.ultimo_resultado = resultado
                else:
                    self.ultimo_aluno = None
                    self.ultima_face = face
                    self.ultimo_status = False
                    self.ultimo_resultado = None

            self.remover_ausentes(agora)

            # ==========================
            # INTERFACE
            # ==========================

            tela = desenhar_interface(
                frame,
                self.ultima_face,
                self.ultimo_aluno,
                self.ultimo_status,
                self.ultimo_resultado
            )

            CameraView.mostrar(
                tela
            )

            # ==========================
            # FECHAR
            # ==========================

            if (
                cv2.waitKey(1)
                & 0xFF == ord('q')
            ):

                break

        self.finalizar()

    # ==========================
    # CONTROLE DA PORTA
    # ==========================

    def iniciar_ciclo_porta(self, aluno, agora):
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

    # ==========================
    # PROCESSAR ALUNO
    # ==========================

    def processar_aluno(
        self,
        aluno,
        agora
    ):

        matricula = aluno.matricula

        # ==========================
        # ÚLTIMO FRAME
        # ==========================

        self.ultimo_frame_visto[
            matricula
        ] = agora

        resultado = self.resultados_presentes.get(
            matricula
        )

        # ==========================
        # JÁ PRESENTE
        # ==========================

        if (
            matricula
            in self.rostos_presentes
        ):

            estado = (
                self.rostos_presentes[
                    matricula
                ]
            )

            # ==========================
            # LIBERADO
            # ==========================

            if estado == 'liberado':

                return True, resultado

            # ==========================
            # BLOQUEADO
            # ==========================

            elif estado == 'bloqueado':

                ultimo_acesso = (
                    self.ultimos_acessos.get(
                        matricula
                    )
                )

                # nunca liberou antes
                if ultimo_acesso is None:

                    return False, resultado

                tempo_passado = (
                    agora - ultimo_acesso
                )

                restante = int(
                    TEMPO_COOLDOWN -
                    tempo_passado
                )

                # ==========================
                # LIBERAR AUTOMÁTICO
                # ==========================

                if restante <= 0:

                    # O fim do cooldown não pode ignorar a regra escolar.
                    if resultado.get('liberado', False):
                        if self.iniciar_ciclo_porta(aluno, agora):
                            self.rostos_presentes[
                                matricula
                            ] = 'liberado'
                            return True, resultado

                        return False, self.resultado_com_mensagem(
                            resultado,
                            'PORTA INDISPONIVEL'
                        )

                return False, resultado

        # Consulta a regra apenas quando o aluno aparece. Enquanto ele permanecer
        # diante da câmera, os frames seguintes reutilizam este resultado.
        resultado = (
            LiberacaoService
            .aluno_pode_sair(aluno)
        )
        self.resultados_presentes[
            matricula
        ] = resultado

        # ==========================
        # REGRA ESCOLAR
        # ==========================

        liberado = resultado[
            "liberado"
        ]

        bloqueado = not liberado

        # ==========================
        # COOLDOWN
        # ==========================

        ultimo_acesso = (
            self.ultimos_acessos.get(
                matricula
            )
        )

        if ultimo_acesso is not None:

            tempo_passado = (
                agora - ultimo_acesso
            )

            if (
                tempo_passado
                < TEMPO_COOLDOWN
            ):

                bloqueado = True

        # ==========================
        # BLOQUEADO
        # ==========================

        if bloqueado:

            self.rostos_presentes[
                matricula
            ] = 'bloqueado'

            return False, resultado

        # ==========================
        # LIBERADO
        # ==========================

        print(
            f'{aluno.nome} liberado'
        )

        if not self.iniciar_ciclo_porta(aluno, agora):
            self.rostos_presentes[
                matricula
            ] = 'bloqueado'
            return False, self.resultado_com_mensagem(
                resultado,
                'ARDUINO DESCONECTADO'
                if not self.arduino.conectado
                else 'PORTA EM USO'
            )

        self.rostos_presentes[
            matricula
        ] = 'liberado'

        return True, resultado

    # ==========================
    # REMOVER AUSENTES
    # ==========================

    def remover_ausentes(
        self,
        agora
    ):

        remover = []

        for matricula in (
            self.ultimo_frame_visto
        ):

            tempo_sem_ver = (
                agora -
                self.ultimo_frame_visto[
                    matricula
                ]
            )

            if (
                tempo_sem_ver
                > TEMPO_AUSENTE
            ):

                remover.append(
                    matricula
                )

        for matricula in remover:

            self.rostos_presentes.pop(
                matricula,
                None
            )

            self.ultimo_frame_visto.pop(
                matricula,
                None
            )

            self.resultados_presentes.pop(
                matricula,
                None
            )

    # ==========================
    # FINALIZAR
    # ==========================

    def finalizar(self):

        self.camera.liberar()

        self.arduino.fechar_conexao()

        CameraView.fechar()
