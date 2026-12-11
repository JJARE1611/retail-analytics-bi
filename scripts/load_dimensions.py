from pathlib import Path
from getpass import getpass
import pandas as pd
import psycopg

BASE_DIR = Path(__file__).resolve().parent.parent

FILE_PATH = (
    BASE_DIR / "data" / "processed" / "retail_clasificado.csv"
)

if not FILE_PATH.exists():
    raise FileNotFoundError(
        f"No se encontró el archivo: {FILE_PATH}"
    )

print("=== CARGA DE DIMENSIONES RETAIL ===")

productos = {}
clientes = set()
paises = set()
fechas = set()

total_registros = 0

# 1. Leer el CSV por bloques
for bloque in pd.read_csv(
    FILE_PATH,
    usecols=[
        "StockCode",
        "Description",
        "Customer ID",
        "Country",
        "InvoiceDate"
    ],
    dtype={
        "StockCode": "string",
        "Description": "string",
        "Customer ID": "string",
        "Country": "string"
    },
    chunksize=100_000,
    encoding="utf-8-sig"
):

    total_registros += len(bloque)

    # 2. Normalizar valores de texto
    for columna in [
        "StockCode",
        "Description",
        "Customer ID",
        "Country"
    ]:
        bloque[columna] = bloque[columna].str.strip()
        bloque[columna] = bloque[columna].replace("", pd.NA)

    # Validar códigos de producto y países
    if bloque["StockCode"].isna().any():
        raise ValueError("Hay productos sin StockCode")

    if bloque["Country"].isna().any():
        raise ValueError("Hay registros sin país")

    # 3. Obtener productos únicos
    productos_bloque = (
        bloque.groupby("StockCode", sort=False)
        ["Description"].first()
    )

    for codigo, descripcion in productos_bloque.items():

        descripcion = (
            str(descripcion)
            if pd.notna(descripcion)
            else None
        )

        if codigo not in productos:
            productos[codigo] = descripcion

        elif productos[codigo] is None:
            productos[codigo] = descripcion

    # 4. Obtener clientes identificados
    clientes.update(
        bloque["Customer ID"]
        .dropna()
        .unique()
        .tolist()
    )

    # 5. Obtener países
    paises.update(
        bloque["Country"]
        .dropna()
        .unique()
        .tolist()
    )

    # 6. Obtener fechas
    fechas_bloque = pd.to_datetime(
        bloque["InvoiceDate"],
        errors="coerce"
    )

    if fechas_bloque.isna().any():
        raise ValueError("Se encontraron fechas inválidas")

    fechas.update(
        fechas_bloque.dt.date.unique().tolist()
    )

    print(f"Registros examinados: {total_registros:,}")

# 7. Verificar cantidad de registros
assert total_registros == 1_044_848, (
    "La cantidad de registros no coincide."
)

print("\n=== DIMENSIONES IDENTIFICADAS ===")
print(f"Productos únicos: {len(productos):,}")
print(f"Clientes identificados: {len(clientes):,}")
print(f"Países: {len(paises):,}")
print(f"Fechas: {len(fechas):,}")

# 8. Preparar registros de fecha
registros_fecha = []

for fecha in sorted(fechas):

    fecha_id = int(fecha.strftime("%Y%m%d"))

    registros_fecha.append((
        fecha_id,
        fecha,
        fecha.year,
        (fecha.month - 1) // 3 + 1,
        fecha.month,
        fecha.day,
        fecha.isoweekday()
    ))

# 9. Conectar a PostgreSQL
password = getpass(
    "\nIngresa tu contraseña de PostgreSQL: "
)

try:
    with psycopg.connect(
        host="localhost",
        port=5432,
        dbname="retail_analytics",
        user="postgres",
        password=password
    ) as conexion:

        with conexion.cursor() as cursor:

            # 10. Insertar dimensión fecha
            cursor.executemany(
                """
                INSERT INTO retail.dim_fecha (
                    fecha_id, fecha, anio, trimestre,
                    mes, dia, dia_semana
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (fecha_id) DO NOTHING;
                """,
                registros_fecha
            )

            print("Dimensión fecha procesada.")

            # 11. Insertar dimensión producto
            cursor.executemany(
                """
                INSERT INTO retail.dim_producto (
                    stock_code, descripcion
                )
                VALUES (%s, %s)
                ON CONFLICT (stock_code) DO NOTHING;
                """,
                sorted(productos.items())
            )

            print("Dimensión producto procesada.")

            # 12. Insertar dimensión cliente
            cursor.executemany(
                """
                INSERT INTO retail.dim_cliente (
                    codigo_cliente
                )
                VALUES (%s)
                ON CONFLICT (codigo_cliente) DO NOTHING;
                """,
                [(cliente,) for cliente in sorted(clientes)]
            )

            print("Dimensión cliente procesada.")

            # 13. Insertar dimensión país
            cursor.executemany(
                """
                INSERT INTO retail.dim_pais (
                    nombre_pais
                )
                VALUES (%s)
                ON CONFLICT (nombre_pais) DO NOTHING;
                """,
                [(pais,) for pais in sorted(paises)]
            )

            print("Dimensión país procesada.")

            # 14. Comprobar los registros cargados
            print("\n=== REGISTROS EN POSTGRESQL ===")

            for tabla in [
                "dim_fecha",
                "dim_producto",
                "dim_cliente",
                "dim_pais"
            ]:
                # Los nombres son una lista fija del proyecto
                cursor.execute(
                    f"SELECT COUNT(*) FROM retail.{tabla}"
                )

                cantidad = cursor.fetchone()[0]
                print(f"{tabla}: {cantidad:,}")

    print("\n=== CARGA FINALIZADA CORRECTAMENTE ===")

except psycopg.Error as error:
    print("\nERROR DURANTE LA CARGA:")
    print(error)
    raise
