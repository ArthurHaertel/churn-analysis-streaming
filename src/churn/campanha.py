"""Simula o retorno de uma campanha de retenção a partir de premissas declaradas."""
import numpy as np
import pandas as pd

from . import config as c


def risco_minimo(custo=c.CUSTO_CONTATO, valor=c.VALOR_RETIDO, sucesso=c.TAXA_SUCESSO):
    """Probabilidade de churn a partir da qual o contato se paga."""
    return custo / (valor * sucesso)


def retorno(y, contatados, custo=c.CUSTO_CONTATO, valor=c.VALOR_RETIDO, sucesso=c.TAXA_SUCESSO):
    """Ganho menos custo, usando o churn que de fato ocorreu no teste."""
    return float(y[contatados].sum() * sucesso * valor - contatados.sum() * custo)


def por_faixa(y, prob, faixas=10):
    """Faixa 1 = maior risco."""
    ordem = np.argsort(-prob, kind="stable")
    linhas = []
    for i, idx in enumerate(np.array_split(ordem, faixas), 1):
        marcados = np.zeros(len(y), bool)
        marcados[idx] = True
        linhas.append({
            "faixa": i, "usuarios": len(idx), "risco_previsto": prob[idx].mean(),
            "churn_observado": y[idx].mean(), "retorno_por_mil": retorno(y, marcados) / len(idx) * 1000,
        })
    return pd.DataFrame(linhas)


def sensibilidade(y, prob, sucessos=(0.03, 0.05, 0.10, 0.15), valores=(20, 40, 80)):
    linhas = []
    for s in sucessos:
        for v in valores:
            alvo = prob >= risco_minimo(valor=v, sucesso=s)
            linhas.append({
                "taxa_sucesso": s, "valor_retido": v, "risco_minimo": risco_minimo(valor=v, sucesso=s),
                "contatados": alvo.mean(), "retorno": retorno(y, alvo, valor=v, sucesso=s),
                "retorno_contatar_todos": retorno(y, np.ones(len(y), bool), valor=v, sucesso=s),
            })
    return pd.DataFrame(linhas)
