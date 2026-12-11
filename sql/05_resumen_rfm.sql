
-- ==========================================
-- RETAIL ANALYTICS
-- SEGMENTACION RFM
-- ==========================================

WITH fecha_referencia AS (

    SELECT
        MAX(fecha_hora)::DATE + 1
            AS fecha_analisis
    FROM retail.fact_transaccion

),

-- 1. Calcular frecuencia y compras brutas
ventas_cliente AS (

    SELECT
        f.cliente_id,

        COUNT(DISTINCT f.invoice)
            AS frecuencia,

        MAX(f.fecha_hora)::DATE
            AS ultima_compra,

        SUM(f.importe_venta)
            AS compras_brutas_gbp

    FROM retail.fact_transaccion f

    WHERE f.tipo_transaccion = 'VENTA'

    AND f.cliente_id <> 0

    GROUP BY f.cliente_id

),

-- 2. Calcular cancelaciones por cliente
cancelaciones AS (

    SELECT
        cliente_id,

        SUM(ABS(quantity * price))
            AS cancelaciones_gbp

    FROM retail.fact_transaccion

    WHERE tipo_transaccion = 'CANCELACION'

    GROUP BY cliente_id

),

-- 3. Calcular las tres variables RFM
metricas_rfm AS (

    SELECT
        c.codigo_cliente AS cliente,

        fr.fecha_analisis - v.ultima_compra
            AS recencia_dias,

        v.frecuencia,

        ROUND(
            v.compras_brutas_gbp
            - COALESCE(
                ca.cancelaciones_gbp, 0
            ), 2
        ) AS monetario_ajustado_gbp

    FROM ventas_cliente v

    INNER JOIN retail.dim_cliente c
        ON v.cliente_id = c.cliente_id

    LEFT JOIN cancelaciones ca
        ON v.cliente_id = ca.cliente_id

    CROSS JOIN fecha_referencia fr

),

-- 4. Asignar puntuaciones entre 1 y 5
puntuaciones AS (

    SELECT
        *,

        CASE
            WHEN recencia_dias <= 30 THEN 5
            WHEN recencia_dias <= 90 THEN 4
            WHEN recencia_dias <= 180 THEN 3
            WHEN recencia_dias <= 365 THEN 2
            ELSE 1
        END AS r_score,

        CASE
            WHEN frecuencia = 1 THEN 1
            WHEN frecuencia <= 5 THEN 2
            WHEN frecuencia <= 10 THEN 3
            WHEN frecuencia <= 20 THEN 4
            ELSE 5
        END AS f_score,

        CEIL(
            5 * CUME_DIST() OVER (
                ORDER BY monetario_ajustado_gbp
            )
        )::INTEGER AS m_score

    FROM metricas_rfm

),

-- 5. Clasificar los clientes
segmentacion AS (

    SELECT
        *,

        CASE
            WHEN r_score >= 4
             AND f_score >= 4
             AND m_score >= 4
                THEN 'CLIENTES VIP'

            WHEN r_score <= 2
             AND f_score >= 3
                THEN 'CLIENTES EN RIESGO'

            WHEN r_score >= 4
             AND f_score <= 2
                THEN 'CLIENTES RECIENTES'

            WHEN m_score >= 4
                THEN 'ALTO VALOR'

            ELSE 'OTROS CLIENTES'
        END AS segmento_rfm

    FROM puntuaciones

)


-- ==========================================
-- DISTRIBUCION DE SEGMENTOS RFM
-- ==========================================

SELECT
    segmento_rfm,

    COUNT(*) AS total_clientes,

    ROUND(
        100.0 * COUNT(*)
        / SUM(COUNT(*)) OVER (),
        2
    ) AS porcentaje_clientes,

    ROUND(
        SUM(monetario_ajustado_gbp), 2
    ) AS compras_ajustadas_gbp,

    ROUND(
        AVG(monetario_ajustado_gbp), 2
    ) AS promedio_por_cliente_gbp,

    ROUND(
        AVG(recencia_dias), 2
    ) AS recencia_promedio_dias,

    ROUND(
        AVG(frecuencia), 2
    ) AS frecuencia_promedio

FROM segmentacion

GROUP BY segmento_rfm

ORDER BY
    compras_ajustadas_gbp DESC;
