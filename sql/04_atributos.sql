-- Uma linha por usuário ativo nos 14 dias até o corte.
-- Atributos: somente dias <= corte. Alvo: somente dias > corte.
WITH janela AS (
    SELECT user_id,
        $corte - MAX(dia) AS dias_sem_acesso,
        COUNT(*) AS dias_ativos_28,
        COUNT(*) FILTER (dia > $corte - 14) AS dias_ativos_14,
        COUNT(*) FILTER (dia > $corte - 7) AS dias_ativos_7,
        AVG(abertura_tipo_1) AS parcela_abertura_tipo_1
    FROM dias_ativos
    WHERE dia BETWEEN $corte - 27 AND $corte
    GROUP BY user_id
    HAVING MAX(dia) > $corte - 14
), consumo AS (
    SELECT user_id,
        SUM(horas) AS horas_28,
        COALESCE(SUM(horas) FILTER (dia > $corte - 7), 0) AS horas_7,
        SUM(videos) AS videos_28,
        COUNT(*) AS dias_com_video_28
    FROM consumo_diario
    WHERE dia BETWEEN $corte - 27 AND $corte
    GROUP BY user_id
), retorno AS (
    SELECT DISTINCT user_id
    FROM dias_ativos
    WHERE dia BETWEEN $corte + 1 AND $corte + $horizonte
)
SELECT j.*,
    j.dias_ativos_7 - (j.dias_ativos_28 - j.dias_ativos_7) / 3 AS tendencia_dias,
    COALESCE(c.horas_28, 0) AS horas_28,
    COALESCE(c.horas_7, 0) AS horas_7,
    COALESCE(c.videos_28, 0) AS videos_28,
    COALESCE(c.dias_com_video_28, 0) AS dias_com_video_28,
    (r.user_id IS NULL)::INTEGER AS churn
FROM janela j
LEFT JOIN consumo c USING (user_id)
LEFT JOIN retorno r USING (user_id)
ORDER BY j.user_id;
