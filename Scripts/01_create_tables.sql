
BEGIN
   EXECUTE IMMEDIATE 'DROP TABLE STG_NUEVAS_TRANSACCIONES';
EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN
   EXECUTE IMMEDIATE 'DROP TABLE DW_TRANSACCIONES_FINALES';
EXCEPTION WHEN OTHERS THEN NULL; END;
/


CREATE TABLE SYSTEM.STG_NUEVAS_TRANSACCIONES (
    id_transaccion      VARCHAR2(50),
    cuenta_origen       NUMBER(20),
    cuenta_destino      NUMBER(20),
    monto               NUMBER(15,2),
    fecha_transaccion   VARCHAR2(50),
    categoria_monto     VARCHAR2(30),
    referencia_prestamo NUMBER(20),
    comentario_limpio   VARCHAR2(4000)
);
CREATE TABLE DW_TRANSACCIONES_FINALES (
    id_transaccion      VARCHAR2(50) CONSTRAINT pk_dw_transacciones PRIMARY KEY,
    cuenta_origen       NUMBER(20) NOT NULL,
    cuenta_destino      NUMBER(20) NOT NULL,
    monto               NUMBER(15,2),
    fecha_transaccion   DATE,
    categoria_monto     VARCHAR2(30),
    referencia_prestamo NUMBER(20),
    comentario_limpio   VARCHAR2(4000),
    fecha_actualizacion DATE DEFAULT SYSDATE 
);



