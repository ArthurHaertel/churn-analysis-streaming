"""Escreve os resultados em JSON e CSV e atualiza os blocos numéricos do README."""
import json
import re

from . import config as c


def pct(v, casas=0):
    return f"{100 * v:.{casas}f}%".replace(".", ",")


def num(v, casas=0):
    return f"{v:,.{casas}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def quadro(pergunta, resposta, recomendacao):
    """Resumo do topo do README, em três colunas."""
    colunas = {"Pergunta": (22, pergunta), "Resposta": (39, resposta), "Recomendação": (39, recomendacao)}
    titulos = "\n".join(f'<th align="left" width="{largura}%">{nome}</th>' for nome, (largura, _) in colunas.items())
    textos = "\n".join(f"<td>{texto}</td>" for _, texto in colunas.values())
    return f'<table>\n<tr>\n{titulos}\n</tr>\n<tr valign="top">\n{textos}\n</tr>\n</table>'


def blocos(r):
    ret, camp, melhor = r["retencao"], r["campanha"], r["modelos"][r["melhor_modelo"]]
    regra = r["modelos"][r["melhor_regra"]]
    resumo = quadro(
        "Quais usuários de um streaming tendem a sumir nas próximas duas semanas, e quem vale a pena tentar reter?",
        f"""Frequência é o sinal mais visível. De quem usou o serviço em um só dia da semana, {pct(ret['1 dia'])} voltaram na semana seguinte; de quem usou em quatro dias ou mais, {pct(ret['4 a 7 dias'])}. O modelo separa bem os extremos: sumiram {pct(r['churn_faixa_1'])} dos usuários na faixa de maior risco e {pct(r['churn_faixa_10'])} na de menor.""",
        f"""Contatar só quem tem risco acima de {pct(camp['risco_minimo'])}, começando por um piloto com grupo de controle. Com as premissas adotadas, isso rende R$ {num(camp['retorno_alvo'])}, contra R$ {num(camp['retorno_todos'])} ao contatar todos.""")
    achados = f"""| Achado | Número | Onde é calculado |
|---|---|---|
| Churn em 14 dias no período de teste | {pct(r['churn_teste'], 1)} de {num(r['usuarios_teste'])} usuários | [`sql/04_atributos.sql`](sql/04_atributos.sql) |
| Retorno na semana seguinte: 1 dia de uso / 4 a 7 dias | {pct(ret['1 dia'])} / {pct(ret['4 a 7 dias'])} | [`sql/03_retencao.sql`](sql/03_retencao.sql) |
| AUC do melhor modelo ({r['melhor_modelo'].lower()}) | {num(melhor['auc'], 3)} | [`src/churn/modelo.py`](src/churn/modelo.py) |
| AUC da melhor regra simples | {num(regra['auc'], 3)} | [`src/churn/modelo.py`](src/churn/modelo.py) |
| Churn entre os 20% de maior risco | {pct(melhor['precisao_top20'])} | [`src/churn/modelo.py`](src/churn/modelo.py) |
| Retorno simulado: contatar o alvo / contatar todos | R$ {num(camp['retorno_alvo'])} / R$ {num(camp['retorno_todos'])} | [`src/churn/campanha.py`](src/churn/campanha.py) |
| Marcados como churn que voltaram nos 14 dias seguintes | {pct(r['voltaram_depois'])} | [`sql/05_retorno_tardio.sql`](sql/05_retorno_tardio.sql) |"""
    linhas = ["| Método | AUC | Precisão média | Churn no top 20% | Brier |", "|---|---|---|---|---|"]
    for nome, m in r["modelos"].items():
        brier = "não se aplica" if m["brier"] is None else num(m["brier"], 3)
        linhas.append(f"| {nome} | {num(m['auc'], 3)} | {num(m['precisao_media'], 3)} | {pct(m['precisao_top20'], 1)} | {brier} |")
    baixo, alto = r["ic_auc_modelo_menos_regra"]
    linhas.append(f"\nO melhor modelo supera a melhor regra em {num(melhor['auc'] - regra['auc'], 3)} de AUC (intervalo de 95%: {num(baixo, 3)} a {num(alto, 3)}). "
                  f"No topo da lista, o ganho é menor: {pct(melhor['precisao_top20'], 1)} contra {pct(regra['precisao_top20'], 1)} de churn entre os 20% de maior risco.")
    return {"resumo": resumo, "achados": achados, "modelos": "\n".join(linhas)}


def atualizar_readme(r, caminho=None):
    caminho = caminho or c.RAIZ / "README.md"
    texto = caminho.read_text(encoding="utf-8")
    for nome, conteudo in blocos(r).items():
        padrao = rf"(<!-- inicio:{nome} -->\n).*?(<!-- fim:{nome} -->)"
        texto, trocas = re.subn(padrao, lambda m: m[1] + conteudo + "\n" + m[2], texto, flags=re.S)
        if trocas != 1:
            raise RuntimeError(f"O README deve ter um bloco '{nome}'.")
    caminho.write_text(texto, encoding="utf-8")


def arredondar(v):
    """Seis casas: evita diferenças de ponto flutuante entre execuções."""
    if isinstance(v, dict):
        return {k: arredondar(x) for k, x in v.items()}
    if isinstance(v, list):
        return [arredondar(x) for x in v]
    return round(v, 6) if isinstance(v, float) else v


def salvar(r, **tabelas):
    c.RESULTADOS.mkdir(exist_ok=True)
    (c.RESULTADOS / "metricas.json").write_text(json.dumps(arredondar(r), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for nome, df in tabelas.items():
        df.to_csv(c.RESULTADOS / f"{nome}.csv", index=False, float_format="%.6f")
