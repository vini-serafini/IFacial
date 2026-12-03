from types import SimpleNamespace
import unittest
from collections import deque

import numpy as np

from app.services.anti_spoofing_service import AntiSpoofingService
from app.config.settings import ANTI_SPOOFING_TAMANHO_JANELA
from app.controllers.reconhecimento_controller import ReconhecimentoController


class ModeloFalso:
    def __init__(self):
        self.ultima_bbox = None

    def predict(self, frame, bbox):
        self.ultima_bbox = bbox
        return SimpleNamespace(is_real=True, confidence=0.93)


class AntiSpoofingServiceTest(unittest.TestCase):
    def setUp(self):
        self.modelo_anterior = AntiSpoofingService._modelo
        self.erro_anterior = AntiSpoofingService._erro_inicializacao
        AntiSpoofingService._erro_inicializacao = None

    def tearDown(self):
        AntiSpoofingService._modelo = self.modelo_anterior
        AntiSpoofingService._erro_inicializacao = self.erro_anterior

    def test_converte_coordenadas_para_o_frame_original(self):
        bbox = AntiSpoofingService.converter_face_para_bbox(
            (10, 20, 30, 5),
            largura=640,
            altura=480,
        )

        self.assertEqual(bbox, [20, 40, 80, 120])

    def test_verificar_repassa_bbox_e_resultado_do_modelo(self):
        modelo = ModeloFalso()
        AntiSpoofingService._modelo = modelo
        frame = np.zeros((480, 640, 3), dtype=np.uint8)

        resultado = AntiSpoofingService.verificar(frame, (10, 20, 30, 5))

        self.assertEqual(modelo.ultima_bbox, [20, 40, 80, 120])
        self.assertEqual(resultado, {'real': True, 'confianca': 0.93})

    def test_rejeita_regiao_sem_area(self):
        with self.assertRaises(ValueError):
            AntiSpoofingService.converter_face_para_bbox(
                (10, 5, 10, 5),
                largura=640,
                altura=480,
            )


class AgregacaoProvaVidaTest(unittest.TestCase):
    def setUp(self):
        self.controller = ReconhecimentoController.__new__(ReconhecimentoController)
        self.controller.amostras_prova_vida = deque(maxlen=ANTI_SPOOFING_TAMANHO_JANELA)
        self.controller.prova_vida_aprovada = False
        self.controller.prova_vida_indisponivel = False
        self.controller.mensagem_prova_vida = None

    def adicionar_amostra(self, real, confianca=0.95):
        self.controller.aplicar_prova_vida({
            'real': real,
            'confianca': confianca,
        })

    def test_aprova_quatro_de_cinco_amostras_reais(self):
        for real in (True, True, False, True, True):
            self.adicionar_amostra(real)

        self.assertTrue(self.controller.prova_vida_aprovada)
        self.assertEqual(self.controller.mensagem_prova_vida, 'PROVA DE VIDA APROVADA')

    def test_rejeita_quando_nao_atinge_minimo(self):
        for real in (True, False, False, True, True):
            self.adicionar_amostra(real)

        self.assertFalse(self.controller.prova_vida_aprovada)
        self.assertEqual(self.controller.mensagem_prova_vida, 'FOTO OU TELA DETECTADA')

    def test_confianca_baixa_nao_conta_como_real(self):
        for _ in range(ANTI_SPOOFING_TAMANHO_JANELA):
            self.adicionar_amostra(True, confianca=0.50)

        self.assertFalse(self.controller.prova_vida_aprovada)

    def test_erro_deixa_sistema_em_modo_seguro(self):
        self.controller.aplicar_prova_vida({'erro': True})

        self.assertFalse(self.controller.prova_vida_aprovada)
        self.assertTrue(self.controller.prova_vida_indisponivel)
        self.assertEqual(self.controller.mensagem_prova_vida, 'PROVA DE VIDA INDISPONIVEL')


if __name__ == '__main__':
    unittest.main()
