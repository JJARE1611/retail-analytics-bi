
from pathlib import Path
import pandas as pd
import numpy as np

BASE_DIR = Path(__file__).resolve().parent.parent

FILE_PATH = (
    BASE_DIR / "data" / "processed" / "retail_clasificado.csv"
)

print("=== VALIDACIÓN DE DATOS RETAIL ===")

# 1. Cargar dataset clasificado
df = pd.read_csv(
    FILE_PATH,
    dtype={
        "Invoice": "string",
        "StockCode": "string",
        "Customer ID": "string"
    },
    parse_dates=["InvoiceDate"],
    low_memory=False
)

# 2. Validar cantidad de registros
print("\n1. VALIDACIÓN DE REGISTROS")

total = len(df)
esperado = 1_044_848

assert total == esperado, (
    f"ERROR: Se esperaban {esperado:,} registros, "
    f"pero se encontraron {total:,}"
)

print(f"Total de registros: {total:,}")
print("VALIDACIÓN EXITOSA")

# 3. Validar categorías
print("\n2. VALIDACIÓN DE CLASIFICACIÓN")

categorias_validas = {
    "VENTA",
    "CANCELACION",
    "NEGATIVA_SIN_C_REVISION",
    "FACTURA_C_INCONSISTENTE",
    "PRECIO_NO_POSITIVO",
    "DATOS_NUMERICOS_INCOMPLETOS",
    "CANTIDAD_NO_POSITIVA",
    "OTRA_REVISION"
}

categorias_encontradas = set(
    df["tipo_transaccion"].dropna().unique()
)

assert df["tipo_transaccion"].notna().all(), (
    "ERROR: Hay transacciones sin clasificar"
)

assert categorias_encontradas.issubset(
    categorias_validas
), "ERROR: Hay categorías desconocidas"

print("Todas las transacciones tienen categoría válida.")
print("VALIDACIÓN EXITOSA")

# 4. Validar ventas
print("\n3. VALIDACIÓN DE VENTAS")

ventas = df["tipo_transaccion"] == "VENTA"

factura_c = (
    df["Invoice"]
    .str.upper()
    .str.startswith("C", na=False)
)

ventas_invalidas = (
    ventas
    & (
        (df["Quantity"] <= 0)
        | (df["Price"] <= 0)
        | factura_c
        | df["Quantity"].isna()
        | df["Price"].isna()
    )
)

assert ventas_invalidas.sum() == 0, (
    "ERROR: Existen ventas clasificadas incorrectamente"
)

print(f"Ventas verificadas: {ventas.sum():,}")
print("VALIDACIÓN EXITOSA")

# 5. Validar importes
print("\n4. VALIDACIÓN DE IMPORTES")

# Solo las ventas deben tener importe_venta
importe_fuera_de_ventas = (
    df.loc[~ventas, "importe_venta"]
    .notna()
    .sum()
)

assert importe_fuera_de_ventas == 0, (
    "ERROR: Hay importes de venta en otras categorías"
)

assert df.loc[ventas, "importe_venta"].notna().all(), (
    "ERROR: Existen ventas sin importe"
)

# Recalcular los importes desde cantidad y precio
importe_calculado = (
    df.loc[ventas, "Quantity"]
    * df.loc[ventas, "Price"]
)

importe_guardado = df.loc[
    ventas, "importe_venta"
]

assert np.allclose(
    importe_calculado.to_numpy(),
    importe_guardado.to_numpy(),
    rtol=0,
    atol=0.000001
), "ERROR: Los importes no coinciden"

total_ventas = importe_guardado.sum()

print(f"Importe validado: £{total_ventas:,.2f}")
print("VALIDACIÓN EXITOSA")

# 6. Validar fechas
print("\n5. VALIDACIÓN DE FECHAS")

assert df["InvoiceDate"].notna().all(), (
    "ERROR: Existen fechas inválidas"
)

print(f"Fecha inicial: {df['InvoiceDate'].min()}")
print(f"Fecha final: {df['InvoiceDate'].max()}")
print("VALIDACIÓN EXITOSA")

# 7. Resultado final
print("\n=== VALIDACIÓN FINALIZADA ===")
print("Todos los controles se ejecutaron correctamente.")
