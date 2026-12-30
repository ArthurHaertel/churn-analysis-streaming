"""Treina no passado, testa no futuro e compara com regras simples."""
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler

from . import config as c

REGRA_RECENCIA = "Regra: dias sem acesso"
REGRA_FREQUENCIA = "Regra: poucos dias ativos em 28"
REGRAS = (REGRA_RECENCIA, REGRA_FREQUENCIA)
LOGISTICA = "Regressão logística"
BOOSTING = "Gradient boosting"


def separar(df):
    return df.drop(columns=["user_id", "churn"]), df["churn"].to_numpy()


def _log(x):
    return np.sign(x) * np.log1p(np.abs(x))


def treinar(treino):
    x, y = separar(treino)
    modelos = {
        LOGISTICA: make_pipeline(FunctionTransformer(_log), StandardScaler(), LogisticRegression(max_iter=1000)),
        BOOSTING: HistGradientBoostingClassifier(
            learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=200,
            early_stopping=True, random_state=c.SEMENTE),
    }
    return {nome: m.fit(x, y) for nome, m in modelos.items()}


def prever(modelos, teste):
    x, _ = separar(teste)
    notas = {
        REGRA_RECENCIA: teste["dias_sem_acesso"].to_numpy(dtype=float),
        REGRA_FREQUENCIA: -teste["dias_ativos_28"].to_numpy(dtype=float),
    }
    return notas | {nome: m.predict_proba(x)[:, 1] for nome, m in modelos.items()}


def topo(nota, parcela, semente=c.SEMENTE):
    """Índices da parcela de maior risco; empates são desfeitos por sorteio fixo."""
    desempate = np.random.default_rng(semente).random(len(nota))
    ordem = np.lexsort((desempate, -nota))
    return ordem[: int(round(parcela * len(nota)))]


def avaliar(y, nota, probabilidade=True):
    alvo = y[topo(nota, 0.20)]
    metricas = {
        "auc": roc_auc_score(y, nota),
        "precisao_media": average_precision_score(y, nota),
        "brier": brier_score_loss(y, nota) if probabilidade else None,
        "precisao_top20": alvo.mean(),
        "recall_top20": alvo.sum() / y.sum(),
        "lift_top10": y[topo(nota, 0.10)].mean() / y.mean(),
    }
    return {k: None if v is None else float(v) for k, v in metricas.items()}


def intervalo_diferenca_auc(y, a, b, repeticoes=200):
    """Intervalo de 95% (bootstrap) para AUC(a) - AUC(b)."""
    rng = np.random.default_rng(c.SEMENTE)
    difs = []
    for _ in range(repeticoes):
        i = rng.integers(0, len(y), len(y))
        difs.append(roc_auc_score(y[i], a[i]) - roc_auc_score(y[i], b[i]))
    return [float(v) for v in np.quantile(difs, [0.025, 0.975])]


def importancia(modelo, teste, amostra=20_000):
    """Queda da AUC no teste quando cada atributo é embaralhado."""
    x, y = separar(teste.sample(min(amostra, len(teste)), random_state=c.SEMENTE))
    r = permutation_importance(modelo, x, y, scoring="roc_auc", n_repeats=3, random_state=c.SEMENTE)
    return dict(sorted(zip(x.columns, map(float, r.importances_mean)), key=lambda par: -par[1]))
