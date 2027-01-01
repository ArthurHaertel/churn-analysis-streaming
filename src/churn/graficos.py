"""Gráficos do README."""
from . import config as c
from .desenho import (AMBAR, AMBAR_CLARO, APOIO, AZUL, FORTE, LARANJA, MEDIO, ROXO, VAO, VERDE, Y0, Tela,
                      colunas, grafico, num)

GRUPOS = {"4 a 7 dias": AZUL, "2 a 3 dias": ROXO, "1 dia": LARANJA}


def pct(v, casas=0):
    return num(100 * v, casas) + "%"


def capa(retencao, r):
    altura = 690
    t = Tela(altura, "Quem usa pouco some logo na primeira semana",
             f"Streaming de vídeo: {num(r['usuarios_teste'])} usuários no período de teste. Churn é passar {c.HORIZONTE} dias sem abrir o aplicativo")
    camp, ret = r["campanha"], r["retencao"]
    for (x, w), dados in zip(colunas(4), [
            ("Churn em 14 dias", pct(r["churn_teste"], 1), "dos usuários ativos", ROXO),
            ("Voltaram: 1 dia de uso", pct(ret["1 dia"]), "na semana seguinte", LARANJA),
            ("Voltaram: 4 a 7 dias de uso", pct(ret["4 a 7 dias"]), "na semana seguinte", AZUL),
            ("Churn no maior risco", pct(r["churn_faixa_1"]), f"contra {pct(r['churn_faixa_10'])} na faixa de menor risco", VERDE)]):
        t.indicador(x, Y0, w, *dados)

    y, h = Y0 + 132 + VAO, 282
    (x1, w), (x2, _) = colunas(2)
    t.cartao(x1, y, w, h, "Usuários ainda ativos em cada semana", "Por dias de uso na semana inicial")
    e = t.eixo_y(x1 + 70, x1 + w - 150, y + 84, y + h - 46, 0, 1, [0, 0.25, 0.5, 0.75, 1], pct)
    semanas = sorted(retencao["semana"].unique())
    passo = (w - 220) / (len(semanas) - 1)
    for s in semanas:
        t.texto(x1 + 70 + passo * s, y + h - 26, "Início" if s == 0 else f"Sem. {s}", 13, cor=APOIO, ha="center")
    for grupo, cor in GRUPOS.items():
        g = retencao[retencao["grupo"] == grupo]
        xs, ys = [x1 + 70 + passo * s for s in g["semana"]], [e(v) for v in g["retencao"]]
        t.linha(xs, ys, cor)
        for px, py in zip(xs, ys):
            t.ponto(px, py, cor, ms=8)
        t.texto(xs[-1] + 14, ys[-1], f"{grupo}: {pct(g['retencao'].iloc[-1])}", 14, MEDIO)

    t.cartao(x2, y, w, h, "Retorno simulado da campanha, em R$", "Contatar só quem tem risco alto rende mais que falar com todos")
    t.barras(x2 + 190, x2 + w - 90, y + 128, 76, [
        (f"Risco acima de {pct(camp['risco_minimo'])}", camp["retorno_alvo"], AZUL),
        ("Todos os usuários", camp["retorno_todos"], "#9aa4b5")], num, h=38)
    t.texto(x2 + 22, y + h - 30, f"A campanha alcançaria {pct(camp['parcela_contatada'])} dos usuários", 14, cor=APOIO)

    y += h + VAO
    t.aviso(x1, y, w, f"Decisão: contatar só quem tem risco acima de {pct(camp['risco_minimo'])}",
            "Abaixo disso, o contato custa mais do que o valor que segura")
    t.aviso(x2, y, w, "Cuidado: custo, valor e sucesso são premissas", "Um piloto com grupo de controle precisa confirmar antes de escalar",
            AMBAR, AMBAR_CLARO)
    t.salvar("capa.png")


def _eixo_das_faixas(t, x0, x1, y, df):
    passo = (x1 - x0) / len(df)
    xs = [x0 + passo * (i + 0.5) for i in range(len(df))]
    for x, faixa in zip(xs, df["faixa"]):
        t.texto(x, y + 20, str(faixa), 14, cor=APOIO, ha="center")
    t.texto((x0 + x1) / 2, y + 46, "Faixa de risco (1 = maior)", 14, cor=APOIO, ha="center")
    return xs, passo


def faixas(df):
    t, x0, x1, y0, y1 = grafico("O risco previsto acompanha o churn que aconteceu", "Teste no período seguinte ao treino",
                                 "Churn em cada faixa de risco", "Cada faixa tem 10% dos usuários")
    t.legenda(x1 - 300, Y0 + 30, [("Churn observado", AZUL), ("Risco previsto", LARANJA)])
    e = t.eixo_y(x0, x1, y0, y1, 0, 0.65, [0, 0.2, 0.4, 0.6], pct)
    xs, passo = _eixo_das_faixas(t, x0, x1, y1, df)
    for x, obs, prev in zip(xs, df["churn_observado"], df["risco_previsto"]):
        t.coluna(x, e(0), e(obs), passo * 0.56, AZUL)
        t.texto(x, min(e(obs), e(prev) - 8) - 16, pct(obs), 14.5, FORTE, ha="center")
        t.ponto(x, e(prev), LARANJA)
    t.salvar("faixas_de_risco.png")


def campanha(df):
    t, x0, x1, y0, y1 = grafico("Contatar as faixas de baixo risco dá prejuízo", "Simulação com as premissas de custo, valor e sucesso adotadas",
                                 "Retorno líquido, em R$ por mil usuários contatados", "Valores negativos: o contato custa mais do que segura")
    e = t.eixo_y(x0, x1, y0, y1, -1250, 1450, [-1000, -500, 0, 500, 1000])
    xs, passo = _eixo_das_faixas(t, x0, x1, y1, df)
    for x, v in zip(xs, df["retorno_por_mil"]):
        t.coluna(x, e(0), e(v), passo * 0.56, AZUL if v >= 0 else LARANJA)
        t.texto(x, e(v) + (-15 if v >= 0 else 15), num(v), 14.5, FORTE, ha="center")
    t.salvar("retorno_campanha.png")


def auditoria(df):
    t, x0, x1, y0, y1 = grafico(f"A taxa de abandono dá saltos nos dias {c.QUEBRAS[0]} e {c.QUEBRAS[1]}",
                                 "Sinal de regra de seleção da amostra, não de mudança no comportamento",
                                 f"Quem voltou após mais de 7 dias fora e depois sumiu por mais de {c.HORIZONTE} dias", "Em % das visitas de retorno de cada dia")
    primeiro, ultimo = df["dia"].min(), df["dia"].max()

    def px(dia):
        return x0 + (dia - primeiro) / (ultimo - primeiro) * (x1 - x0)

    e = t.eixo_y(x0, x1, y0, y1, 0, 0.6, [0, 0.2, 0.4, 0.6], pct)
    for dia in c.QUEBRAS:
        t.linha([px(dia - 0.5)] * 2, [y0, y1], AMBAR, 2)
        t.texto(px(dia - 0.5) + 10, y0 + 14, f"Dia {dia}", 14, MEDIO, APOIO)
    t.linha([px(d) for d in df["dia"]], [e(v) for v in df["nao_voltou"]], AZUL)
    for dia in range(-(-primeiro // 10) * 10, ultimo + 1, 10):
        t.texto(px(dia), y1 + 20, str(dia), 14, cor=APOIO, ha="center")
    t.texto((x0 + x1) / 2, y1 + 46, "Dia da visita (numeração da base)", 14, cor=APOIO, ha="center")
    t.salvar("auditoria.png")
