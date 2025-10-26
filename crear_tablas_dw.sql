-- ============================================================================
-- SCRIPT DE CREACIÓN - DATA WAREHOUSE DETECCIÓN DE FRAUDE
-- ============================================================================

-- Crear base de datos
DROP DATABASE IF EXISTS dw_fraude;
CREATE DATABASE dw_fraude CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE dw_fraude;

-- ============================================================================
-- TABLAS DE DIMENSIONES
-- ============================================================================

-- DIM_TIEMPO
CREATE TABLE DIM_TIEMPO (
    idTiempo INT PRIMARY KEY AUTO_INCREMENT,
    Fecha_Hora DATETIME NOT NULL,
    Año INT NOT NULL,
    Trimestre VARCHAR(3) NOT NULL,
    Mes_Numero INT NOT NULL,
    Mes_Nombre VARCHAR(20) NOT NULL,
    Dia_Mes INT NOT NULL,
    Dia_Semana_Numero INT NOT NULL,
    Dia_Semana_Nombre VARCHAR(20) NOT NULL,
    Hora INT NOT NULL,
    Es_Fin_Semana BOOLEAN NOT NULL,
    Periodo_Dia VARCHAR(20) NOT NULL,
    INDEX idx_fecha_hora (Fecha_Hora),
    INDEX idx_año_mes (Año, Mes_Numero)
) ENGINE=InnoDB;

-- DIM_UBICACION
CREATE TABLE DIM_UBICACION (
    idUbicacion INT PRIMARY KEY AUTO_INCREMENT,
    Location VARCHAR(100) NOT NULL,
    Rango_Distancia VARCHAR(20) NOT NULL,
    IP_Sospechosa BOOLEAN NOT NULL,
    INDEX idx_location (Location)
) ENGINE=InnoDB;

-- DIM_COMERCIANTE
CREATE TABLE DIM_COMERCIANTE (
    idComerciante INT PRIMARY KEY AUTO_INCREMENT,
    Categoria_Comerciante VARCHAR(50) NOT NULL,
    INDEX idx_categoria (Categoria_Comerciante)
) ENGINE=InnoDB;

-- DIM_DISPOSITIVO
CREATE TABLE DIM_DISPOSITIVO (
    idDispositivo INT PRIMARY KEY AUTO_INCREMENT,
    Tipo_Dispositivo VARCHAR(20) NOT NULL,
    INDEX idx_tipo (Tipo_Dispositivo)
) ENGINE=InnoDB;

-- DIM_AUTENTICACION
CREATE TABLE DIM_AUTENTICACION (
    idAutenticacion INT PRIMARY KEY AUTO_INCREMENT,
    Metodo_Autenticacion VARCHAR(20) NOT NULL,
    Nivel_Seguridad VARCHAR(10) NOT NULL,
    INDEX idx_metodo (Metodo_Autenticacion)
) ENGINE=InnoDB;

-- DIM_TARJETA
CREATE TABLE DIM_TARJETA (
    idTarjeta INT PRIMARY KEY AUTO_INCREMENT,
    Tipo_Tarjeta VARCHAR(20) NOT NULL,
    Antiguedad_Meses INT NOT NULL,
    Rango_Antiguedad VARCHAR(20) NOT NULL,
    INDEX idx_tipo_tarjeta (Tipo_Tarjeta),
    INDEX idx_rango_antiguedad (Rango_Antiguedad)
) ENGINE=InnoDB;

-- DIM_TIPO_TRANSACCION
CREATE TABLE DIM_TIPO_TRANSACCION (
    idTipoTransaccion INT PRIMARY KEY AUTO_INCREMENT,
    Tipo_Transaccion VARCHAR(50) NOT NULL,
    INDEX idx_tipo (Tipo_Transaccion)
) ENGINE=InnoDB;

-- DIM_PERFIL_USUARIO
CREATE TABLE DIM_PERFIL_USUARIO (
    idPerfilUsuario INT PRIMARY KEY AUTO_INCREMENT,
    Usuario_ID VARCHAR(50) NOT NULL UNIQUE,
    Saldo_Cuenta FLOAT NOT NULL,
    Rango_Saldo_Cuenta VARCHAR(20) NOT NULL,
    Tiene_Historial_Fraude BOOLEAN NOT NULL,
    INDEX idx_usuario (Usuario_ID),
    INDEX idx_historial (Tiene_Historial_Fraude)
) ENGINE=InnoDB;

-- ============================================================================
-- TABLA DE HECHOS
-- ============================================================================

CREATE TABLE HECHOS_TRANSACCIONES (
    idHecho INT PRIMARY KEY AUTO_INCREMENT,
    Transaction_ID VARCHAR(50) NOT NULL UNIQUE,
    
    -- Claves foráneas
    idTiempo INT NOT NULL,
    idUbicacion INT NOT NULL,
    idComerciante INT NOT NULL,
    idDispositivo INT NOT NULL,
    idAutenticacion INT NOT NULL,
    idTarjeta INT NOT NULL,
    idTipoTransaccion INT NOT NULL,
    idPerfilUsuario INT NOT NULL,
    
    -- Hechos/Métricas
    Cantidad_Fraudes INT NOT NULL,
    Monto_Total_Fraudulento FLOAT NOT NULL,
    Monto_Total_Transacciones FLOAT NOT NULL,
    Risk_Score FLOAT NOT NULL,
    Transacciones_Fallidas_7d INT NOT NULL,
    Transacciones_Diarias INT NOT NULL,
    Promedio_Monto_7d FLOAT NOT NULL,
    
    -- Restricciones de integridad referencial
    FOREIGN KEY (idTiempo) REFERENCES DIM_TIEMPO(idTiempo),
    FOREIGN KEY (idUbicacion) REFERENCES DIM_UBICACION(idUbicacion),
    FOREIGN KEY (idComerciante) REFERENCES DIM_COMERCIANTE(idComerciante),
    FOREIGN KEY (idDispositivo) REFERENCES DIM_DISPOSITIVO(idDispositivo),
    FOREIGN KEY (idAutenticacion) REFERENCES DIM_AUTENTICACION(idAutenticacion),
    FOREIGN KEY (idTarjeta) REFERENCES DIM_TARJETA(idTarjeta),
    FOREIGN KEY (idTipoTransaccion) REFERENCES DIM_TIPO_TRANSACCION(idTipoTransaccion),
    FOREIGN KEY (idPerfilUsuario) REFERENCES DIM_PERFIL_USUARIO(idPerfilUsuario),
    
    -- Índices para optimizar consultas
    INDEX idx_transaction (Transaction_ID),
    INDEX idx_tiempo (idTiempo),
    INDEX idx_fraude (Cantidad_Fraudes),
    INDEX idx_monto (Monto_Total_Transacciones)
) ENGINE=InnoDB;

-- ============================================================================
-- VISTAS ÚTILES
-- ============================================================================

-- Vista: Transacciones monetarias (excluye <$1)
CREATE VIEW VW_TRANSACCIONES_MONETARIAS AS
SELECT * 
FROM HECHOS_TRANSACCIONES
WHERE Monto_Total_Transacciones >= 1.00;

-- Vista: Análisis completo (con todas las dimensiones)
CREATE VIEW VW_ANALISIS_COMPLETO AS
SELECT 
    h.idHecho,
    h.Transaction_ID,
    
    -- Dimensión Tiempo
    t.Fecha_Hora,
    t.Año,
    t.Trimestre,
    t.Mes_Nombre,
    t.Dia_Semana_Nombre,
    t.Hora,
    t.Es_Fin_Semana,
    t.Periodo_Dia,
    
    -- Dimensión Ubicación
    u.Location,
    u.Rango_Distancia,
    u.IP_Sospechosa,
    
    -- Dimensión Comerciante
    c.Categoria_Comerciante,
    
    -- Dimensión Dispositivo
    d.Tipo_Dispositivo,
    
    -- Dimensión Autenticación
    a.Metodo_Autenticacion,
    a.Nivel_Seguridad,
    
    -- Dimensión Tarjeta
    ta.Tipo_Tarjeta,
    ta.Rango_Antiguedad,
    ta.Antiguedad_Meses,
    
    -- Dimensión Tipo Transacción
    tt.Tipo_Transaccion,
    
    -- Dimensión Perfil Usuario
    p.Usuario_ID,
    p.Rango_Saldo_Cuenta,
    p.Tiene_Historial_Fraude,
    
    -- Hechos
    h.Cantidad_Fraudes,
    h.Monto_Total_Fraudulento,
    h.Monto_Total_Transacciones,
    h.Risk_Score,
    h.Transacciones_Fallidas_7d,
    h.Transacciones_Diarias,
    h.Promedio_Monto_7d
    
FROM HECHOS_TRANSACCIONES h
JOIN DIM_TIEMPO t ON h.idTiempo = t.idTiempo
JOIN DIM_UBICACION u ON h.idUbicacion = u.idUbicacion
JOIN DIM_COMERCIANTE c ON h.idComerciante = c.idComerciante
JOIN DIM_DISPOSITIVO d ON h.idDispositivo = d.idDispositivo
JOIN DIM_AUTENTICACION a ON h.idAutenticacion = a.idAutenticacion
JOIN DIM_TARJETA ta ON h.idTarjeta = ta.idTarjeta
JOIN DIM_TIPO_TRANSACCION tt ON h.idTipoTransaccion = tt.idTipoTransaccion
JOIN DIM_PERFIL_USUARIO p ON h.idPerfilUsuario = p.idPerfilUsuario;

-- Vista: Solo fraudes
CREATE VIEW VW_SOLO_FRAUDES AS
SELECT * 
FROM VW_ANALISIS_COMPLETO
WHERE Cantidad_Fraudes = 1;

-- Vista: Resumen por dispositivo
CREATE VIEW VW_RESUMEN_DISPOSITIVO AS
SELECT 
    d.Tipo_Dispositivo,
    COUNT(*) as Total_Transacciones,
    SUM(h.Cantidad_Fraudes) as Total_Fraudes,
    ROUND((SUM(h.Cantidad_Fraudes) * 100.0 / COUNT(*)), 2) as Tasa_Fraude,
    ROUND(SUM(h.Monto_Total_Transacciones), 2) as Monto_Total,
    ROUND(SUM(h.Monto_Total_Fraudulento), 2) as Perdidas_Fraude
FROM HECHOS_TRANSACCIONES h
JOIN DIM_DISPOSITIVO d ON h.idDispositivo = d.idDispositivo
GROUP BY d.Tipo_Dispositivo;

-- ============================================================================
-- VERIFICACIÓN
-- ============================================================================

SELECT 'Esquema creado exitosamente' as Estado;
SHOW TABLES;