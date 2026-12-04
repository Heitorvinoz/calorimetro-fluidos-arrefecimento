import random
import time

# Arduino de mentira, para testar o app sem o hardware.
# Imita o firmware: mesmos comandos (a, d, t40) e mesmas linhas de saída.

VELOCIDADE = 10        # segundos simulados por segundo real
MASSA_G = 500          # massa de fluido simulada
C_FLUIDO = 4180.0      # calor específico simulado, J/(kg·K) (água)
C_POTE = 150.0         # capacidade térmica do pote simulado, J/K
T_AMBIENTE = 25.0
T_INICIAL = 20.0
TENSAO = 24.0
RESISTENCIA = 8.8
PERDA = 0.5            # perda de calor para o ambiente, W/K


class ArduinoSimulado:
    """Tem os mesmos métodos da porta serial que o app usa."""

    def __init__(self):
        self.inicio = time.time()
        self.linhas_enviadas = 0
        self.temperatura = T_INICIAL
        self.modo = "d"
        self.setpoint = 0.0
        self.rele = False

    @property
    def in_waiting(self):
        # quantas linhas já "chegaram" e ainda não foram lidas
        linhas_devidas = int((time.time() - self.inicio) * VELOCIDADE)
        return linhas_devidas - self.linhas_enviadas

    def readline(self):
        t = self.linhas_enviadas  # uma linha por segundo simulado
        self.linhas_enviadas += 1

        # sensores (com um pouco de ruído; o DS18B20 mede de 0,0625 em 0,0625 °C)
        t_fluido = round((self.temperatura + random.gauss(0, 0.03)) / 0.0625) * 0.0625
        t_amb = T_AMBIENTE

        # controle do relé, igual ao firmware
        if self.modo == "a":
            self.rele = True
        if self.modo == "d":
            self.rele = False
        if self.modo == "t":
            if t_fluido < self.setpoint - 0.5:
                self.rele = True
            if t_fluido > self.setpoint + 0.5:
                self.rele = False
        if t_fluido > 70:
            self.modo = "d"
            self.rele = False

        if self.rele:
            tensao = TENSAO + random.gauss(0, 0.02)
        else:
            tensao = 0.0
        corrente = tensao / RESISTENCIA

        # física: P - perda = (m·c + C)·dT/dt, com passo de 1 s
        potencia = tensao * corrente
        capacidade = MASSA_G / 1000 * C_FLUIDO + C_POTE
        self.temperatura += (potencia - PERDA * (self.temperatura - T_AMBIENTE)) / capacidade

        linha = f"{t:.1f},{t_fluido:.2f},{t_amb:.2f},{tensao:.3f},{corrente:.3f},{int(self.rele)}\r\n"
        return linha.encode()

    def write(self, dados):
        comando = dados.decode().strip()
        if comando == "a" or comando == "d":
            self.modo = comando
        if comando.startswith("t"):
            self.setpoint = float(comando[1:])
            self.modo = "t"

    def flush(self):
        pass

    def close(self):
        pass
