# Retail Analytics & Business Intelligence

## Descripción del proyecto

Desarrollo de una solución de Business Intelligence
orientada al análisis de transacciones comerciales
de una empresa de retail.

El proyecto integra procesos ETL con Python,
almacenamiento y modelado dimensional en
PostgreSQL, consultas analíticas SQL y
visualización mediante Power BI.

El objetivo es transformar datos transaccionales
en información útil para la toma de decisiones
comerciales.

## Tecnologías utilizadas

- Python 3.11
- Pandas y NumPy
- PostgreSQL 17
- SQL
- Power BI Desktop
- DAX
- Git y GitHub

## Dataset

**Nombre:** Online Retail II

**Fuente:** UCI Machine Learning Repository

https://archive.ics.uci.edu/dataset/502/online+retail+ii

El dataset contiene transacciones realizadas
entre diciembre de 2009 y diciembre de 2011.

## Arquitectura de la solución

1. Extracción de datos desde Excel.
2. Exploración y diagnóstico de calidad.
3. Limpieza y clasificación mediante Python.
4. Consolidación de periodos superpuestos.
5. Validación de los datos transformados.
6. Carga a PostgreSQL.
7. Construcción de un modelo dimensional.
8. Análisis SQL de indicadores comerciales.
9. Visualización interactiva en Power BI.

## Modelo de datos

Se implementó un modelo estrella compuesto por:

- fact_transaccion
- dim_cliente
- dim_producto
- dim_fecha
- dim_pais

La tabla de hechos almacena las transacciones
y se relaciona con las cuatro dimensiones
mediante claves foráneas.

## Resultados preliminares

- Registros originales: 1,067,371
- Registros consolidados: 1,044,848
- Líneas clasificadas como ventas: 1,019,654
- Ventas brutas: GBP 20,533,741.92
- Cancelaciones: GBP 1,465,677.23
- Ventas ajustadas: GBP 19,068,064.69

Los indicadores corresponden al periodo histórico
analizado y a las reglas de clasificación definidas.

## Análisis desarrollados

- Evolución mensual de ventas.
- Productos con mayores ingresos.
- Productos con mayor volumen de unidades.
- Cancelaciones y operaciones atípicas.
- Frecuencia de compra de clientes.
- Segmentación RFM.
- Distribución geográfica de ventas.
- Proporción monetaria de cancelaciones por país.

## Hallazgos preliminares

- El Reino Unido concentra aproximadamente
  el 84.94% de las ventas ajustadas.

- El segmento VIP representa el 12.96% de
  los clientes identificados y concentra
  aproximadamente el 61.31% de sus compras
  ajustadas.

- Se identificó una venta extraordinaria de
  80,995 unidades que fue cancelada
  completamente doce minutos después.

## Limitaciones

Las ventas ajustadas descuentan las cancelaciones
clasificadas, pero todavía existen movimientos
negativos pendientes de revisión.

El dataset no proporciona información suficiente
para calcular la rentabilidad real por producto.

Los códigos de servicios, cargos especiales
y posibles duplicados requieren reglas
adicionales de clasificación.

## Estructura del repositorio

- `scripts/`: procesos ETL, carga y validación.
- `sql/`: modelo dimensional y análisis SQL.
- `dashboards/`: desarrollo de Power BI.
- `docs/`: documentación técnica y visual.
- `requirements.txt`: dependencias de Python.

Los datasets originales y procesados no se
incluyen en el repositorio.

## Reproducción del proyecto

1. Descargar el dataset desde UCI.
2. Instalar las dependencias de `requirements.txt`.
3. Configurar PostgreSQL.
4. Crear el esquema mediante los scripts SQL.
5. Ejecutar los scripts de exploración y ETL.
6. Cargar dimensiones y transacciones.
7. Ejecutar las consultas analíticas.
8. Conectar Power BI a PostgreSQL.

## Estado del proyecto

**En desarrollo**

Completados:
- Procesos ETL.
- Modelo dimensional.
- Carga de datos en PostgreSQL.
- Análisis SQL.
- Medidas DAX principales.

Pendientes:
- Finalización del dashboard.
- Validaciones y documentación finales.
- Publicación de resultados visuales.
