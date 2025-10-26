import pandas as pd
import numpy as np
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# ============================================================================
# CONFIGURACIÓN INICIAL
# ============================================================================
print("="*80)
print("ANÁLISIS DE CALIDAD DE DATOS - DATA WAREHOUSE DETECCIÓN DE FRAUDE")
print("="*80)
print(f"Fecha de análisis: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("="*80)

# Ruta del archivo CSV
CSV_PATH = 'synthetic_fraud_dataset.csv'

# ============================================================================
# 1. CARGA DE DATOS
# ============================================================================
print("\n[1/10] CARGANDO DATASET...")
try:
    df = pd.read_csv(CSV_PATH)
    print(f"✅ Dataset cargado exitosamente")
    print(f"   - Filas: {len(df):,}")
    print(f"   - Columnas: {len(df.columns)}")
except Exception as e:
    print(f"❌ Error al cargar el archivo: {e}")
    exit()

# ============================================================================
# 2. INFORMACIÓN GENERAL DEL DATASET
# ============================================================================
print("\n[2/10] INFORMACIÓN GENERAL DEL DATASET")
print("-" * 80)
print(df.info())
print("\n📊 Resumen estadístico de columnas numéricas:")
print(df.describe())

# ============================================================================
# 3. VERIFICACIÓN DE VALORES NULOS
# ============================================================================
print("\n[3/10] VERIFICACIÓN DE VALORES NULOS")
print("-" * 80)
valores_nulos = df.isnull().sum()
porcentaje_nulos = (valores_nulos / len(df)) * 100

reporte_nulos = pd.DataFrame({
    'Columna': valores_nulos.index,
    'Valores_Nulos': valores_nulos.values,
    'Porcentaje': porcentaje_nulos.values
})
reporte_nulos = reporte_nulos[reporte_nulos['Valores_Nulos'] > 0]

if len(reporte_nulos) > 0:
    print("⚠️  Se encontraron valores nulos:")
    print(reporte_nulos.to_string(index=False))
else:
    print("✅ No se encontraron valores nulos en ninguna columna")

# ============================================================================
# 4. VERIFICACIÓN DE VALORES DUPLICADOS
# ============================================================================
print("\n[4/10] VERIFICACIÓN DE VALORES DUPLICADOS")
print("-" * 80)

# 4.1 Registros completamente duplicados
duplicados_completos = df.duplicated().sum()
print(f"Registros completamente duplicados: {duplicados_completos}")

if duplicados_completos > 0:
    print("⚠️  Se encontraron registros duplicados:")
    print(df[df.duplicated(keep=False)].sort_values('Transaction_ID'))
else:
    print("✅ No hay registros completamente duplicados")

# 4.2 Transaction_ID duplicados (debe ser único)
duplicados_id = df['Transaction_ID'].duplicated().sum()
print(f"\nTransaction_ID duplicados: {duplicados_id}")

if duplicados_id > 0:
    print("⚠️  CRÍTICO: Se encontraron Transaction_ID duplicados:")
    ids_duplicados = df[df['Transaction_ID'].duplicated(keep=False)]['Transaction_ID'].unique()
    for tid in ids_duplicados[:5]:  # Muestra los primeros 5
        print(f"   - {tid}: {df[df['Transaction_ID'] == tid].shape[0]} ocurrencias")
else:
    print("✅ Transaction_ID es único (sin duplicados)")

# 4.3 User_ID duplicados (esperado, un usuario puede tener múltiples transacciones)
usuarios_unicos = df['User_ID'].nunique()
print(f"\nUser_ID únicos: {usuarios_unicos:,} de {len(df):,} transacciones")
print(f"Promedio de transacciones por usuario: {len(df) / usuarios_unicos:.2f}")

# ============================================================================
# 5. VERIFICACIÓN DE TIPOS DE DATOS
# ============================================================================
print("\n[5/10] VERIFICACIÓN DE TIPOS DE DATOS")
print("-" * 80)

tipos_esperados = {
    'Transaction_ID': 'object',
    'User_ID': 'object',
    'Transaction_Amount': ['float64', 'int64'],
    'Transaction_Type': 'object',
    'Timestamp': 'object',  # Debería convertirse a datetime
    'Account_Balance': ['float64', 'int64'],
    'Device_Type': 'object',
    'Location': 'object',
    'Merchant_Category': 'object',
    'IP_Address_Flag': ['int64', 'bool'],
    'Previous_Fraudulent_Activity': ['int64', 'bool'],
    'Daily_Transaction_Count': 'int64',
    'Avg_Transaction_Amount_7d': ['float64', 'int64'],
    'Failed_Transaction_Count_7d': 'int64',
    'Card_Type': 'object',
    'Card_Age': 'int64',
    'Transaction_Distance': ['float64', 'int64'],
    'Authentication_Method': 'object',
    'Risk_Score': ['float64', 'int64'],
    'Is_Weekend': ['int64', 'bool'],
    'Fraud_Label': ['int64', 'bool']
}

print("Verificando tipos de datos...")
errores_tipo = []
for col, tipo_esperado in tipos_esperados.items():
    tipo_actual = str(df[col].dtype)
    if isinstance(tipo_esperado, list):
        if tipo_actual not in tipo_esperado:
            errores_tipo.append(f"❌ {col}: esperado {tipo_esperado}, encontrado {tipo_actual}")
    else:
        if tipo_actual != tipo_esperado:
            errores_tipo.append(f"❌ {col}: esperado {tipo_esperado}, encontrado {tipo_actual}")

if errores_tipo:
    print("⚠️  Se encontraron discrepancias de tipos:")
    for error in errores_tipo:
        print(f"   {error}")
else:
    print("✅ Todos los tipos de datos son correctos")

# ============================================================================
# 6. VERIFICACIÓN DE RANGOS Y VALORES VÁLIDOS
# ============================================================================
print("\n[6/10] VERIFICACIÓN DE RANGOS Y VALORES VÁLIDOS")
print("-" * 80)

# 6.1 Transaction_Amount (debe ser positivo)
print("\n📌 Transaction_Amount:")
negativos = df[df['Transaction_Amount'] < 0]
if len(negativos) > 0:
    print(f"   ⚠️  {len(negativos)} transacciones con monto negativo")
    print(f"   Valores: {negativos['Transaction_Amount'].values[:5]}")
else:
    print(f"   ✅ Todos los montos son positivos o cero")
print(f"   Rango: ${df['Transaction_Amount'].min():.2f} - ${df['Transaction_Amount'].max():.2f}")
print(f"   Media: ${df['Transaction_Amount'].mean():.2f}")

# 6.2 Account_Balance (debe ser positivo o cero)
print("\n📌 Account_Balance:")
negativos_balance = df[df['Account_Balance'] < 0]
if len(negativos_balance) > 0:
    print(f"   ⚠️  {len(negativos_balance)} cuentas con saldo negativo")
else:
    print(f"   ✅ Todos los saldos son positivos o cero")
print(f"   Rango: ${df['Account_Balance'].min():.2f} - ${df['Account_Balance'].max():.2f}")

# 6.3 Fraud_Label (debe ser 0 o 1)
print("\n📌 Fraud_Label:")
valores_fraud = df['Fraud_Label'].unique()
print(f"   Valores únicos: {valores_fraud}")
if set(valores_fraud).issubset({0, 1}):
    print(f"   ✅ Solo contiene valores válidos (0, 1)")
    print(f"   Distribución:")
    print(f"      - No Fraude (0): {(df['Fraud_Label'] == 0).sum():,} ({(df['Fraud_Label'] == 0).sum() / len(df) * 100:.2f}%)")
    print(f"      - Fraude (1): {(df['Fraud_Label'] == 1).sum():,} ({(df['Fraud_Label'] == 1).sum() / len(df) * 100:.2f}%)")
else:
    print(f"   ❌ Contiene valores inválidos")

# 6.4 IP_Address_Flag (debe ser 0 o 1)
print("\n📌 IP_Address_Flag:")
valores_ip = df['IP_Address_Flag'].unique()
print(f"   Valores únicos: {valores_ip}")
if set(valores_ip).issubset({0, 1}):
    print(f"   ✅ Solo contiene valores válidos (0, 1)")
else:
    print(f"   ❌ Contiene valores inválidos")

# 6.5 Previous_Fraudulent_Activity (debe ser 0 o 1)
print("\n📌 Previous_Fraudulent_Activity:")
valores_prev = df['Previous_Fraudulent_Activity'].unique()
print(f"   Valores únicos: {valores_prev}")
if set(valores_prev).issubset({0, 1}):
    print(f"   ✅ Solo contiene valores válidos (0, 1)")
else:
    print(f"   ❌ Contiene valores inválidos")

# 6.6 Is_Weekend (debe ser 0 o 1)
print("\n📌 Is_Weekend:")
valores_weekend = df['Is_Weekend'].unique()
print(f"   Valores únicos: {valores_weekend}")
if set(valores_weekend).issubset({0, 1}):
    print(f"   ✅ Solo contiene valores válidos (0, 1)")
else:
    print(f"   ❌ Contiene valores inválidos")

# 6.7 Card_Age (debe ser positivo)
print("\n📌 Card_Age:")
negativos_age = df[df['Card_Age'] < 0]
if len(negativos_age) > 0:
    print(f"   ⚠️  {len(negativos_age)} tarjetas con edad negativa")
else:
    print(f"   ✅ Todas las edades son positivas")
print(f"   Rango: {df['Card_Age'].min()} - {df['Card_Age'].max()} meses")

# 6.8 Risk_Score (típicamente 0-100)
print("\n📌 Risk_Score:")
print(f"   Rango: {df['Risk_Score'].min():.2f} - {df['Risk_Score'].max():.2f}")
fuera_rango = df[(df['Risk_Score'] < 0) | (df['Risk_Score'] > 100)]
if len(fuera_rango) > 0:
    print(f"   ⚠️  {len(fuera_rango)} valores fuera del rango esperado [0-100]")
else:
    print(f"   ✅ Todos los valores están en rango esperado")

# ============================================================================
# 7. VERIFICACIÓN DE VALORES CATEGÓRICOS
# ============================================================================
print("\n[7/10] VERIFICACIÓN DE VALORES CATEGÓRICOS")
print("-" * 80)

columnas_categoricas = [
    'Device_Type', 'Transaction_Type', 'Card_Type', 
    'Authentication_Method', 'Location', 'Merchant_Category'
]

for col in columnas_categoricas:
    print(f"\n📌 {col}:")
    valores_unicos = df[col].nunique()
    print(f"   Valores únicos: {valores_unicos}")
    print(f"   Valores: {sorted(df[col].unique())}")
    
    # Verificar valores vacíos o espacios
    vacios = df[col].str.strip().eq('').sum() if df[col].dtype == 'object' else 0
    if vacios > 0:
        print(f"   ⚠️  {vacios} valores vacíos o con solo espacios")
    
    # Mostrar distribución
    print(f"   Distribución:")
    conteo = df[col].value_counts()
    for valor, cantidad in conteo.items():
        porcentaje = (cantidad / len(df)) * 100
        print(f"      - {valor}: {cantidad:,} ({porcentaje:.2f}%)")

# ============================================================================
# 8. VERIFICACIÓN DE FECHAS (Timestamp)
# ============================================================================
print("\n[8/10] VERIFICACIÓN DE FECHAS")
print("-" * 80)

print("📌 Timestamp:")
print(f"   Tipo actual: {df['Timestamp'].dtype}")

# Intentar convertir a datetime
try:
    df['Timestamp_parsed'] = pd.to_datetime(df['Timestamp'], errors='coerce')
    errores_fecha = df['Timestamp_parsed'].isnull().sum()
    
    if errores_fecha > 0:
        print(f"   ⚠️  {errores_fecha} fechas no pudieron parsearse")
        print(f"   Ejemplos de fechas problemáticas:")
        print(df[df['Timestamp_parsed'].isnull()]['Timestamp'].head())
    else:
        print(f"   ✅ Todas las fechas se parsearon correctamente")
        print(f"   Rango de fechas:")
        print(f"      - Desde: {df['Timestamp_parsed'].min()}")
        print(f"      - Hasta: {df['Timestamp_parsed'].max()}")
        print(f"      - Período: {(df['Timestamp_parsed'].max() - df['Timestamp_parsed'].min()).days} días")
        
        # Verificar consistencia con Is_Weekend
        df['dia_semana'] = df['Timestamp_parsed'].dt.dayofweek  # 0=Lunes, 6=Domingo
        df['es_finde_calculado'] = df['dia_semana'].isin([4, 5, 6]).astype(int)  # 5=Sábado, 6=Domingo
        
        inconsistencias = (df['es_finde_calculado'] != df['Is_Weekend']).sum()
        if inconsistencias > 0:
            print(f"   ⚠️  {inconsistencias} inconsistencias entre Timestamp y Is_Weekend")
        else:
            print(f"   ✅ Campo Is_Weekend es consistente con Timestamp")
        
except Exception as e:
    print(f"   ❌ Error al parsear fechas: {e}")

# ============================================================================
# 9. RESUMEN DE CALIDAD DE DATOS
# ============================================================================
print("\n" + "="*80)
print("[10/10] RESUMEN DE CALIDAD DE DATOS")
print("="*80)

# Calcular score de calidad
checks = {
    'Valores nulos': len(reporte_nulos) == 0,
    'Registros duplicados': duplicados_completos == 0,
    'Transaction_ID únicos': duplicados_id == 0,
    'Tipos de datos correctos': len(errores_tipo) == 0,
    'Montos válidos': len(df[df['Transaction_Amount'] < 0]) == 0,
    'Fechas válidas': errores_fecha == 0 if 'errores_fecha' in locals() else True,
}

checks_pasados = sum(checks.values())
total_checks = len(checks)
score_calidad = (checks_pasados / total_checks) * 100

print(f"\n📊 SCORE DE CALIDAD: {score_calidad:.1f}% ({checks_pasados}/{total_checks} checks pasados)")
print("\nDetalle de checks:")
for check, resultado in checks.items():
    simbolo = "✅" if resultado else "❌"
    print(f"   {simbolo} {check}")

# Recomendaciones
print("\n💡 RECOMENDACIONES:")
if score_calidad == 100:
    print("   ✅ El dataset tiene excelente calidad. Puede proceder con la carga al DW.")
elif score_calidad >= 80:
    print("   ⚠️  El dataset tiene buena calidad, pero revise los checks fallidos.")
    print("   📝 Considere aplicar limpieza de datos antes de cargar al DW.")
else:
    print("   ❌ El dataset tiene problemas de calidad significativos.")
    print("   🔧 Es NECESARIO aplicar procesos de limpieza antes de continuar.")

# Acciones específicas
print("\n🔧 ACCIONES SUGERIDAS:")
if duplicados_completos > 0:
    print(f"   - Eliminar {duplicados_completos} registros duplicados")
if duplicados_id > 0:
    print(f"   - Resolver {duplicados_id} Transaction_ID duplicados")
if len(errores_tipo) > 0:
    print(f"   - Convertir tipos de datos incorrectos")
if 'errores_fecha' in locals() and errores_fecha > 0:
    print(f"   - Corregir {errores_fecha} fechas inválidas")

print("\n" + "="*80)
print("ANÁLISIS COMPLETADO")
print("="*80)

# Guardar reporte
timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
reporte_filename = f'reporte_calidad_datos_{timestamp}.txt'
# Aquí podrías guardar el reporte en un archivo si lo deseas