# Sistema de Detección de Fraude - Data Warehouse

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![MySQL](https://img.shields.io/badge/MySQL-8.0+-orange.svg)
![Pandas](https://img.shields.io/badge/Pandas-Latest-green.svg)

## 📋 Descripción

Sistema completo de **Data Warehouse** para análisis y detección de fraude en transacciones financieras. Implementa un proceso ETL (Extract, Transform, Load) que procesa 50,000 transacciones sintéticas y las estructura en un modelo dimensional tipo **estrella** optimizado para análisis en herramientas de Business Intelligence.

Este proyecto es parte de un sistema anti-fraude que permite:
- Identificar patrones de comportamiento fraudulento
- Analizar transacciones por múltiples dimensiones (tiempo, ubicación, dispositivo, etc.)
- Generar reportes y dashboards en Power BI
- Calcular tasas de fraude por segmentos

## 🎯 Características

### ETL Completo
- ✅ **Extracción** desde CSV (50k registros)
- ✅ **Transformación** con limpieza y enriquecimiento de datos
- ✅ **Carga** batch a MySQL con integridad referencial
- ✅ **Validación** automática de calidad de datos

### Modelo Dimensional
- 🌟 Esquema estrella con 1 tabla de hechos y 8 dimensiones
- 📊 Granularidad por hora para análisis temporal detallado
- 🔑 Integridad referencial con claves foráneas
- 📈 Índices optimizados para consultas analíticas

### Análisis de Calidad
- 🔍 Verificación de valores nulos y duplicados
- 📐 Validación de rangos y tipos de datos
- ⚠️ Detección y corrección de inconsistencias
- 📊 Score de calidad con recomendaciones

## 🛠️ Tecnologías

- **Python 3.8+**: Lenguaje principal para ETL
- **Pandas**: Manipulación y transformación de datos
- **NumPy**: Operaciones numéricas
- **MySQL 8.0+**: Base de datos relacional
- **mysql-connector-python**: Conector Python-MySQL

## 📦 Instalación

### Prerrequisitos

1. **Python 3.8 o superior**
2. **MySQL Server 8.0 o superior**
3. **MySQL Workbench** (opcional, para visualización)

### Paso 1: Clonar el repositorio

```bash
git clone https://github.com/juan-cabra1/AntiFraudSystem.git
cd AntiFraudSystem
```

### Paso 2: Crear entorno virtual

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### Paso 3: Instalar dependencias

```bash
pip install pandas numpy mysql-connector-python
```

### Paso 4: Configurar MySQL

Edita el archivo `carga_mysql.py` y actualiza las credenciales:

```python
MYSQL_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'TU_CONTRASEÑA',  # ⚠️ CAMBIAR AQUÍ
    'database': 'dw_fraude'
}
```

## 🚀 Uso

### Flujo de Trabajo Completo

#### 1️⃣ Análisis de Calidad de Datos

```bash
python analisis_calidad_datos.py
```

Valida la integridad, tipos de datos, rangos y consistencia del dataset fuente. Genera un score de calidad y recomendaciones antes de ejecutar el ETL.

#### 2️⃣ Ejecutar ETL

```bash
python etl_completo.py
```

**Proceso:**
1. Extrae datos de `synthetic_fraud_dataset.csv`
2. Corrige inconsistencias (ej: campo `Is_Weekend`)
3. Crea campos derivados (rangos, categorías, períodos)
4. Construye 8 tablas de dimensiones
5. Construye tabla de hechos con métricas
6. Guarda archivos CSV en `dw_output/`

#### 3️⃣ Crear Base de Datos en MySQL

```bash
mysql -u root -p < crear_tablas_dw.sql
```

Crea:
- Base de datos `dw_fraude`
- 8 tablas de dimensiones con índices
- 1 tabla de hechos con claves foráneas
- 4 vistas analíticas predefinidas

#### 4️⃣ Cargar Datos a MySQL

```bash
python carga_mysql.py
```

Carga las dimensiones primero (respetando integridad referencial) y luego la tabla de hechos mediante procesamiento por lotes.

## 📊 Modelo de Datos

### Esquema Estrella

El modelo implementa un esquema estrella con:

**Tabla de Hechos**: `HECHOS_TRANSACCIONES` (~50k registros)
- Granularidad: Una fila por transacción
- Métricas: montos fraudulentos, risk scores, conteos de transacciones
- Referencias: 8 claves foráneas a dimensiones

**Dimensiones**:

| Dimensión | Descripción | Campos Clave |
|-----------|-------------|--------------|
| **DIM_TIEMPO** | Atributos temporales | Año, mes, día, hora, período del día, fin de semana |
| **DIM_UBICACION** | Ubicación geográfica | Localidad, rango distancia, IP sospechosa |
| **DIM_COMERCIANTE** | Categoría del comercio | Retail, Online, Travel, Entertainment, etc. |
| **DIM_DISPOSITIVO** | Tipo de dispositivo | Mobile, Desktop, Tablet |
| **DIM_AUTENTICACION** | Método de seguridad | Biometric, OTP, PIN, Password + nivel de seguridad |
| **DIM_TARJETA** | Información de tarjeta | Tipo (Credit/Debit), antigüedad en meses, rango |
| **DIM_TIPO_TRANSACCION** | Tipo de operación | Purchase, Withdrawal, Transfer, Payment |
| **DIM_PERFIL_USUARIO** | Perfil del usuario | Saldo, rango de saldo, historial de fraude |

### Métricas Principales

La tabla de hechos contiene:
- `Cantidad_Fraudes`: Indicador binario (0 o 1)
- `Monto_Total_Fraudulento`: Monto si es fraude, 0 si es legítima
- `Monto_Total_Transacciones`: Monto de la transacción
- `Risk_Score`: Puntaje de riesgo (0-100)
- `Transacciones_Fallidas_7d`: Conteo de fallos en últimos 7 días
- `Transacciones_Diarias`: Transacciones del día actual
- `Promedio_Monto_7d`: Promedio móvil de 7 días

## 📁 Estructura del Proyecto

```
AntiFraudSystem/
│
├── 📄 synthetic_fraud_dataset.csv      # Dataset fuente (50k registros)
│
├── 🐍 analisis_calidad_datos.py        # Script de validación de datos
├── 🐍 etl_completo.py                  # Pipeline ETL principal
├── 🐍 carga_mysql.py                   # Cargador a MySQL
│
├── 🗄️ crear_tablas_dw.sql              # DDL del Data Warehouse
│
├── 📂 dw_output/                       # Salida del ETL
│   ├── dataset_limpio.csv              # Dataset con correcciones
│   ├── DIM_TIEMPO.csv
│   ├── DIM_UBICACION.csv
│   ├── DIM_COMERCIANTE.csv
│   ├── DIM_DISPOSITIVO.csv
│   ├── DIM_AUTENTICACION.csv
│   ├── DIM_TARJETA.csv
│   ├── DIM_TIPO_TRANSACCION.csv
│   ├── DIM_PERFIL_USUARIO.csv
│   └── HECHOS_TRANSACCIONES.csv
│
├── 📂 venv/                            # Entorno virtual Python
│
├── 📖 README.md                        # Este archivo
└── 📖 CLAUDE.md                        # Guía para Claude Code
```

## 🔍 Vistas Analíticas Disponibles

El script SQL crea 4 vistas predefinidas para facilitar el análisis:

### 1. `VW_ANALISIS_COMPLETO`
Une todas las dimensiones con la tabla de hechos. Útil para análisis exploratorio y reportes detallados.

```sql
SELECT * FROM VW_ANALISIS_COMPLETO LIMIT 10;
```

### 2. `VW_SOLO_FRAUDES`
Filtra únicamente transacciones fraudulentas.

```sql
SELECT * FROM VW_SOLO_FRAUDES
WHERE Monto_Total_Transacciones > 1000;
```

### 3. `VW_RESUMEN_DISPOSITIVO`
Agregación de métricas de fraude por tipo de dispositivo (tasas, montos, pérdidas).

```sql
SELECT * FROM VW_RESUMEN_DISPOSITIVO
ORDER BY Tasa_Fraude DESC;
```

### 4. `VW_TRANSACCIONES_MONETARIAS`
Excluye transacciones menores a $1 para análisis de transacciones significativas.

```sql
SELECT COUNT(*), AVG(Monto_Total_Transacciones)
FROM VW_TRANSACCIONES_MONETARIAS;
```

## 💡 Ejemplos de Consultas

### Fraudes por período del día

```sql
SELECT
    t.Periodo_Dia,
    COUNT(*) as Total_Transacciones,
    SUM(h.Cantidad_Fraudes) as Total_Fraudes,
    ROUND(SUM(h.Cantidad_Fraudes) * 100.0 / COUNT(*), 2) as Tasa_Fraude_Pct
FROM HECHOS_TRANSACCIONES h
JOIN DIM_TIEMPO t ON h.idTiempo = t.idTiempo
GROUP BY t.Periodo_Dia
ORDER BY Tasa_Fraude_Pct DESC;
```

### Top 5 usuarios con más fraudes

```sql
SELECT
    p.Usuario_ID,
    p.Tiene_Historial_Fraude,
    COUNT(*) as Total_Transacciones,
    SUM(h.Cantidad_Fraudes) as Total_Fraudes,
    SUM(h.Monto_Total_Fraudulento) as Perdidas_USD
FROM HECHOS_TRANSACCIONES h
JOIN DIM_PERFIL_USUARIO p ON h.idPerfilUsuario = p.idPerfilUsuario
WHERE h.Cantidad_Fraudes = 1
GROUP BY p.Usuario_ID, p.Tiene_Historial_Fraude
ORDER BY Total_Fraudes DESC
LIMIT 5;
```

### Fraudes por método de autenticación

```sql
SELECT
    a.Metodo_Autenticacion,
    a.Nivel_Seguridad,
    COUNT(*) as Total,
    SUM(h.Cantidad_Fraudes) as Fraudes,
    ROUND(AVG(h.Risk_Score), 2) as Risk_Score_Promedio
FROM HECHOS_TRANSACCIONES h
JOIN DIM_AUTENTICACION a ON h.idAutenticacion = a.idAutenticacion
GROUP BY a.Metodo_Autenticacion, a.Nivel_Seguridad
ORDER BY Fraudes DESC;
```

### Análisis temporal de fraudes

```sql
SELECT
    t.Año,
    t.Mes_Nombre,
    COUNT(*) as Total_Transacciones,
    SUM(h.Cantidad_Fraudes) as Fraudes,
    SUM(h.Monto_Total_Transacciones) as Volumen_Total,
    SUM(h.Monto_Total_Fraudulento) as Perdidas_Fraude
FROM HECHOS_TRANSACCIONES h
JOIN DIM_TIEMPO t ON h.idTiempo = t.idTiempo
GROUP BY t.Año, t.Mes_Numero, t.Mes_Nombre
ORDER BY t.Año, t.Mes_Numero;
```

## 🔧 Solución de Problemas

### Error: "Access denied for user"
```bash
# Verifica credenciales en carga_mysql.py
# Asegúrate que el usuario tenga permisos
GRANT ALL PRIVILEGES ON dw_fraude.* TO 'root'@'localhost';
FLUSH PRIVILEGES;
```

### Error: "Can't connect to MySQL server"
```bash
# Verifica que MySQL esté corriendo
# Windows:
net start MySQL80

# Linux:
sudo systemctl start mysql
```

### Error: "Table doesn't exist"
```bash
# Asegúrate de ejecutar primero el script DDL
mysql -u root -p < crear_tablas_dw.sql
```

### Los archivos CSV no existen en dw_output/
```bash
# Ejecuta primero el ETL
python etl_completo.py
```

## 📈 Conectar con Power BI

1. Abre **Power BI Desktop**
2. **Obtener datos** → **Base de datos** → **MySQL**
3. Configura la conexión:
   - Servidor: `localhost`
   - Base de datos: `dw_fraude`
4. Selecciona las vistas o tablas que deseas analizar
5. Carga los datos y crea tus visualizaciones

**Recomendación**: Usa las vistas predefinidas (`VW_*`) para mejor rendimiento en Power BI.

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor:

1. Haz fork del proyecto
2. Crea una rama para tu feature (`git checkout -b feature/nueva-funcionalidad`)
3. Commit tus cambios (`git commit -m 'Agregar nueva funcionalidad'`)
4. Push a la rama (`git push origin feature/nueva-funcionalidad`)
5. Abre un Pull Request

## 📝 Notas Importantes

- ⚠️ **Seguridad**: No commitear credenciales. El archivo `carga_mysql.py` contiene contraseñas. Usa variables de entorno en producción.
- 🔄 **Idempotencia**: El ETL puede ejecutarse múltiples veces sin problemas. Los archivos en `dw_output/` se sobrescriben.
- 💾 **Advertencia SQL**: El script `crear_tablas_dw.sql` ejecuta `DROP DATABASE` al inicio, eliminando datos existentes.
- 📊 **Granularidad temporal**: Los timestamps están truncados a nivel de hora (sin minutos ni segundos) para facilitar agregaciones.
- 🔍 **Corrección automática**: El ETL detecta y corrige inconsistencias en el campo `Is_Weekend` comparando con el timestamp real.

## 📜 Licencia

Este proyecto es de código abierto y está disponible bajo la licencia MIT.

## 👤 Autor

**Juan Cabra**
- GitHub: [@juan-cabra1](https://github.com/juan-cabra1)

## 🙏 Agradecimientos

- Dataset sintético generado para fines educativos
- Proyecto desarrollado como parte del curso de Bases de Datos 2

---

⭐ Si este proyecto te fue útil, considera darle una estrella en GitHub!
