-- Extensión para generar UUIDs
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

---
--- TIPOS ENUMERADOS (Basados en el diagrama)
---
CREATE TYPE tipo_archivo_enum AS ENUM ('pdf', 'docx', 'txt', 'imagen');
CREATE TYPE prioridad_enum AS ENUM ('baja', 'media', 'alta');
CREATE TYPE estado_actividad_enum AS ENUM ('pendiente', 'en_progreso', 'completada');
CREATE TYPE rol_chat_enum AS ENUM ('user', 'assistant', 'system');
CREATE TYPE canal_recordatorio_enum AS ENUM ('email', 'push', 'whatsapp');
CREATE TYPE tipo_pomodoro_enum AS ENUM ('trabajo', 'descanso_corto', 'descanso_largo');

---
--- MÓDULO: AUTH
---

CREATE TABLE usuarios (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    nombre VARCHAR(255) NOT NULL,
    apellido VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    nivel_educativo VARCHAR(100),
    activo BOOLEAN DEFAULT true,
    email_verified BOOLEAN DEFAULT false,
    ultimo_login TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE sesiones (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    usuario_id UUID REFERENCES usuarios(id) ON DELETE CASCADE,
    expira_en TIMESTAMPTZ NOT NULL
);

---
--- MÓDULO: CONTENT
---

CREATE TABLE materias (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    usuario_id UUID REFERENCES usuarios(id) ON DELETE CASCADE,
    nombre VARCHAR(255) NOT NULL,
    descripcion TEXT,
    archivada BOOLEAN DEFAULT false,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE documentos (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    usuario_id UUID REFERENCES usuarios(id) ON DELETE CASCADE,
    materia_id UUID REFERENCES materias(id) ON DELETE SET NULL,
    nombre_original VARCHAR(255) NOT NULL,
    ruta_storage TEXT NOT NULL,
    tipo_archivo tipo_archivo_enum,
    tamano_bytes BIGINT,
    procesado BOOLEAN DEFAULT false,
    texto_extraido TEXT,
    metadata JSONB,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_documentos_texto_extraido ON documentos USING GIN (to_tsvector('spanish', texto_extraido));

CREATE TABLE notas (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    usuario_id UUID REFERENCES usuarios(id) ON DELETE CASCADE,
    materia_id UUID REFERENCES materias(id) ON DELETE CASCADE,
    documento_id UUID REFERENCES documentos(id) ON DELETE SET NULL,
    titulo VARCHAR(255) NOT NULL,
    contenido TEXT,
    fijada BOOLEAN DEFAULT false,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

---
--- MÓDULO: IA
---

CREATE TABLE chats_ia (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    usuario_id UUID REFERENCES usuarios(id) ON DELETE CASCADE,
    documento_id UUID REFERENCES documentos(id) ON DELETE SET NULL,
    materia_id UUID REFERENCES materias(id) ON DELETE SET NULL,
    titulo VARCHAR(255),
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE mensajes_chat (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    chat_id UUID REFERENCES chats_ia(id) ON DELETE CASCADE,
    rol rol_chat_enum NOT NULL,
    contenido TEXT NOT NULL,
    modelo_ia VARCHAR(100),
    metadata JSONB,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

---
--- MÓDULO: TASKS (Actividades y Recordatorios)
---

CREATE TABLE actividades (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    usuario_id UUID REFERENCES usuarios(id) ON DELETE CASCADE,
    materia_id UUID REFERENCES materias(id) ON DELETE SET NULL,
    titulo VARCHAR(255) NOT NULL,
    descripcion TEXT,
    fecha_limite TIMESTAMPTZ,
    prioridad prioridad_enum DEFAULT 'media',
    estado estado_actividad_enum DEFAULT 'pendiente',
    porcentaje_avance SMALLINT DEFAULT 0 CHECK (porcentaje_avance BETWEEN 0 AND 100),
    etiquetas TEXT[],
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE recordatorios (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    usuario_id UUID REFERENCES usuarios(id) ON DELETE CASCADE,
    actividad_id UUID REFERENCES actividades(id) ON DELETE CASCADE,
    titulo VARCHAR(255) NOT NULL,
    fecha_envio TIMESTAMPTZ NOT NULL,
    canal canal_recordatorio_enum DEFAULT 'push',
    enviado BOOLEAN DEFAULT false,
    leido BOOLEAN DEFAULT false
);

---
--- MÓDULO: POMO (Pomodoro)
---

CREATE TABLE config_pomodoro (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    usuario_id UUID UNIQUE REFERENCES usuarios(id) ON DELETE CASCADE,
    duracion_trabajo_min SMALLINT DEFAULT 25,
    descanso_corto_min SMALLINT DEFAULT 5,
    descanso_largo_min SMALLINT DEFAULT 15,
    ciclos_antes_largo SMALLINT DEFAULT 4,
    sonido_activo BOOLEAN DEFAULT true,
    auto_iniciar_trabajo BOOLEAN DEFAULT false
);

CREATE TABLE sesiones_pomodoro (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    usuario_id UUID REFERENCES usuarios(id) ON DELETE CASCADE,
    actividad_id UUID REFERENCES actividades(id) ON DELETE SET NULL,
    materia_id UUID REFERENCES materias(id) ON DELETE SET NULL,
    tipo tipo_pomodoro_enum,
    estado VARCHAR(50),
    duracion_min SMALLINT,
    inicio TIMESTAMPTZ NOT NULL,
    fin TIMESTAMPTZ
);

---
--- MÓDULO: STATS (Estadísticas)
---

CREATE TABLE estadisticas_diarias (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    usuario_id UUID REFERENCES usuarios(id) ON DELETE CASCADE,
    fecha DATE NOT NULL,
    pomodoros_completados INT DEFAULT 0,
    minutos_estudiados INT DEFAULT 0,
    tareas_completadas INT DEFAULT 0,
    documentos_subidos INT DEFAULT 0,
    preguntas_ia INT DEFAULT 0,
    UNIQUE(usuario_id, fecha)
);

-- Índices para mejor rendimiento
CREATE INDEX idx_usuarios_email ON usuarios(email);
CREATE INDEX idx_materias_usuario ON materias(usuario_id);
CREATE INDEX idx_documentos_usuario ON documentos(usuario_id);
CREATE INDEX idx_chats_ia_usuario ON chats_ia(usuario_id);
CREATE INDEX idx_mensajes_chat_chat ON mensajes_chat(chat_id);
CREATE INDEX idx_actividades_usuario ON actividades(usuario_id);
CREATE INDEX idx_estadisticas_usuario_fecha ON estadisticas_diarias(usuario_id, fecha);
