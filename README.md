# 📚 Sistema IA de Repaso para Estudiantes

Un sistema inteligente que utiliza **Google Gemini AI** y **PostgreSQL** para ayudar a estudiantes a repasar creando preguntas personalizadas basadas en sus documentos y notas.

---

## ✨ Características Principales

- 🤖 **Generación de Preguntas Inteligentes** con Gemini AI
- 📝 **Gestión de Materias y Notas** con PostgreSQL
- 📄 **Subida de Documentos** (PDF, DOCX, TXT)
- 💬 **Chat Interactivo** con la IA sobre temas de estudio
- ✅ **Evaluación Automática** de respuestas del estudiante
- 📊 **Estadísticas de Progreso** y seguimiento
- 🎯 **Dificultad Personalizable** (fácil, media, difícil)

---

## 🚀 Inicio Rápido

### 1. Configura el archivo `.env`
```bash
GEMINI_API_KEY=tu_api_key
DB_NAME=estudiante_ia
DB_USER=postgres
DB_PASSWORD=tu_password_postgres
```

### 2. Instala las dependencias
```bash
pip install -r requirements.txt
```

### 3. Inicializa la base de datos
```bash
python init_db.py
```

### 4. Verifica la configuración
```bash
python verify_setup.py
```

### 5. Prueba el sistema
```bash
python back.py
```

---

## 📚 Funciones Principales

### Generación de Preguntas de Repaso ⭐
```python
from back import GestorEstudiantes

gestor = GestorEstudiantes()

# Crear una materia
materia_id = gestor.crear_materia("Python Avanzado")

# Agregar notas
gestor.crear_nota(
    materia_id,
    "Conceptos OOP",
    "Las clases son plantillas para crear objetos..."
)

# ✨ GENERAR PREGUNTAS
preguntas = gestor.generar_preguntas_repaso(
    materia_id=materia_id,
    cantidad=5,
    dificultad="media"  # "facil", "media", "dificil"
)
```

### Chat con IA
```python
chat_id = gestor.crear_chat(materia_id=materia_id)
gestor.enviar_mensaje_chat(chat_id, "¿Qué es herencia en OOP?")
```

### Evaluar Respuestas
```python
evaluacion = gestor.evaluar_respuesta(
    pregunta="¿Qué es una clase?",
    respuesta_estudiante="Una plantilla para crear objetos..."
)
```

### Obtener Resumen
```python
resumen = gestor.generar_resumen_materia(materia_id)
```

---

## 📂 Estructura de Archivos

```
ProyectoSO/
├── back.py                 # Lógica principal con GestorEstudiantes
├── config.py              # Configuración centralizada
├── init_db.py             # Script para inicializar la BD
├── verify_setup.py        # Verificar que todo esté bien configurado
├── schema.sql             # Estructura de la base de datos
├── requirements.txt       # Paquetes necesarios
├── .env                   # Variables de entorno (tu creas esto)
├── SETUP.md              # Guía de instalación detallada
├── API_REFERENCE.md      # Referencia de funciones
└── README.md             # Este archivo
```

---

## 🗄️ Base de Datos PostgreSQL

El sistema organiza los datos en estas tablas principales:

| Tabla | Descripción |
|-------|-------------|
| `usuarios` | Información de usuarios |
| `materias` | Asignaturas/cursos |
| `documentos` | Archivos subidos |
| `notas` | Notas de estudio |
| `chats_ia` | Sesiones de chat |
| `mensajes_chat` | Conversaciones |
| `estadisticas_diarias` | Progreso del estudiante |

---

## 🎯 Flujo de Uso Típico

```
1. Estudiante crea una materia
        ↓
2. Sube documentos o crea notas
        ↓
3. IA analiza el contenido
        ↓
4. IA genera preguntas personalizadas
        ↓
5. Estudiante responde las preguntas
        ↓
6. IA evalúa y da retroalimentación
        ↓
7. Sistema registra progreso
```

---

## 🛠️ Requisitos

- **Python 3.8+**
- **PostgreSQL 12+**
- **API Key de Google Gemini** (gratuita)

---

## 📦 Dependencias

```
psycopg2-binary==2.9.9
google-generativeai==0.3.0
python-dotenv==1.0.0
```

---

## 🔧 Configuración

### Obtener API Key de Gemini

1. Ve a [Google AI Studio](https://aistudio.google.com)
2. Haz clic en "Get API Key"
3. Selecciona o crea un proyecto
4. Copia la key
5. Pégala en tu archivo `.env`:
   ```
   GEMINI_API_KEY=tu_key_aqui
   ```

### Configurar PostgreSQL

```bash
# En Windows
psql -U postgres

# Crear base de datos
CREATE DATABASE estudiante_ia;
```

---

## 💡 Ejemplos de Uso

### Ejemplo 1: Generar preguntas de una materia
```python
from back import GestorEstudiantes

gestor = GestorEstudiantes()
materia_id = "uuid-de-la-materia"

preguntas = gestor.generar_preguntas_repaso(
    materia_id,
    cantidad=10,
    dificultad="dificil"
)
```

### Ejemplo 2: Chat interactivo
```python
chat_id = gestor.crear_chat(materia_id=materia_id)

# Primera pregunta
gestor.enviar_mensaje_chat(chat_id, "¿Cuáles son los pilares de OOP?")

# Seguimiento
gestor.enviar_mensaje_chat(chat_id, "¿Puedes dar un ejemplo?")
```

### Ejemplo 3: Sistema completo
```python
# Crear materia
materia = gestor.crear_materia("Cálculo", "Derivadas e integrales")

# Agregar contenido
gestor.crear_nota(materia, "Derivada", "La derivada es la pendiente...")

# Generar preguntas
preguntas = gestor.generar_preguntas_repaso(materia)

# Evaluar
evaluacion = gestor.evaluar_respuesta("¿Qué es una derivada?", "Es...")
```

---

## 📈 Próximas Mejoras

- [ ] Interfaz web con React/Vue
- [ ] Mobile app
- [ ] Integración con Google Drive
- [ ] Sistema de badges y logros
- [ ] Análisis de fortalezas/debilidades
- [ ] Exportar preguntas a PDF
- [ ] Predicciones de desempeño

---

## 📞 Solución de Problemas

### "Error de conexión a PostgreSQL"
```bash
# Verifica que PostgreSQL esté corriendo
psql -U postgres -h localhost
```

### "API Key inválida"
- Obtén una nueva en https://aistudio.google.com
- Actualiza el `.env`

### "Base de datos no existe"
```bash
python init_db.py
```

---

## 📝 Licencia

Este proyecto es de código abierto.

---

## 🎓 Casos de Uso

- **Estudiantes**: Repaso automático basado en apuntes
- **Profesores**: Generar bancos de preguntas
- **Tutorías**: Evaluación personalizada
- **Autoaprendizaje**: Sistema de práctica inteligente

---

**¿Listo para empezar?** → Lee [SETUP.md](SETUP.md)
