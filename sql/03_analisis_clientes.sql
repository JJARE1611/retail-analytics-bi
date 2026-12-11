
-- ==========================================
-- TOP 10 CLIENTES AJUSTADO POR CANCELACIONES
-- ==========================================

SELECT
    c.codigo_cliente AS cliente,

    COUNT(DISTINCT f.invoice) FILTER (
        WHERE f.tipo_transaccion = 'VENTA'
    ) AS total_compras,

    COUNT(DISTINCT f.invoice) FILTER (
        WHERE f.tipo_transaccion = 'CANCELACION'
    ) AS facturas_cancelacion,

    ROUND(
        COALESCE(
            SUM(f.quantity * f.price) FILTER (
                WHERE f.tipo_transaccion = 'VENTA'
            ), 0
        ), 2
    ) AS compras_brutas_gbp,

    ROUND(
        COALESCE(
            SUM(ABS(f.quantity * f.price)) FILTER (
                WHERE f.tipo_transaccion = 'CANCELACION'
            ), 0
        ), 2
    ) AS cancelaciones_gbp,

    ROUND(
        SUM(f.quantity * f.price), 2
    ) AS compras_ajustadas_gbp

FROM retail.fact_transaccion f

INNER JOIN retail.dim_cliente c
    ON f.cliente_id = c.cliente_id

WHERE f.tipo_transaccion IN (
    'VENTA',
    'CANCELACION'
)

AND c.codigo_cliente <> 'SIN_IDENTIFICAR'

GROUP BY
    c.cliente_id,
    c.codigo_cliente

ORDER BY
    compras_ajustadas_gbp DESC

LIMIT 10;


-- ==========================================
-- ANALISIS DE FRECUENCIA DE CLIENTES
-- ==========================================

WITH compras_cliente AS (

    SELECT
        c.codigo_cliente AS cliente,

        COUNT(DISTINCT f.invoice)
            AS total_compras,

        COUNT(DISTINCT f.fecha_hora::DATE)
            AS dias_con_compras,

        MIN(f.fecha_hora)
            AS primera_compra,

        MAX(f.fecha_hora)
            AS ultima_compra,

        ROUND(
            SUM(f.importe_venta), 2
        ) AS compras_brutas_gbp

    FROM retail.fact_transaccion f

    INNER JOIN retail.dim_cliente c
        ON f.cliente_id = c.cliente_id

    WHERE f.tipo_transaccion = 'VENTA'

    AND c.codigo_cliente <> 'SIN_IDENTIFICAR'

    GROUP BY c.codigo_cliente

)

SELECT
    cliente,
    total_compras,
    dias_con_compras,
    compras_brutas_gbp,
    primera_compra,
    ultima_compra,

    (ultima_compra::DATE - primera_compra::DATE)
        AS dias_entre_primera_y_ultima,

    CASE
        WHEN total_compras = 1
            THEN 'UNA COMPRA'

        WHEN total_compras BETWEEN 2 AND 5
            THEN '2 A 5 COMPRAS'

        WHEN total_compras BETWEEN 6 AND 20
            THEN '6 A 20 COMPRAS'

        ELSE 'MAS DE 20 COMPRAS'
    END AS segmento_frecuencia

FROM compras_cliente

ORDER BY
    total_compras DESC,
    compras_brutas_gbp DESC

LIMIT 10;


-- ==========================================
-- DISTRIBUCION DE CLIENTES POR FRECUENCIA
-- ==========================================

WITH compras_cliente AS (

    SELECT
        c.codigo_cliente AS cliente,

        COUNT(DISTINCT f.invoice)
            AS total_compras,

        SUM(f.importe_venta)
            AS compras_brutas_gbp

    FROM retail.fact_transaccion f

    INNER JOIN retail.dim_cliente c
        ON f.cliente_id = c.cliente_id

    WHERE f.tipo_transaccion = 'VENTA'

    AND c.codigo_cliente <> 'SIN_IDENTIFICAR'

    GROUP BY c.codigo_cliente
),

segmentacion AS (

    SELECT
        cliente,
        total_compras,
        compras_brutas_gbp,

        CASE
            WHEN total_compras = 1 THEN 1
            WHEN total_compras BETWEEN 2 AND 5 THEN 2
            WHEN total_compras BETWEEN 6 AND 20 THEN 3
            ELSE 4
        END AS orden,

        CASE
            WHEN total_compras = 1
                THEN 'UNA COMPRA'

            WHEN total_compras BETWEEN 2 AND 5
                THEN '2 A 5 COMPRAS'

            WHEN total_compras BETWEEN 6 AND 20
                THEN '6 A 20 COMPRAS'

            ELSE 'MAS DE 20 COMPRAS'
        END AS segmento_frecuencia

    FROM compras_cliente
)

SELECT
    segmento_frecuencia,

    COUNT(*) AS total_clientes,

    ROUND(
        100.0 * COUNT(*)
        / SUM(COUNT(*)) OVER (),
        2
    ) AS porcentaje_clientes,

    SUM(total_compras)
        AS total_facturas,

    ROUND(
        SUM(compras_brutas_gbp), 2
    ) AS compras_brutas_gbp

FROM segmentacion

GROUP BY
    orden,
    segmento_frecuencia

ORDER BY orden;
