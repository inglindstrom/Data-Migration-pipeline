-- MERGE CON DEDUPLICACIÓN EN VUELO
MERGE INTO DW_TRANSACCIONES_FINALES destino
USING (
    --  CTE y ROW_NUMBER() para ver si en STG vinieron 
    -- duplicados con la misma clave, nos quedemos con el registro más reciente.
    WITH datos_unicos AS (
        SELECT 
            id_transaccion,
            cuenta_origen,
            cuenta_destino,
            monto,
            -- Convertimos el text del CSV a tipo DATE nativo de Oracle
            TO_DATE(fecha_transaccion, 'YYYY-MM-DD HH24:MI:SS') as fecha_tx_date,
            categoria_monto,
            referencia_prestamo,
            comentario_limpio,
            ROW_NUMBER() OVER (
                PARTITION BY id_transaccion 
                ORDER BY fecha_transaccion DESC
            ) as ranking
        FROM STG_NUEVAS_TRANSACCIONES
    )
    SELECT * FROM datos_unicos WHERE ranking = 1
) origen
ON (destino.id_transaccion = origen.id_transaccion)

-- SI EL ID YA EXISTE: Actualizamos monto y la fecha 
WHEN MATCHED THEN
    UPDATE SET 
        destino.monto = origen.monto,
        destino.categoria_monto = origen.categoria_monto,
        destino.fecha_actualizacion = SYSDATE

-- SI ID = NUEVO: Lo insertamos completo
WHEN NOT MATCHED THEN
    INSERT (id_transaccion, cuenta_origen, cuenta_destino, monto, fecha_transaccion, categoria_monto, referencia_prestamo, comentario_limpio, fecha_actualizacion)
    VALUES (origen.id_transaccion, origen.cuenta_origen, origen.cuenta_destino, origen.monto, origen.fecha_tx_date, origen.categoria_monto, origen.referencia_prestamo, origen.comentario_limpio, SYSDATE);


-- CONTROL DE CALIDAD / RECONCILIACIÓN DE DATOS (DATA QUALITY)
-- Este  valida que monto total impactado cuadre y detecta descuadres.
SELECT 
    'Validacion de Saldos Migrados' AS reporte_control,
    (SELECT SUM(monto) FROM STG_NUEVAS_TRANSACCIONES WHERE monto IS NOT NULL) AS sumatoria_origen_stg,
    (SELECT SUM(monto) FROM DW_TRANSACCIONES_FINALES) AS sumatoria_destino_dw,
    -- Variación absoluta entre el crudo y el DW
    (SELECT SUM(monto) FROM STG_NUEVAS_TRANSACCIONES WHERE monto IS NOT NULL) - (SELECT SUM(monto) FROM DW_TRANSACCIONES_FINALES) AS descuadre_total
FROM DUAL;