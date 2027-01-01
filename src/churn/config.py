"""Parâmetros do projeto. Datas são dias numerados, como na base original."""
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
DADOS = RAIZ / "data"
SQL = RAIZ / "sql"
DOCS = RAIZ / "docs"
RESULTADOS = RAIZ / "resultados"
FONTES = RAIZ / "fontes"

URL = "https://zenodo.org/api/records/7886937/files/raw%20data.zip/content"
MD5 = "16b9b0f3d96dd7fcb72f047cc0e4cfb0"
ARQUIVOS = {
    "acessos": "app_launch_logs.csv",
    "reproducoes": "user_playback_data.csv",
}

INICIO_PAINEL, ULTIMA_ENTRADA, FIM_PAINEL = 100, 113, 191
HORIZONTE = 14
# Antes do dia 131 e, em menor grau, do 154, a seleção da amostra distorce o churn
# (veja docs/auditoria.png). Os atributos usam dias >= 136 e os alvos, dias >= 164.
QUEBRAS = (131, 154)
INICIO_RETENCAO = 154
CORTE_TREINO = 163  # alvo observado nos dias 164 a 177
CORTE_TESTE = 177  # alvo observado nos dias 178 a 191

# Premissas da campanha. NÃO vêm dos dados: troque pelos valores da empresa.
CUSTO_CONTATO = 1.0  # R$ por usuário contatado
VALOR_RETIDO = 40.0  # R$ de margem por usuário que deixa de sair
TAXA_SUCESSO = 0.10  # parcela dos que sairiam e ficam por causa do contato

SEMENTE = 42
