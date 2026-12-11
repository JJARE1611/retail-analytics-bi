
from pathlib import Path
import gc
import pandas as pd

# 1. Configurar la ruta del proyecto
BASE_DIR = Path(__file__).resolve().parent.parent

FILE_PATH = (
    BASE_DIR / "data" / "raw" / "online_retail_II.xlsx"
)

# 2. Verificar el archivo
if not FILE_PATH.exists():
    print("ERROR: No se encontró el dataset.")
    raise SystemExit(1)

print("=== ANÁLISIS DE CALIDAD DE DATOS ===")

# 3. Abrir el archivo Excel
with pd.ExcelFile(FILE_PATH) as excel:

    for hoja in excel.sheet_names:

        print(f"\n{'=' * 50}")
        print(f"ANALIZANDO: {hoja}")
        print(f"{'=' * 50}")

        # 4. Cargar una hoja a la vez
        df = pd.read_excel(
            excel,
            sheet_name=hoja,
            dtype={
                "Invoice": "string",
                "StockCode": "string",
                "Customer ID": "string"
            }
        )

        # 5. Dimensiones
        print("\n1. DIMENSIONES")
        print(f"Filas: {len(df):,}")
        print(f"Columnas: {len(df.columns)}")

        # 6. Valores nulos
        print("\n2. VALORES NULOS")
        print(df.isnull().sum().to_string())

        # 7. Duplicados
        print("\n3. REGISTROS DUPLICADOS")
        duplicados = df.duplicated().sum()
        print(f"Duplicados exactos: {duplicados:,}")

        # 8. Cantidades negativas
        print("\n4. CANTIDADES NEGATIVAS")
        cantidades_negativas = (df["Quantity"] < 0).sum()
        print(f"Registros: {cantidades_negativas:,}")

        # 9. Precios inválidos
        print("\n5. PRECIOS MENORES O IGUALES A CERO")
        precios_invalidos = (df["Price"] <= 0).sum()
        print(f"Registros: {precios_invalidos:,}")

        # 10. Facturas canceladas
        print("\n6. FACTURAS CON PREFIJO C")
        cancelaciones = (
            df["Invoice"]
            .str.startswith("C", na=False)
            .sum()
        )
        print(f"Registros: {cancelaciones:,}")

        # 11. Rango de fechas
        print("\n7. RANGO DE FECHAS")
        print(f"Fecha inicial: {df['InvoiceDate'].min()}")
        print(f"Fecha final: {df['InvoiceDate'].max()}")

        # 12. Resumen de clientes y productos
        print("\n8. INFORMACIÓN GENERAL")
        print(
            f"Clientes identificados: "
            f"{df['Customer ID'].nunique():,}"
        )
        print(
            f"Productos identificados: "
            f"{df['StockCode'].nunique():,}"
        )
        print(
            f"Países identificados: "
            f"{df['Country'].nunique():,}"
        )

        # Liberar memoria antes de la siguiente hoja
        del df
        gc.collect()

print("\n=== ANÁLISIS FINALIZADO ===")
