# Calorímetro de fluidos de arrefecimento com Arduino

**Quanto da capacidade de absorver calor da água se perde quando se troca a água pelo fluido 50/50 de água e etilenoglicol usado para resfriar baterias de carro elétrico?**

Para responder a essa pergunta, montamos um calorímetro elétrico de baixo custo (cerca de R$ 290). Um Arduino UNO mede a potência na resistência e as temperaturas, e um aplicativo em Python mostra o gráfico ao vivo e salva os dados. Com ele medimos o calor específico da água, de misturas de 50 % e 75 % de etilenoglicol e do etilenoglicol puro.

> **Resposta curta:** a mistura 50/50 conserva **(86 ± 3) %** da capacidade da água de absorver calor. Ela perde cerca de 14 % e, em troca, só congela por volta de −37 °C e só ferve por volta de 107 °C.

Trabalho interdisciplinar de **Física Experimental 2, Física Teórica 2 e Programação 1** do curso de Engenharia de Controle e Automação do **IFSP São José dos Campos** (2º semestre de 2026).

<p align="center">
  <a href="https://youtu.be/zOD5uRvTRxQ">
    <img src="https://img.youtube.com/vi/zOD5uRvTRxQ/maxresdefault.jpg" width="720" alt="Vídeo do projeto no YouTube">
  </a>
  <br>
  <b>▶ <a href="https://youtu.be/zOD5uRvTRxQ">Assista ao vídeo do projeto no YouTube</a></b>
</p>

---

## Sumário

- [A montagem](#a-montagem)
- [A física](#a-física)
- [Resultados](#resultados)
- [Lista de materiais e custo](#lista-de-materiais-e-custo)
- [Ligações](#ligações)
- [Segurança](#segurança)
- [Como reproduzir](#como-reproduzir)
- [Estrutura do repositório](#estrutura-do-repositório)
- [Equipe](#equipe)
- [Licença](#licença)
- [Referências](#referências)

---

## A montagem

<p align="center">
  <img src="docs/imagens/montagem.jpg" width="720" alt="Montagem completa com os componentes numerados">
</p>

O calorímetro é uma caixa de isopor com tampa. Dentro dela fica um pote de 1 L com o fluido e uma **resistência de chuveiro** alimentada por uma **fonte de 24 V em corrente contínua**, que dissipa cerca de 40 W. Um agitador feito com um **motor TT** e uma hélice impressa em 3D mantém o fluido misturado. Um sensor DS18B20 mede a temperatura do fluido e outro, fora da caixa, mede a temperatura da sala. O INA219 mede a tensão e a corrente na resistência.

<table>
  <tr>
    <td width="50%"><img src="docs/imagens/interior.jpg" alt="Interior do calorímetro visto de cima"></td>
    <td width="50%"><img src="docs/imagens/agitador.gif" alt="Agitador girando dentro do pote"><br><br><img src="docs/imagens/enchimento.jpg" alt="Enchimento do pote com o fluido"></td>
  </tr>
  <tr>
    <td align="center"><sub>Interior do calorímetro, sem a tampa</sub></td>
    <td align="center"><sub>Agitador em funcionamento e enchimento do pote</sub></td>
  </tr>
</table>

### O aplicativo

<p align="center">
  <img src="docs/imagens/app.png" width="800" alt="Tela do aplicativo">
</p>

O aplicativo ([app.py](app.py)) conversa com o Arduino pela porta serial. Ele mostra as leituras e o gráfico ao vivo, liga e desliga o aquecimento com um limite de tempo ou de temperatura e salva cada rodada em CSV. Também tem um **modo simulado** que funciona sem o Arduino, para quem quiser só testar o programa.

---

## A física

A resistência converte energia elétrica em calor (efeito Joule, **P = V·I**). Parte desse calor aquece o fluido e o pote, e parte escapa para o ar. O balanço de energia é:

$$
(m\,c + C)\,\frac{dT}{dt} = P - h\,(T - T_{amb})
$$

- **m** e **c**: massa e calor específico do fluido
- **C**: capacidade térmica do pote, da resistência, do sensor e da hélice
- **dT/dt**: taxa de aquecimento, obtida por ajuste linear de T × t
- **h**: coeficiente de perda de calor para o ar, h = (0,36 ± 0,07) W/K

O procedimento tem três passos:

1. **Calibração com água.** Com o c da água conhecido (4183 J/(kg·K)), a rodada de água dá a capacidade térmica do pote: **C = (84 ± 31) J/K**. Esse é o método do equivalente em água.
2. **Medição de cada fluido.** Para cada fluido, c = (y − C) ÷ m, em que y = P_útil ÷ (dT/dt) e P_útil = P − h·(T − T_amb).
3. **Escolha da faixa de temperatura.** Cada rodada começa alguns graus **abaixo** da temperatura da sala e termina alguns graus **acima**. Assim a perda de calor para o ar troca de sinal no meio da rodada e, em média, quase se cancela.

A incerteza da taxa de aquecimento não vem do erro do ajuste. Ela vem das taxas de 4 blocos do trecho analisado, porque a mistura do fluido faz a taxa oscilar e o erro do ajuste subestimaria a incerteza. Todas as equações e a propagação de incertezas estão no [relatório](docs/relatorio.pdf), nos Apêndices A e B.

---

## Resultados

<p align="center">
  <img src="graficos/curvas.png" width="800" alt="Temperatura em função do tempo em cada rodada, com o trecho usado destacado">
</p>

| Fluido (% de etilenoglicol em massa) | c medido (J/(kg·K)) | Referência | Diferença | % da capacidade da água | Vazão para 1 kW com ΔT = 5 K |
|---|---|---|---|---|---|
| Água (calibração) | 4183 (adotado) | 4183 | — | 100 % | 2,9 kg/min |
| 50 % | **3600 ± 132** | 3482 | +3,4 % (compatível) | **86 ± 3 %** | 3,3 kg/min |
| 75 % | **2949 ± 125** | 2990 | −1,4 % (compatível) | 71 ± 3 % | 4,1 kg/min |
| 100 % (etilenoglicol puro) | **2549 ± 137** | 2460 | +3,6 % (compatível) | 61 ± 3 % | 4,7 kg/min |

<p align="center">
  <img src="graficos/calor_especifico.png" width="620" alt="Calor específico em função da fração de etilenoglicol">
</p>

- **Os três fluidos são compatíveis com a referência** (Engineering ToolBox), a menos de uma incerteza.
- **O etilenoglicol puro tende a dar acima da referência.** No relatório fizemos 3 repetições com ele, e todas ficaram acima, com média de (2565 ± 88) J/(kg·K), 5,5 % acima. A causa provável é a mistura lenta desse fluido, que é viscoso, e talvez umidade no produto. Aqui publicamos uma dessas repetições.
- **A maior limitação é a homogeneização irregular do calor, não a resolução dos sensores.** É ela que torna incerta a taxa de aquecimento. Padronizar o volume de fluido, o trecho analisado e o número de repetições é o que mais melhoraria o resultado.

### Por que 50/50?

<p align="center">
  <img src="docs/imagens/compromisso_50_50.png" width="560" alt="Compromisso da mistura: ponto de congelamento, calor específico e viscosidade">
</p>

A mistura de 50 % custa cerca de **14 % da capacidade de absorver calor** e exige **16 % a mais de vazão** na bomba. Em troca, ela protege contra o congelamento até cerca de **−37 °C**, só ferve por volta de **107 °C** e protege o circuito contra a corrosão.

O etilenoglicol puro seria pior em quase tudo: perderia 39 % da capacidade, seria cerca de 18 vezes mais viscoso que a água e ainda congelaria a −12,8 °C. Acima de uns 60 % de glicol, a mistura passa a perder em todos os critérios. Por isso a indústria adota o 50/50 como meio-termo.

---

## Lista de materiais e custo

| Item | Custo aprox. |
|---|---|
| Arduino UNO + cabo USB | R$ 44,90 |
| Sensor de tensão e corrente INA219 (shunt de 0,1 Ω) | R$ 13,20 |
| 2× sensor de temperatura DS18B20 à prova d'água | R$ 37,80 |
| Módulo relé 5 V, conversor LM2596 e fusível de 4 A com porta-fusível | R$ 21,40 |
| Fonte chaveada 24 V / 4 A | R$ 77,90 |
| Resistência de chuveiro (≈ 13,8 Ω) | ≈ R$ 20,00 |
| Motor TT (agitador) + peças impressas em PETG | R$ 9,90 + R$ 0,10/g |
| Pote plástico de 1 L + caixa de isopor 27 × 17,5 × 16 cm | R$ 29,80 |
| Monoetilenoglicol, 1 L | R$ 22,90 |
| Jumpers + resistor de 4,7 kΩ | R$ 9,05 |
| **Total** | **≈ R$ 287** |

<sub>Preços de dezembro de 2026, sem frete. Também é preciso uma balança de cozinha com resolução de 1 g.</sub>

---

## Ligações

<p align="center">
  <img src="docs/imagens/esquema.png" width="800" alt="Esquema elétrico">
</p>

| Componente | Ligação no Arduino UNO |
|---|---|
| INA219 | VCC → 5V · GND → GND · SDA → **A4** · SCL → **A5** |
| 2× DS18B20 (mesmo barramento) | VDD → 5V · GND → GND · DQ → **D2**, com resistor de **4,7 kΩ entre D2 e 5V** |
| Módulo relé | VCC → 5V · GND → GND · IN → **D7** (o relé liga com o pino em LOW) |

**Caminho da potência:** + da fonte → fusível de 4 A → relé (COM → NA) → INA219 VIN+ → VIN− → resistência → − da fonte.

O LM2596, ajustado em 5 V, alimenta o motor do agitador. Ele é ligado **depois do fusível e antes do INA219**, para que o INA219 meça só a potência da resistência (≈ 1,7 A, 37 a 41 W).

O esquema completo no KiCad, a montagem passo a passo e as observações estão em [hardware/](hardware/README.md).

---

## Segurança

> [!WARNING]
> - **Nunca ligue a resistência de chuveiro na tomada.** O fio dela é nu e fica dentro do fluido. Use somente a fonte de **24 V em corrente contínua**, como neste projeto.
> - **Só ligue a resistência com ela totalmente submersa.** No ar, ela esquenta demais e pode queimar o pote ou derreter o isopor.
> - **Use o fusível de 4 A** logo na saída da fonte.
> - **O firmware desliga a resistência se o fluido passar de 70 °C** ou se o sensor do fluido falhar 3 vezes seguidas. Mesmo assim, não deixe o experimento sozinho.
> - **O etilenoglicol é tóxico se ingerido** e tem gosto adocicado. Use luvas, não use utensílios de cozinha e mantenha o produto longe de crianças e animais.

---

## Como reproduzir

### 1. Firmware do Arduino

Instale na Arduino IDE as bibliotecas **OneWire**, **DallasTemperature** e **Adafruit INA219** (pelo Gerenciador de Bibliotecas).

1. **Teste peça por peça:** grave [firmware/teste_componentes](firmware/teste_componentes/teste_componentes.ino) e abra o Monitor Serial em **115200 baud**. O menu tem 4 testes: sensores de temperatura, INA219, relé e resistência.
2. **Firmware do experimento:** grave [firmware/calorimetria_uno](firmware/calorimetria_uno/calorimetria_uno.ino). Ele envia uma linha CSV por leitura (`t_s,T_fluido,T_amb,V,I,rele`) e aceita os comandos `a` (liga), `d` (desliga) e `t40` (termostato em 40 °C).

> [!NOTE]
> O firmware lê os sensores **pela posição no barramento**: o índice 1 é o fluido e o índice 0 é o ambiente. Essa ordem depende do endereço de cada sensor. Antes de medir, rode o teste 1 e segure um dos sensores na mão. Se o "fluido" e o "ambiente" estiverem trocados, troque os índices 0 e 1 em `calorimetria_uno.ino`.

### 2. Aplicativo

Precisa do Python 3.10 ou mais novo.

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate

pip install -r requirements.txt
python app.py
```

Para testar sem Arduino, escolha **"Simulado (sem Arduino)"** na lista de portas. As rodadas salvas vão para a pasta `dados/`. As rodadas simuladas recebem o prefixo `simulado_` no nome.

O resultado que o app mostra ao fim da rodada é uma **estimativa rápida**. Ele usa só os pontos a até ±3 °C da temperatura ambiente e não corrige a perda de calor. Para ver o calor específico, preencha a massa do fluido e o **C do pote**: use 84 J/K se o seu pote for igual ao nosso, ou calibre o seu com uma rodada de água. Os números finais vêm do script de análise.

### 3. Análise dos dados

```bash
python analise.py
```

O script calcula o calor específico de cada fluido a partir dos CSVs em [dados/](dados/), com o mesmo método do relatório. Ele escreve os resultados no terminal e salva os gráficos em `graficos/`. Para analisar novas rodadas, edite as listas `AGUA` e `FLUIDOS` no início do arquivo: nome do arquivo, massa e trecho estável em segundos.

---

## Estrutura do repositório

```
├── app.py                  aplicativo (tkinter): serial, gráfico ao vivo, CSV
├── analise.py              análise final, reproduz o relatório
├── modulos/
│   ├── calculos.py         estimativa rápida usada no app
│   └── simulador.py        Arduino simulado, para testar sem hardware
├── firmware/
│   ├── calorimetria_uno/   firmware do experimento
│   └── teste_componentes/  firmware para testar cada peça separadamente
├── hardware/
│   ├── kicad/              esquema elétrico (KiCad + PDF)
│   └── 3d/                 peças impressas em 3D (em breve)
├── dados/
│   ├── 01 a 04 *.csv       uma rodada de cada fluido (água, 50 %, 75 %, 100 %)
│   └── indice_arquivos.csv massas, trechos e resultado de cada rodada
├── docs/
│   ├── relatorio.pdf       relatório completo (34 páginas)
│   ├── apresentacao.pdf    slides da apresentação
│   └── imagens/            fotos e figuras deste README
└── graficos/               gráficos gerados pelo analise.py
```

---

## Equipe

- Gabriel Assis Ribeiro Lima
- Giovani de Santi Alves
- Heitor Victorino de Souza
- Lucas de Sousa Araujo
- Pedro Henrique de Azevedo Landim

**Orientação:** Profa. Dra. Kenya Aparecida Alves (Física Experimental 2) e Profa. Amita (Programação 1), com a disciplina de Física Teórica 2.
**Instituição:** Instituto Federal de São Paulo, campus São José dos Campos, Engenharia de Controle e Automação.

---

## Licença

- **Código e firmware:** [MIT](LICENSE).
- **Relatório, apresentação, dados, fotos e figuras:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.pt_BR). Pode usar, adaptar e compartilhar, desde que cite os autores.

Se este projeto te ajudou, deixe uma ⭐ e conte para a gente o que você montou.

---

## Referências

- ENGINEERING TOOLBOX. *Ethylene glycol heat-transfer fluid properties*, 2003. https://www.engineeringtoolbox.com/ethylene-glycol-d_146.html
- YANG, C. et al. Excess molar volumes, viscosities, and heat capacities for the mixtures of ethylene glycol + water from 273.15 K to 353.15 K. *J. Chem. Eng. Data*, v. 48, n. 4, p. 836-840, 2003.
- HALLIDAY, D.; RESNICK, R.; WALKER, J. *Fundamentos de física*, v. 2. 10. ed. LTC, 2016.
- INMETRO. *Guia para a expressão de incerteza de medição (GUM 2008)*, 2012.
- TEXAS INSTRUMENTS. *INA219 datasheet*, 2015. · MAXIM INTEGRATED. *DS18B20 datasheet*, 2019.
- ATSDR. *Toxicological profile for ethylene glycol*, 2010.

A lista completa está no [relatório](docs/relatorio.pdf).
