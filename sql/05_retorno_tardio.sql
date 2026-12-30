-- Dos usuários marcados como churn no treino, quantos voltaram depois do prazo?
WITH base AS (
    SELECT user_id FROM dias_ativos
    WHERE dia BETWEEN $corte - 13 AND $corte
    GROUP BY user_id
), marcados AS (
    SELECT user_id FROM base
    ANTI JOIN (SELECT user_id FROM dias_ativos WHERE dia BETWEEN $corte + 1 AND $corte + $horizonte) USING (user_id)
)
SELECT COUNT(*) AS marcados,
    AVG((EXISTS (SELECT 1 FROM dias_ativos d WHERE d.user_id = m.user_id AND d.dia > $corte + $horizonte))::INTEGER) AS voltaram
FROM marcados m;
