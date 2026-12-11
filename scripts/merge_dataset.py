
from pathlib import Path
import pandas as pd

# 1. Configuración de rutas
BASE_DIR = Path(__file__).resolve().parent.parent

FILE_PATH = (
    BASE_DIR / "data" / "raw" / "online_retail_II.xlsx"
)

OUTPUT_PATH = (
    BASE_DIR / "data" / "processed" / "retail_unificado.csv"
)

OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

# 2. Definir periodo superpuesto
FECHA_CORTE = pd.Timestamp("2010-12-01")
FIN_SUPERPOSICION = pd.Timestamp("2010-12-10")

print("=== UNIFICACIÓN DE DATOS RETAIL ===")

# 3. Leer las dos hojas
with pd.ExcelFile(FILE_PATH) as excel:

    df_2009 = pd.read_excel(
        excel,
        sheet_name="Year 2009-2010",
        dtype={
            "Invoice": "string",
            "StockCode": "string",
            "Customer ID": "string"
        }
    )

    df_2010 = pd.read_excel(
        excel,
        sheet_name="Year 2010-2011",
        dtype={
            "Invoice": "string",
            "StockCode": "string",
            "Customer ID": "string"
        }
    )

print(f"Registros primera hoja: {len(df_2009):,}")
print(f"Registros segunda hoja: {len(df_2010):,}")

# 4. Identificar el periodo superpuesto
filtro_2009 = (
    (df_2009["InvoiceDate"] >= FECHA_CORTE)
    & (df_2009["InvoiceDate"] < FIN_SUPERPOSICION)
)

filtro_2010 = (
    (df_2010["InvoiceDate"] >= FECHA_CORTE)
    & (df_2010["InvoiceDate"] < FIN_SUPERPOSICION)
)

superpuesto_2009 = df_2009.loc[filtro_2009]
superpuesto_2010 = df_2010.loc[filtro_2010]

# 5. Verificar coincidencias incluyendo repeticiones
columnas = list(df_2009.columns)

conteo_2009 = (
    superpuesto_2009
    .value_counts(subset=columnas, dropna=False)
    .sort_index()
)

conteo_2010 = (
    superpuesto_2010
    .value_counts(subset=columnas, dropna=False)
    .sort_index()
)

coinciden = conteo_2009.equals(conteo_2010)

print("\n=== VALIDACIÓN DEL PERIODO SUPERPUESTO ===")
print(f"Filas primera hoja: {len(superpuesto_2009):,}")
print(f"Filas segunda hoja: {len(superpuesto_2010):,}")
print(f"Coincidencia completa: {coinciden}")

if not coinciden:
    raise SystemExit(
        "ERROR: Los periodos superpuestos no coinciden. "
        "Se detuvo la unificación."
    )

print("VALIDACIÓN EXITOSA")

# 6. Conservar la primera hoja antes del 01/12/2010
df_2009 = df_2009.loc[
    df_2009["InvoiceDate"] < FECHA_CORTE
].copy()

# 7. Registrar la procedencia de los datos
df_2009["origen_hoja"] = "Year 2009-2010"
df_2010["origen_hoja"] = "Year 2010-2011"

# 8. Unificar ambas hojas
df_final = pd.concat(
    [df_2009, df_2010],
    ignore_index=True
)

# 9. Ordenar cronológicamente
df_final = df_final.sort_values(
    by="InvoiceDate",
    kind="stable"
).reset_index(drop=True)

# 10. Exportar archivo consolidado
df_final.to_csv(
    OUTPUT_PATH,
    index=False,
    encoding="utf-8-sig",
    date_format="%Y-%m-%d %H:%M:%S"
)

# 11. Mostrar resultados
print("\n=== RESULTADO FINAL ===")
print(f"Registros unificados: {len(df_final):,}")
print(f"Fecha inicial: {df_final['InvoiceDate'].min()}")
print(f"Fecha final: {df_final['InvoiceDate'].max()}")
print(f"Archivo generado: {OUTPUT_PATH}")

print("\n=== UNIFICACIÓN FINALIZADA ===")
