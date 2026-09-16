DB_HOST = 'localhost'
DB_USER = 'root'
DB_PASSWORD = ''
DB_NAME = 'ifacial'

PASTA_ALUNOS = 'data/alunos'
PASTA_ENCODINGS = 'data/encodings'

TEMPO_COOLDOWN = 15
TEMPO_AUSENTE = 1.5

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
