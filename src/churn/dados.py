"""Baixa a base, confere a integridade e monta as tabelas no DuckDB."""
import hashlib
import shutil
import urllib.request
import zipfile

import duckdb

from . import config as c


def baixar():
    c.DADOS.mkdir(exist_ok=True)
    if all((c.DADOS / nome).exists() for nome in c.ARQUIVOS.values()):
        return
    pacote = c.DADOS / "raw.zip"
    if not pacote.exists():
        print("Baixando a base (cerca de 860 MB)...")
        parcial = pacote.with_suffix(".parcial")
        with urllib.request.urlopen(c.URL) as origem, open(parcial, "wb") as destino:
            shutil.copyfileobj(origem, destino)
        parcial.rename(pacote)
    with open(pacote, "rb") as arquivo:
        md5 = hashlib.file_digest(arquivo, "md5").hexdigest()
    if md5 != c.MD5:
        raise RuntimeError(f"{pacote} não confere com o original. Apague o arquivo e rode de novo.")
    with zipfile.ZipFile(pacote) as z:
        for nome in c.ARQUIVOS.values():
            parcial = c.DADOS / f"{nome}.parcial"
            with z.open(f"raw data/{nome}") as origem, open(parcial, "wb") as destino:
                shutil.copyfileobj(origem, destino)
            parcial.rename(c.DADOS / nome)


def executar(con, arquivo, **parametros):
    """Roda um arquivo .sql, passando a cada comando só os parâmetros que ele usa."""
    resultado = None
    for comando in con.extract_statements((c.SQL / arquivo).read_text(encoding="utf-8")):
        usados = {k: v for k, v in parametros.items() if k in comando.named_parameters}
        resultado = con.execute(comando, usados)
    return resultado


def carregar():
    con = duckdb.connect()
    for tabela, nome in c.ARQUIVOS.items():
        con.execute(f"CREATE TABLE {tabela} AS SELECT * FROM read_csv(?)", [str(c.DADOS / nome)])
    return con


def montar_painel(con):
    executar(con, "01_painel.sql", ultima_entrada=c.ULTIMA_ENTRADA, fim_painel=c.FIM_PAINEL)


def auditoria(con):
    return executar(con, "02_auditoria.sql", horizonte=c.HORIZONTE, fim_painel=c.FIM_PAINEL).df()


def retencao(con):
    return executar(con, "03_retencao.sql", inicio=c.INICIO_RETENCAO, fim_painel=c.FIM_PAINEL).df()


def atributos(con, corte):
    if corte + c.HORIZONTE > c.FIM_PAINEL:
        raise ValueError("O alvo passaria do fim do painel e criaria churn falso.")
    return executar(con, "04_atributos.sql", corte=corte, horizonte=c.HORIZONTE).df()


def retorno_tardio(con):
    return executar(con, "05_retorno_tardio.sql", corte=c.CORTE_TREINO, horizonte=c.HORIZONTE).df().iloc[0].to_dict()
