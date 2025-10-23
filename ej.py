import pandas as pd

# Cargar el CSV
df = pd.read_csv('synthetic_fraud_dataset.csv')

# 1. Verificar valores nulos
print("Valores nulos por columna:")
print(df.isnull().sum())

# 2. Verificar tipos de datos
print("\nTipos de datos:")
print(df.dtypes)

# 3. Verificar distribución de fraude
print("\nDistribución de Fraud_Label:")
print(df['Fraud_Label'].value_counts())
print(f"Tasa de fraude: {df['Fraud_Label'].mean()*100:.2f}%")

# 4. Verificar valores únicos en campos categóricos
print("\nValores únicos en campos clave:")
print(f"Device_Type: {df['Device_Type'].unique()}")
print(f"Transaction_Type: {df['Transaction_Type'].unique()}")
print(f"Card_Type: {df['Card_Type'].unique()}")
print(f"Authentication_Method: {df['Authentication_Method'].unique()}")
print(f"Merchant_Category: {df['Merchant_Category'].nunique()} categorías")
print(f"Location: {df['Location'].nunique()} ubicaciones")