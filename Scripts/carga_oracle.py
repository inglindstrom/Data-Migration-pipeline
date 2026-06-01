import os
import numpy as np
import pandas as pd
import oracledb


RUTA_PROCESADA = os.path.join("data", "processed", "datos_consolidados.csv")

DB_USER = "system"       
DB_PASSWORD = "yoko"  
DB_DSN = "localhost:1521/FREE"     

def cargar_datos_a_staging():
    # Verificar si el archivo existe
    if not os.path.exists(RUTA_PROCESADA):
        print(f"Error: No se encontró el archivo en {RUTA_PROCESADA}. ¿Corriste el paso 2?")
        return

    # Leer el CSV con Pandas
    df = pd.read_csv(RUTA_PROCESADA)
    
    # Reemplazar NaN de Pandas por None de Python
    # Oracle entiende 'None' como un valor NULL de base de datos.
    df = df.replace({np.nan: None})

    
    registros = list(df.itertuples(index=False, name=None))

    print(f"Conectando a Oracle Database 23ai...")
    try:
        # Establecer la conexión en modo Thin (nativo de Python, ultra rápido)
        connection = oracledb.connect(user=DB_USER, password=DB_PASSWORD, dsn=DB_DSN)
        cursor = connection.cursor()

        print("Limpiando la tabla de Staging antes de la nueva carga...")
        cursor.execute("TRUNCATE TABLE STG_NUEVAS_TRANSACCIONES")

        # Preparar el query de inserción masiva
        insert_query = """
            INSERT INTO STG_NUEVAS_TRANSACCIONES (
                id_transaccion, cuenta_origen, cuenta_destino, monto, 
                fecha_transaccion, categoria_monto, referencia_prestamo, comentario_limpio
            ) VALUES (:1, :2, :3, :4, :5, :6, :7, :8)
        """

        print(f"Insertando {len(registros)} registros en STG_NUEVAS_TRANSACCIONES...")
        # executemany  inserta  filas en un solo viaje a la BD
        cursor.executemany(insert_query, registros)
        
        # Confirmar la transacción en la base de datos
        connection.commit()
        print("¡Carga masiva en Staging completada con éxito!")

    except Exception as e:
        print(f"Error durante la carga a la base de datos: {e}")
        if 'connection' in locals():
            connection.rollback() # Si hay error, deshace los cambios para evitar datos corruptos
    finally:
        # Cerrar conexiones p/ liberar memoria en el servidor
        if 'cursor' in locals():
            cursor.close()
        if 'connection' in locals():
            connection.close()
        print("Conexión con Oracle cerrada.")

if __name__ == "__main__":
    cargar_datos_a_staging()