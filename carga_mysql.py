import pandas as pd
import mysql.connector
from mysql.connector import Error
import os
from datetime import datetime

# ============================================================================
# CONFIGURACIÓN
# ============================================================================
print("="*80)
print("CARGA A MYSQL - DATA WAREHOUSE DETECCIÓN DE FRAUDE")
print("="*80)
print(f"Inicio: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("="*80)

# Configuración MySQL (CAMBIAR SEGÚN TU ENTORNO)
MYSQL_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'Prueba.9876',  # CAMBIAR
    'database': 'dw_fraude'
}

OUTPUT_DIR = 'dw_output'

# ============================================================================
# FUNCIONES
# ============================================================================

def crear_conexion():
    """Crear conexión a MySQL"""
    try:
        conexion = mysql.connector.connect(
            host=MYSQL_CONFIG['host'],
            user=MYSQL_CONFIG['user'],
            password=MYSQL_CONFIG['password']
        )
        if conexion.is_connected():
            print("✅ Conexión a MySQL exitosa")
            return conexion
    except Error as e:
        print(f"❌ Error de conexión: {e}")
        return None

def cargar_tabla(conexion, archivo_csv, nombre_tabla, batch_size=1000):
    """Cargar datos de CSV a tabla MySQL en lotes"""
    try:
        # Leer CSV
        df = pd.read_csv(f'{OUTPUT_DIR}/{archivo_csv}')
        
        # Conectar a BD
        cursor = conexion.cursor()
        cursor.execute(f"USE {MYSQL_CONFIG['database']}")
        
        # Preparar query INSERT
        columnas = ', '.join(df.columns)
        placeholders = ', '.join(['%s'] * len(df.columns))
        query = f"INSERT INTO {nombre_tabla} ({columnas}) VALUES ({placeholders})"
        
        # Insertar en lotes
        total_registros = len(df)
        registros_insertados = 0
        
        for i in range(0, total_registros, batch_size):
            batch = df.iloc[i:i+batch_size]
            datos = [tuple(row) for _, row in batch.iterrows()]
            cursor.executemany(query, datos)
            conexion.commit()
            registros_insertados += len(batch)
            print(f"      {registros_insertados}/{total_registros} registros...", end='\r')
        
        print(f"   ✅ {nombre_tabla}: {total_registros:,} registros cargados")
        cursor.close()
        return True
        
    except Error as e:
        print(f"   ❌ Error en {nombre_tabla}: {e}")
        return False
    except Exception as e:
        print(f"   ❌ Error general en {nombre_tabla}: {e}")
        return False

def verificar_carga(conexion):
    """Verificar que los datos se cargaron correctamente"""
    try:
        cursor = conexion.cursor()
        cursor.execute(f"USE {MYSQL_CONFIG['database']}")
        
        tablas = [
            'DIM_TIEMPO', 'DIM_UBICACION', 'DIM_COMERCIANTE', 'DIM_DISPOSITIVO',
            'DIM_AUTENTICACION', 'DIM_TARJETA', 'DIM_TIPO_TRANSACCION', 
            'DIM_PERFIL_USUARIO', 'HECHOS_TRANSACCIONES'
        ]
        
        print("\n📊 Conteo de registros:")
        for tabla in tablas:
            cursor.execute(f"SELECT COUNT(*) FROM {tabla}")
            count = cursor.fetchone()[0]
            print(f"   {tabla}: {count:,} registros")
        
        cursor.close()
        return True
        
    except Error as e:
        print(f"❌ Error en verificación: {e}")
        return False

# ============================================================================
# PROCESO PRINCIPAL
# ============================================================================

def main():
    # Verificar que existen los archivos CSV
    archivos_requeridos = [
        'DIM_TIEMPO.csv', 'DIM_UBICACION.csv', 'DIM_COMERCIANTE.csv',
        'DIM_DISPOSITIVO.csv', 'DIM_AUTENTICACION.csv', 'DIM_TARJETA.csv',
        'DIM_TIPO_TRANSACCION.csv', 'DIM_PERFIL_USUARIO.csv',
        'HECHOS_TRANSACCIONES.csv'
    ]
    
    print("\n[1/4] VERIFICANDO ARCHIVOS CSV")
    print("-" * 80)
    for archivo in archivos_requeridos:
        ruta = f'{OUTPUT_DIR}/{archivo}'
        if os.path.exists(ruta):
            print(f"   ✅ {archivo}")
        else:
            print(f"   ❌ {archivo} NO ENCONTRADO")
            print("\n⚠️  Ejecuta primero: python etl_completo.py")
            return
    
    # Conectar a MySQL
    print("\n[2/4] CONECTANDO A MYSQL")
    print("-" * 80)
    conexion = crear_conexion()
    if not conexion:
        return
    
    # Verificar que la base de datos existe
    try:
        cursor = conexion.cursor()
        cursor.execute(f"USE {MYSQL_CONFIG['database']}")
        print(f"✅ Base de datos '{MYSQL_CONFIG['database']}' encontrada")
        cursor.close()
    except Error as e:
        print(f"❌ Base de datos no encontrada. Ejecuta primero: crear_tablas_dw.sql")
        print(f"   Error: {e}")
        conexion.close()
        return
    
    # Cargar dimensiones (PRIMERO, por integridad referencial)
    print("\n[3/4] CARGANDO DIMENSIONES")
    print("-" * 80)
    
    dimensiones = [
        ('DIM_TIEMPO.csv', 'DIM_TIEMPO'),
        ('DIM_UBICACION.csv', 'DIM_UBICACION'),
        ('DIM_COMERCIANTE.csv', 'DIM_COMERCIANTE'),
        ('DIM_DISPOSITIVO.csv', 'DIM_DISPOSITIVO'),
        ('DIM_AUTENTICACION.csv', 'DIM_AUTENTICACION'),
        ('DIM_TARJETA.csv', 'DIM_TARJETA'),
        ('DIM_TIPO_TRANSACCION.csv', 'DIM_TIPO_TRANSACCION'),
        ('DIM_PERFIL_USUARIO.csv', 'DIM_PERFIL_USUARIO')
    ]
    
    errores = 0
    for archivo, tabla in dimensiones:
        if not cargar_tabla(conexion, archivo, tabla):
            errores += 1
    
    if errores > 0:
        print(f"\n⚠️  {errores} dimensiones con errores. Revisa los mensajes.")
        conexion.close()
        return
    
    # Cargar tabla de hechos (DESPUÉS de dimensiones)
    print("\n[4/4] CARGANDO TABLA DE HECHOS")
    print("-" * 80)
    
    if not cargar_tabla(conexion, 'HECHOS_TRANSACCIONES.csv', 'HECHOS_TRANSACCIONES', batch_size=500):
        print("\n⚠️  Error al cargar tabla de hechos")
        conexion.close()
        return
    
    # Verificar carga
    verificar_carga(conexion)
    
    # Cerrar conexión
    conexion.close()
    
    # Resumen final
    print("\n" + "="*80)
    print("✅ CARGA COMPLETADA EXITOSAMENTE")
    print("="*80)
    print("\n📌 Próximos pasos:")
    print("   1. Verificar datos en MySQL Workbench")
    print("   2. Probar vistas creadas:")
    print("      SELECT * FROM VW_ANALISIS_COMPLETO LIMIT 10;")
    print("      SELECT * FROM VW_RESUMEN_DISPOSITIVO;")
    print("   3. Conectar Power BI al Data Warehouse")
    print(f"\nFin: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*80)

if __name__ == "__main__":
    main()