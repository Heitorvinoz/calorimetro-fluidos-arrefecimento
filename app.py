# App do experimento de calorimetria: conversa com o Arduino pela serial,
# mostra as leituras e o resultado da rodada, e salva o CSV.
#
# Organização deste arquivo:
#   1. Serial            - conectar, enviar comandos e ler as linhas
#   2. Tela              - atualizar leituras, gráfico e resultado
#   3. Rodada            - salvar CSV, limpar e fechar
#   4. Montagem da janela

import ctypes
import os
import tkinter as tk
from tkinter import ttk, messagebox

import serial
from serial.tools import list_ports
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from modulos.calculos import calcular_rodada, JANELA_C
from modulos.simulador import ArduinoSimulado

C_AGUA = 4180.0  # J/(kg·K), referência para comparar o resultado
CALORIA = 4.184  # J
DELTA_T_RADIADOR = 5.0  # °C que o fluido esquenta no cálculo da vazão para tirar 1 kW
SIMULADO = "Simulado (sem Arduino)"

porta = None
t_inicial = None
dados = []  # cada item: (t_s, T_fluido, T_amb, V, I, P, rele)

aquecendo = False
inicio_aquecimento = None  # tempo (s) da leitura em que o aquecimento começou
tempo_maximo = None        # s; None = sem limite de tempo
temperatura_final = None   # °C; None = sem limite de temperatura


# ---------- 1. Serial ----------

def listar_portas():
    lista_portas["values"] = [p.device for p in list_ports.comports()] + [SIMULADO]


def conectar():
    global porta, t_inicial, aquecendo
    if len(dados) > 0:
        if not messagebox.askyesno("Aviso", "Conectar apaga as leituras que estão na tela. Continuar?"):
            return
    if porta is not None:
        porta.close()
        porta = None
    dados.clear()
    t_inicial = None
    aquecendo = False  # o Arduino reinicia com o relé desligado
    atualizar_tela()

    if lista_portas.get() == SIMULADO:
        porta = ArduinoSimulado()
        estado_conexao.config(text="Simulado")
        avisar("Arduino simulado: os dados NÃO são medidas reais.")
        return
    try:
        porta = serial.Serial(lista_portas.get(), 115200, timeout=1)
        estado_conexao.config(text="Conectado")
        avisar("Conectado. Aguardando leituras...")
    except serial.SerialException as erro:
        estado_conexao.config(text="Desconectado")
        avisar(f"Não foi possível conectar: {erro}")


def enviar(comando):
    if porta is None:
        avisar("Conecte o Arduino primeiro.")
        return
    porta.write(comando.encode())
    avisar(f"Comando enviado: {comando.strip()}")


def iniciar():
    global aquecendo, inicio_aquecimento, tempo_maximo, temperatura_final
    if porta is None:
        avisar("Conecte o Arduino primeiro.")
        return
    if len(dados) == 0:
        avisar("Aguarde a primeira leitura.")
        return
    minutos = ler_numero(campo_tempo)
    temperatura_final = ler_numero(campo_temperatura)
    if minutos is None and temperatura_final is None:
        avisar("Preencha o tempo máximo ou a temperatura final.")
        return
    tempo_maximo = None if minutos is None else minutos * 60

    inicio_aquecimento = dados[-1][0]
    aquecendo = True
    enviar("a")
    avisar("Aquecendo. Desliga sozinho ao atingir o limite.")


def parar(motivo):
    global aquecendo
    aquecendo = False
    enviar("d")
    avisar(motivo)


def cancelar():
    parar("Aquecimento cancelado.")


def verificar_limites():
    if not aquecendo:
        return
    t, t_fluido, rele = dados[-1][0], dados[-1][1], dados[-1][6]
    # o Arduino leva até ~2 s para ligar o relé; depois disso, relé desligado = desligou sozinho
    if rele == 0 and t - inicio_aquecimento > 5:
        parar("O Arduino desligou a resistência sozinho: sensor do fluido falhando (−127) ou acima de 70 °C.")
    elif tempo_maximo is not None and t - inicio_aquecimento >= tempo_maximo:
        parar("Tempo máximo atingido. Aquecimento desligado.")
    elif temperatura_final is not None and t_fluido >= temperatura_final:
        parar("Temperatura final atingida. Aquecimento desligado.")


def ler_serial():
    global t_inicial
    chegou_leitura = False
    while porta is not None and porta.in_waiting:
        linha = porta.readline().decode(errors="ignore").strip()
        partes = linha.split(",")
        if len(partes) != 6:
            continue
        try:
            t, t_fluido, t_amb, v, i = [float(x) for x in partes[:5]]
            rele = int(partes[5])
        except ValueError:
            continue  # cabeçalho ou linha incompleta
        if t_fluido <= -127 or t_amb <= -127:
            avisar("Falha na leitura de um sensor de temperatura (−127). Leitura ignorada.")
            continue
        if t_inicial is None:
            t_inicial = t
        dados.append((t - t_inicial, t_fluido, t_amb, v, i, v * i, rele))
        chegou_leitura = True

    if chegou_leitura:
        verificar_limites()
        atualizar_tela()
    janela.after(200, ler_serial)


# ---------- 2. Tela ----------

def numero(valor, casas):
    return f"{valor:.{casas}f}".replace(".", ",")


def ler_numero(campo):
    try:
        return float(campo.get().replace(",", "."))
    except ValueError:
        return None


def avisar(texto):
    barra_avisos.config(text=texto)


def atualizar_tela():
    atualizar_leituras()
    atualizar_grafico()
    atualizar_resultado()


def atualizar_leituras():
    if len(dados) == 0:
        for valor in (valor_fluido, valor_amb, valor_tensao, valor_corrente,
                      valor_potencia, valor_tempo, valor_rele):
            valor.config(text="—")
        return

    t, t_fluido, t_amb, v, i, p, rele = dados[-1]
    valor_fluido.config(text=f"{numero(t_fluido, 2)} °C")
    valor_amb.config(text=f"{numero(t_amb, 2)} °C")
    valor_tensao.config(text=f"{numero(v, 2)} V")
    valor_corrente.config(text=f"{numero(i, 3)} A")
    valor_potencia.config(text=f"{numero(p, 1)} W")
    valor_tempo.config(text=f"{int(t) // 60:02d}:{int(t) % 60:02d}")
    valor_rele.config(text="sim" if rele == 1 else "não")


def atualizar_grafico():
    global faixa
    tempos = [d[0] for d in dados]
    linha_fluido.set_data(tempos, [d[1] for d in dados])
    linha_amb.set_data(tempos, [d[2] for d in dados])

    # faixa em volta da temperatura ambiente: pontos usados no cálculo
    if faixa is not None:
        faixa.remove()
        faixa = None
    if len(dados) > 0:
        t_amb = dados[-1][2]
        faixa = eixo.axhspan(t_amb - JANELA_C, t_amb + JANELA_C, color="tab:blue", alpha=0.1)

    eixo.relim()
    eixo.autoscale_view()
    tela_grafico.draw()


def atualizar_resultado():
    for valor in (resultado_c, resultado_agua, resultado_vazao, resultado_temperaturas, resultado_energia,
                  resultado_potencia, resultado_dTdt, resultado_10graus, resultado_y):
        valor.config(text="—")
    if len(dados) == 0:
        mensagem_resultado.config(text="Sem leituras ainda.")
        return

    # rodada inteira: temperaturas e energia fornecida (soma de P·Δt)
    t_comeco, t_fim = dados[0][1], dados[-1][1]
    resultado_temperaturas.config(
        text=f"{numero(t_comeco, 1)} °C → {numero(t_fim, 1)} °C   (subiu {numero(t_fim - t_comeco, 1)} °C)")
    energia = 0
    for k in range(1, len(dados)):
        energia += dados[k][5] * (dados[k][0] - dados[k - 1][0])
    resultado_energia.config(text=f"{numero(energia / 1000, 1)} kJ   ({numero(energia / CALORIA / 1000, 1)} kcal)")

    r = calcular_rodada([d[0] for d in dados], [d[1] for d in dados], [d[2] for d in dados],
                        [d[5] for d in dados], [d[6] for d in dados])
    if r is None:
        mensagem_resultado.config(text="Ainda sem resultado: aqueça o fluido até ele atravessar a faixa azul "
                                       f"(temperatura ambiente ± {JANELA_C:g} °C).")
        return

    segundos_10graus = int(10 / r["dTdt"])
    resultado_potencia.config(text=f"{numero(r['P'], 1)} W")
    resultado_dTdt.config(text=f"{numero(r['dTdt'] * 60, 2)} °C por minuto")
    resultado_10graus.config(text=f"{segundos_10graus // 60} min {segundos_10graus % 60} s")
    resultado_y.config(text=f"{numero(r['y'] / 1000, 2)} kJ/°C   ({numero(r['y'] / CALORIA, 0)} cal/°C)")

    # c = (y - C)/m, só se a massa foi preenchida
    massa_g = ler_numero(campo_massa)
    c_pote = ler_numero(campo_pote)
    if massa_g is None or massa_g <= 0 or c_pote is None:
        mensagem_resultado.config(text="Preencha a massa do fluido (quadro Rodada) para ver o calor específico.")
        return
    c = (r["y"] - c_pote) / (massa_g / 1000)        # J/(kg·K)
    vazao = 1000 / (c * DELTA_T_RADIADOR) * 60      # kg/min para tirar 1 kW
    resultado_c.config(text=f"{numero(c / CALORIA / 1000, 3)} cal/(g·°C)   ({numero(c, 0)} J/(kg·K))")
    resultado_agua.config(text=f"{numero(c / C_AGUA * 100, 1)} % da água")
    resultado_vazao.config(text=f"{numero(vazao, 2)} kg de fluido por minuto")
    mensagem_resultado.config(text=f"Calculado com {r['n']} leituras: resistência ligada e fluido na faixa azul.")


# ---------- 3. Rodada ----------

def salvar_csv():
    nome = campo_nome.get().strip()
    if nome == "":
        avisar("Digite o nome da rodada.")
        return
    if len(dados) == 0:
        avisar("Não há dados para salvar.")
        return

    if isinstance(porta, ArduinoSimulado):
        nome = "simulado_" + nome  # para não misturar com as medidas reais

    os.makedirs("dados", exist_ok=True)
    caminho = os.path.join("dados", nome + ".csv")
    if os.path.exists(caminho):
        if not messagebox.askyesno("Aviso", f"{caminho} já existe. Substituir?"):
            return

    with open(caminho, "w") as arquivo:
        arquivo.write("t_s;T_fluido_C;T_amb_C;V_V;I_A;P_W;rele\n")
        for t, t_fluido, t_amb, v, i, p, rele in dados:
            arquivo.write(
                f"{numero(t, 1)};{numero(t_fluido, 2)};{numero(t_amb, 2)};"
                f"{numero(v, 3)};{numero(i, 3)};{numero(p, 2)};{rele}\n"
            )
    avisar(f"{len(dados)} leituras salvas em {caminho}")


def limpar():
    global t_inicial
    if aquecendo:
        avisar("Cancele o aquecimento antes de limpar.")
        return
    dados.clear()
    t_inicial = None
    atualizar_tela()
    avisar("Dados apagados. Pronto para a próxima rodada.")


def fechar():
    if porta is not None:
        try:
            porta.write(b"d")
            porta.flush()
            porta.close()
        except serial.SerialException:
            pass  # Arduino já foi desconectado
    janela.destroy()


# ---------- 4. Montagem da janela ----------

def criar_valor(quadro, rotulo, linha):
    """Rótulo e valor lado a lado. Devolve o rótulo do valor."""
    ttk.Label(quadro, text=rotulo).grid(row=linha, column=0, sticky="w")
    valor = ttk.Label(quadro, text="—", width=-20)  # negativo = largura mínima
    valor.grid(row=linha, column=1, sticky="w", padx=(8, 0))
    return valor


def criar_campo(quadro, rotulo, linha, valor_inicial=""):
    ttk.Label(quadro, text=rotulo).grid(row=linha, column=0, sticky="w", pady=2)
    campo = ttk.Entry(quadro, width=16)
    campo.insert(0, valor_inicial)
    campo.grid(row=linha, column=1, sticky="ew", padx=(8, 0), pady=2)
    return campo


if os.name == "nt":
    ctypes.windll.shcore.SetProcessDpiAwareness(1)  # Windows: texto nítido em tela com zoom

janela = tk.Tk()
janela.title("Calorimetria de fluidos de arrefecimento")

# Barra de cima: porta e conexão
barra_conexao = ttk.Frame(janela, padding=8)
barra_conexao.pack(fill="x")
ttk.Label(barra_conexao, text="Porta:").pack(side="left")
lista_portas = ttk.Combobox(barra_conexao, width=24, postcommand=listar_portas)
lista_portas.pack(side="left", padx=6)
ttk.Button(barra_conexao, text="Conectar", command=conectar).pack(side="left")
estado_conexao = ttk.Label(barra_conexao, text="Desconectado")
estado_conexao.pack(side="left", padx=10)

# Barra de avisos no pé da janela
barra_avisos = ttk.Label(janela, text="Escolha a porta e clique em Conectar.", relief="sunken", padding=(6, 2))
barra_avisos.pack(side="bottom", fill="x")

# Coluna da direita: leituras, controle e rodada
direita = ttk.Frame(janela, padding=(0, 0, 8, 8))
direita.pack(side="right", fill="y")

leituras = ttk.LabelFrame(direita, text="Última leitura", padding=8)
leituras.pack(fill="x")
valor_fluido = criar_valor(leituras, "Fluido", 0)
valor_amb = criar_valor(leituras, "Ambiente", 1)
valor_tensao = criar_valor(leituras, "Tensão", 2)
valor_corrente = criar_valor(leituras, "Corrente", 3)
valor_potencia = criar_valor(leituras, "Potência", 4)
valor_tempo = criar_valor(leituras, "Tempo (min:s)", 5)
valor_rele = criar_valor(leituras, "Aquecendo", 6)

controle = ttk.LabelFrame(direita, text="Controle", padding=8)
controle.pack(fill="x", pady=8)
controle.columnconfigure((0, 1), weight=1)
campo_tempo = criar_campo(controle, "Tempo máximo (min)", 0)
campo_temperatura = criar_campo(controle, "Temperatura final (°C)", 1)
ttk.Button(controle, text="Iniciar", command=iniciar).grid(row=2, column=0, sticky="ew", pady=(4, 0))
ttk.Button(controle, text="Cancelar", command=cancelar).grid(row=2, column=1, sticky="ew", padx=(8, 0), pady=(4, 0))

rodada = ttk.LabelFrame(direita, text="Rodada", padding=8)
rodada.pack(fill="x")
rodada.columnconfigure((0, 1), weight=1)
campo_nome = criar_campo(rodada, "Nome", 0)
campo_massa = criar_campo(rodada, "Massa do fluido (g)", 1)
campo_pote = criar_campo(rodada, "C do pote (J/K)", 2, "0")
ttk.Button(rodada, text="Salvar CSV", command=salvar_csv).grid(row=3, column=0, sticky="ew", pady=(4, 0))
ttk.Button(rodada, text="Limpar", command=limpar).grid(row=3, column=1, sticky="ew", padx=(8, 0), pady=(4, 0))

# Coluna da esquerda: gráfico e, embaixo, o resultado
esquerda = ttk.Frame(janela, padding=(8, 0, 8, 8))
esquerda.pack(side="left", fill="both", expand=True)

resultado = ttk.LabelFrame(esquerda, text="Resultado da rodada", padding=8)
resultado.pack(side="bottom", fill="x", pady=(8, 0))
resultado_c = criar_valor(resultado, "Calor específico do fluido   (c = (y − C do pote) ÷ massa)", 0)
resultado_c.config(font=("Segoe UI", 12, "bold"))  # o resultado principal, em destaque
resultado_agua = criar_valor(resultado, "Comparado com a água", 1)
resultado_vazao = criar_valor(resultado, f"Para tirar 1 kW aquecendo o fluido em {DELTA_T_RADIADOR:g} °C", 2)
ttk.Separator(resultado).grid(row=3, column=0, columnspan=2, sticky="ew", pady=6)
resultado_temperaturas = criar_valor(resultado, "Temperatura no começo e no fim", 4)
resultado_energia = criar_valor(resultado, "Energia fornecida pela resistência", 5)
resultado_potencia = criar_valor(resultado, "Potência média da resistência   (P)", 6)
resultado_dTdt = criar_valor(resultado, "Velocidade de aquecimento   (dT/dt)", 7)
resultado_10graus = criar_valor(resultado, "Tempo para subir 10 °C", 8)
resultado_y = criar_valor(resultado, "Calor para subir 1 °C, fluido + pote   (y = P ÷ dT/dt)", 9)
mensagem_resultado = ttk.Label(resultado)
mensagem_resultado.grid(row=10, column=0, columnspan=2, sticky="w", pady=(6, 0))

figura = Figure(figsize=(6, 3), layout="constrained")
eixo = figura.add_subplot()
(linha_fluido,) = eixo.plot([], [], color="tab:orange", label="Fluido")
(linha_amb,) = eixo.plot([], [], color="tab:blue", label="Ambiente")
faixa = None  # faixa de ±JANELA_C em volta do ambiente, criada quando chegam dados
eixo.set_xlabel("Tempo (s)")
eixo.set_ylabel("Temperatura (°C)")
eixo.grid(True)
eixo.legend(loc="upper left")
tela_grafico = FigureCanvasTkAgg(figura, master=esquerda)
tela_grafico.get_tk_widget().pack(fill="both", expand=True)

# Início
listar_portas()
janela.protocol("WM_DELETE_WINDOW", fechar)
janela.after(200, ler_serial)
janela.mainloop()
