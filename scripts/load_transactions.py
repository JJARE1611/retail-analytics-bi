
from pathlib import Path
from getpass import getpass

import pandas as pd
import psycopg

BASE_DIR = Path(__file__).resolve().parent.parent

FILE_PATH = (
    BASE_DIR / "data" / "processed" / "retail_clasificado.csv"
)

TOTAL_ESPERADO = 1_044_848
TAMANIO_BLOQUE = 25_000

if not FILE_PATH.exists():
    raise FileNotFoundError(FILE_PATH)

print("=== CARGA DE TRANSACCIONES RETAIL ===")

password = getpass(
    "Ingresa tu contraseña de PostgreSQL: "
)

# Convierte los indicadores del CSV en booleanos.
def convertir_booleano(serie, nombre):
    resultado = (
        serie.astype("string")
        .str.strip()
        .str.lower()
        .map({"true": True, "false": False})
    )

    if resultado.isna().any():
        raise ValueError(
            f"Hay valores booleanos inválidos en {nombre}"
        )

    return resultado


with psycopg.connect(
    host="localhost",
    port=5432,
    dbname="retail_analytics",
    user="postgres",
    password=password
) as conexion:

    with conexion.cursor() as cursor:

        # 1. Evitar cargas duplicadas
        cursor.execute(
            "SELECT COUNT(*) FROM retail.fact_transaccion"
        )

        registros_existentes = cursor.fetchone()[0]

        if registros_existentes != 0:
            raise RuntimeError(
                "La tabla de hechos ya contiene registros. "
                "Se detuvo la carga para evitar duplicados."
            )

        # 2. Obtener las claves de las dimensiones
        cursor.execute(
            "SELECT producto_id, stock_code "
            "FROM retail.dim_producto"
        )

        productos = {
            codigo: identificador
            for identificador, codigo in cursor.fetchall()
        }

        cursor.execute(
            "SELECT cliente_id, codigo_cliente "
            "FROM retail.dim_cliente"
        )

        clientes = {
            codigo: identificador
            for identificador, codigo in cursor.fetchall()
        }

        cursor.execute(
            "SELECT pais_id, nombre_pais "
            "FROM retail.dim_pais"
        )

        paises = {
            nombre: identificador
            for identificador, nombre in cursor.fetchall()
        }

        cursor.execute(
            "SELECT fecha_id FROM retail.dim_fecha"
        )

        fechas = {
            fila[0] for fila in cursor.fetchall()
        }

        print("\nDimensiones cargadas en memoria.")

        # 3. Preparar la carga masiva
        consulta_copy = """
            COPY retail.fact_transaccion (
                fila_fuente,
                fecha_id,
                producto_id,
                cliente_id,
                pais_id,
                invoice,
                quantity,
                price,
                importe_venta,
                tipo_transaccion,
                cliente_no_identificado,
                descripcion_faltante,
                posible_duplicado,
                origen_hoja,
                fecha_hora
            )
            FROM STDIN
        """

        total_cargado = 0

        with cursor.copy(consulta_copy) as copia:

            # 4. Leer y procesar el CSV por bloques
            for bloque in pd.read_csv(
                FILE_PATH,
                chunksize=TAMANIO_BLOQUE,
                encoding="utf-8-sig",
                dtype={
                    "Invoice": "string",
                    "StockCode": "string",
                    "Customer ID": "string",
                    "Country": "string"
                },
                low_memory=False
            ):

                # Normalizar identificadores
                bloque["StockCode"] = (
                    bloque["StockCode"].str.strip()
                )

                bloque["Country"] = (
                    bloque["Country"].str.strip()
                )

                bloque["Customer ID"] = (
                    bloque["Customer ID"]
                    .str.strip()
                    .replace("", pd.NA)
                    .fillna("SIN_IDENTIFICAR")
                )

                # Preparar fecha y hora
                bloque["fecha_hora"] = pd.to_datetime(
                    bloque["InvoiceDate"],
                    errors="coerce"
                )

                if bloque["fecha_hora"].isna().any():
                    raise ValueError(
                        "Se encontraron fechas inválidas."
                    )

                bloque["fecha_id"] = (
                    bloque["fecha_hora"]
                    .dt.strftime("%Y%m%d")
                    .astype(int)
                )

                # Relacionar claves de dimensiones
                bloque["producto_id"] = (
                    bloque["StockCode"].map(productos)
                )

                bloque["cliente_id"] = (
                    bloque["Customer ID"].map(clientes)
                )

                bloque["pais_id"] = (
                    bloque["Country"].map(paises)
                )

                # Comprobar relaciones
                for columna in [
                    "producto_id",
                    "cliente_id",
                    "pais_id"
                ]:
                    if bloque[columna].isna().any():
                        raise ValueError(
                            f"Hay claves faltantes en {columna}"
                        )

                if not bloque["fecha_id"].isin(fechas).all():
                    raise ValueError(
                        "Hay fechas que no existen "
                        "en dim_fecha."
                    )

                # Normalizar indicadores
                for columna in [
                    "cliente_no_identificado",
                    "descripcion_faltante",
                    "posible_duplicado"
                ]:
                    bloque[columna] = convertir_booleano(
                        bloque[columna], columna
                    )

                # Identificador de cada fila original
                bloque["fila_fuente"] = range(
                    total_cargado + 1,
                    total_cargado + len(bloque) + 1
                )

                columnas_carga = [
                    "fila_fuente",
                    "fecha_id",
                    "producto_id",
                    "cliente_id",
                    "pais_id",
                    "Invoice",
                    "Quantity",
                    "Price",
                    "importe_venta",
                    "tipo_transaccion",
                    "cliente_no_identificado",
                    "descripcion_faltante",
                    "posible_duplicado",
                    "origen_hoja",
                    "fecha_hora"
                ]

                # 5. Enviar registros a PostgreSQL
                for fila in bloque[
                    columnas_carga
                ].itertuples(index=False, name=None):

                    (
                        id_fila, fecha_id, producto_id,
                        cliente_id, pais_id, factura,
                        cantidad, precio, importe, tipo,
                        sin_cliente, sin_descripcion,
                        duplicado, origen, fecha_hora
                    ) = fila

                    copia.write_row((
                        int(id_fila),
                        int(fecha_id),
                        int(producto_id),
                        int(cliente_id),
                        int(pais_id),
                        str(factura),
                        int(cantidad),
                        float(precio),
                        None if pd.isna(importe)
                        else float(importe),
                        str(tipo),
                        bool(sin_cliente),
                        bool(sin_descripcion),
                        bool(duplicado),
                        str(origen),
                        fecha_hora.to_pydatetime()
                    ))

                total_cargado += len(bloque)

                print(
                    f"Registros enviados: "
                    f"{total_cargado:,}"
                )

        # 6. Verificar total antes de confirmar
        cursor.execute(
            "SELECT COUNT(*) FROM retail.fact_transaccion"
        )

        total_postgresql = cursor.fetchone()[0]

        if total_postgresql != TOTAL_ESPERADO:
            raise ValueError(
                f"Se esperaban {TOTAL_ESPERADO:,} filas, "
                f"pero PostgreSQL tiene "
                f"{total_postgresql:,}."
            )

        print("\n=== VALIDACIÓN FINAL ===")
        print(f"Registros en PostgreSQL: {total_postgresql:,}")
        print("VALIDACIÓN EXITOSA")

# La transacción se confirma al salir correctamente.

print("\n=== CARGA FINALIZADA CORRECTAMENTE ===")
