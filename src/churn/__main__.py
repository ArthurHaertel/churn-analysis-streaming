"""Roda o projeto inteiro: python -m churn (com src no PYTHONPATH)."""
import numpy as np

from . import campanha, config as c, dados, graficos, modelo, relatorio


def main():
    dados.baixar()
    print("Montando as tabelas...")
    con = dados.carregar()
    dados.montar_painel(con)
    auditoria, retencao = dados.auditoria(con), dados.retencao(con)
    treino, teste = dados.atributos(con, c.CORTE_TREINO), dados.atributos(con, c.CORTE_TESTE)

    print("Treinando e avaliando...")
    modelos = modelo.treinar(treino)
    notas = modelo.prever(modelos, teste)
    y = teste["churn"].to_numpy()
    metricas = {n: modelo.avaliar(y, p, n not in modelo.REGRAS) for n, p in notas.items()}
    melhor = max(modelos, key=lambda n: metricas[n]["auc"])
    regra = max(modelo.REGRAS, key=lambda n: metricas[n]["auc"])
    prob = notas[melhor]
    faixas = campanha.por_faixa(y, prob)
    alvo = prob >= campanha.risco_minimo()
    semana_1 = retencao[retencao["semana"] == 1].set_index("grupo")["retencao"]

    r = {
        "usuarios_painel": int(con.execute("SELECT COUNT(*) FROM painel").fetchall()[0][0]),
        "usuarios_treino": len(treino), "usuarios_teste": len(teste),
        "churn_treino": float(treino["churn"].mean()), "churn_teste": float(y.mean()),
        "retencao": {k: float(v) for k, v in semana_1.items()},
        "voltaram_depois": float(dados.retorno_tardio(con)["voltaram"]),
        "modelos": metricas, "melhor_modelo": melhor, "melhor_regra": regra,
        "ic_auc_modelo_menos_regra": modelo.intervalo_diferenca_auc(y, prob, notas[regra]),
        "importancia": modelo.importancia(modelos[melhor], teste),
        "churn_faixa_1": float(faixas["churn_observado"].iloc[0]),
        "churn_faixa_10": float(faixas["churn_observado"].iloc[-1]),
        "campanha": {
            "custo_contato": c.CUSTO_CONTATO, "valor_retido": c.VALOR_RETIDO, "taxa_sucesso": c.TAXA_SUCESSO,
            "risco_minimo": campanha.risco_minimo(), "parcela_contatada": float(alvo.mean()),
            "retorno_alvo": campanha.retorno(y, alvo),
            "retorno_todos": campanha.retorno(y, np.ones(len(y), bool)),
        },
    }
    relatorio.salvar(r, auditoria=auditoria, retencao=retencao, faixas=faixas,
                     sensibilidade=campanha.sensibilidade(y, prob))
    graficos.auditoria(auditoria)
    graficos.retencao(retencao)
    graficos.faixas(faixas)
    graficos.campanha(faixas)
    relatorio.atualizar_readme(r)
    print(f"Pronto. AUC no teste: {metricas[melhor]['auc']:.3f} ({melhor}). Veja resultados/ e docs/.")


if __name__ == "__main__":
    main()
