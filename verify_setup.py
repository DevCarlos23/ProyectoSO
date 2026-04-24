"""
Script de verificación: Valida que todo está configurado correctamente
"""

import sys
import os

def verificar_entorno():
    """Verifica que el entorno esté configurado correctamente"""
    
    print("🔍 Verificando configuración...\n")
    
    # 1. Verificar .env existe
    if not os.path.exists('.env'):
        print("❌ Archivo .env no encontrado")
        print("   Solución: Crea el archivo .env con tus credenciales")
        return False
    print("✅ Archivo .env existe")
    
    # 2. Verificar paquetes instalados
    try:
        import psycopg2
        print("✅ psycopg2 instalado")
    except ImportError:
        print("❌ psycopg2 no está instalado")
        print("   Solución: pip install psycopg2-binary")
        return False
    
    try:
        import google.generativeai
        print("✅ google-generativeai instalado")
    except ImportError:
        print("❌ google-generativeai no está instalado")
        print("   Solución: pip install google-generativeai")
        return False
    
    try:
        import dotenv
        print("✅ python-dotenv instalado")
    except ImportError:
        print("❌ python-dotenv no está instalado")
        print("   Solución: pip install python-dotenv")
        return False
    
    # 3. Verificar config.py
    try:
        from config import GEMINI_API_KEY, DB_CONFIG
        print("✅ config.py cargado correctamente")
        
        if GEMINI_API_KEY == "tu_clave_aqui":
            print("⚠️  Advertencia: GEMINI_API_KEY no está configurada en .env")
            return False
        print("✅ GEMINI_API_KEY configurada")
        
    except Exception as e:
        print(f"❌ Error cargando config.py: {e}")
        return False
    
    # 4. Intentar conexión a PostgreSQL
    try:
        import psycopg2
        from config import DB_CONFIG
        
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()
        cursor.execute("SELECT 1")
        cursor.close()
        conn.close()
        print("✅ Conexión a PostgreSQL exitosa")
    except psycopg2.OperationalError as e:
        print(f"❌ No se pudo conectar a PostgreSQL")
        print(f"   Error: {e}")
        print(f"   Verifica que PostgreSQL está corriendo en {DB_CONFIG['host']}:{DB_CONFIG['port']}")
        return False
    except Exception as e:
        print(f"❌ Error de conexión: {e}")
        return False
    
    # 5. Verificar que la BD existe
    try:
        # Intentar conectar a la BD específica
        conn = psycopg2.connect(**DB_CONFIG)
        print("✅ Base de datos accesible")
        conn.close()
    except psycopg2.ProgrammingError:
        print("⚠️  La base de datos aún no está inicializada")
        print("   Ejecuta: python init_db.py")
        return False
    
    return True

if __name__ == "__main__":
    print("=" * 60)
    print("VERIFICADOR DE CONFIGURACIÓN")
    print("=" * 60 + "\n")
    
    if verificar_entorno():
        print("\n" + "=" * 60)
        print("✅ ¡TODO ESTÁ CONFIGURADO CORRECTAMENTE!")
        print("=" * 60)
        print("\nPuedes ejecutar: python back.py")
        sys.exit(0)
    else:
        print("\n" + "=" * 60)
        print("❌ Hay problemas de configuración")
        print("=" * 60)
        sys.exit(1)
