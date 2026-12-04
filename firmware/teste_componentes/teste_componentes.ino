// Teste dos componentes, um de cada vez - Arduino UNO
// Abra o Monitor Serial em 115200 baud, digite o número do teste e aperte Enter.
// F("...") guarda o texto na memória flash, para não lotar a RAM do UNO.

#include <Wire.h>
#include <OneWire.h>
#include <DallasTemperature.h>
#include <Adafruit_INA219.h>

const int PINO_SENSORES = 2;
const int PINO_RELE = 7;  // liga em LOW

OneWire oneWire(PINO_SENSORES);
DallasTemperature sensores(&oneWire);
Adafruit_INA219 ina219;

void setup() {
  digitalWrite(PINO_RELE, HIGH);  // relé desligado antes de virar saída
  pinMode(PINO_RELE, OUTPUT);
  Serial.begin(115200);
  mostrarMenu();
}

void loop() {
  if (!Serial.available()) return;
  char c = Serial.read();
  if (c == '1') testarTemperatura();
  if (c == '2') testarIna219();
  if (c == '3') testarRele();
  if (c == '4') testarResistencia();
  if (c >= '1' && c <= '4') mostrarMenu();
}

void mostrarMenu() {
  Serial.println();
  Serial.println(F("=== Teste dos componentes ==="));
  Serial.println(F("1 - Sensores de temperatura (DS18B20)"));
  Serial.println(F("2 - Tensão e corrente (INA219)"));
  Serial.println(F("3 - Relé (liga 3 s e desliga)"));
  Serial.println(F("4 - Resistência (relé ligado 10 s, mostrando V, I e P)"));
  Serial.println(F("Digite o número e aperte Enter."));
}

void testarTemperatura() {
  Serial.println(F("--- DS18B20 (pino D2) ---"));
  sensores.begin();  // procura os sensores no fio
  int quantidade = sensores.getDeviceCount();
  Serial.print(F("Sensores encontrados: "));
  Serial.print(quantidade);
  Serial.println(F(" (esperado: 2)"));
  if (quantidade == 0) {
    Serial.println(F("Nenhum sensor. Confira: dados no D2, GND, 5 V e o resistor de 4,7 kOhm entre dados e 5 V."));
    return;
  }

  DeviceAddress endereco;
  for (int i = 0; i < quantidade; i++) {
    sensores.getAddress(endereco, i);
    Serial.print(F("  endereço do sensor "));
    Serial.print(i);
    Serial.print(F(": "));
    imprimirEndereco(endereco);
    Serial.println();
  }
  Serial.println(F("Segure na mão o sensor que vai no fluido: o número que subir é o dele."));
  Serial.println(F("Copie o endereço dele para SENSOR_FLUIDO no firmware principal e o outro para SENSOR_AMBIENTE."));
  Serial.println(F("-127 significa sensor com mau contato."));
  for (int leitura = 0; leitura < 10; leitura++) {
    sensores.requestTemperatures();  // demora ~0,75 s
    for (int i = 0; i < quantidade; i++) {
      Serial.print(F("  sensor "));
      Serial.print(i);
      Serial.print(F(": "));
      Serial.print(sensores.getTempCByIndex(i), 2);
      Serial.print(F(" °C"));
    }
    Serial.println();
  }
}

void imprimirEndereco(DeviceAddress endereco) {
  Serial.print(F("{"));
  for (int b = 0; b < 8; b++) {
    Serial.print(F("0x"));
    if (endereco[b] < 0x10) Serial.print(F("0"));
    Serial.print(endereco[b], HEX);
    if (b < 7) Serial.print(F(", "));
  }
  Serial.print(F("}"));
}

void testarIna219() {
  Serial.println(F("--- INA219 (A4 = SDA, A5 = SCL) ---"));
  if (!ina219.begin()) {
    Serial.println(F("INA219 não encontrado. Confira: SDA no A4, SCL no A5, VCC no 5 V e GND."));
    return;
  }
  Serial.println(F("INA219 encontrado. Com o relé desligado, a corrente deve ficar perto de 0."));
  for (int leitura = 0; leitura < 5; leitura++) {
    lerIna219();
    delay(1000);
  }
}

void testarRele() {
  Serial.println(F("--- Relé (pino D7) ---"));
  Serial.println(F("Ligado por 3 s: deve dar um clique e acender o LED do módulo."));
  digitalWrite(PINO_RELE, LOW);
  delay(3000);
  digitalWrite(PINO_RELE, HIGH);
  Serial.println(F("Desligado (outro clique)."));
}

void testarResistencia() {
  Serial.println(F("--- Resistência (relé + INA219) ---"));
  if (!ina219.begin()) {
    Serial.println(F("INA219 não encontrado. Faça o teste 2 primeiro."));
    return;
  }
  Serial.println(F("Ligada por 10 s. A resistência precisa estar dentro da água!"));
  digitalWrite(PINO_RELE, LOW);
  for (int segundo = 0; segundo < 10; segundo++) {
    delay(1000);
    lerIna219();
  }
  digitalWrite(PINO_RELE, HIGH);
  Serial.println(F("Desligada. Esperado: ~24 V, ~2,7 A e ~65 W."));
}

void lerIna219() {
  float tensao = ina219.getBusVoltage_V();
  float corrente = ina219.getCurrent_mA() / 1000.0;
  Serial.print(F("  V = "));
  Serial.print(tensao, 2);
  Serial.print(F(" V   I = "));
  Serial.print(corrente, 3);
  Serial.print(F(" A   P = "));
  Serial.print(tensao * corrente, 1);
  Serial.println(F(" W"));
}
