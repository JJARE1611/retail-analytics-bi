
from pathlib import Path
import pandas as pd

# 1. Ubicación del proyecto
BASE_DIR = Path(__file__).resolve().parent.parent

# 2. Ruta del dataset
FILE_PATH = BASE_DIR / "data" / "raw" / "online_retail_II.xlsx"

# 3. Verificar si existe
if not FILE_PATH.exists():
    print("ERROR: No se encontró el dataset.")
    print(f"Ruta esperada: {FILE_PATH}")
    raise SystemExit(1)

print("=== EXPLORACIÓN DEL DATASET ===")

# 4. Abrir el archivo Excel
with pd.ExcelFile(FILE_PATH) as excel:

    # 5. Mostrar las hojas disponibles
    print("\nHojas disponibles:")
    print(excel.sheet_names)

    # 6. Explorar cada hoja
    for hoja in excel.sheet_names:

        print(f"\n=== HOJA: {hoja} ===")

        # Leer solamente 5 registros
        df = pd.read_excel(
            excel,
            sheet_name=hoja,
            nrows=5
        )

        # Mostrar columnas
        print("\nColumnas:")
        print(df.columns.tolist())

        # Mostrar los primeros registros
        print("\nPrimeros 5 registros:")
        print(df.to_string(index=False))

        # Mostrar tipos de datos
        print("\nTipos de datos:")
        print(df.dtypes)

print("\n=== EXPLORACIÓN FINALIZADA ===")
