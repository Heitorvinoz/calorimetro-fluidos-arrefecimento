# Análise final: calcula o calor específico de cada fluido a partir dos CSVs da pasta dados.
#
# Método (relatório, Seção 2.5 e Apêndices A e B):
#   1. Em cada rodada, só o trecho estável (início a fim, em s) com o relé ligado.
#   2. dT/dt por ajuste linear de T × t; a incerteza vem das taxas de 4 blocos do trecho.
#   3. Potência útil = P média − h·(T − T_amb)  e  y = P_útil ÷ (dT/dt).
#   4. Pote (equivalente em água): C = y_água − m_água·c_água.
#   5. Cada fluido: c = (y − C) ÷ m.
#
# Rodar da pasta do projeto:  python analise.py

import os

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

PASTA = "dados"
C_AGUA = 4183.0         # J/(kg·K), adotado na calibração
H = 0.356               # W/K, perda de calor para o ar (relatório, Seção 3.2)
U_H = 0.069             # W/K, incerteza de H
U_MASSA = 0.0014        # kg: duas pesagens numa balança de 1 g
POTENCIA_BATERIA = 1000  # W, para o cálculo da vazão
DELTA_T_FLUIDO = 5       # K que o fluido esquenta ao passar pela bateria

# Rodada de água: (arquivo, massa em g, início e fim do trecho em s)
AGUA = ("01_agua_354g.csv", 354, 148, 379)

# Fluidos: (arquivo, massa em g, % de glicol, início e fim do trecho em s, c de referência)
# Referência: Engineering ToolBox (2003), na temperatura média de cada rodada.
FLUIDOS = [
    ("02_glicol50_286g.csv", 286, 50, 436, 767, 3482),
    ("03_glicol75_297g.csv", 297, 75, 230, 474, 2990),
    ("04_glicol100_488g.csv", 488, 100, 417, 656, 2460),
]


def br(valor, casas):
    return f"{valor:.{casas}f}".replace(".", ",")


def taxa(t, temperatura):
    return np.polyfit(t, temperatura, 1)[0]


def medir_rodada(arquivo, inicio, fim):
    """Devolve y, a incerteza de y, dT/dt e a diferença média T − T_amb do trecho."""
    tabela = pd.read_csv(os.path.join(PASTA, arquivo), sep=";", decimal=",")
    trecho = tabela[(tabela["t_s"] >= inicio) & (tabela["t_s"] <= fim) & (tabela["rele"] == 1)]
    t = trecho["t_s"].to_numpy()
    temperatura = trecho["T_fluido_C"].to_numpy()

    dTdt = taxa(t, temperatura)
    limites = np.linspace(inicio, fim, 5)
    taxas_blocos = []
    for a, b in zip(limites[:-1], limites[1:]):
        bloco = (t >= a) & (t <= b)
        taxas_blocos.append(taxa(t[bloco], temperatura[bloco]))
    u_dTdt = np.std(taxas_blocos, ddof=1) / 2  # desvio padrão da média de 4 blocos

    diferenca = (trecho["T_fluido_C"] - trecho["T_amb_C"]).mean()
    potencia_util = trecho["P_W"].mean() - H * diferenca
    y = potencia_util / dTdt
    u_y = np.sqrt((y * u_dTdt / dTdt) ** 2 + (diferenca * U_H / dTdt) ** 2)

    print(f"{arquivo}: P = {br(trecho['P_W'].mean(), 2)} W   "
          f"dT/dt = {br(dTdt * 1000, 1)} ± {br(u_dTdt * 1000, 1)} mK/s   "
          f"y = {br(y, 0)} ± {br(u_y, 0)} J/K")
    return y, u_y, dTdt, diferenca


def eixo_com_virgula(eixo):
    formato = FuncFormatter(lambda valor, posicao: f"{valor:g}".replace(".", ","))
    eixo.xaxis.set_major_formatter(formato)
    eixo.yaxis.set_major_formatter(formato)


# ---------- Calibração: capacidade térmica do pote ----------

print("CALIBRAÇÃO (água)")
arquivo, massa_g, inicio, fim = AGUA
y_agua, u_y_agua, _, _ = medir_rodada(arquivo, inicio, fim)
C_pote = y_agua - massa_g / 1000 * C_AGUA
u_C = np.sqrt(u_y_agua ** 2 + (C_AGUA * U_MASSA) ** 2)
print(f"C do pote = {br(C_pote, 0)} ± {br(u_C, 0)} J/K")

# ---------- Calor específico de cada fluido ----------

print()
print(f"FLUIDOS   (vazão para tirar {POTENCIA_BATERIA} W aquecendo o fluido {DELTA_T_FLUIDO} K)")
porcentagens = []
medias = []
incertezas = []
referencias = []
for arquivo, massa_g, porcentagem, inicio, fim, referencia in FLUIDOS:
    y, u_y, dTdt, diferenca = medir_rodada(arquivo, inicio, fim)
    massa = massa_g / 1000
    c = (y - C_pote) / massa
    u_c = np.sqrt(u_y ** 2 + u_C ** 2 + (c * U_MASSA) ** 2) / massa

    erro = (c - referencia) / referencia * 100
    z = abs(c - referencia) / u_c
    vazao = POTENCIA_BATERIA / (c * DELTA_T_FLUIDO) * 60
    sinal = "+" if erro >= 0 else "−"
    print(f"    {porcentagem} % de glicol: c = {br(c, 0)} ± {br(u_c, 0)} J/(kg·K)   "
          f"ref. {br(referencia, 0)} ({sinal}{br(abs(erro), 1)} %, z = {br(z, 2)})   "
          f"{br(c / C_AGUA * 100, 0)} ± {br(u_c / C_AGUA * 100, 0)} % da água   "
          f"vazão {br(vazao, 1)} kg/min")
    porcentagens.append(porcentagem)
    medias.append(c)
    incertezas.append(u_c)
    referencias.append(referencia)

# ---------- Gráficos ----------

os.makedirs("graficos", exist_ok=True)

# 1. Calor específico × fração de etilenoglicol
figura, eixo = plt.subplots(figsize=(7, 4.5))
eixo.plot([0], [C_AGUA], "s", color="tab:blue", label="Água (valor adotado)")
eixo.errorbar(porcentagens, medias, yerr=incertezas, fmt="o", color="tab:orange", capsize=4,
              label="Medido")
eixo.plot(porcentagens, referencias, "x", color="gray", markersize=9, label="Referência")
eixo.set_xlabel("Etilenoglicol em massa (%)")
eixo.set_ylabel("Calor específico (J/(kg·K))")
eixo.legend()
eixo.grid(True, alpha=0.3)
eixo_com_virgula(eixo)
figura.tight_layout()
figura.savefig(os.path.join("graficos", "calor_especifico.png"), dpi=150)

# 2. Temperatura × tempo de cada rodada, com o trecho usado destacado
rodadas = [("Água", AGUA[0], AGUA[2], AGUA[3])]
rodadas += [(f"{f[2]} % de glicol", f[0], f[3], f[4]) for f in FLUIDOS]
figura, eixos = plt.subplots(2, 2, figsize=(10, 6.5), sharey=True)
for eixo, (titulo, arquivo, inicio, fim) in zip(eixos.flat, rodadas):
    tabela = pd.read_csv(os.path.join(PASTA, arquivo), sep=";", decimal=",")
    eixo.axvspan(inicio, fim, color="tab:orange", alpha=0.12, label="Trecho usado")
    eixo.plot(tabela["t_s"], tabela["T_fluido_C"], color="tab:orange", label="Fluido")
    eixo.plot(tabela["t_s"], tabela["T_amb_C"], color="tab:blue", label="Ambiente")
    eixo.set_title(titulo)
    eixo.grid(True, alpha=0.3)
    eixo_com_virgula(eixo)
for eixo in eixos[1]:
    eixo.set_xlabel("Tempo (s)")
for eixo in eixos[:, 0]:
    eixo.set_ylabel("Temperatura (°C)")
eixos[0, 0].legend()
figura.tight_layout()
figura.savefig(os.path.join("graficos", "curvas.png"), dpi=150)

print()
print("Gráficos salvos em graficos/calor_especifico.png e graficos/curvas.png")
