// IFacial - controle não bloqueante de uma porta com Arduino Uno,
// motor 28BYJ-48 e driver ULN2003.

const byte IN1 = 8;
const byte IN2 = 9;
const byte IN3 = 10;
const byte IN4 = 11;

// Ajuste estes valores depois do teste mecânico da porta.
const long PASSOS_ABERTURA = 3450;
const long PASSOS_FECHAMENTO = 3450;
const int DIRECAO_ABRIR = -1;
const unsigned long INTERVALO_PASSO_US = 1200;
const unsigned long TEMPO_PORTA_ABERTA_MS = 1000;

const byte SEQUENCIA[8][4] = {
  {1, 0, 0, 0},
  {1, 1, 0, 0},
  {0, 1, 0, 0},
  {0, 1, 1, 0},
  {0, 0, 1, 0},
  {0, 0, 1, 1},
  {0, 0, 0, 1},
  {1, 0, 0, 1}
};

enum EstadoPorta {
  FECHADA,
  ABRINDO,
  ABERTA,
  FECHANDO
};

EstadoPorta estadoPorta = FECHADA;
long passosRestantes = 0;
int direcaoAtual = 1;
byte indicePasso = 0;
unsigned long ultimoPassoUs = 0;
unsigned long momentoPortaAbertaMs = 0;
String comando = "";

void setup() {
  pinMode(IN1, OUTPUT);
  pinMode(IN2, OUTPUT);
  pinMode(IN3, OUTPUT);
  pinMode(IN4, OUTPUT);
  pararMotor();

  Serial.begin(9600);
  comando.reserve(24);
  Serial.println("PRONTO");
  Serial.println("PORTA_FECHADA");
}

void loop() {
  receberComandos();
  atualizarMotor();
  atualizarFechamentoAutomatico();
}

void receberComandos() {
  while (Serial.available() > 0) {
    char caractere = Serial.read();

    if (caractere == '\n') {
      comando.trim();
      executarComando(comando);
      comando = "";
    } else if (caractere != '\r' && comando.length() < 23) {
      comando += caractere;
    }
  }
}

void executarComando(const String &novoComando) {
  if (novoComando == "ABRIR") {
    if (estadoPorta == FECHADA) {
      iniciarMovimento(PASSOS_ABERTURA, DIRECAO_ABRIR);
      estadoPorta = ABRINDO;
      Serial.println("ABRINDO");
    } else {
      Serial.println("COMANDO_IGNORADO");
    }
  } else if (novoComando == "FECHAR") {
    if (estadoPorta == ABERTA) {
      iniciarMovimento(PASSOS_FECHAMENTO, -DIRECAO_ABRIR);
      estadoPorta = FECHANDO;
      Serial.println("FECHANDO");
    } else {
      Serial.println("COMANDO_IGNORADO");
    }
  } else if (novoComando == "ESTADO") {
    informarEstado();
  } else if (novoComando.length() > 0) {
    Serial.println("COMANDO_INVALIDO");
  }
}

void iniciarMovimento(long quantidadePassos, int direcao) {
  passosRestantes = quantidadePassos;
  direcaoAtual = direcao;
  ultimoPassoUs = micros();
}

void atualizarMotor() {
  if (passosRestantes <= 0) {
    return;
  }

  unsigned long agoraUs = micros();

  if (agoraUs - ultimoPassoUs < INTERVALO_PASSO_US) {
    return;
  }

  ultimoPassoUs = agoraUs;
  indicePasso = (indicePasso + direcaoAtual + 8) % 8;
  aplicarPasso(indicePasso);
  passosRestantes--;

  if (passosRestantes == 0) {
    pararMotor();

    if (estadoPorta == ABRINDO) {
      estadoPorta = ABERTA;
      momentoPortaAbertaMs = millis();
      Serial.println("PORTA_ABERTA");
    } else if (estadoPorta == FECHANDO) {
      estadoPorta = FECHADA;
      Serial.println("PORTA_FECHADA");
    }
  }
}

void atualizarFechamentoAutomatico() {
  if (estadoPorta != ABERTA) {
    return;
  }

  if (millis() - momentoPortaAbertaMs < TEMPO_PORTA_ABERTA_MS) {
    return;
  }

  iniciarMovimento(PASSOS_FECHAMENTO, -DIRECAO_ABRIR);
  estadoPorta = FECHANDO;
  Serial.println("FECHANDO");
}

void aplicarPasso(byte passo) {
  digitalWrite(IN1, SEQUENCIA[passo][0]);
  digitalWrite(IN2, SEQUENCIA[passo][1]);
  digitalWrite(IN3, SEQUENCIA[passo][2]);
  digitalWrite(IN4, SEQUENCIA[passo][3]);
}

void pararMotor() {
  digitalWrite(IN1, LOW);
  digitalWrite(IN2, LOW);
  digitalWrite(IN3, LOW);
  digitalWrite(IN4, LOW);
}

void informarEstado() {
  switch (estadoPorta) {
    case FECHADA:
      Serial.println("PORTA_FECHADA");
      break;
    case ABRINDO:
      Serial.println("ABRINDO");
      break;
    case ABERTA:
      Serial.println("PORTA_ABERTA");
      break;
    case FECHANDO:
      Serial.println("FECHANDO");
      break;
  }
}
