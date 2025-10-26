import pandas as pd
import numpy as np
from datetime import datetime
import os

# ============================================================================
# CONFIGURACIÓN
# ============================================================================
print("="*80)
print("ETL COMPLETO - DATA WAREHOUSE DETECCIÓN DE FRAUDE")
print("="*80)
print(f"Inicio: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("="*80)

CSV_ORIGEN = 'synthetic_fraud_dataset.csv'
OUTPUT_DIR = 'dw_output'
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ============================================================================
# EXTRACCIÓN
# ============================================================================
print("\n[1/5] EXTRACCIÓN")
print("-" * 80)

try:
    df = pd.read_csv(CSV_ORIGEN)
    print(f"✅ Dataset cargado: {len(df):,} registros, {len(df.columns)} columnas")
except Exception as e:
    print(f"❌ Error: {e}")
    exit()

# ============================================================================
# TRANSFORMACIÓN BÁSICA
# ============================================================================
print("\n[2/5] TRANSFORMACIÓN BÁSICA")
print("-" * 80)

# Corrección Is_Weekend
df['Timestamp'] = pd.to_datetime(df['Timestamp'])
inconsistencias = (df['Is_Weekend'] != (df['Timestamp'].dt.dayofweek >= 5).astype(int)).sum()
df['Is_Weekend'] = (df['Timestamp'].dt.dayofweek >= 5).astype(int)
print(f"✅ Is_Weekend corregido: {inconsistencias:,} registros")

# Guardar CSV limpio (formato original)
df_limpio = df.copy()
df_limpio.to_csv(f'{OUTPUT_DIR}/dataset_limpio.csv', index=False)
print(f"✅ CSV limpio guardado: dataset_limpio.csv ({len(df_limpio):,} registros)")

# ============================================================================
# TRANSFORMACIÓN AVANZADA (para DW)
# ============================================================================
print("\n[3/5] TRANSFORMACIÓN AVANZADA")
print("-" * 80)

# Truncar timestamp a HORA (elimina minutos/segundos)
df['Timestamp_Hora'] = df['Timestamp'].dt.floor('H')
print("✅ Timestamp truncado a hora")

# Campos derivados para DIM_TIEMPO
df['Año'] = df['Timestamp_Hora'].dt.year
df['Trimestre'] = 'Q' + df['Timestamp_Hora'].dt.quarter.astype(str)
df['Mes_Numero'] = df['Timestamp_Hora'].dt.month
df['Mes_Nombre'] = df['Timestamp_Hora'].dt.month_name()
df['Dia_Mes'] = df['Timestamp_Hora'].dt.day
df['Dia_Semana_Numero'] = df['Timestamp_Hora'].dt.dayofweek + 1
df['Dia_Semana_Nombre'] = df['Timestamp_Hora'].dt.day_name()
df['Hora'] = df['Timestamp_Hora'].dt.hour

def periodo_dia(hora):
    if 0 <= hora <= 5: return 'Madrugada'
    elif 6 <= hora <= 11: return 'Mañana'
    elif 12 <= hora <= 17: return 'Tarde'
    else: return 'Noche'

df['Periodo_Dia'] = df['Hora'].apply(periodo_dia)
print("✅ Campos temporales creados")

# Campos derivados para DIM_UBICACION
def categorizar_distancia(d):
    if d < 10: return 'Local'
    elif d < 100: return 'Regional'
    elif d < 500: return 'Nacional'
    else: return 'Internacional'

df['Rango_Distancia'] = df['Transaction_Distance'].apply(categorizar_distancia)
print("✅ Rango_Distancia creado")

# Campos derivados para DIM_AUTENTICACION
def nivel_seguridad(m):
    if m == 'Biometric': return 'Alto'
    elif m in ['OTP', 'PIN']: return 'Medio'
    else: return 'Bajo'

df['Nivel_Seguridad'] = df['Authentication_Method'].apply(nivel_seguridad)
print("✅ Nivel_Seguridad creado")

# Campos derivados para DIM_TARJETA
def rango_antiguedad(m):
    if m <= 12: return 'Nueva'
    elif m <= 36: return 'Intermedia'
    else: return 'Antigua'

df['Rango_Antiguedad'] = df['Card_Age'].apply(rango_antiguedad)
print("✅ Rango_Antiguedad creado")

# Campos derivados para DIM_PERFIL_USUARIO
def rango_saldo(s):
    if s < 1000: return 'Bajo'
    elif s <= 10000: return 'Medio'
    else: return 'Alto'

df['Rango_Saldo_Cuenta'] = df['Account_Balance'].apply(rango_saldo)
print("✅ Rango_Saldo_Cuenta creado")

# Campos derivados para HECHOS
df['Monto_Total_Fraudulento'] = df['Transaction_Amount'] * df['Fraud_Label']
print("✅ Monto_Total_Fraudulento creado")

# ============================================================================
# CONSTRUCCIÓN DE DIMENSIONES
# ============================================================================
print("\n[4/5] CONSTRUCCIÓN DE DIMENSIONES")
print("-" * 80)

# DIM_TIEMPO
dim_tiempo = df[['Timestamp_Hora', 'Año', 'Trimestre', 'Mes_Numero', 'Mes_Nombre',
                 'Dia_Mes', 'Dia_Semana_Numero', 'Dia_Semana_Nombre',
                 'Hora', 'Is_Weekend', 'Periodo_Dia']].drop_duplicates().reset_index(drop=True)
dim_tiempo.insert(0, 'idTiempo', range(1, len(dim_tiempo) + 1))
dim_tiempo.rename(columns={'Timestamp_Hora': 'Fecha_Hora'}, inplace=True)
dim_tiempo['Es_Fin_Semana'] = dim_tiempo['Is_Weekend'].astype(bool)
dim_tiempo.drop('Is_Weekend', axis=1, inplace=True)
print(f"   ✅ DIM_TIEMPO: {len(dim_tiempo):,} registros")

# DIM_UBICACION
dim_ubicacion = df[['Location', 'Rango_Distancia', 'IP_Address_Flag']].drop_duplicates().reset_index(drop=True)
dim_ubicacion.insert(0, 'idUbicacion', range(1, len(dim_ubicacion) + 1))
dim_ubicacion['IP_Sospechosa'] = dim_ubicacion['IP_Address_Flag'].astype(bool)
dim_ubicacion.drop('IP_Address_Flag', axis=1, inplace=True)
print(f"   ✅ DIM_UBICACION: {len(dim_ubicacion):,} registros")

# DIM_COMERCIANTE
dim_comerciante = df[['Merchant_Category']].drop_duplicates().reset_index(drop=True)
dim_comerciante.insert(0, 'idComerciante', range(1, len(dim_comerciante) + 1))
dim_comerciante.rename(columns={'Merchant_Category': 'Categoria_Comerciante'}, inplace=True)
print(f"   ✅ DIM_COMERCIANTE: {len(dim_comerciante):,} registros")

# DIM_DISPOSITIVO
dim_dispositivo = df[['Device_Type']].drop_duplicates().reset_index(drop=True)
dim_dispositivo.insert(0, 'idDispositivo', range(1, len(dim_dispositivo) + 1))
dim_dispositivo.rename(columns={'Device_Type': 'Tipo_Dispositivo'}, inplace=True)
print(f"   ✅ DIM_DISPOSITIVO: {len(dim_dispositivo):,} registros")

# DIM_AUTENTICACION
dim_autenticacion = df[['Authentication_Method', 'Nivel_Seguridad']].drop_duplicates().reset_index(drop=True)
dim_autenticacion.insert(0, 'idAutenticacion', range(1, len(dim_autenticacion) + 1))
dim_autenticacion.rename(columns={'Authentication_Method': 'Metodo_Autenticacion'}, inplace=True)
print(f"   ✅ DIM_AUTENTICACION: {len(dim_autenticacion):,} registros")

# DIM_TARJETA
dim_tarjeta = df[['Card_Type', 'Card_Age', 'Rango_Antiguedad']].drop_duplicates().reset_index(drop=True)
dim_tarjeta.insert(0, 'idTarjeta', range(1, len(dim_tarjeta) + 1))
dim_tarjeta.rename(columns={'Card_Type': 'Tipo_Tarjeta', 'Card_Age': 'Antiguedad_Meses'}, inplace=True)
print(f"   ✅ DIM_TARJETA: {len(dim_tarjeta):,} registros")

# DIM_TIPO_TRANSACCION
dim_tipo_transaccion = df[['Transaction_Type']].drop_duplicates().reset_index(drop=True)
dim_tipo_transaccion.insert(0, 'idTipoTransaccion', range(1, len(dim_tipo_transaccion) + 1))
dim_tipo_transaccion.rename(columns={'Transaction_Type': 'Tipo_Transaccion'}, inplace=True)
print(f"   ✅ DIM_TIPO_TRANSACCION: {len(dim_tipo_transaccion):,} registros")

# DIM_PERFIL_USUARIO
dim_perfil_usuario = df[['User_ID', 'Previous_Fraudulent_Activity', 
                         'Account_Balance', 'Rango_Saldo_Cuenta']].drop_duplicates(subset=['User_ID']).reset_index(drop=True)
dim_perfil_usuario.insert(0, 'idPerfilUsuario', range(1, len(dim_perfil_usuario) + 1))
dim_perfil_usuario.rename(columns={'User_ID': 'Usuario_ID', 'Account_Balance': 'Saldo_Cuenta'}, inplace=True)
dim_perfil_usuario['Tiene_Historial_Fraude'] = dim_perfil_usuario['Previous_Fraudulent_Activity'].astype(bool)
dim_perfil_usuario.drop('Previous_Fraudulent_Activity', axis=1, inplace=True)
print(f"   ✅ DIM_PERFIL_USUARIO: {len(dim_perfil_usuario):,} registros")

# ============================================================================
# CONSTRUCCIÓN TABLA DE HECHOS
# ============================================================================
print("\n[5/5] CONSTRUCCIÓN TABLA DE HECHOS")
print("-" * 80)

hechos = df.copy()

# JOINs con dimensiones
hechos = hechos.merge(dim_tiempo[['idTiempo', 'Fecha_Hora']], 
                      left_on='Timestamp_Hora', right_on='Fecha_Hora', how='left')

hechos = hechos.merge(dim_ubicacion[['idUbicacion', 'Location', 'Rango_Distancia', 'IP_Sospechosa']], 
                      left_on=['Location', 'Rango_Distancia', 'IP_Address_Flag'], 
                      right_on=['Location', 'Rango_Distancia', 'IP_Sospechosa'], how='left')

hechos = hechos.merge(dim_comerciante[['idComerciante', 'Categoria_Comerciante']], 
                      left_on='Merchant_Category', right_on='Categoria_Comerciante', how='left')

hechos = hechos.merge(dim_dispositivo[['idDispositivo', 'Tipo_Dispositivo']], 
                      left_on='Device_Type', right_on='Tipo_Dispositivo', how='left')

hechos = hechos.merge(dim_autenticacion[['idAutenticacion', 'Metodo_Autenticacion', 'Nivel_Seguridad']], 
                      left_on=['Authentication_Method', 'Nivel_Seguridad'], 
                      right_on=['Metodo_Autenticacion', 'Nivel_Seguridad'], how='left')

hechos = hechos.merge(dim_tarjeta[['idTarjeta', 'Tipo_Tarjeta', 'Antiguedad_Meses', 'Rango_Antiguedad']], 
                      left_on=['Card_Type', 'Card_Age', 'Rango_Antiguedad'], 
                      right_on=['Tipo_Tarjeta', 'Antiguedad_Meses', 'Rango_Antiguedad'], how='left')

hechos = hechos.merge(dim_tipo_transaccion[['idTipoTransaccion', 'Tipo_Transaccion']], 
                      left_on='Transaction_Type', right_on='Tipo_Transaccion', how='left')

hechos = hechos.merge(dim_perfil_usuario[['idPerfilUsuario', 'Usuario_ID']], 
                      left_on='User_ID', right_on='Usuario_ID', how='left')

# Crear PK autogenerada
hechos['idHecho'] = range(1, len(hechos) + 1)

# Seleccionar columnas finales
hechos_transacciones = hechos[[
    'idHecho', 'Transaction_ID',
    'idTiempo', 'idUbicacion', 'idComerciante', 'idDispositivo',
    'idAutenticacion', 'idTarjeta', 'idTipoTransaccion', 'idPerfilUsuario',
    'Fraud_Label', 'Monto_Total_Fraudulento', 'Transaction_Amount',
    'Risk_Score', 'Failed_Transaction_Count_7d', 'Daily_Transaction_Count',
    'Avg_Transaction_Amount_7d'
]].copy()

# Renombrar
hechos_transacciones.rename(columns={
    'Fraud_Label': 'Cantidad_Fraudes',
    'Transaction_Amount': 'Monto_Total_Transacciones',
    'Failed_Transaction_Count_7d': 'Transacciones_Fallidas_7d',
    'Daily_Transaction_Count': 'Transacciones_Diarias',
    'Avg_Transaction_Amount_7d': 'Promedio_Monto_7d'
}, inplace=True)

print(f"   ✅ HECHOS_TRANSACCIONES: {len(hechos_transacciones):,} registros")

# Validar cantidad de registros
if len(hechos_transacciones) == len(df):
    print(f"   ✅ Cantidad correcta (igual al CSV original)")
else:
    print(f"   ⚠️  Diferencia: Esperado {len(df):,}, Obtenido {len(hechos_transacciones):,}")

# Validar NULLs en FKs
nulls = hechos_transacciones[['idTiempo', 'idUbicacion', 'idComerciante', 'idDispositivo',
                               'idAutenticacion', 'idTarjeta', 'idTipoTransaccion', 'idPerfilUsuario']].isnull().sum()
if nulls.sum() > 0:
    print(f"   ⚠️  NULLs en FKs:")
    print(nulls[nulls > 0])
else:
    print(f"   ✅ Sin NULLs en FKs")

# ============================================================================
# GUARDAR ARCHIVOS CSV
# ============================================================================
print("\nGuardando dimensiones...")
dim_tiempo.to_csv(f'{OUTPUT_DIR}/DIM_TIEMPO.csv', index=False)
dim_ubicacion.to_csv(f'{OUTPUT_DIR}/DIM_UBICACION.csv', index=False)
dim_comerciante.to_csv(f'{OUTPUT_DIR}/DIM_COMERCIANTE.csv', index=False)
dim_dispositivo.to_csv(f'{OUTPUT_DIR}/DIM_DISPOSITIVO.csv', index=False)
dim_autenticacion.to_csv(f'{OUTPUT_DIR}/DIM_AUTENTICACION.csv', index=False)
dim_tarjeta.to_csv(f'{OUTPUT_DIR}/DIM_TARJETA.csv', index=False)
dim_tipo_transaccion.to_csv(f'{OUTPUT_DIR}/DIM_TIPO_TRANSACCION.csv', index=False)
dim_perfil_usuario.to_csv(f'{OUTPUT_DIR}/DIM_PERFIL_USUARIO.csv', index=False)
print("✅ 8 dimensiones guardadas")

print("\nGuardando tabla de hechos...")
hechos_transacciones.to_csv(f'{OUTPUT_DIR}/HECHOS_TRANSACCIONES.csv', index=False)
print("✅ Tabla de hechos guardada")

# ============================================================================
# RESUMEN
# ============================================================================
print("\n" + "="*80)
print("RESUMEN ETL")
print("="*80)
print(f"✅ CSV limpio: dataset_limpio.csv ({len(df_limpio):,} registros)")
print(f"✅ Dimensiones: 8 tablas creadas")
print(f"✅ Tabla de hechos: {len(hechos_transacciones):,} registros")
print(f"✅ Todos los archivos en: ./{OUTPUT_DIR}/")
print(f"\nFin: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("="*80)