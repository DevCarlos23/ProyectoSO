"""
Ejemplos avanzados de uso de GestorEstudiantes con IA y PostgreSQL
"""

from back import GestorEstudiantes

# ==================== EJEMPLO 1: FLUJO COMPLETO ====================
def flujo_completo():
    """
    Ejemplo de un flujo educativo completo:
    1. Crear materia
    2. Subir documento
    3. Generar preguntas con IA
    4. Chat educativo
    5. Evaluar respuestas
    6. Ver estadísticas
    """
    gestor = GestorEstudiantes()
    
    try:
        # Paso 1: Crear materia
        print("📚 Paso 1: Crear materia...")
        materia_id = gestor.crear_materia(
            "Programación en Python",
            "Curso introductorio de Python para principiantes"
        )
        
        # Paso 2: Subir documento con contenido
        print("\n📄 Paso 2: Subir documento...")
        # Primero crear un archivo de prueba
        with open("contenido_python.txt", "w", encoding="utf-8") as f:
            f.write("""
            Python es un lenguaje de programación de alto nivel, interpretado y multiparadigma.
            
            Variables: Son contenedores que almacenan valores. Se crean sin especificar tipo.
            Ejemplo: nombre = "Juan", edad = 25
            
            Funciones: Bloques de código reutilizables que realizan tareas específicas.
            Ejemplo: def saludar(nombre): return f"Hola {nombre}"
            
            Bucles: Permiten ejecutar código repetidamente.
            - for: Itera sobre secuencias
            - while: Ejecuta mientras condición es verdadera
            
            Condicionales: if, elif, else para control de flujo
            
            Listas: Colecciones ordenadas y mutables [1, 2, 3]
            Diccionarios: Pares clave-valor {"nombre": "Juan"}
            """)
        
        doc_id = gestor.subir_documento(
            materia_id,
            "introduccion_python.txt",
            "contenido_python.txt",
            "txt"
        )
        
        # Paso 3: Generar preguntas con IA
        print("\n🤖 Paso 3: Generar preguntas con IA...")
        preguntas = gestor.generar_preguntas_ia(doc_id, cantidad=3)
        
        # Paso 4: Chat educativo
        print("\n💬 Paso 4: Chat con IA...")
        chat_id = gestor.crear_chat(materia_id=materia_id, documento_id=doc_id)
        
        mensajes = [
            "¿Cuál es la diferencia entre una lista y un diccionario?",
            "¿Cómo defino una función en Python?",
            "¿Para qué sirven los bucles?"
        ]
        
        for msg in mensajes:
            print(f"\n👤 Estudiante: {msg}")
            gestor.enviar_mensaje_chat(chat_id, msg)
        
        # Paso 5: Evaluar respuestas
        print("\n✅ Paso 5: Evaluar respuestas...")
        gestor.evaluar_respuesta(
            "¿Qué es una variable en Python?",
            "Una variable es un contenedor que almacena datos y puede cambiar de valor"
        )
        
        # Paso 6: Registrar estadísticas
        print("\n📊 Paso 6: Registrar estadísticas...")
        gestor.registrar_estadisticas(
            pomodoros=3,
            minutos=75,
            tareas=1
        )
        
        # Paso 7: Ver estadísticas
        print("\n📈 Paso 7: Ver estadísticas...")
        gestor.obtener_estadisticas(dias=7)
        
    finally:
        gestor.desconectar()


# ==================== EJEMPLO 2: MÚLTIPLES ESTUDIANTES ====================
def gestion_multiples_estudiantes():
    """
    Maneja múltiples estudiantes con diferentes materias
    """
    gestor = GestorEstudiantes()
    
    try:
        # Crear materias
        materias = {
            "Python": "Programación en Python",
            "SQL": "Bases de datos SQL",
            "JavaScript": "Programación web con JavaScript"
        }
        
        materias_ids = {}
        for nombre, desc in materias.items():
            materias_ids[nombre] = gestor.crear_materia(nombre, desc)
        
        print(f"\n✓ Se crearon {len(materias_ids)} materias")
        
        # Crear chats para cada materia
        for materia_nombre, materia_id in materias_ids.items():
            chat_id = gestor.crear_chat(materia_id=materia_id)
            pregunta = f"¿Cuáles son los conceptos fundamentales de {materia_nombre}?"
            print(f"\n💬 Chat para {materia_nombre}:")
            gestor.enviar_mensaje_chat(chat_id, pregunta)
        
    finally:
        gestor.desconectar()


# ==================== EJEMPLO 3: EVALUACIÓN AUTOMÁTICA ====================
def evaluacion_automatica():
    """
    Sistema de evaluación automática de respuestas con IA
    """
    gestor = GestorEstudiantes()
    
    try:
        # Banco de preguntas
        cuestionario = [
            {
                "pregunta": "¿Cuál es la función principal de una base de datos?",
                "respuesta_estudiante": "Almacenar datos de manera organizada y permitir su recuperación"
            },
            {
                "pregunta": "¿Qué es normalizaciónen SQL?",
                "respuesta_estudiante": "Un proceso para organizar datos y reducir redundancia"
            },
            {
                "pregunta": "¿Cuál es la diferencia entre SQL y NoSQL?",
                "respuesta_estudiante": "SQL usa tablas y NoSQL usa documentos"
            }
        ]
        
        print("📋 Evaluando respuestas...\n")
        
        for i, item in enumerate(cuestionario, 1):
            print(f"Pregunta {i}: {item['pregunta']}")
            print(f"Respuesta: {item['respuesta_estudiante']}")
            gestor.evaluar_respuesta(item['pregunta'], item['respuesta_estudiante'])
            print("-" * 80)
        
    finally:
        gestor.desconectar()


# ==================== EJEMPLO 4: REPORTES PERSONALIZADOS ====================
def reportes_estudiante(usuario_id, dias=7):
    """
    Genera reportes de progreso del estudiante
    """
    gestor = GestorEstudiantes(usuario_id=usuario_id)
    
    try:
        print(f"\n📊 REPORTE DE PROGRESO - Últimos {dias} días\n")
        
        # Obtener estadísticas
        stats = gestor.obtener_estadisticas(dias=dias)
        
        if stats:
            total_minutos = sum(s['minutos_estudiados'] for s in stats)
            total_pomodoros = sum(s['pomodoros_completados'] for s in stats)
            total_tareas = sum(s['tareas_completadas'] for s in stats)
            
            print(f"⏱️  Minutos estudiados: {total_minutos}")
            print(f"🍅 Pomodoros completados: {total_pomodoros}")
            print(f"✅ Tareas completadas: {total_tareas}")
            print(f"📈 Promedio diario: {total_minutos // len(stats) if stats else 0} minutos")
        else:
            print("No hay datos disponibles")
        
    finally:
        gestor.desconectar()


# ==================== EJEMPLO 5: CHAT INTERACTIVO ====================
def chat_interactivo():
    """
    Sistema de chat interactivo en línea de comandos
    """
    gestor = GestorEstudiantes()
    
    try:
        # Crear materia y chat
        materia_id = gestor.crear_materia("Consultas Interactivas")
        chat_id = gestor.crear_chat(materia_id=materia_id)
        
        print("\n💬 CHAT EDUCATIVO CON IA")
        print("(Escribe 'salir' para terminar)\n")
        
        while True:
            pregunta = input("📝 Tu pregunta: ").strip()
            
            if pregunta.lower() == 'salir':
                print("👋 Hasta luego!")
                break
            
            if not pregunta:
                continue
            
            gestor.enviar_mensaje_chat(chat_id, pregunta)
            print()
    
    finally:
        gestor.desconectar()


# ==================== EJECUTAR EJEMPLOS ====================
if __name__ == "__main__":
    import sys
    
    ejemplos = {
        "1": ("Flujo Completo", flujo_completo),
        "2": ("Múltiples Estudiantes", gestion_multiples_estudiantes),
        "3": ("Evaluación Automática", evaluacion_automatica),
        "4": ("Reportes", reportes_estudiante),
        "5": ("Chat Interactivo", chat_interactivo)
    }
    
    print("🎓 EJEMPLOS DE USO - GestorEstudiantes IA\n")
    for key, (nombre, _) in ejemplos.items():
        print(f"{key}. {nombre}")
    
    opcion = input("\nElige un ejemplo (1-5): ").strip()
    
    if opcion in ejemplos:
        _, funcion = ejemplos[opcion]
        funcion()
    else:
        print("Opción no válida")
