# 📚 API Reference - GestorEstudiantes

## Tabla de Contenidos
1. [Inicialización](#inicialización)
2. [Gestión de Materias](#gestión-de-materias)
3. [Gestión de Documentos](#gestión-de-documentos)
4. [IA y Preguntas](#ia-y-preguntas)
5. [Chat con IA](#chat-con-ia)
6. [Evaluación](#evaluación)
7. [Estadísticas](#estadísticas)

---

## Inicialización

### `GestorEstudiantes(usuario_id=None)`

Inicializa el gestor y conecta con PostgreSQL.

```python
# Con usuario_id específico
gestor = GestorEstudiantes(usuario_id="uuid-aqui")

# Sin usuario_id (genera uno automático)
gestor = GestorEstudiantes()
```

**Parámetros:**
- `usuario_id` (str, opcional): UUID del usuario. Si no se proporciona, se genera uno nuevo.

**Ejemplo:**
```python
gestor = GestorEstudiantes("550e8400-e29b-41d4-a716-446655440000")
```

---

## Gestión de Materias

### `crear_materia(nombre, descripcion="")`

Crea una nueva materia en la base de datos.

```python
materia_id = gestor.crear_materia(
    nombre="Python Avanzado",
    descripcion="Programación orientada a objetos"
)
```

**Parámetros:**
- `nombre` (str, requerido): Nombre de la materia
- `descripcion` (str, opcional): Descripción de la materia

**Retorna:** UUID de la materia creada

**Ejemplo completo:**
```python
materia_id = gestor.crear_materia(
    "Bases de Datos SQL",
    "Aprende SQL desde cero"
)
print(materia_id)  # 123e4567-e89b-12d3-a456-426614174000
```

---

### `listar_materias()`

Lista todas las materias del usuario (sin archivar).

```python
materias = gestor.listar_materias()
```

**Retorna:** Lista de diccionarios con estructura:
```python
[
    {
        'id': 'uuid',
        'nombre': 'Python Avanzado',
        'descripcion': 'Descripción...'
    },
    ...
]
```

**Ejemplo:**
```python
materias = gestor.listar_materias()
for materia in materias:
    print(f"ID: {materia['id']}, Nombre: {materia['nombre']}")
```

---

## Gestión de Documentos

### `subir_documento(materia_id, nombre, ruta_archivo, tipo_archivo)`

Sube un documento a una materia y extrae su texto.

```python
doc_id = gestor.subir_documento(
    materia_id="uuid-materia",
    nombre="clase_01.txt",
    ruta_archivo="ruta/local/clase_01.txt",
    tipo_archivo="txt"
)
```

**Parámetros:**
- `materia_id` (str): UUID de la materia
- `nombre` (str): Nombre del archivo
- `ruta_archivo` (str): Ruta local del archivo
- `tipo_archivo` (str): Tipo ('txt', 'pdf', 'docx', 'imagen')

**Retorna:** UUID del documento creado

**Tipos soportados:**
- `txt` - Archivos de texto plano
- `pdf` - Documentos PDF
- `docx` - Documentos Word
- `imagen` - Imágenes (jpg, png, etc.)

**Ejemplo:**
```python
doc_id = gestor.subir_documento(
    materia_id="550e8400-e29b-41d4-a716-446655440000",
    nombre="capitulo_1.txt",
    ruta_archivo="docs/capitulo_1.txt",
    tipo_archivo="txt"
)
```

---

## IA y Preguntas

### `generar_preguntas_ia(documento_id, cantidad=3)`

Genera preguntas educativas inteligentes usando Gemini basadas en el contenido del documento.

```python
preguntas = gestor.generar_preguntas_ia(
    documento_id="uuid-doc",
    cantidad=5
)
```

**Parámetros:**
- `documento_id` (str): UUID del documento
- `cantidad` (int, default=3): Número de preguntas a generar

**Retorna:** Lista de strings con las preguntas generadas

**Ejemplo:**
```python
preguntas = gestor.generar_preguntas_ia(doc_id, cantidad=5)
for i, pregunta in enumerate(preguntas, 1):
    print(f"{i}. {pregunta}")
```

**Salida esperada:**
```
1. ¿Cuál es la diferencia entre una lista y un diccionario en Python?
2. ¿Cómo se define una función con parámetros en Python?
3. ¿Qué son los operadores de comparación y cuándo se usan?
4. Explica el concepto de indentación en Python
5. ¿Qué es un bucle for y para qué se utiliza?
```

---

## Chat con IA

### `crear_chat(materia_id=None, documento_id=None)`

Crea una nueva sesión de chat con la IA.

```python
chat_id = gestor.crear_chat(
    materia_id="uuid-materia",
    documento_id="uuid-doc"
)
```

**Parámetros:**
- `materia_id` (str, opcional): UUID de la materia
- `documento_id` (str, opcional): UUID del documento para contexto

**Retorna:** UUID del chat creado

**Ejemplo:**
```python
chat_id = gestor.crear_chat(
    materia_id="550e8400-e29b-41d4-a716-446655440000"
)
```

---

### `enviar_mensaje_chat(chat_id, mensaje_usuario)`

Envía un mensaje a la IA y recibe una respuesta contextualizada.

```python
respuesta = gestor.enviar_mensaje_chat(
    chat_id="uuid-chat",
    mensaje_usuario="¿Qué es la herencia en POO?"
)
```

**Parámetros:**
- `chat_id` (str): UUID del chat
- `mensaje_usuario` (str): Pregunta o mensaje del usuario

**Retorna:** Respuesta de la IA (string)

**Características:**
- ✅ Usa contexto del documento si está disponible
- ✅ Almacena automáticamente el historial
- ✅ Respuestas educativas y contextualizadas

**Ejemplo completo:**
```python
# Crear chat para una materia
chat_id = gestor.crear_chat(materia_id=materia_id)

# Conversar
respuesta = gestor.enviar_mensaje_chat(
    chat_id,
    "¿Cuál es la diferencia entre if y elif?"
)
print(respuesta)
# Output: "La diferencia entre if y elif es que if..."
```

---

## Evaluación

### `evaluar_respuesta(pregunta, respuesta_estudiante)`

Evalúa la respuesta de un estudiante usando Gemini AI.

```python
evaluacion = gestor.evaluar_respuesta(
    pregunta="¿Qué es una clase en POO?",
    respuesta_estudiante="Una clase es un blueprint para crear objetos"
)
```

**Parámetros:**
- `pregunta` (str): La pregunta formulada
- `respuesta_estudiante` (str): La respuesta del estudiante

**Retorna:** Evaluación detallada (string) con:
- Calificación (0-100)
- Fortalezas
- Áreas de mejora
- Respuesta modelo (opcional)

**Ejemplo:**
```python
evaluacion = gestor.evaluar_respuesta(
    "¿Cómo se declara una variable en Python?",
    "Con el signo = se asigna un valor a una variable"
)
print(evaluacion)
```

**Formato de salida:**
```
Calificación: 85/100

Fortalezas:
- Identificaste correctamente el operador de asignación
- La respuesta es concisa y directa

Áreas de mejora:
- Podrías mencionar que no necesitas especificar el tipo
- Ejemplo: nombre = "Juan"

Respuesta modelo:
En Python, las variables se declaran asignando un valor...
```

---

## Estadísticas

### `registrar_estadisticas(pomodoros=0, minutos=0, tareas=0)`

Registra estadísticas diarias del estudiante.

```python
gestor.registrar_estadisticas(
    pomodoros=2,
    minutos=50,
    tareas=1
)
```

**Parámetros:**
- `pomodoros` (int, default=0): Pomodoros completados
- `minutos` (int, default=0): Minutos estudiados
- `tareas` (int, default=0): Tareas completadas

**Ejemplo:**
```python
# Después de una sesión de estudio
gestor.registrar_estadisticas(
    pomodoros=3,
    minutos=75,
    tareas=2
)
```

---

### `obtener_estadisticas(dias=7)`

Obtiene estadísticas de los últimos N días.

```python
stats = gestor.obtener_estadisticas(dias=7)
```

**Parámetros:**
- `dias` (int, default=7): Número de días a recuperar

**Retorna:** Lista de diccionarios con estructura:
```python
[
    {
        'fecha': date(2024, 4, 23),
        'pomodoros_completados': 3,
        'minutos_estudiados': 75,
        'tareas_completadas': 2
    },
    ...
]
```

**Ejemplo:**
```python
stats = gestor.obtener_estadisticas(dias=30)

total_minutos = sum(s['minutos_estudiados'] for s in stats)
total_tareas = sum(s['tareas_completadas'] for s in stats)

print(f"Minutos totales: {total_minutos}")
print(f"Tareas completadas: {total_tareas}")
```

---

### `desconectar()`

Cierra la conexión con la base de datos.

```python
gestor.desconectar()
```

**Importante:** Siempre llamar al final de tu código.

**Ejemplo con try-finally:**
```python
gestor = GestorEstudiantes()

try:
    # Tu código aquí
    gestor.crear_materia("Python")
finally:
    gestor.desconectar()
```

---

## Manejo de Errores

### Excepciones comunes

```python
try:
    gestor = GestorEstudiantes()
    materia_id = gestor.crear_materia("Python")
except psycopg2.Error as e:
    print(f"Error de BD: {e}")
except Exception as e:
    print(f"Error: {e}")
finally:
    gestor.desconectar()
```

---

## Casos de Uso Prácticos

### 1. Crear un cuestionario automatizado
```python
gestor = GestorEstudiantes()
doc_id = gestor.subir_documento(materia_id, "contenido.txt", "contenido.txt", "txt")
preguntas = gestor.generar_preguntas_ia(doc_id, cantidad=10)
```

### 2. Sistema de tutoría interactivo
```python
chat_id = gestor.crear_chat(materia_id=materia_id)
for pregunta in preguntas:
    respuesta = gestor.enviar_mensaje_chat(chat_id, pregunta)
    evaluacion = gestor.evaluar_respuesta(pregunta, respuesta)
```

### 3. Generar reportes de progreso
```python
gestor.registrar_estadisticas(pomodoros=3, minutos=75, tareas=2)
stats = gestor.obtener_estadisticas(dias=30)
```

---

## Notas Importantes

- 🔑 **Clave API:** Configura tu clave de Gemini en `.env`
- 🗄️ **Base de Datos:** Asegúrate de que PostgreSQL esté corriendo
- 🔒 **Autenticación:** La aplicación genera un UUID de usuario automáticamente
- 📄 **Límites:** Los documentos se limitan a 2000 caracteres para IA
- 💾 **Historial:** Todos los mensajes se guardan automáticamente en la BD

---

## Soporte

Para reportar bugs o sugerir mejoras, contacta al equipo de desarrollo.
