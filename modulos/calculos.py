import numpy as np

JANELA_C = 3.0     # usa só os pontos com |T_fluido - T_amb| <= JANELA_C
MINIMO_PONTOS = 5


def calcular_rodada(t, t_fluido, t_amb, potencia, rele):
    """Calcula P média, dT/dt e y = P/(dT/dt) de uma rodada, com incertezas.

    Usa só os pontos com o relé ligado e perto da temperatura ambiente.
    Devolve um dicionário, ou None se ainda não der para calcular.
    """
    t = np.array(t, dtype=float)
    t_fluido = np.array(t_fluido, dtype=float)
    t_amb = np.array(t_amb, dtype=float)
    potencia = np.array(potencia, dtype=float)
    rele = np.array(rele)

    usar = (rele == 1) & (abs(t_fluido - t_amb) <= JANELA_C)
    n = int(usar.sum())
    if n < MINIMO_PONTOS:
        return None

    # dT/dt: inclinação da reta T x t
    coeficientes, covariancia = np.polyfit(t[usar], t_fluido[usar], 1, cov=True)
    dTdt = coeficientes[0]
    inc_dTdt = np.sqrt(covariancia[0, 0])
    if dTdt <= 0:
        return None

    p_media = potencia[usar].mean()
    inc_p = potencia[usar].std(ddof=1) / np.sqrt(n)

    y = p_media / dTdt
    inc_y = y * np.sqrt((inc_p / p_media) ** 2 + (inc_dTdt / dTdt) ** 2)

    return {"n": n, "P": p_media, "inc_P": inc_p,
            "dTdt": dTdt, "inc_dTdt": inc_dTdt, "y": y, "inc_y": inc_y}
