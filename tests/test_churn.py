"""Testes com dados pequenos e inventados; não precisam do download."""
import json

import duckdb
import numpy as np
import pandas as pd
import pytest

from churn import campanha, config as c, dados, modelo, relatorio


@pytest.fixture
def con():
    acessos = [
        # 1: ativo no treino e volta 5 dias depois
        (1, 0, 105), (1, 0, 160), (1, 0, 163), (1, 0, 168),
        # 2: ativo no treino e só volta depois do prazo de 14 dias
        (2, 1, 105), (2, 0, 155), (2, 0, 185),
        # 3: sem acesso nos 14 dias antes do corte, fica fora
        (3, 0, 105), (3, 0, 140), (3, 0, 170),
        # 4: entrou depois do dia 113, pertence a outro painel
        (4, 0, 131), (4, 0, 160), (4, 0, 163),
        # 1 de novo no mesmo dia: não pode contar duas vezes
        (1, 1, 163),
    ]
    con = duckdb.connect()
    acessos = pd.DataFrame(acessos, columns=["user_id", "launch_type", "date"])
    videos = pd.DataFrame([(1, 10, 3600.0, 163), (1, 11, 7200.0, 168)],
                          columns=["user_id", "item_id", "playtime", "date"])
    con.register("a", acessos)
    con.register("v", videos)
    con.execute("CREATE TABLE acessos AS SELECT * FROM a")
    con.execute("CREATE TABLE reproducoes AS SELECT * FROM v")
    dados.montar_painel(con)
    return con


def test_populacao_e_alvo(con):
    df = dados.atributos(con, 163).set_index("user_id")
    assert df["churn"].to_dict() == {1: 0, 2: 1}


def test_atributos_nao_usam_o_futuro(con):
    df = dados.atributos(con, 163).set_index("user_id")
    assert df.loc[1, "dias_ativos_28"] == 2
    assert df.loc[1, "horas_28"] == pytest.approx(1.0)  # o vídeo do dia 168 não entra


def test_alvo_nao_passa_do_fim_do_painel(con):
    with pytest.raises(ValueError):
        dados.atributos(con, c.FIM_PAINEL - c.HORIZONTE + 1)


def test_treino_termina_antes_do_teste():
    assert c.CORTE_TREINO + c.HORIZONTE <= c.CORTE_TESTE
    assert c.CORTE_TREINO - 27 >= c.QUEBRAS[0]
    assert c.CORTE_TREINO + 1 >= c.QUEBRAS[1]


def test_retorno_tardio(con):
    assert dados.retorno_tardio(con) == {"marcados": 1, "voltaram": 1.0}


def test_campanha():
    y = np.array([1, 0, 1, 0])
    alvo = np.array([True, True, False, False])
    assert campanha.risco_minimo(1, 40, 0.1) == pytest.approx(0.25)
    assert campanha.retorno(y, alvo, 1, 40, 0.1) == pytest.approx(1 * 0.1 * 40 - 2)


def test_topo_pega_as_maiores_notas():
    nota = np.array([0.1, 0.9, 0.5, 0.8, 0.2])
    assert set(modelo.topo(nota, 0.4)) == {1, 3}


def test_readme_pode_ser_atualizado_varias_vezes(tmp_path):
    r = json.loads((c.RESULTADOS / "metricas.json").read_text(encoding="utf-8"))
    readme = tmp_path / "README.md"
    readme.write_text("".join(f"<!-- inicio:{n} -->\n<!-- fim:{n} -->\n" for n in relatorio.blocos(r)), encoding="utf-8")
    relatorio.atualizar_readme(r, readme)
    primeira = readme.read_text(encoding="utf-8")
    relatorio.atualizar_readme(r, readme)
    assert readme.read_text(encoding="utf-8") == primeira


def test_readme_mostra_os_resultados_salvos():
    r = json.loads((c.RESULTADOS / "metricas.json").read_text(encoding="utf-8"))
    readme = (c.RAIZ / "README.md").read_text(encoding="utf-8")
    assert all(bloco in readme for bloco in relatorio.blocos(r).values())
