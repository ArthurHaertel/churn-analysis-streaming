-- Retenção semanal por frequência de uso na semana inicial.
-- A data de cadastro não existe na base, então o grupo de entrada é a frequência.
WITH base AS (
    SELECT user_id,
        CASE WHEN COUNT(*) = 1 THEN '1 dia' WHEN COUNT(*) <= 3 THEN '2 a 3 dias' ELSE '4 a 7 dias' END AS grupo
    FROM dias_ativos
    WHERE dia BETWEEN $inicio AND $inicio + 6
    GROUP BY user_id
), tamanho AS (
    SELECT grupo, COUNT(*) AS usuarios FROM base GROUP BY grupo
), ativos AS (
    SELECT b.grupo, (d.dia - $inicio) // 7 AS semana, COUNT(DISTINCT b.user_id) AS ativos
    FROM base b
    JOIN dias_ativos d USING (user_id)
    WHERE d.dia >= $inicio
    GROUP BY ALL
)
SELECT a.grupo, t.usuarios, a.semana, a.ativos, a.ativos / t.usuarios AS retencao
FROM ativos a
JOIN tamanho t USING (grupo)
WHERE $inicio + 7 * a.semana + 6 <= $fim_painel
ORDER BY a.grupo, a.semana;
