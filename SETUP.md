# 🚀 GUÍA DE CONFIGURACIÓN - Sistema IA de Repaso para Estudiantes

## Requisitos Previos
- Python 3.8+
- PostgreSQL 12+ instalado y corriendo
- Una API key de Google Gemini

---

## 📋 PASO 1: Configurar Variables de Entorno

Edita el archivo `.env` con tus credenciales:

```bash
# .env
GEMINI_API_KEY=tu_api_key_de_gemini_aqui
DB_NAME=estudiante_ia
DB_USER=postgres
DB_PASSWORD=tu_password_postgres
DB_HOST=localhost
DB_PORT=5432
```

### Obtener API Key de Gemini:
1. Ve a [Google AI Studio](https://aistudio.google.com)
2. Click en "Get API Key"
3. Copia la key y pégala en `.env`

---

## 🗄️ PASO 2: Instalar Dependencias

```bash
# Activar el ambiente virtual (si lo tienes)
.venv\Scripts\activate

# Instalar paquetes
pip install -r requirements.txt
```

---

## 📦 PASO 3: Inicializar la Base de Datos

```bash
# Ejecutar el script de inicialización
python init_db.py
```

Este script:
- ✓ Crea la base de datos (si no existe)
- ✓ Crea todas las tablas necesarias
- ✓ Configura extensiones de PostgreSQL
- ✓ Crea índices para mejor rendimiento

**Nota:** Si la BD ya existe, recibirás una advertencia (esto es normal)

---

## 🧪 PASO 4: Probar la Conexión

```bash
python back.py
```

Esto ejecutará el ejemplo de uso que:
1. Crea una materia "Python Avanzado"
2. Añade notas de estudio
3. **Genera 3 preguntas fáciles con IA** ← Función Principal
4. **Genera 3 preguntas medias con IA** ← Función Principal
5. Genera un resumen automático
6. Crea un chat interactivo con IA
7. Evalúa respuestas de estudiantes

---

## 📚 FUNCIONES PRINCIPALES

### 1️⃣ Obtener Documentos de una Materia
```python
gestor = GestorEstudiantes()
docs = gestor.obtener_documentos_materia(materia_id)
```

### 2️⃣ Obtener Notas de una Materia
```python
notas = gestor.obtener_notas_materia(materia_id)
```

### 3️⃣ Generar Preguntas de Repaso (⭐ PRINCIPAL)
```python
# Generar preguntas fáciles
preguntas = gestor.generar_preguntas_repaso(
    materia_id=materia_id,
    cantidad=5,
    dificultad="facil"  # "facil", "media", "dificil"
)

# Generar preguntas medias
preguntas = gestor.generar_preguntas_repaso(
    materia_id=materia_id,
    cantidad=3,
    dificultad="media"
)
```

### 4️⃣ Generar Resumen Automático
```python
resumen = gestor.generar_resumen_materia(materia_id)
```

### 5️⃣ Chat Interactivo con IA
```python
chat_id = gestor.crear_chat(materia_id=materia_id)
gestor.enviar_mensaje_chat(chat_id, "¿Qué es una clase?")
```

### 6️⃣ Evaluar Respuestas del Estudiante
```python
evaluacion = gestor.evaluar_respuesta(
    pregunta="¿Qué es herencia en OOP?",
    respuesta_estudiante="La herencia permite que una clase herede propiedades..."
)
```

---

## 📊 Estructura de la Base de Datos

```
usuarios (id, nombre, email, password_hash, ...)
├── materias (nombre, descripcion, ...)
├── documentos (nombre_original, tipo_archivo, texto_extraido, ...)
├── notas (titulo, contenido, fijada, ...)
├── chats_ia (conversaciones con IA, ...)
├── mensajes_chat (contenido de conversaciones, ...)
├── actividades (tareas, ...)
├── recordatorios (notificaciones, ...)
└── estadisticas_diarias (seguimiento de progreso, ...)
```

---

## 🔗 Flujo Completo de Uso

```
1. Usuario crea una materia
   ↓
2. Usuario sube documentos o crea notas
   ↓
3. IA Analiza documentos + notas
   ↓
4. IA Genera preguntas de repaso personalizadas
   ↓
5. Estudiante responde preguntas
   ↓
6. IA Evalúa las respuestas y da retroalimentación
   ↓
7. Se registran estadísticas de progreso
```

---

## 🛠️ Solución de Problemas

### Error: "No se puede conectar a PostgreSQL"
- Verifica que PostgreSQL está corriendo
- Revisa las credenciales en `.env`
- Prueba con: `psql -U postgres -h localhost`

### Error: "API Key de Gemini inválida"
- Obtén una nueva key en https://aistudio.google.com
- Asegúrate de reemplazar el valor en `.env`

### Error: "Base de datos ya existe"
- Esto es normal si ya la inicializaste
- Las tablas se crearán normalmente

### La IA genera respuestas cortas
- Aumenta la cantidad de contenido (documentos/notas)
- Usa la función `obtener_contenido_materia_completo()` para ver qué contenido ve la IA

---

## 5️⃣ Uso de la Aplicación

```python
from back import GestorEstudiantes

# Inicializar
gestor = GestorEstudiantes()

# Crear materia
materia_id = gestor.crear_materia("Python Avanzado")

# Generar preguntas con IA
preguntas = gestor.generar_preguntas_ia(doc_id, cantidad=3)

# Chat con IA
chat_id = gestor.crear_chat(materia_id=materia_id)
gestor.enviar_mensaje_chat(chat_id, "¿Qué es POO?")

# Evaluar respuesta
gestor.evaluar_respuesta(
    "¿Qué es una clase?",
    "Una plantilla para crear objetos"
)

# Ver estadísticas
gestor.obtener_estadisticas(dias=7)

# Desconectar
gestor.desconectar()
```

## 📋 Funcionalidades Principales

### 🎓 Gestión de Materias
- `crear_materia()` - Crear nueva materia
- `listar_materias()` - Ver todas las materias

### 📄 Documentos
- `subir_documento()` - Subir archivos (txt, pdf, docx, imágenes)

### 🤖 IA Integrada
- `generar_preguntas_ia()` - Preguntas generadas por Gemini
- `crear_chat()` - Crear sesión de chat
- `enviar_mensaje_chat()` - Comunicación bidireccional con IA
- `evaluar_respuesta()` - Evaluar respuestas de estudiantes

### 📊 Estadísticas
- `registrar_estadisticas()` - Guardar progreso diario
- `obtener_estadisticas()` - Ver histórico de estadísticas

## 🔧 Solución de Problemas

### "Error de conexión a PostgreSQL"
- Verifica que PostgreSQL esté corriendo
- Comprueba las credenciales en `.env`
- Asegúrate de que el usuario tiene permisos

### "API Key no válida"
- Verifica que copiaste correctamente la clave de Gemini
- Confirma que esté en `.env`
- Revisa que la API esté habilitada en Google Cloud

### "Tabla no existe"
- Ejecuta nuevamente: `psql -U tu_usuario -d tu_db -f schema.sql`
- Verifica que estés conectado a la BD correcta

## 📚 Estructura de la Base de Datos

La aplicación utiliza 13 tablas principales:
- **usuarios** - Autenticación de usuarios
- **materias** - Temas/asignaturas
- **documentos** - Archivos subidos
- **notas** - Notas de estudio
- **chats_ia** - Sesiones de chat
- **mensajes_chat** - Historial de conversaciones
- **actividades** - Tareas y trabajos
- **recordatorios** - Notificaciones
- **config_pomodoro** - Configuración de técnica Pomodoro
- **sesiones_pomodoro** - Historial de sesiones
- **estadisticas_diarias** - Métricas de progreso

## 🎯 Próximas Mejoras

- [ ] Procesamiento de PDFs
- [ ] Análisis de rendimiento del estudiante
- [ ] Recomendaciones personalizadas con IA
- [ ] Exportar reportes
- [ ] Sistema de gamificación
