
-- ==========================================
-- RETAIL ANALYTICS
-- ANALISIS DE VENTAS POR PAIS
-- ==========================================

WITH resumen_paises AS (

    SELECT
        p.nombre_pais AS pais,

        COUNT(*) FILTER (
            WHERE f.tipo_transaccion = 'VENTA'
        ) AS lineas_venta,

        COUNT(DISTINCT f.invoice) FILTER (
            WHERE f.tipo_transaccion = 'VENTA'
        ) AS total_facturas,

        SUM(
            CASE
                WHEN f.tipo_transaccion = 'VENTA'
                THEN f.quantity
                ELSE 0
            END
        ) AS unidades_brutas,

        ROUND(
            SUM(
                CASE
                    WHEN f.tipo_transaccion = 'VENTA'
                    THEN f.quantity * f.price
                    ELSE 0
                END
            ), 2
        ) AS ventas_brutas_gbp,

        ROUND(
            SUM(
                CASE
                    WHEN f.tipo_transaccion = 'CANCELACION'
                    THEN ABS(f.quantity * f.price)
                    ELSE 0
                END
            ), 2
        ) AS cancelaciones_gbp,

        ROUND(
            SUM(f.quantity * f.price), 2
        ) AS ventas_ajustadas_gbp

    FROM retail.fact_transaccion f

    INNER JOIN retail.dim_pais p
        ON f.pais_id = p.pais_id

    WHERE f.tipo_transaccion IN (
        'VENTA',
        'CANCELACION'
    )

    GROUP BY p.nombre_pais
)

SELECT
    pais,
    lineas_venta,
    total_facturas,
    unidades_brutas,
    ventas_brutas_gbp,
    cancelaciones_gbp,
    ventas_ajustadas_gbp,

    ROUND(
        100.0 * ventas_ajustadas_gbp
        / NULLIF(
            SUM(ventas_ajustadas_gbp) OVER (),
            0
        ), 2
    ) AS participacion_porcentaje

FROM resumen_paises

ORDER BY
    ventas_ajustadas_gbp DESC

LIMIT 10;
