
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
FILE_PATH = BASE_DIR / "data" / "raw" / "online_retail_II.xlsx"

columnas = [
    "Invoice", "StockCode", "Description",
    "Quantity", "InvoiceDate", "Price",
    "Customer ID", "Country"
]

periodos_superpuestos = []

print("=== DIAGNÓSTICO DE ANOMALÍAS ===")

with pd.ExcelFile(FILE_PATH) as excel:

    for hoja in excel.sheet_names:

        print(f"\nHOJA: {hoja}")

        df = pd.read_excel(
            excel,
            sheet_name=hoja,
            dtype={
                "Invoice": "string",
                "StockCode": "string",
                "Customer ID": "string"
            }
        )

        # Identificar cancelaciones y cantidades negativas
        cancelada = df["Invoice"].str.startswith(
            "C", na=False
        )

        negativa = df["Quantity"] < 0

        # Cantidades negativas sin prefijo C
        negativas_sin_c = (
            negativa & ~cancelada
        ).sum()

        # Facturas C sin cantidad negativa
        c_sin_negativa = (
            cancelada & ~negativa
        ).sum()

        # Ventas positivas sin cliente identificado
        sin_cliente = (
            df["Customer ID"].isna()
            & (df["Quantity"] > 0)
            & (df["Price"] > 0)
            & ~cancelada
        ).sum()

        print(
            f"Cantidad negativa sin prefijo C: "
            f"{negativas_sin_c:,}"
        )

        print(
            f"Factura C sin cantidad negativa: "
            f"{c_sin_negativa:,}"
        )

        print(
            f"Ventas positivas sin cliente: "
            f"{sin_cliente:,}"
        )

        # Extraer solamente las fechas superpuestas
        inicio = pd.Timestamp("2010-12-01")
        fin = pd.Timestamp("2010-12-09 23:59:59")

        filtro = df["InvoiceDate"].between(
            inicio, fin
        )

        periodo = df.loc[filtro, columnas].copy()

        print(
            f"Registros en fechas superpuestas: "
            f"{len(periodo):,}"
        )

        periodos_superpuestos.append(periodo)

        del df


# Comparar coincidencias incluyendo repeticiones
print("\n=== COMPARACIÓN ENTRE HOJAS ===")

# Contar cuántas veces aparece cada fila
conteo_2009 = (
    periodos_superpuestos[0]
    .value_counts(subset=columnas, dropna=False)
    .rename("n_2009")
    .reset_index()
)

conteo_2010 = (
    periodos_superpuestos[1]
    .value_counts(subset=columnas, dropna=False)
    .rename("n_2010")
    .reset_index()
)

# Comparar los conteos
comparacion = pd.merge(
    conteo_2009,
    conteo_2010,
    on=columnas,
    how="outer"
)

comparacion[["n_2009", "n_2010"]] = (
    comparacion[["n_2009", "n_2010"]]
    .fillna(0)
    .astype(int)
)

# Calcular coincidencias reales
coincidencias = comparacion[
    ["n_2009", "n_2010"]
].min(axis=1).sum()

# Detectar diferencias entre hojas
solo_2009 = (
    comparacion["n_2009"]
    - comparacion["n_2010"]
).clip(lower=0).sum()

solo_2010 = (
    comparacion["n_2010"]
    - comparacion["n_2009"]
).clip(lower=0).sum()

print(f"Coincidencias totales: {coincidencias:,}")
print(f"Registros adicionales en 2009-2010: {solo_2009:,}")
print(f"Registros adicionales en 2010-2011: {solo_2010:,}")

# Verificación final
if solo_2009 == 0 and solo_2010 == 0:
    print("\nVALIDACIÓN EXITOSA")
    print("Ambos periodos contienen los mismos registros.")
else:
    print("\nSE ENCONTRARON DIFERENCIAS")
    print("Es necesario revisar antes de unificar.")

print("\n=== DIAGNÓSTICO FINALIZADO ===")
