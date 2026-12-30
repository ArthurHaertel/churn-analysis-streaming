-- A base junta três painéis de usuários, cada um com cerca de 92 dias de histórico.
-- O histórico de um painel termina de repente (dias 191, 206 e 222). Tratar esse
-- fim como abandono criaria churn falso. Usamos só o primeiro painel: quem
-- apareceu até o dia 113, antes de o segundo começar. O filtro olha apenas para a
-- entrada do usuário, nunca para o comportamento futuro.
CREATE OR REPLACE TABLE painel AS
SELECT user_id, MIN(date) AS primeiro_dia
FROM acessos
GROUP BY user_id
HAVING MIN(date) <= $ultima_entrada;

CREATE OR REPLACE TABLE dias_ativos AS
SELECT a.user_id, a.date AS dia, MAX(a.launch_type) AS abertura_tipo_1
FROM acessos a
JOIN painel USING (user_id)
WHERE a.date <= $fim_painel
GROUP BY a.user_id, a.date;

CREATE OR REPLACE TABLE consumo_diario AS
SELECT r.user_id, r.date AS dia, SUM(r.playtime) / 3600 AS horas, COUNT(DISTINCT r.item_id) AS videos
FROM reproducoes r
JOIN painel USING (user_id)
WHERE r.date <= $fim_painel
GROUP BY r.user_id, r.date;
