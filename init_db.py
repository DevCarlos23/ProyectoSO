"""
Script de inicialización de la base de datos PostgreSQL
Este script crea todas las tablas y extensiones necesarias
"""

import psycopg2
from config import DB_CONFIG
import sys

def crear_base_datos():
    """Crea la base de datos y todas las tablas necesarias"""
    
    try:
        # Conectar a PostgreSQL sin especificar la base de datos
        conn = psycopg2.connect(
            host=DB_CONFIG['host'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password'],
            port=DB_CONFIG['port']
        )
        conn.autocommit = True
        cursor = conn.cursor()
        
        # Crear base de datos si no existe
        db_name = DB_CONFIG['dbname']
        cursor.execute(f"CREATE DATABASE {db_name};")
        print(f"✓ Base de datos '{db_name}' creada exitosamente")
        cursor.close()
        conn.close()
        
        # Conectar a la nueva base de datos
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # Leer y ejecutar el schema
        with open('schema.sql', 'r', encoding='utf-8') as f:
            schema = f.read()
        
        cursor.execute(schema)
        conn.commit()
        print("✓ Todas las tablas creadas exitosamente")
        
        cursor.close()
        conn.close()
        
        print("\n✅ Base de datos inicializada correctamente")
        print(f"📍 Host: {DB_CONFIG['host']}")
        print(f"📍 Usuario: {DB_CONFIG['user']}")
        print(f"📍 Base de datos: {DB_CONFIG['dbname']}")
        
    except psycopg2.errors.DuplicateDatabase:
        print(f"⚠️  La base de datos '{DB_CONFIG['dbname']}' ya existe")
    except psycopg2.Error as e:
        print(f"✗ Error: {e}")
        sys.exit(1)
    except FileNotFoundError:
        print("✗ No se encontró el archivo schema.sql")
        sys.exit(1)
    except Exception as e:
        print(f"✗ Error inesperado: {e}")
        sys.exit(1)

if __name__ == "__main__":
    print("🔧 Inicializando base de datos...")
    crear_base_datos()
