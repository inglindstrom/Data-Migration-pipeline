# Pipeline ETL Bancario: Migración, Limpieza y Conciliación Automatizada

Este proyecto implementa un pipeline de datos (ETL) robusto e idempotente diseñado para migrar transacciones financieras desde sistemas heredados (archivos crudos desestructurados) hacia un Data Warehouse centralizado en **Oracle Database 23ai**.

El flujo incluye la ingesta híbrida de fuentes, limpieza de duplicados en vuelo mediante lógica SQL avanzada, y un mecanismo automático de **Data Quality (Conciliación)** para asegurar la integridad de los saldos migrados.

---

## 🚀 Arquitectura del Pipeline

El proceso está completamente orquestado desde un punto único (`main.py`) y sigue los siguientes pasos:

1. **Extracción y Limpieza (Python & Pandas):** Lee datos estructurados (CSV) y comentarios no estructurados (TXT), resuelve valores nulos y consolida la información en un formato unificado.
2. **Carga en Área de Tránsito (Staging Area):** Limpia la zona de tránsito de la base de datos de manera idempotente e inserta los registros masivos de forma eficiente utilizando `oracledb`.
3. **Transformación y Deduplicación (Oracle SQL):** Aplica Window Functions (`ROW_NUMBER()`) para priorizar eventos cronológicos y eliminar registros duplicados antes de impactar las tablas finales.
4. **Auditoría de Datos (Data Quality):** Ejecuta un control de saldos que compara la sumatoria de la fuente contra el destino, calculando descuadres para el equipo de auditoría financiera.

---

## 🛠️ Tecnologías Utilizadas

* **Lenguaje:** Python 3.x
* **Base de Datos:** Oracle Database 23ai (Local / Free Edition)
* **Librerías Python:** `pandas`, `oracledb`, `python-dotenv`
* **Herramientas de Desarrollo:** VS Code, Oracle SQL Developer

---

## 📊 Demostración de Ejecución (Output del Orquestador)

Cuando el pipeline se ejecuta de punta a punta, el orquestador genera la siguiente trazabilidad en consola, demostrando la detección exacta de un duplicado de $500,000 en el balance financiero:

```text
=========================================================
🚀 INICIANDO ORQUESTADOR AUTOMÁTICO DEL PIPELINE ETL BANCARIO
=========================================================

== Ejecutando limpieza de archivos crudos en Python =
--Procesando Datos Estructurados (CSV)--
...
 Archivo guardado en data/processed/
-> Paso 2 completado con éxito.

=== PASO 4: Iniciando carga masiva a Oracle (Staging) ===
Conectando a Oracle Database 23ai...
Limpiando la tabla de Staging antes de la nueva carga...
Insertando 4 registros en STG_NUEVAS_TRANSACCIONES...
¡Carga masiva en Staging completada con éxito!
Conexión con Oracle cerrada.
-> Paso 4 completado con éxito.

=== PASO 5: Ejecutando MERGE y Reporte de Control en Base de Datos ===
Ejecutando proceso de transformación (MERGE) en Oracle...
Generando Reporte de Control...

📊 --- REPORTE DE CONTROL DE CALIDAD (DATA QUALITY) ---
REPORTE_CONTROL                | SUMATORIA_ORIGEN_STG | SUMATORIA_DESTINO_DW | DESCUADRE_TOTAL
-----------------------------------------------------------------------------------------------
Validacion de Saldos Migrados  | 2550000              | 2050000              | 500000
-----------------------------------------------------------------------------------------------
-> Proceso DW Finalizado exitosamente.

=========================================================
🏁 PIPELINE FINALIZADO - CORE DATA MIGRADO Y AUDITADO
=========================================================




Cómo Ejecutar el Proyecto
Clonar el repositorio.

Copiar el archivo .env.example como .env y configurar las credenciales locales de Oracle.

Instalar las dependencias necesarias:

Bash
pip install pandas oracledb python-dotenv
Ejecutar el orquestador principal:

Bash
python main.py

---
