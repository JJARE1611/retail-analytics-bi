SELECT
    DATE_TRUNC('month', fecha_hora)::DATE
        AS mes,

    COUNT(*) AS lineas_venta,

    COUNT(DISTINCT invoice)
        AS total_facturas,

    SUM(quantity)
        AS unidades_vendidas,

    ROUND(SUM(importe_venta), 2)
        AS ventas_brutas_gbp,

    ROUND(
        SUM(importe_venta)
        / NULLIF(COUNT(DISTINCT invoice), 0),
        2
    ) AS ticket_promedio_gbp

FROM retail.fact_transaccion

WHERE tipo_transaccion = 'VENTA'

GROUP BY
    DATE_TRUNC('month', fecha_hora)::DATE

ORDER BY mes;

-- ==========================================
-- TOP 5 MESES CON MAYORES VENTAS
-- ==========================================

SELECT
    DATE_TRUNC('month', fecha_hora)::DATE
        AS mes,

    COUNT(DISTINCT invoice)
        AS total_facturas,

    SUM(quantity)
        AS unidades_vendidas,

    ROUND(SUM(importe_venta), 2)
        AS ventas_brutas_gbp

FROM retail.fact_transaccion

WHERE tipo_transaccion = 'VENTA'

-- Excluir diciembre de 2011 por estar incompleto
AND fecha_hora < '2011-12-01'

GROUP BY
    DATE_TRUNC('month', fecha_hora)::DATE

ORDER BY ventas_brutas_gbp DESC

LIMIT 5;


-- ==========================================
-- TOP 10 PRODUCTOS POR INGRESOS
-- ==========================================

SELECT
    p.stock_code AS codigo_producto,

    p.descripcion AS producto,

    COUNT(DISTINCT f.invoice)
        AS facturas,

    SUM(f.quantity)
        AS unidades_vendidas,

    ROUND(SUM(f.importe_venta), 2)
        AS ventas_brutas_gbp

FROM retail.fact_transaccion f

INNER JOIN retail.dim_producto p
    ON f.producto_id = p.producto_id

WHERE f.tipo_transaccion = 'VENTA'

GROUP BY
    p.producto_id,
    p.stock_code,
    p.descripcion

ORDER BY
    ventas_brutas_gbp DESC

LIMIT 10;


-- ==========================================
-- ANALISIS DE CODIGOS ESPECIALES
-- ==========================================

SELECT
    p.stock_code AS codigo_producto,

    p.descripcion AS descripcion,

    COUNT(*) AS lineas_venta,

    COUNT(DISTINCT f.invoice)
        AS total_facturas,

    SUM(f.quantity)
        AS unidades_vendidas,

    MAX(f.quantity)
        AS cantidad_maxima_por_linea,

    ROUND(SUM(f.importe_venta), 2)
        AS ventas_brutas_gbp

FROM retail.fact_transaccion f

INNER JOIN retail.dim_producto p
    ON f.producto_id = p.producto_id

WHERE f.tipo_transaccion = 'VENTA'

AND p.stock_code IN (
    'M', 'DOT', 'POST', '23843'
)

GROUP BY
    p.stock_code,
    p.descripcion

ORDER BY ventas_brutas_gbp DESC;


-- ==========================================
-- INVESTIGACION DE VALOR ATIPICO
-- ==========================================

SELECT
    f.invoice AS numero_factura,

    f.fecha_hora AS fecha_transaccion,

    p.stock_code AS codigo_producto,

    p.descripcion AS producto,

    f.quantity AS cantidad,

    f.price AS precio_unitario,

    ROUND(f.importe_venta, 2)
        AS importe_total_gbp,

    c.codigo_cliente AS cliente,

    pa.nombre_pais AS pais,

    f.posible_duplicado,

    f.origen_hoja

FROM retail.fact_transaccion f

INNER JOIN retail.dim_producto p
    ON f.producto_id = p.producto_id

INNER JOIN retail.dim_cliente c
    ON f.cliente_id = c.cliente_id

INNER JOIN retail.dim_pais pa
    ON f.pais_id = pa.pais_id

WHERE p.stock_code = '23843'

AND f.tipo_transaccion = 'VENTA'

ORDER BY f.importe_venta DESC;


-- ==========================================
-- VERIFICAR POSIBLE CANCELACION
-- ==========================================

SELECT
    f.invoice AS numero_factura,

    f.fecha_hora AS fecha_transaccion,

    p.stock_code AS codigo_producto,

    p.descripcion AS producto,

    c.codigo_cliente AS cliente,

    f.quantity AS cantidad,

    f.price AS precio_unitario,

    ROUND(
        f.quantity * f.price, 2
    ) AS importe_con_signo_gbp,

    f.tipo_transaccion,

    f.posible_duplicado

FROM retail.fact_transaccion f

INNER JOIN retail.dim_producto p
    ON f.producto_id = p.producto_id

INNER JOIN retail.dim_cliente c
    ON f.cliente_id = c.cliente_id

WHERE p.stock_code = '23843'
AND c.codigo_cliente = '16446'

ORDER BY f.fecha_hora ASC;



-- ==========================================
-- TOP 10 PRODUCTOS AJUSTADOS POR CANCELACIONES
-- ==========================================

SELECT
    p.stock_code AS codigo_producto,

    p.descripcion AS producto,

    COUNT(*) FILTER (
        WHERE f.tipo_transaccion = 'VENTA'
    ) AS lineas_venta,

    SUM(
        CASE
            WHEN f.tipo_transaccion = 'VENTA'
            THEN f.quantity
            ELSE 0
        END
    ) AS unidades_brutas,

    SUM(
        CASE
            WHEN f.tipo_transaccion = 'CANCELACION'
            THEN ABS(f.quantity)
            ELSE 0
        END
    ) AS unidades_canceladas,

    SUM(f.quantity)
        AS unidades_ajustadas,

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

INNER JOIN retail.dim_producto p
    ON f.producto_id = p.producto_id

WHERE f.tipo_transaccion IN (
    'VENTA',
    'CANCELACION'
)

AND p.stock_code NOT IN (
    'M',
    'DOT',
    'POST'
)

GROUP BY
    p.producto_id,
    p.stock_code,
    p.descripcion

ORDER BY
    ventas_ajustadas_gbp DESC

LIMIT 10;


-- ==========================================
-- TOP 10 PRODUCTOS POR UNIDADES AJUSTADAS
-- ==========================================

SELECT
    p.stock_code AS codigo_producto,

    p.descripcion AS producto,

    SUM(
        CASE
            WHEN f.tipo_transaccion = 'VENTA'
            THEN f.quantity
            ELSE 0
        END
    ) AS unidades_brutas,

    SUM(
        CASE
            WHEN f.tipo_transaccion = 'CANCELACION'
            THEN ABS(f.quantity)
            ELSE 0
        END
    ) AS unidades_canceladas,

    SUM(f.quantity) AS unidades_ajustadas,

    ROUND(
        SUM(f.quantity * f.price), 2
    ) AS ventas_ajustadas_gbp

FROM retail.fact_transaccion f

INNER JOIN retail.dim_producto p
    ON f.producto_id = p.producto_id

WHERE f.tipo_transaccion IN (
    'VENTA',
    'CANCELACION'
)

AND p.stock_code NOT IN (
    'M',
    'DOT',
    'POST'
)

GROUP BY
    p.producto_id,
    p.stock_code,
    p.descripcion

HAVING SUM(f.quantity) > 0

ORDER BY
    unidades_ajustadas DESC

LIMIT 10;


-- ==========================================
-- ANALISIS DE CANCELACIONES DEL PRODUCTO 84347
-- ==========================================

SELECT
    f.price AS precio_unitario,

    COUNT(*) AS lineas_canceladas,

    SUM(ABS(f.quantity))
        AS unidades_canceladas,

    MAX(ABS(f.quantity))
        AS cantidad_maxima_por_linea,

    ROUND(
        SUM(ABS(f.quantity * f.price)), 2
    ) AS importe_cancelado_gbp

FROM retail.fact_transaccion f

INNER JOIN retail.dim_producto p
    ON f.producto_id = p.producto_id

WHERE p.stock_code = '84347'

AND f.tipo_transaccion = 'CANCELACION'

GROUP BY
    f.price

ORDER BY
    unidades_canceladas DESC;
