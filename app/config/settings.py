DB_HOST = 'localhost'
DB_USER = 'root'
DB_PASSWORD = ''
DB_NAME = 'ifacial'

PASTA_ALUNOS = 'data/alunos'
PASTA_ENCODINGS = 'data/encodings'

TEMPO_COOLDOWN = 15
TEMPO_AUSENTE = 5
INTERVALO_RECONHECIMENTO = 3
INTERVALO_DETECCAO = 0.08
TEMPO_GRACA_CONTORNO = 0.3

# Prova de vida passiva (MiniFASNet/UniFace). A identidade somente e comparada
# depois que a quantidade minima de frames reais for atingida na janela.
ANTI_SPOOFING_ATIVO = True
ANTI_SPOOFING_INTERVALO = 0.25
ANTI_SPOOFING_CONFIANCA_MINIMA = 0.80
ANTI_SPOOFING_TAMANHO_JANELA = 5
ANTI_SPOOFING_MINIMO_REAIS = 4

TOLERANCIA_RECONHECIMENTO = 0.5

# Usa 25% da largura e da altura na etapa pesada de reconhecimento.
# Isso reduz para 1/4 a quantidade de pixels processados anteriormente.
ESCALA_FRAME = 0.25

# Evita baixar a mesma planilha novamente a cada frame da câmera.
TEMPO_CACHE_PLANILHA = 60

# Use None para localizar automaticamente Arduino/CH340. Caso necessário,
# substitua por uma porta fixa, por exemplo: 'COM3'.
ARDUINO_ATIVO = True
ARDUINO_PORTA = None
ARDUINO_BAUD_RATE = 9600

# Índice preferencial. O sistema também testa automaticamente outras câmeras.
CAMERA_INDEX = 1
