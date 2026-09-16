# Integração da porta do IFacial

## Ligações atuais

- ULN2003 IN1: Arduino Uno pino 8
- ULN2003 IN2: Arduino Uno pino 9
- ULN2003 IN3: Arduino Uno pino 10
- ULN2003 IN4: Arduino Uno pino 11
- GND da fonte do motor e GND do Arduino devem estar em comum.

Use uma fonte adequada para o motor. Não alimente uma carga mecânica real
diretamente pelo pino de 5 V do Arduino.

## Preparação

1. Abra `ifacial_porta/ifacial_porta.ino` na Arduino IDE.
2. Selecione a placa Arduino Uno e a porta correspondente.
3. Envie o programa para a placa.
4. Feche o Monitor Serial antes de iniciar o Python. Apenas um programa pode
   usar a porta serial por vez.
5. Instale as dependências com `pip install -r requirements-arduino.txt`.

O Python tenta localizar automaticamente descrições Arduino, CH340 e USB
Serial. Se isso não funcionar, configure `ARDUINO_PORTA` em
`app/config/settings.py`, por exemplo `ARDUINO_PORTA = 'COM3'`.

## Calibração

Em `ifacial_porta.ino`, ajuste `PASSOS_ABERTURA`, `PASSOS_FECHAMENTO`,
`DIRECAO_ABRIR`, `INTERVALO_PASSO_US` e `TEMPO_PORTA_ABERTA_MS` para a
mecânica da porta. Ao receber um único comando `ABRIR`, o Arduino conclui a
abertura, espera o tempo configurado e fecha a porta automaticamente.

Este protótipo considera que a porta está fechada quando o Arduino inicia. Uma
porta real deve usar fins de curso e sensor de obstáculo antes de operar sem
supervisão.
