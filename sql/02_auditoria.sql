-- Entre quem voltou após mais de 7 dias fora, quantos somem por 14 dias ou mais?
-- Sem viés de amostragem, a linha seria contínua. Quebras bruscas em um único dia
-- indicam regras de seleção da amostra, não comportamento de usuários.
WITH visitas AS (
    SELECT dia,
        dia - LAG(dia) OVER (PARTITION BY user_id ORDER BY dia) AS dias_desde_anterior,
        LEAD(dia) OVER (PARTITION BY user_id ORDER BY dia) - dia AS dias_ate_proxima
    FROM dias_ativos
)
SELECT dia, COUNT(*) AS visitas,
    AVG((dias_ate_proxima IS NULL OR dias_ate_proxima > $horizonte)::INTEGER) AS nao_voltou
FROM visitas
WHERE dias_desde_anterior > 7 AND dia BETWEEN 114 AND $fim_painel - $horizonte
GROUP BY dia
ORDER BY dia;
