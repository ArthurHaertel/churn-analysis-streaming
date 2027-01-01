<h1 align="center">Churn em streaming: quem está prestes a sumir e quem vale a pena reter</h1>

<p align="center">Previsão de abandono em um streaming de vídeo, da auditoria da amostra à decisão de quem contatar</p>

<p align="center">
  <img alt="Python 3.12 ou mais novo" src="https://img.shields.io/badge/Python-3.12%2B-14213d?style=flat-square&logo=python&logoColor=white">
  <img alt="SQL com DuckDB" src="https://img.shields.io/badge/SQL-DuckDB-14213d?style=flat-square&logo=duckdb&logoColor=white">
  <img alt="Modelos com scikit-learn" src="https://img.shields.io/badge/modelos-scikit--learn-14213d?style=flat-square&logo=scikitlearn&logoColor=white">
  <img alt="Código sob licença MIT" src="https://img.shields.io/badge/licen%C3%A7a-MIT-5c667a?style=flat-square">
</p>

<p align="center">
  <a href="#resultados">Resultados</a> ·
  <a href="#recomendações">Recomendações</a> ·
  <a href="#como-foi-feito">Método</a> ·
  <a href="#como-executar">Como executar</a> ·
  <a href="#limitações-e-próximos-passos">Limitações</a>
</p>

![Painel: retenção por frequência de uso e retorno da campanha](docs/capa.png)

<!-- inicio:resumo -->
<table>
<tr>
<th align="left" width="22%">Pergunta</th>
<th align="left" width="39%">Resposta</th>
<th align="left" width="39%">Recomendação</th>
</tr>
<tr valign="top">
<td>Quais usuários de um streaming tendem a sumir nas próximas duas semanas, e quem vale a pena tentar reter?</td>
<td>Frequência é o sinal mais visível. De quem usou o serviço em um só dia da semana, 43% voltaram na semana seguinte; de quem usou em quatro dias ou mais, 94%. O modelo separa bem os extremos: sumiram 57% dos usuários na faixa de maior risco e 2% na de menor.</td>
<td>Contatar só quem tem risco acima de 25%, começando por um piloto com grupo de controle. Com as premissas adotadas, isso rende R$ 39.224, contra R$ 22.485 ao contatar todos.</td>
</tr>
</table>
<!-- fim:resumo -->

## Contexto

Conquistar um usuário costuma custar mais do que manter um. Mas falar com todo mundo também custa, e boa parte das pessoas voltaria sozinha. O trabalho aqui é achar quem está em risco e decidir até onde o contato se paga.

## Resultados

<!-- inicio:achados -->
| Achado | Número | Onde é calculado |
|---|---|---|
| Churn em 14 dias no período de teste | 32,2% de 77.835 usuários | [`sql/04_atributos.sql`](sql/04_atributos.sql) |
| Retorno na semana seguinte: 1 dia de uso / 4 a 7 dias | 43% / 94% | [`sql/03_retencao.sql`](sql/03_retencao.sql) |
| AUC do melhor modelo (gradient boosting) | 0,749 | [`src/churn/modelo.py`](src/churn/modelo.py) |
| AUC da melhor regra simples | 0,713 | [`src/churn/modelo.py`](src/churn/modelo.py) |
| Churn entre os 20% de maior risco | 55% | [`src/churn/modelo.py`](src/churn/modelo.py) |
| Retorno simulado: contatar o alvo / contatar todos | R$ 39.224 / R$ 22.485 | [`src/churn/campanha.py`](src/churn/campanha.py) |
| Marcados como churn que voltaram nos 14 dias seguintes | 43% | [`sql/05_retorno_tardio.sql`](sql/05_retorno_tardio.sql) |
<!-- fim:achados -->

### O modelo acerta quem vai sumir?

O modelo separa bem os extremos e supera as regras simples, mas o ganho no topo da lista é pequeno.

<details>
<summary><b>Ver a comparação dos quatro métodos</b></summary>

<!-- inicio:modelos -->
| Método | AUC | Precisão média | Churn no top 20% | Brier |
|---|---|---|---|---|
| Regra: dias sem acesso | 0,692 | 0,465 | 51,1% | não se aplica |
| Regra: poucos dias ativos em 28 | 0,713 | 0,490 | 54,6% | não se aplica |
| Regressão logística | 0,736 | 0,513 | 55,4% | 0,188 |
| Gradient boosting | 0,749 | 0,524 | 55,4% | 0,183 |

O melhor modelo supera a melhor regra em 0,037 de AUC (intervalo de 95%: 0,035 a 0,039). No topo da lista, o ganho é menor: 55,4% contra 54,6% de churn entre os 20% de maior risco.
<!-- fim:modelos -->

</details>

![Risco previsto e churn observado por faixa](docs/faixas_de_risco.png)

## Recomendações

1. **Testar antes de escalar.** Separar um grupo de controle e medir quantos usuários o contato realmente segura. Essa taxa decide o resultado e não existe na base.
2. **Contatar pelo risco, não por lista geral.** O corte sai de uma conta simples: custo do contato ÷ (valor retido × taxa de sucesso).
3. **Agir cedo com quem usou um dia só.** É o grupo com a maior queda já na semana seguinte.

![Retorno simulado por faixa de risco](docs/retorno_campanha.png)

**Premissas da campanha, que não vêm dos dados:** R$ 1 por contato, R$ 40 de margem por usuário retido e 10% de sucesso entre os que sairiam. Elas ficam em [`src/churn/config.py`](src/churn/config.py), e [`resultados/sensibilidade.csv`](resultados/sensibilidade.csv) mostra o que muda com outros valores. Em vários desses cenários, a campanha não se paga.

## Dados

- **Fonte:** [A dataset for Customer Churn Prediction for Video Websites](https://zenodo.org/records/7886937), de Chen Shuofeng, Asif Mahbub Karim, Wenbin Ma e Guoen Xia (2023). São registros da iQIYI, serviço chinês de streaming de vídeo.
- **Tamanho:** 600 mil usuários, 8,5 milhões de acessos e 71 milhões de reproduções em 123 dias numerados de 100 a 222. A base não informa as datas reais. Este projeto usa um painel de 145 mil usuários.
- **Licença:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), declarada pelos autores da publicação no Zenodo. Os dados brutos não são copiados para este repositório.
- **Dados simulados:** só as premissas financeiras da campanha.

## Como foi feito

1. **Definição de churn.** Usuário ativo nos últimos 14 dias que não abre o aplicativo nos 14 dias seguintes. É churn de uso: a base não tem assinaturas, pagamentos nem cancelamentos.
2. **Auditoria da amostra.** A base junta três painéis, e o histórico de cada um termina de repente. Tratar esse fim como abandono criaria churn falso, então só entra o primeiro painel, acompanhado até o dia 191.
3. **Período confiável.** Dentro do painel, a taxa de abandono dá saltos nos dias 131 e 154, sinal de regra de seleção da amostra. Os atributos usam dias a partir do 136, e os alvos, a partir do 164.
4. **Validação no tempo.** O modelo treina com o que se sabia no dia 163 e é testado no dia 177. Os alvos do treino terminam antes de os do teste começarem.
5. **Comparação justa.** Duas regras simples servem de referência para a regressão logística e o gradient boosting.
6. **Atributos pessoais de fora.** Sexo, idade, escolaridade e ocupação existem na base e não são usados.

![Saltos na taxa de abandono causados pela amostragem](docs/auditoria.png)

## Como executar

Requer Python 3.12 ou mais novo, cerca de 4 GB livres em disco e 8 GB de memória. O primeiro uso baixa cerca de 860 MB.

```bash
git clone https://github.com/ArthurHaertel/churn-analysis-streaming
cd churn-analysis-streaming
python -m venv .venv
source .venv/bin/activate        # no Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run.py                    # baixa os dados, treina e atualiza resultados e README
pytest                           # testes rápidos, sem download
```

## Estrutura

```text
├── run.py               roda tudo
├── sql/                 painel, auditoria, retenção, atributos e retorno tardio
├── src/churn/           download, modelo, campanha, gráficos e relatório
├── tests/               testes com dados pequenos inventados
├── fontes/              fonte Inter, usada nos gráficos (licença OFL)
├── resultados/          métricas e tabelas geradas pelo código
└── docs/                gráficos gerados pelo código
```

Os números do resumo e das tabelas de resultados são escritos pelo código em cada execução.

## Limitações e próximos passos

- Parte dos usuários marcados como churn volta depois do prazo. O alvo mede uma pausa de 14 dias, não uma saída definitiva.
- A regra exata de amostragem não é documentada. As taxas valem para esta amostra, não para toda a base da iQIYI.
- O modelo subestima um pouco o risco nas faixas intermediárias, porque o churn subiu entre o treino e o teste.
- O teste cobre um único período. O melhor modelo foi escolhido nesse mesmo período, o que pode favorecê-lo um pouco.
- A simulação supõe a mesma taxa de sucesso para todas as faixas. Na prática, quem tem risco muito alto pode ser mais difícil de reter.
- O modelo prevê quem some, não quem muda de ideia com o contato. Com dados de um piloto, o próximo passo é modelar esse efeito.

## Contato

Arthur Haertel · [GitHub](https://github.com/ArthurHaertel)
