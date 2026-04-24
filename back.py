import json
import random
from datetime import datetime, timedelta
from uuid import uuid4
import psycopg2
from psycopg2.extras import RealDictCursor
import google.generativeai as genai
from config import GEMINI_API_KEY, DB_CONFIG, CARACTERES_MAX_PARA_IA, PREGUNTAS_DEFECTO

# ==================== CONFIG IA ====================
genai.configure(api_key=GEMINI_API_KEY)
modelo_ia = genai.GenerativeModel('gemini-pro')

# ==================== CONEXIÓN A BD ====================
class ConexionBD:
    def __init__(self, config=DB_CONFIG):
        self.config = config
        self.conexion = None
    
    def conectar(self):
        try:
            self.conexion = psycopg2.connect(**self.config)
            print("✓ Conectado a PostgreSQL")
            return self.conexion
        except psycopg2.Error as e:
            print(f"✗ Error de conexión: {e}")
            return None
    
    def desconectar(self):
        if self.conexion:
            self.conexion.close()
            print("✓ Desconectado de PostgreSQL")
    
    def ejecutar_query(self, query, params=None, fetch=False):
        try:
            cursor = self.conexion.cursor(cursor_factory=RealDictCursor)
            cursor.execute(query, params or ())
            
            if fetch:
                resultado = cursor.fetchall()
            else:
                self.conexion.commit()
                resultado = cursor.rowcount
            
            cursor.close()
            return resultado
        except psycopg2.Error as e:
            print(f"✗ Error en query: {e}")
            self.conexion.rollback()
            return None

# ==================== GESTOR DE ESTUDIANTES CON IA ====================
class GestorEstudiantes:
    def __init__(self, usuario_id=None):
        self.bd = ConexionBD()
        self.bd.conectar()
        self.usuario_id = usuario_id or str(uuid4())
    
    # ========== GESTIÓN DE MATERIAS ==========
    def crear_materia(self, nombre, descripcion=""):
        query = """
        INSERT INTO materias (usuario_id, nombre, descripcion, created_at)
        VALUES (%s, %s, %s, %s)
        RETURNING id, nombre
        """
        resultado = self.bd.ejecutar_query(
            query, 
            (self.usuario_id, nombre, descripcion, datetime.now()),
            fetch=True
        )
        if resultado:
            print(f"✓ Materia '{nombre}' creada")
            return resultado[0]['id']
        return None
    
    def listar_materias(self):
        query = "SELECT id, nombre, descripcion FROM materias WHERE usuario_id = %s AND NOT archivada"
        materias = self.bd.ejecutar_query(query, (self.usuario_id,), fetch=True)
        if materias:
            print("\n📚 Materias:")
            for m in materias:
                print(f"  - {m['nombre']} (ID: {m['id']})")
        return materias
    
    # ========== GESTIÓN DE DOCUMENTOS ==========
    def subir_documento(self, materia_id, nombre, ruta_archivo, tipo_archivo):
        """Sube documento y extrae texto para procesamiento con IA"""
        try:
            with open(ruta_archivo, 'r', encoding='utf-8') as f:
                texto_extraido = f.read()
        except:
            texto_extraido = ""
        
        query = """
        INSERT INTO documentos (usuario_id, materia_id, nombre_original, ruta_storage, 
                               tipo_archivo, texto_extraido, procesado, created_at)
        VALUES (%s, %s, %s, %s, %s, %s, true, %s)
        RETURNING id
        """
        resultado = self.bd.ejecutar_query(
            query,
            (self.usuario_id, materia_id, nombre, ruta_archivo, tipo_archivo, 
             texto_extraido, datetime.now()),
            fetch=True
        )
        if resultado:
            print(f"✓ Documento '{nombre}' subido")
            return resultado[0]['id']
        return None
    
    # ========== GENERACIÓN DE PREGUNTAS CON IA ==========
    def generar_preguntas_ia(self, documento_id, cantidad=3):
        """Genera preguntas inteligentes usando Gemini basadas en el documento"""
        query = "SELECT texto_extraido, nombre_original FROM documentos WHERE id = %s"
        doc = self.bd.ejecutar_query(query, (documento_id,), fetch=True)
        
        if not doc or not doc[0]['texto_extraido']:
            print("✗ Documento no encontrado o sin contenido")
            return None
        
        contenido = doc[0]['texto_extraido'][:2000]  # Limitar a 2000 caracteres
        nombre_doc = doc[0]['nombre_original']
        
        prompt = f"""
        Basándote en el siguiente contenido, genera {cantidad} preguntas educativas 
        de nivel intermedio que ayuden a evaluar la comprensión:
        
        CONTENIDO:
        {contenido}
        
        Formato: Una pregunta por línea, sin números.
        """
        
        try:
            respuesta = modelo_ia.generate_content(prompt)
            preguntas = respuesta.text.strip().split('\n')
            preguntas = [p.strip() for p in preguntas if p.strip()][:cantidad]
            
            print(f"\n📚 Preguntas para '{nombre_doc}':")
            for i, pregunta in enumerate(preguntas, 1):
                print(f"{i}. {pregunta}")
            
            return preguntas
        except Exception as e:
            print(f"✗ Error generando preguntas: {e}")
            return None
    
    # ========== SISTEMA DE CHAT CON IA ==========
    def crear_chat(self, materia_id=None, documento_id=None):
        """Crea una sesión de chat con IA"""
        query = """
        INSERT INTO chats_ia (usuario_id, materia_id, documento_id, created_at)
        VALUES (%s, %s, %s, %s)
        RETURNING id
        """
        resultado = self.bd.ejecutar_query(
            query,
            (self.usuario_id, materia_id, documento_id, datetime.now()),
            fetch=True
        )
        if resultado:
            print("✓ Chat creado")
            return resultado[0]['id']
        return None
    
    def enviar_mensaje_chat(self, chat_id, mensaje_usuario):
        """Envía mensaje y obtiene respuesta de IA"""
        
        # Guardar mensaje del usuario
        query_usuario = """
        INSERT INTO mensajes_chat (chat_id, rol, contenido, modelo_ia, created_at)
        VALUES (%s, 'user', %s, 'gemini-pro', %s)
        """
        self.bd.ejecutar_query(
            query_usuario,
            (chat_id, mensaje_usuario, datetime.now())
        )
        
        # Obtener contexto del documento si existe
        query_context = """
        SELECT c.documento_id, d.texto_extraido 
        FROM chats_ia c
        LEFT JOIN documentos d ON c.documento_id = d.id
        WHERE c.id = %s
        """
        context = self.bd.ejecutar_query(query_context, (chat_id,), fetch=True)
        texto_documento = context[0]['texto_extraido'][:1000] if context and context[0]['texto_extraido'] else ""
        
        # Generar respuesta con IA
        prompt = f"""
        Eres un asistente educativo. Responde de manera clara y educativa.
        {f'CONTEXTO DEL DOCUMENTO: {texto_documento}' if texto_documento else ''}
        
        Pregunta del estudiante: {mensaje_usuario}
        """
        
        try:
            respuesta_ia = modelo_ia.generate_content(prompt).text
            
            # Guardar respuesta de IA
            query_asistente = """
            INSERT INTO mensajes_chat (chat_id, rol, contenido, modelo_ia, created_at)
            VALUES (%s, 'assistant', %s, 'gemini-pro', %s)
            """
            self.bd.ejecutar_query(
                query_asistente,
                (chat_id, respuesta_ia, datetime.now())
            )
            
            print(f"\n🤖 Asistente: {respuesta_ia}")
            return respuesta_ia
        except Exception as e:
            print(f"✗ Error en chat: {e}")
            return None
    
    # ========== EVALUACIÓN DE RESPUESTAS ==========
    def evaluar_respuesta(self, pregunta, respuesta_estudiante):
        """Evalúa la respuesta del estudiante usando IA"""
        prompt = f"""
        Como evaluador educativo, califica la siguiente respuesta:
        
        PREGUNTA: {pregunta}
        RESPUESTA DEL ESTUDIANTE: {respuesta_estudiante}
        
        Proporciona:
        1. Calificación (0-100)
        2. Fortalezas (2-3 líneas)
        3. Áreas de mejora (2-3 líneas)
        4. Respuesta modelo (opcional)
        """
        
        try:
            evaluacion = modelo_ia.generate_content(prompt).text
            print(f"\n✅ Evaluación:\n{evaluacion}")
            return evaluacion
        except Exception as e:
            print(f"✗ Error evaluando: {e}")
            return None
    
    # ========== ESTADÍSTICAS ==========
    def registrar_estadisticas(self, pomodoros=0, minutos=0, tareas=0):
        """Registra estadísticas diarias"""
        query = """
        INSERT INTO estadisticas_diarias 
        (usuario_id, fecha, pomodoros_completados, minutos_estudiados, tareas_completadas)
        VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT (usuario_id, fecha) DO UPDATE SET
            pomodoros_completados = pomodoros_completados + EXCLUDED.pomodoros_completados,
            minutos_estudiados = minutos_estudiados + EXCLUDED.minutos_estudiados,
            tareas_completadas = tareas_completadas + EXCLUDED.tareas_completadas
        """
        self.bd.ejecutar_query(
            query,
            (self.usuario_id, datetime.now().date(), pomodoros, minutos, tareas)
        )
        print("✓ Estadísticas registradas")
    
    def obtener_estadisticas(self, dias=7):
        """Obtiene estadísticas de los últimos N días"""
        query = """
        SELECT fecha, pomodoros_completados, minutos_estudiados, tareas_completadas
        FROM estadisticas_diarias
        WHERE usuario_id = %s AND fecha >= %s
        ORDER BY fecha DESC
        """
        fecha_inicio = datetime.now().date() - timedelta(days=dias)
        stats = self.bd.ejecutar_query(query, (self.usuario_id, fecha_inicio), fetch=True)
        
        if stats:
            print(f"\n📊 Estadísticas últimos {dias} días:")
            for s in stats:
                print(f"  {s['fecha']}: {s['minutos_estudiados']}min | {s['pomodoros_completados']} pomodoros | {s['tareas_completadas']} tareas")
        return stats
    
    # ========== OBTENER MATERIALES DE ESTUDIO ==========
    def obtener_documentos_materia(self, materia_id):
        """Obtiene todos los documentos de una materia"""
        query = """
        SELECT id, nombre_original, texto_extraido, tipo_archivo
        FROM documentos
        WHERE usuario_id = %s AND materia_id = %s
        ORDER BY created_at DESC
        """
        docs = self.bd.ejecutar_query(query, (self.usuario_id, materia_id), fetch=True)
        if docs:
            print(f"\n📄 Documentos encontrados: {len(docs)}")
            for doc in docs:
                print(f"  - {doc['nombre_original']} ({doc['tipo_archivo']})")
        return docs or []
    
    def obtener_notas_materia(self, materia_id):
        """Obtiene todas las notas de una materia"""
        query = """
        SELECT id, titulo, contenido, fijada, created_at
        FROM notas
        WHERE usuario_id = %s AND materia_id = %s
        ORDER BY fijada DESC, created_at DESC
        """
        notas = self.bd.ejecutar_query(query, (self.usuario_id, materia_id), fetch=True)
        if notas:
            print(f"\n📝 Notas encontradas: {len(notas)}")
            for nota in notas:
                pin = "📌" if nota['fijada'] else "  "
                print(f"  {pin} {nota['titulo']}")
        return notas or []
    
    def obtener_contenido_materia_completo(self, materia_id):
        """Obtiene todo el contenido (documentos + notas) de una materia"""
        docs = self.obtener_documentos_materia(materia_id)
        notas = self.obtener_notas_materia(materia_id)
        
        contenido_compilado = "# CONTENIDO DE ESTUDIO\n\n"
        
        # Agregar documentos
        for doc in docs:
            contenido_compilado += f"## DOCUMENTO: {doc['nombre_original']}\n"
            contenido_compilado += f"{doc['texto_extraido'][:CARACTERES_MAX_PARA_IA]}\n\n"
        
        # Agregar notas
        for nota in notas:
            contenido_compilado += f"## NOTA: {nota['titulo']}\n"
            contenido_compilado += f"{nota['contenido']}\n\n"
        
        return contenido_compilado
    
    # ========== GENERAR PREGUNTAS DE REPASO INTELIGENTES ==========
    def generar_preguntas_repaso(self, materia_id, cantidad=PREGUNTAS_DEFECTO, dificultad="media"):
        """
        Genera preguntas de repaso basadas en TODO el contenido de una materia
        dificultad: "facil", "media", "dificil"
        """
        print(f"\n🔄 Preparando contenido de la materia...")
        contenido = self.obtener_contenido_materia_completo(materia_id)
        
        if len(contenido.strip()) < 50:
            print("✗ No hay suficiente contenido para generar preguntas")
            return None
        
        # Obtener nombre de la materia
        query_materia = "SELECT nombre FROM materias WHERE id = %s"
        materia = self.bd.ejecutar_query(query_materia, (materia_id,), fetch=True)
        nombre_materia = materia[0]['nombre'] if materia else "Unknown"
        
        instrucciones_dificultad = {
            "facil": "básico y fundamentales",
            "media": "intermedias y de comprensión",
            "dificil": "avanzadas, de análisis y pensamiento crítico"
        }
        
        prompt = f"""
        Eres un profesor experto creando un cuestionario de repaso para ayudar a estudiantes a prepararse.
        
        MATERIA: {nombre_materia}
        NIVEL: {instrucciones_dificultad.get(dificultad, 'medio')}
        
        Basándote en el siguiente contenido de estudio, genera exactamente {cantidad} preguntas {dificultad} de opción múltiple.
        
        CONTENIDO:
        {contenido[:3000]}  # Limitar para no exceder tokens
        
        FORMATO (muy importante):
        Cada pregunta debe estar en este formato exacto:
        P1) [Texto de la pregunta]
        A) Primera opción
        B) Segunda opción
        C) Tercera opción
        D) Cuarta opción
        Respuesta: [A/B/C/D]
        
        P2) [Siguiente pregunta]
        ...
        
        Solo genera las preguntas en el formato especificado. No agregues explicaciones extras.
        """
        
        try:
            print(f"🤖 Generando {cantidad} preguntas de nivel {dificultad}...\n")
            respuesta = modelo_ia.generate_content(prompt)
            preguntas_texto = respuesta.text.strip()
            
            # Guardar las preguntas generadas
            self._guardar_preguntas_generadas(materia_id, preguntas_texto, dificultad, cantidad)
            
            print("=" * 60)
            print(preguntas_texto)
            print("=" * 60)
            
            return preguntas_texto
        except Exception as e:
            print(f"✗ Error generando preguntas: {e}")
            return None
    
    def _guardar_preguntas_generadas(self, materia_id, contenido_preguntas, dificultad, cantidad):
        """Guarda las preguntas generadas para auditoría y análisis"""
        try:
            # Aquí podrías crear una tabla para almacenar preguntas generadas
            # Por ahora, registramos en estadísticas
            query = """
            UPDATE estadisticas_diarias
            SET preguntas_ia = preguntas_ia + %s
            WHERE usuario_id = %s AND fecha = CURRENT_DATE
            """
            self.bd.ejecutar_query(query, (cantidad, self.usuario_id))
        except:
            pass  # Si falla, continuamos sin guardar
    
    def generar_resumen_materia(self, materia_id):
        """Genera un resumen automático de toda la materia"""
        contenido = self.obtener_contenido_materia_completo(materia_id)
        
        if len(contenido.strip()) < 50:
            print("✗ No hay suficiente contenido para generar resumen")
            return None
        
        prompt = f"""
        Basándote en el siguiente contenido de estudio, crea un resumen conciso y estructurado.
        Incluye los conceptos clave, definiciones importantes y relaciones entre temas.
        
        CONTENIDO:
        {contenido[:2000]}
        
        FORMATO:
        Resumen ejecutivo (3-4 líneas)
        - Conceptos clave
        - Definiciones
        - Relaciones importantes
        - Aplicaciones prácticas
        """
        
        try:
            respuesta = modelo_ia.generate_content(prompt)
            print("\n📋 RESUMEN DE LA MATERIA:\n")
            print(respuesta.text)
            return respuesta.text
        except Exception as e:
            print(f"✗ Error generando resumen: {e}")
            return None

    # ========== CREAR NOTA DESDE LA IA ==========
    def crear_nota(self, materia_id, titulo, contenido, fijada=False):
        """Crea una nota de estudio manual"""
        query = """
        INSERT INTO notas (usuario_id, materia_id, titulo, contenido, fijada, created_at)
        VALUES (%s, %s, %s, %s, %s, %s)
        RETURNING id
        """
        resultado = self.bd.ejecutar_query(
            query,
            (self.usuario_id, materia_id, titulo, contenido, fijada, datetime.now()),
            fetch=True
        )
        if resultado:
            print(f"✓ Nota '{titulo}' creada")
            return resultado[0]['id']
        return None
    
    def fijdar_nota(self, nota_id, fijada=True):
        """Fija o desfija una nota"""
        query = "UPDATE notas SET fijada = %s WHERE id = %s"
        self.bd.ejecutar_query(query, (fijada, nota_id))
        estado = "fijada" if fijada else "desfijada"
        print(f"✓ Nota {estado}")

    
    def desconectar(self):
        self.bd.desconectar()

# ==================== EJEMPLO DE USO ====================
if __name__ == "__main__":
    # Inicializar gestor
    gestor = GestorEstudiantes()
    
    # 1. Crear materia
    print("\n=== CREAR MATERIA ===")
    materia_id = gestor.crear_materia("Python Avanzado", "Programación orientada a objetos")
    
    # 2. Listar materias
    print("\n=== LISTAR MATERIAS ===")
    gestor.listar_materias()
    
    # 3. Crear notas de ejemplo (simulando contenido guardado)
    print("\n=== CREAR NOTAS DE ESTUDIO ===")
    gestor.crear_nota(
        materia_id,
        "Conceptos de OOP",
        """
        CLASES: Son plantillas para crear objetos. Definen atributos y métodos.
        OBJETOS: Instancias de una clase con valores específicos.
        HERENCIA: Las clases pueden heredar propiedades de otras clases.
        POLIMORFISMO: La capacidad de objetos de tomar múltiples formas.
        ENCAPSULACIÓN: Proteger los datos dentro de la clase.
        """
    )
    
    gestor.crear_nota(
        materia_id,
        "Ejemplo práctico de herencia",
        """
        class Animal:
            def __init__(self, nombre):
                self.nombre = nombre
        
        class Perro(Animal):
            def ladrar(self):
                print(f"{self.nombre} está ladrando")
        """,
        fijada=True  # Fijar nota importante
    )
    
    # 4. Listar notas y documentos
    print("\n=== MATERIALES DE ESTUDIO ===")
    gestor.obtener_notas_materia(materia_id)
    
    # 5. GENERAR PREGUNTAS DE REPASO (Función Principal)
    print("\n=== GENERAR PREGUNTAS DE REPASO CON IA ===")
    preguntas_faciles = gestor.generar_preguntas_repaso(materia_id, cantidad=3, dificultad="facil")
    preguntas_medias = gestor.generar_preguntas_repaso(materia_id, cantidad=3, dificultad="media")
    
    # 6. Generar resumen
    print("\n=== GENERAR RESUMEN AUTOMÁTICO ===")
    resumen = gestor.generar_resumen_materia(materia_id)
    
    # 7. Chat con IA sobre la materia
    print("\n=== CHAT CON IA SOBRE LA MATERIA ===")
    chat_id = gestor.crear_chat(materia_id=materia_id)
    if chat_id:
        gestor.enviar_mensaje_chat(chat_id, "¿Cuál es la diferencia entre una clase y un objeto?")
        gestor.enviar_mensaje_chat(chat_id, "¿Cómo se implementaría herencia múltiple en Python?")
    
    # 8. Evaluar respuesta del estudiante
    print("\n=== EVALUAR RESPUESTA DEL ESTUDIANTE ===")
    gestor.evaluar_respuesta(
        "¿Qué es una clase en Python?",
        "Una clase es un modelo o plantilla para crear objetos que comparten atributos y métodos"
    )
    
    # 9. Registrar y ver estadísticas
    print("\n=== ESTADÍSTICAS ===")
    gestor.registrar_estadisticas(pomodoros=2, minutos=50, tareas=1)
    gestor.obtener_estadisticas(dias=7)
    
    # Desconectar
    gestor.desconectar()
    print("\n✓ Sesión finalizada")
