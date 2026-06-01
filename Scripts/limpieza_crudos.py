import os
import re
import numpy as np 
import pandas as pd 

#Defino rutas de archivos
RUTA_CSV = os.path.join("data", "raw_transacciones.csv")
RUTA_TXT = os.path.join("data", "raw_comentarios.txt")

def procesar_datos_estructurados(ruta_csv):
    print("--Procesando Datos Estructurados (CSV)--")
    df = pd.read_csv(ruta_csv)

    #remplazo montos vacios o ceros con NaN
    df["monto"] = pd.to_numeric(df["monto"], errors="coerce")
    df["monto"] = np.where(df["monto"] <= 0, np.nan, df["monto"])
    
    #clasificacion de transacciones por rango d riesgo o monto
    #si es mayor a 1 millon gs es "alto valor", si NaN "requiere revision"
    condiciones = [np.isnan(df["monto"]), df["monto"] >= 1000000]
    resultados = ["Requiere Revision", "Alto Valor"]

    df["categoria_monto"] = np.select(condiciones, resultados, default="Estandar")

    #Eliminar duplicados exacto
    df = df.drop_duplicates(
        subset=["id_transaccion", "fecha_transaccion"], keep="last"
    )
    print(df)

    return df

def procesar_datos_no_estructurados(ruta_txt):
    print("--Procesando Datos No Estructurados (TXT) --")
    datos_comentarios =[]

    #leer el txt linea por linea
    with open(ruta_txt, "r", encoding="utf-8") as file:
        for linea in file:
            # RegEx: Extraer el ID de transacción dentro de los corchetes 
            match_tx = re.search(r"\[REG-(TX\d+)\]", linea)
            # RegEx: Extraer la referencia del prestamo
            match_ref = re.search(r"REF-(\d+)", linea)

            id_tx = match_tx.group(1) if match_tx else None
            ref_prestamo = match_ref.group(1) if match_ref else np.nan

            datos_comentarios.append(
                {
                    "id_transaccion": id_tx,
                    "referencia_prestamo": ref_prestamo,
                    "comentario_limpio": linea.strip(),
                }
            )
    #convertir la lista a un dataframe de pandas pd
    df_txt = pd.DataFrame(datos_comentarios)
    print(df_txt)
    return df_txt 

def main():
    #limpiezas 
    df_transacciones = procesar_datos_estructurados(RUTA_CSV)
    df_comentarios = procesar_datos_no_estructurados(RUTA_TXT)

    print("\n--Consolidacion Final de fuentes (Merge)--")
    #unir el csv limpio con datos del txt con left join
    df_final = pd.merge(
        df_transacciones, df_comentarios, on="id_transaccion", how="left"
    )

    print(df_final)
    #guardar resultados intermedio en folder "processed"
    os.makedirs(os.path.join("data", "processed"), exist_ok=True)
    df_final.to_csv(
        os.path.join("data", "processed", "datos_consolidados.csv"), index=False
    )
    print("\n Archivo guardado en data/processed/")

if __name__ == "__main__":
    main()

