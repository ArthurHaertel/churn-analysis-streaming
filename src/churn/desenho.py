"""Peças visuais dos gráficos: tela, cartões, barras e intervalos.

Tudo é posicionado em pixels, com a origem no canto superior esquerdo, como em um painel.
O visual repete o do painel de crédito em Power BI do portfólio.
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import FancyBboxPatch, PathPatch, Rectangle
from matplotlib.path import Path

from . import config as c

LARGURA, MARGEM, VAO, TOPO = 1320, 28, 20, 100
MARINHO, FUNDO, TEXTO, APOIO = "#14213d", "#eff2f7", "#1b2436", "#5c667a"
GRADE, BORDA, TRILHO = "#e3e8f0", "#dde3ec", "#f1f4f8"
AMBAR, AMBAR_CLARO, AZUL_CLARO = "#f2a600", "#fff4df", "#e6f0fd"
AZUL, LARANJA, VERDE, ROXO, CINZA = "#257de0", "#f47230", "#00a382", "#7a4fb5", "#9aa4b5"
Y0 = TOPO + 22  # onde começa o primeiro cartão

NORMAL, MEDIO, FORTE = (FontProperties(fname=c.FONTES / f"Inter-{p}.otf") for p in ("Regular", "SemiBold", "Bold"))


def num(v, casas=0, sinal=False):
    texto = f"{v:+,.{casas}f}" if sinal else f"{v:,.{casas}f}"
    return texto.replace(",", "_").replace(".", ",").replace("_", ".").replace("-", "−")


def colunas(n):
    """Posição e largura de n cartões lado a lado."""
    w = (LARGURA - 2 * MARGEM - VAO * (n - 1)) / n
    return [(MARGEM + i * (w + VAO), w) for i in range(n)]


class Tela:
    def __init__(self, altura, titulo, subtitulo):
        self.ordem = 1
        self.fig = plt.figure(figsize=(LARGURA / 100, altura / 100), dpi=150)
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set(xlim=(0, LARGURA), ylim=(altura, 0))
        self.ax.axis("off")
        self.caixa(0, 0, LARGURA, altura, FUNDO, raio=14)
        self.caixa(0, 0, LARGURA, TOPO, MARINHO, raio=14)
        self.retangulo(0, TOPO - 16, LARGURA, 16, MARINHO)
        self.texto(MARGEM, 42, titulo, 27, FORTE, "white")
        self.texto(MARGEM, 75, subtitulo, 15.5, cor="#c3cde0")

    def camada(self):
        """O que é desenhado depois fica por cima, seja linha, forma ou texto."""
        self.ordem += 0.001
        return self.ordem

    def caixa(self, x, y, w, h, cor, raio=10, borda="none", **k):
        self.ax.add_patch(FancyBboxPatch((x + raio, y + raio), w - 2 * raio, h - 2 * raio, lw=1, fc=cor, ec=borda,
                                         boxstyle=f"round,pad={raio},rounding_size={raio}", snap=False, zorder=self.camada(), **k))

    def retangulo(self, x, y, w, h, cor, **k):
        self.ax.add_patch(Rectangle((x, y), w, h, fc=cor, ec="none", snap=False, zorder=self.camada(), **k))

    def texto(self, x, y, s, tamanho=15, fonte=NORMAL, cor=TEXTO, ha="left", **k):
        # O tamanho também é em pixels: a figura tem 100 pixels por polegada, e a polegada, 72 pontos.
        self.ax.text(x, y, s, fontproperties=fonte, fontsize=tamanho * 0.72, color=cor, ha=ha, va="center", zorder=self.camada(), **k)

    def cartao(self, x, y, w, h, titulo=None, subtitulo=None, faixa=None, fundo="white"):
        for d in (4, 2):
            self.caixa(x - d / 2, y + d / 2, w + d, h + d / 2, "#14213d", alpha=0.03)
        self.caixa(x, y, w, h, fundo, borda=BORDA if fundo == "white" else "none")
        recuo = 22
        if faixa:
            self.caixa(x + 14, y + 16, 5, h - 32, faixa, raio=2.5)
            recuo = 34
        if titulo:
            self.texto(x + recuo, y + 30, titulo, 17, MEDIO)
        if subtitulo:
            self.texto(x + recuo, y + 55, subtitulo, 14, cor=APOIO)
        return x + recuo

    def indicador(self, x, y, w, rotulo, valor, apoio, cor):
        x = self.cartao(x, y, w, 132, faixa=cor)
        self.texto(x, y + 28, rotulo, 15.5, MEDIO)
        self.texto(x, y + 68, valor, 34, FORTE)
        self.texto(x, y + 106, apoio, 13.5, cor=APOIO)

    def aviso(self, x, y, w, titulo, texto, cor=AZUL, fundo=AZUL_CLARO):
        self.cartao(x, y, w, 86, titulo, texto, faixa=cor, fundo=fundo)

    def forma(self, x, y, w, h, cor, lado):
        """Retângulo com a ponta arredondada só no lado indicado: direita, cima ou baixo."""
        r = min(5, w / 2, h / 2)
        # Cantos em ordem: superior esquerdo, superior direito, inferior direito, inferior esquerdo.
        redondos = {"direita": (0, 1, 1, 0), "cima": (1, 1, 0, 0), "baixo": (0, 0, 1, 1)}[lado]
        cantos = [(x, y, 0, 1, 1, 0), (x + w, y, -1, 0, 0, 1), (x + w, y + h, 0, -1, -1, 0), (x, y + h, 1, 0, 0, -1)]
        pontos, codigos = [], []
        for (px, py, ax, ay, bx, by), redondo in zip(cantos, redondos):
            k = r if redondo else 0
            pontos += [(px + ax * k, py + ay * k), (px, py), (px + bx * k, py + by * k)]
            codigos += [Path.LINETO, Path.CURVE3, Path.CURVE3]
        codigos[0] = Path.MOVETO
        self.ax.add_patch(PathPatch(Path(pontos + [pontos[0]], codigos + [Path.CLOSEPOLY]), fc=cor, ec="none",
                                    snap=False, zorder=self.camada()))

    def barra(self, x, y, comprimento, total, cor, h=30):
        """Barra horizontal sobre um trilho claro. `y` é o centro."""
        self.forma(x, y - h / 2, total, h, TRILHO, "direita")
        self.forma(x, y - h / 2, comprimento, h, cor, "direita")

    def barras(self, x0, x1, y, passo, linhas, formato, h=30, maximo=None):
        """Barras com nome à esquerda e valor à direita. Cada linha é (nome, valor, cor)."""
        maximo = maximo or max(v for _, v, _ in linhas)
        for i, (nome, v, cor) in enumerate(linhas):
            yy = y + i * passo
            self.texto(x0 - 12, yy, nome, 14.5, ha="right")
            self.barra(x0, yy, (x1 - x0) * v / maximo, x1 - x0, cor, h)
            self.texto(x1 + 12, yy, formato(v), 15, FORTE)

    def coluna(self, x, base, topo, w, cor):
        """Coluna vertical; `topo` abaixo da base desenha um valor negativo."""
        self.forma(x - w / 2, min(base, topo), w, abs(base - topo), cor, "cima" if topo <= base else "baixo")

    def linha(self, x, y, cor, lw=2.6, **k):
        self.ax.plot(x, y, color=cor, lw=lw, solid_capstyle="round", solid_joinstyle="round", zorder=self.camada(), **k)

    def ponto(self, x, y, cor, rotulo=None, dx=0, dy=-18, ha="center", ms=10):
        self.ax.plot(x, y, "o", ms=ms, color=cor, mec="white", mew=2, zorder=self.camada())
        if rotulo:
            self.texto(x + dx, y + dy, rotulo, 15, FORTE, ha=ha)

    def eixo_y(self, x0, x1, y0, y1, minimo, maximo, marcas, formato=num):
        """Desenha a grade horizontal e devolve a função que converte valor em pixel."""
        def escala(v):
            return y1 - (v - minimo) / (maximo - minimo) * (y1 - y0)
        for m in marcas:
            zero = m == 0
            self.linha([x0, x1], [escala(m)] * 2, "#8a94a6" if zero else GRADE, 1.3 if zero else 1)
            self.texto(x0 - 10, escala(m), formato(m), 13, cor=APOIO, ha="right")
        return escala

    def eixo(self, x0, x1, y0, y1, minimo, maximo, marcas, formato=num):
        """Desenha a grade vertical e devolve a função que converte valor em pixel."""
        def escala(v):
            return x0 + (v - minimo) / (maximo - minimo) * (x1 - x0)
        for m in marcas:
            self.ax.plot([escala(m)] * 2, [y0, y1], color="#8a94a6" if m == 0 else GRADE, lw=1.3 if m == 0 else 1, zorder=self.camada())
            self.texto(escala(m), y1 + 18, formato(m), 13, cor=APOIO, ha="center")
        return escala

    def intervalo(self, escala, y, linha, cor, fator=1):
        a, b, v = (escala(linha[k] * fator) for k in ("ic_inf", "ic_sup", "diferenca"))
        self.caixa(a, y - 5, b - a, 10, cor, raio=5, alpha=0.28)
        self.ax.plot(v, y, "o", ms=11, color=cor, mec="white", mew=2, zorder=self.camada())

    def legenda(self, x, y, itens):
        for rotulo, cor in itens:
            self.ax.plot(x + 6, y, "o", ms=8, color=cor, mec="none", zorder=self.camada())
            self.texto(x + 19, y, rotulo, 14, cor=APOIO)
            x += 40 + 7.6 * len(rotulo)

    def salvar(self, nome):
        c.DOCS.mkdir(exist_ok=True)
        self.fig.savefig(c.DOCS / nome, transparent=True, metadata={"Software": None})
        plt.close(self.fig)


def grafico(titulo, subtitulo, cartao, apoio, altura=520):
    """Tela com um único cartão. Devolve a tela e a área livre para o desenho: x0, x1, y0, y1."""
    t = Tela(altura, titulo, subtitulo)
    (x, w), = colunas(1)
    t.cartao(x, Y0, w, altura - Y0 - MARGEM, cartao, apoio)
    return t, x + 84, x + w - 34, Y0 + 90, altura - MARGEM - 68
