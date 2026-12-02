import sqlite3
from core.config import DB_NAME

def get_connection():
    """Retorna una conexión a la base de datos SQLite."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row # Permite acceder a los datos por nombre de columna
    return conn

def inicializar_db():
    """Crea las tablas si no existen."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Tabla Técnicos (Login)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tecnicos (
            id_empleado TEXT PRIMARY KEY,
            nombre TEXT NOT NULL,
            clave_hash TEXT NOT NULL
        )
    ''')
    
    # Tabla Reportes de Mantenimiento
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS reportes (
            id_reporte TEXT PRIMARY KEY,
            id_empleado TEXT,
            tipo_equipo TEXT,
            marca_modelo TEXT,
            numero_serie TEXT,
            notas_diagnostico TEXT,
            latitud REAL,
            longitud REAL,
            foto_antes_path TEXT,
            foto_despues_path TEXT,
            firma_hash TEXT,
            fecha_hora TEXT,
            FOREIGN KEY (id_empleado) REFERENCES tecnicos(id_empleado)
        )
    ''')
    
    conn.commit()
    conn.close()
    print("Base de datos inicializada correctamente.")