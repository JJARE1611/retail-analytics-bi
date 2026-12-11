
import psycopg
from getpass import getpass

# Configuración de PostgreSQL
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "dbname": "retail_analytics",
    "user": "postgres"
}

# Solicitar contraseña sin guardarla en el código
password = getpass("Ingresa tu contraseña de PostgreSQL: ")

try:
    with psycopg.connect(
        **DB_CONFIG,
        password=password
    ) as conexion:

        with conexion.cursor() as cursor:
            cursor.execute("""
                SELECT current_database(), current_user;
            """)

            resultado = cursor.fetchone()

            print("\nConexión exitosa a PostgreSQL")
            print(f"Base de datos: {resultado[0]}")
            print(f"Usuario: {resultado[1]}")

except psycopg.OperationalError as error:
    print("\nError al conectar con PostgreSQL")
    print(error)
