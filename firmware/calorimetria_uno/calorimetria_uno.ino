// Calorimetria de fluidos de arrefecimento - Arduino UNO
// Comandos (115200 baud): a = liga, d = desliga, t40 = termostato em 40 °C

#include <Wire.h>
#include <OneWire.h>
#include <DallasTemperature.h>
#include <Adafruit_INA219.h>

const int PINO_SENSORES = 2;
const int PINO_RELE = 7;  // liga em LOW
const float T_MAXIMA = 70.0;
const int FALHAS_MAXIMAS = 3;  // leituras -127 seguidas antes de desligar

OneWire oneWire(PINO_SENSORES);
DallasTemperature sensores(&oneWire);
Adafruit_INA219 ina219;

char modo = 'd';  // 'a' = aquecer, 'd' = desligado, 't' = termostato
float setpoint = 0;
bool rele = false;
int falhasSeguidas = 0;  // leituras seguidas com o sensor do fluido em -127

void setup() {
  digitalWrite(PINO_RELE, HIGH);  // relé desligado antes de virar saída
  pinMode(PINO_RELE, OUTPUT);

  Serial.begin(115200);
  sensores.begin();
  ina219.begin();

  Serial.println("t_s,T_fluido,T_amb,V,I,rele");
}

void loop() {
  // 1. lê comando
  while (Serial.available()) {
    char c = Serial.read();
    if (c == 'a' || c == 'd') {
      modo = c;
    }
    if (c == 't') {
      setpoint = Serial.parseFloat();
      modo = 't';
    }
  }

  // 2. lê sensores (a leitura de temperatura demora ~0,75 s)
  sensores.requestTemperatures();
  float tFluido = sensores.getTempCByIndex(1);
  float tAmb = sensores.getTempCByIndex(0);
  float tensao = ina219.getBusVoltage_V();
  float corrente = ina219.getCurrent_mA() / 1000.0;

  // 3. controla o relé
  if (modo == 'a') rele = true;
  if (modo == 'd') rele = false;
  if (modo == 't') {
    if (tFluido < setpoint - 0.5) rele = true;
    if (tFluido > setpoint + 0.5) rele = false;
  }

  // segurança: fluido quente demais ou sensor do fluido falhando (-127) várias vezes seguidas
  if (tFluido <= -127) {
    falhasSeguidas++;
  } else {
    falhasSeguidas = 0;
  }
  if (tFluido > T_MAXIMA || falhasSeguidas >= FALHAS_MAXIMAS) {
    modo = 'd';
    rele = false;
  }

  digitalWrite(PINO_RELE, rele ? LOW : HIGH);

  // 4. imprime uma linha
  Serial.print(millis() / 1000.0, 1);
  Serial.print(",");
  Serial.print(tFluido, 2);
  Serial.print(",");
  Serial.print(tAmb, 2  );
  Serial.print(",");
  Serial.print(tensao, 3);
  Serial.print(",");
  Serial.print(corrente*-1, 3);
  Serial.print(",");
  Serial.println(rele ? 1 : 0);

  delay(250);
}
