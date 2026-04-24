"""
Configuración centralizada de la aplicación
"""
import os
from dotenv import load_dotenv

load_dotenv()

# ==================== GEMINI AI ====================
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', 'tu_clave_aqui')

# ==================== POSTGRESQL ====================
DB_CONFIG = {
    'dbname': os.getenv('DB_NAME', 'tu_db'),
    'user': os.getenv('DB_USER', 'tu_usuario'),
    'password': os.getenv('DB_PASSWORD', 'tu_password'),
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': os.getenv('DB_PORT', '5432')
}

# ==================== CONFIGURACIÓN DE LA APP ====================
TAMANO_MAX_DOCUMENTO = 5 * 1024 * 1024  # 5 MB
CARACTERES_MAX_PARA_IA = 2000
PREGUNTAS_DEFECTO = 3
DIAS_ESTADISTICAS_DEFECTO = 7
