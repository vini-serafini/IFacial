from threading import Lock

from app.config.settings import ESCALA_FRAME


class AntiSpoofingService:
    """Executa a prova de vida do UniFace sem bloquear a inicializacao da tela."""

    _modelo = None
    _erro_inicializacao = None
    _lock = Lock()

    @classmethod
    def _obter_modelo(cls):
        if cls._modelo is not None:
            return cls._modelo
        if cls._erro_inicializacao is not None:
            raise RuntimeError('Modelo de prova de vida indisponivel') from cls._erro_inicializacao

        with cls._lock:
            if cls._modelo is not None:
                return cls._modelo
            if cls._erro_inicializacao is not None:
                raise RuntimeError('Modelo de prova de vida indisponivel') from cls._erro_inicializacao

            try:
                # Import tardio: se a dependencia ou o peso falhar, o aplicativo
                # continua aberto, mas permanece em modo seguro e nao libera a porta.
                from uniface import MiniFASNet

                cls._modelo = MiniFASNet()
            except Exception as erro:
                cls._erro_inicializacao = erro
                raise RuntimeError('Nao foi possivel carregar o modelo de prova de vida') from erro

        return cls._modelo

    @staticmethod
    def converter_face_para_bbox(face, largura, altura):
        """Converte (top, right, bottom, left) reduzido para xyxy no frame original."""
        top, right, bottom, left = face
        fator = 1 / ESCALA_FRAME

        x1 = max(0, min(largura - 1, round(left * fator)))
        y1 = max(0, min(altura - 1, round(top * fator)))
        x2 = max(0, min(largura - 1, round(right * fator)))
        y2 = max(0, min(altura - 1, round(bottom * fator)))

        if x2 <= x1 or y2 <= y1:
            raise ValueError('Regiao facial invalida para prova de vida')

        return [x1, y1, x2, y2]

    @classmethod
    def verificar(cls, frame, face):
        altura, largura = frame.shape[:2]
        bbox = cls.converter_face_para_bbox(face, largura, altura)
        resultado = cls._obter_modelo().predict(frame, bbox)

        return {
            'real': bool(resultado.is_real),
            'confianca': float(resultado.confidence),
        }
