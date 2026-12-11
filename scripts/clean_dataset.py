
from pathlib import Path
import pandas as pd
import numpy as np

# 1. Configuración de rutas
BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_PATH = (
    BASE_DIR / "data" / "processed" / "retail_unificado.csv"
)

OUTPUT_PATH = (
    BASE_DIR / "data" / "processed" / "retail_clasificado.csv"
)

print("=== LIMPIEZA Y CLASIFICACIÓN RETAIL ===")

# 2. Cargar datos consolidados
df = pd.read_csv(
    INPUT_PATH,
    dtype={
        "Invoice": "string",
        "StockCode": "string",
        "Customer ID": "string"
    },
    parse_dates=["InvoiceDate"],
    low_memory=False
)

filas_originales = len(df)

print(f"\nRegistros originales: {filas_originales:,}")

# 3. Normalizar identificadores
df["Invoice"] = df["Invoice"].str.strip()
df["StockCode"] = df["StockCode"].str.strip()
df["Customer ID"] = df["Customer ID"].str.strip()

# 4. Convertir columnas numéricas
df["Quantity"] = pd.to_numeric(
    df["Quantity"], errors="coerce"
)

df["Price"] = pd.to_numeric(
    df["Price"], errors="coerce"
)

# 5. Detectar información faltante
df["cliente_no_identificado"] = (
    df["Customer ID"].isna()
    | df["Customer ID"].eq("")
)

df["descripcion_faltante"] = (
    df["Description"].isna()
    | df["Description"].fillna("").str.strip().eq("")
)

# 6. Detectar facturas con prefijo C
es_cancelacion = (
    df["Invoice"].str.upper()
    .str.startswith("C", na=False)
)

# 7. Detectar cantidades negativas
cantidad_negativa = df["Quantity"] < 0

# 8. Detectar precios no positivos
precio_no_positivo = df["Price"] <= 0

# 9. Clasificar las transacciones
condiciones = [
    es_cancelacion & cantidad_negativa,
    es_cancelacion,
    cantidad_negativa,
    df["Quantity"].isna() | df["Price"].isna(),
    df["Quantity"] <= 0,
    precio_no_positivo,
    (df["Quantity"] > 0) & (df["Price"] > 0)
]

categorias = [
    "CANCELACION",
    "FACTURA_C_INCONSISTENTE",
    "NEGATIVA_SIN_C_REVISION",
    "DATOS_NUMERICOS_INCOMPLETOS",
    "CANTIDAD_NO_POSITIVA",
    "PRECIO_NO_POSITIVO",
    "VENTA"
]

df["tipo_transaccion"] = np.select(
    condiciones,
    categorias,
    default="OTRA_REVISION"
)

# 10. Calcular el importe de ventas válidas
# Las demás operaciones quedan sin importe de venta.
df["importe_venta"] = (
    df["Quantity"] * df["Price"]
).where(df["tipo_transaccion"] == "VENTA")

# 11. Identificar posibles duplicados exactos
columnas_originales = [
    "Invoice", "StockCode", "Description",
    "Quantity", "InvoiceDate", "Price",
    "Customer ID", "Country"
]

df["posible_duplicado"] = df.duplicated(
    subset=columnas_originales,
    keep=False
)

# 12. Validar que no se perdieron registros
assert len(df) == filas_originales, (
    "ERROR: Cambió la cantidad de registros."
)

# 13. Guardar archivo clasificado
df.to_csv(
    OUTPUT_PATH,
    index=False,
    encoding="utf-8-sig",
    date_format="%Y-%m-%d %H:%M:%S"
)

# 14. Mostrar resultados
print("\n=== CLASIFICACIÓN DE TRANSACCIONES ===")

resumen = df["tipo_transaccion"].value_counts()
print(resumen.to_string())

print("\n=== INDICADORES GENERALES ===")

print(f"Registros procesados: {len(df):,}")

print(
    "Clientes no identificados: "
    f"{df['cliente_no_identificado'].sum():,}"
)

print(
    "Descripciones faltantes: "
    f"{df['descripcion_faltante'].sum():,}"
)

print(
    "Registros marcados como posibles duplicados: "
    f"{df['posible_duplicado'].sum():,}"
)

print(
    "Importe de ventas brutas válidas (GBP): "
    f"{df['importe_venta'].sum():,.2f}"
)

print(f"\nArchivo generado: {OUTPUT_PATH}")

print("\n=== CLASIFICACIÓN FINALIZADA ===")
