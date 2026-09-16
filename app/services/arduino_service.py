import time

try:
    import serial
    from serial.tools import list_ports
except ImportError:
    serial = None
    list_ports = None

from app.config.settings import (
    ARDUINO_ATIVO,
    ARDUINO_BAUD_RATE,
    ARDUINO_PORTA
)


class ArduinoService:

    def __init__(self):
        self.conexao = None
        self.estado_porta = 'DESCONECTADA'
        self._buffer_recebimento = ''

        if ARDUINO_ATIVO:
            self.conectar()

    def _encontrar_porta(self):
        if ARDUINO_PORTA:
            return ARDUINO_PORTA

        if list_ports is None:
            return None

        palavras = (
            'arduino',
            'ch340',
            'usb serial',
            'usb-serial'
        )

        for porta in list_ports.comports():
            descricao = (
                f'{porta.description} {porta.manufacturer}'
            ).lower()

            if any(palavra in descricao for palavra in palavras):
                return porta.device

        return None

    def conectar(self):
        if serial is None:
            print('PySerial não instalado; Arduino desativado.')
            return False

        porta = self._encontrar_porta()

        if porta is None:
            print('Arduino não encontrado; motor desativado.')
            return False

        try:
            self.conexao = serial.Serial(
                porta,
                ARDUINO_BAUD_RATE,
                timeout=0,
                write_timeout=1
            )
            # O Uno reinicia ao abrir a porta serial.
            time.sleep(2)
            self.conexao.reset_input_buffer()
            self.estado_porta = 'FECHADA'
            self.enviar('ESTADO')
            print(f'Arduino conectado em {porta}.')
            return True
        except (OSError, serial.SerialException) as erro:
            print(f'Não foi possível conectar ao Arduino: {erro}')
            self.conexao = None
            self.estado_porta = 'DESCONECTADA'
            return False

    @property
    def conectado(self):
        return self.conexao is not None and self.conexao.is_open

    def enviar(self, comando):
        if not self.conectado:
            return False

        try:
            self.conexao.write(
                f'{comando}\n'.encode('ascii')
            )
            return True
        except (OSError, serial.SerialException) as erro:
            print(f'Erro ao enviar comando ao Arduino: {erro}')
            self.fechar_conexao()
            return False

    def abrir(self):
        if self.estado_porta != 'FECHADA':
            return False

        if self.enviar('ABRIR'):
            self.estado_porta = 'ABRINDO'
            return True

        return False

    def fechar(self):
        if self.estado_porta != 'ABERTA':
            return False

        if self.enviar('FECHAR'):
            self.estado_porta = 'FECHANDO'
            return True

        return False

    def ler_eventos(self):
        eventos = []

        if not self.conectado:
            return eventos

        try:
            quantidade = self.conexao.in_waiting

            if quantidade:
                self._buffer_recebimento += (
                    self.conexao.read(quantidade)
                    .decode('ascii', errors='ignore')
                )

            while '\n' in self._buffer_recebimento:
                linha, self._buffer_recebimento = (
                    self._buffer_recebimento.split('\n', 1)
                )
                evento = linha.strip()

                if not evento:
                    continue

                eventos.append(evento)

                if evento == 'ABRINDO':
                    self.estado_porta = 'ABRINDO'
                elif evento == 'PORTA_ABERTA':
                    self.estado_porta = 'ABERTA'
                elif evento == 'FECHANDO':
                    self.estado_porta = 'FECHANDO'
                elif evento == 'PORTA_FECHADA':
                    self.estado_porta = 'FECHADA'
        except (OSError, serial.SerialException) as erro:
            print(f'Erro ao ler Arduino: {erro}')
            self.fechar_conexao()

        return eventos

    def fechar_conexao(self):
        if self.conexao is not None:
            try:
                self.conexao.close()
            except (OSError, serial.SerialException):
                pass

        self.conexao = None
        self.estado_porta = 'DESCONECTADA'
        self._buffer_recebimento = ''
