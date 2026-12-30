"""Gráficos do README."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

from . import config as c

AZUL, LARANJA, VERDE = "#257de0", "#f47230", "#00b894"
TEXTO, APOIO, GRADE = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11, "text.color": TEXTO, "axes.edgecolor": GRADE,
    "axes.labelcolor": APOIO, "xtick.color": APOIO, "ytick.color": APOIO, "axes.spines.top": False,
    "axes.spines.right": False, "axes.spines.left": False, "axes.grid": True, "axes.grid.axis": "y",
    "grid.color": GRADE, "axes.axisbelow": True, "ytick.major.size": 0, "xtick.major.size": 0,
})


def _figura(titulo, subtitulo):
    fig, ax = plt.subplots(figsize=(9, 4.8), dpi=150)
    fig.subplots_adjust(top=0.80, bottom=0.13, left=0.09, right=0.86)
    fig.text(0.03, 0.94, titulo, fontsize=14, fontweight="bold")
    fig.text(0.03, 0.88, subtitulo, fontsize=10.5, color=APOIO)
    return fig, ax


def _salvar(fig, nome):
    c.DOCS.mkdir(exist_ok=True)
    fig.savefig(c.DOCS / nome, facecolor="white", metadata={"Software": None})
    plt.close(fig)


def retencao(df):
    fig, ax = _figura("Quem usa pouco some logo na primeira semana",
                      "Usuários ainda ativos em cada semana, por dias de uso na semana inicial")
    for grupo, cor in zip(["4 a 7 dias", "2 a 3 dias", "1 dia"], [AZUL, LARANJA, VERDE]):
        g = df[df["grupo"] == grupo]
        ax.plot(g["semana"], g["retencao"], color=cor, lw=2, marker="o", ms=7, mec="white", mew=1.5)
        fim = g.iloc[-1]
        ax.annotate(f"{grupo}: {fim['retencao']:.0%}", (fim["semana"], fim["retencao"]),
                    xytext=(10, 0), textcoords="offset points", va="center")
    ax.set(xlabel="Semanas depois", ylim=(0, 1.03), xticks=sorted(df["semana"].unique()))
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    _salvar(fig, "capa.png")


def auditoria(df):
    fig, ax = _figura("A taxa de abandono dá saltos nos dias 131 e 154",
                      f"Quem voltou após mais de 7 dias fora e depois sumiu por mais de {c.HORIZONTE} dias")
    ax.plot(df["dia"], df["nao_voltou"], color=AZUL, lw=2)
    for dia in c.QUEBRAS:
        ax.axvline(dia - 0.5, color=APOIO, lw=1, ls=(0, (4, 3)))
        ax.text(dia + 0.3, 0.57, f"dia {dia}", color=APOIO, fontsize=10)
    ax.set(xlabel="Dia da visita (numeração da base)", ylim=(0, 0.6), xlim=(df["dia"].min(), df["dia"].max()))
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    _salvar(fig, "auditoria.png")


def faixas(df):
    fig, ax = _figura("O risco previsto acompanha o churn que aconteceu",
                      "Teste no período seguinte ao treino; cada faixa tem 10% dos usuários")
    ax.bar(df["faixa"], df["churn_observado"], width=0.7, color=AZUL, label="Churn observado")
    ax.plot(df["faixa"], df["risco_previsto"], ls="none", marker="o", ms=9, color=LARANJA,
            mec="white", mew=1.5, label="Risco previsto")
    ax.set(xlabel="Faixa de risco (1 = maior)", xticks=df["faixa"], ylim=(0, 0.7))
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    ax.legend(frameon=False, loc="upper right")
    _salvar(fig, "faixas_de_risco.png")


def campanha(df):
    fig, ax = _figura("Com as premissas adotadas, contatar as faixas de baixo risco dá prejuízo",
                      "Retorno líquido simulado, em R$ por mil usuários contatados")
    cores = [AZUL if v >= 0 else LARANJA for v in df["retorno_por_mil"]]
    ax.bar(df["faixa"], df["retorno_por_mil"], width=0.7, color=cores)
    ax.axhline(0, color=APOIO, lw=1)
    for x, v in zip(df["faixa"], df["retorno_por_mil"]):
        ax.annotate(f"{v:,.0f}".replace(",", "."), (x, v), xytext=(0, 5 if v >= 0 else -5),
                    textcoords="offset points", ha="center", va="bottom" if v >= 0 else "top", fontsize=9.5)
    ax.set(xlabel="Faixa de risco (1 = maior)", xticks=df["faixa"])
    ax.margins(y=0.12)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:,.0f}".replace(",", "."))
    _salvar(fig, "retorno_campanha.png")
