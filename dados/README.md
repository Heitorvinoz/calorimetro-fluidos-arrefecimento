# Dados do experimento

Uma rodada de cada fluido. Os CSVs estão exatamente como saíram do aplicativo; só o nome dos arquivos mudou.

**Formato:** separador `;` e vírgula decimal (abre direto no Excel em português).

| Coluna | Significado | Unidade |
|---|---|---|
| `t_s` | tempo desde o início da gravação | s |
| `T_fluido_C` | temperatura do fluido | °C |
| `T_amb_C` | temperatura do ar da sala, fora da caixa | °C |
| `V_V` | tensão na resistência | V |
| `I_A` | corrente na resistência | A |
| `P_W` | potência, P = V·I | W |
| `rele` | 1 = resistência ligada, 0 = desligada | — |

Para ler em Python:

```python
import pandas as pd
tabela = pd.read_csv("dados/01_agua_354g.csv", sep=";", decimal=",")
```

## Rodadas

| Arquivo | Fluido | Massa | Trecho usado | c (J/(kg·K)) |
|---|---|---|---|---|
| 01_agua_354g | água | 354 g | 148 a 379 s | calibração: C do pote = 84 ± 31 J/K |
| 02_glicol50_286g | 50 % (144 g de glicol + 142 g de água) | 286 g | 436 a 767 s | 3600 ± 132 |
| 03_glicol75_297g | 75 % (223 g de glicol + 74 g de água) | 297 g | 230 a 474 s | 2949 ± 125 |
| 04_glicol100_488g | etilenoglicol puro | 488 g | 417 a 656 s | 2549 ± 137 |

O trecho usado é a parte da rodada com taxa de aquecimento estável e com o relé ligado. Os resultados podem ser refeitos com `python analise.py`. Massas, datas e observações de cada rodada estão em [indice_arquivos.csv](indice_arquivos.csv).

A mistura de 75 % foi anotada como "70/30" durante a coleta, mas tem **75,1 % de glicol em massa** (223 ÷ 297).
