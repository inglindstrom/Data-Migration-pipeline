import os
import subprocess
import oracledb
from dotenv import load_dotenv

# Configuración de la base de datos 
load_dotenv()
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_DSN = os.getenv("DB_DSN")

def ejecutar_paso_2_limpieza():
    print("\n== Ejecutando limpieza de archivos crudos en Python =")
    try:
        #  limpieza con subprocess
        subprocess.run(["python", "scripts/limpieza_crudos.py"], check=True)
        print("-> Paso 2 completado con éxito.")
    except Exception as e:
        print(f"Error en Paso 2: {e}")
        return False
    return True

def ejecutar_paso_4_carga_staging():
    print("\n=== PASO 4: Iniciando carga masiva a Oracle (Staging) ===")
    try:
        subprocess.run(["python", "scripts/carga_oracle.py"], check=True)
        print("-> Paso 4 completado con éxito.")
    except Exception as e:
        print(f"Error en Paso 4: {e}")
        return False
    return True

def ejecutar_paso_5_merge_y_control():
    print("\n=== PASO 5: Ejecutando MERGE y Reporte de Control en Base de Datos ===")
    
    ruta_sql = os.path.join("scripts", "02_dw_rewrite_and_validate.sql")
    if not os.path.exists(ruta_sql):
        print(f"Error: No se encuentra el archivo SQL en {ruta_sql}")
        return

    # 1. Leer archivo y limpiar
    lineas_limpias = []
    with open(ruta_sql, "r", encoding="utf-8") as f:
        for linea in f:
            linea_stripped = linea.strip()
            if not linea_stripped or linea_stripped.startswith("--"):
                continue
            if "--" in linea_stripped:
                linea_stripped = linea_stripped.split("--")[0].strip()
            lineas_limpias.append(linea_stripped)

    sql_completo = " ".join(lineas_limpias)
    commands = [cmd.strip() for cmd in sql_completo.split(";") if cmd.strip()]

    # 2. en oracle
    try:
        connection = oracledb.connect(user=DB_USER, password=DB_PASSWORD, dsn=DB_DSN)
        cursor = connection.cursor()

        for cmd in commands:
            
            es_select = cmd.upper().strip().startswith("SELECT")
            
            if es_select:
                print(f"Generando Reporte de Control...")
                cursor.execute(cmd)
                
                
                if cursor.description:
                    columnas = [col[0] for col in cursor.description]
                    filas = cursor.fetchall()
                    print("\n📊 --- REPORTE DE CONTROL DE CALIDAD (DATA QUALITY) ---")
                    print(f"{columnas[0]:<30} | {columnas[1]:<20} | {columnas[2]:<20} | {columnas[3]:<15}")
                    print("-" * 95)
                    for fila in filas:
                        print(f"{str(fila[0]):<30} | {str(fila[1]):<20} | {str(fila[2]):<20} | {str(fila[3]):<15}")
                    print("-" * 95)
            else:
                print(f"Ejecutando proceso de transformación (MERGE) en Oracle...")
                cursor.execute(cmd)
        
        connection.commit()
        print("-> Proceso DW Finalizado exitosamente.")

    except Exception as e:
        print(f"❌ Error ejecutando lógica en la base de datos: {e}")
    finally:
        if 'cursor' in locals(): cursor.close()
        if 'connection' in locals(): connection.close()
def orquestar_etl():
    print("=========================================================")
    print("🚀 INICIANDO ORQUESTADOR AUTOMÁTICO DEL PIPELINE ETL BANCARIO")
    print("=========================================================")
    
    if ejecutar_paso_2_limpieza():
        if ejecutar_paso_4_carga_staging():
            ejecutar_paso_5_merge_y_control()
            
    print("\n=========================================================")
    print("🏁 PIPELINE FINALIZADO - DATOS MIGRADOS Y AUDITADOS")
    print("=========================================================")

if __name__ == "__main__":
    orquestar_etl()