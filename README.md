# 🧠 NovaMind — Módulo de Análisis de Bienestar Laboral con IA (NLP)

NovaMind es un sistema completo para analizar comentarios de empleados utilizando **Inteligencia Artificial**, **Procesamiento de Lenguaje Natural (NLP)** y **análisis emocional**.  
El backend está construido en **FastAPI**, con modelos Transformer para detectar:

- Nivel de estrés laboral
- Estado emocional
- Categorías de problemas (sobrecarga, liderazgo, comunicación, etc.)
- Resumen automático del comentario
- Recomendaciones generadas por IA

Incluye conexión a **MySQL**, carga de CSV, análisis por lotes, API REST documentada y estructura modular escalable.

---

# 📌 Características principales

✨ Backend FastAPI modular  
✨ IA basada en modelos Transformers (Sentiment, Emotion, Zero-shot, Summarizer)  
✨ Limpieza de texto y análisis multi-dimensional  
✨ Almacenamiento estructurado en MySQL  
✨ API REST lista para consumo por frontend (Streamlit u otro)  
✨ Procesamiento individual y por lotes (CSV)  
✨ Sistema de alertas automáticas por niveles de estrés  
✨ Arquitectura profesional escalable en carpetas  

---

# 🏗️ Arquitectura del Proyecto

NovaMind/
│
├── backend/
│ ├── main.py
│ ├── requirements.txt
│ ├── init.py
│ │
│ ├── api/
│ │ ├── analizarComentario.py
│ │ ├── analizarLote.py
│ │ ├── manejarHistoricos.py
│ │ └── alertasAutomaticas.py
│ │
│ ├── core/
│ │ ├── coreModels.py
│ │ ├── coreServices.py
│ │ └── init.py
│ │
│ ├── config/
│ │ ├── settings.py
│ │ ├── database.py
│ │ └── init.py
│ │
│ ├── ia/
│ │ ├── iaCore.py
│ │ ├── configIA.py
│ │ ├── preProcesamiento.py
│ │ └── init.py
│ │
│ ├── utils/
│ │ ├── helpers.py
│ │ └── init.py
│ │
│ └── test/
│
├── frontend/ (Implementación en Streamlit – pendiente)
├── data/ (CSVs de prueba)
├── docs/ (Diagramas / documentación)
├── logs/
└── .env

---

# 🔧 Tecnologías utilizadas

| Capa | Tecnologías |
|------|--------------|
| **Backend API** | FastAPI, Uvicorn |
| **IA / NLP** | Transformers, PyTorch, Zero-Shot, Summarization |
| **Base de Datos** | MySQL + SQLAlchemy ORM |
| **Procesamiento CSV** | Python CSV, Helpers personalizados |
| **Infraestructura** | Pydantic Settings, CORS Middleware |
| **Frontend sugerido** | Streamlit |

---

# ⚙️ Instalación y Configuración

## 1️⃣ Clonar el repositorio

git clone https://github.com/tuusuario/NovaMind.git
cd NovaMind/backend


## 2️⃣ Crear y activar un entorno virtual

python -m venv .venv
.venv\Scripts\activate   # Windows

## 3️⃣ Instalar dependencias

pip install -r requirements.txt


## 4️⃣ Configurar archivo .env

mysql_user=root
mysql_password=TU_PASSWORD
mysql_host=127.0.0.1
mysql_port=3308
mysql_db=novamind


## 5️⃣ Crear la base de datos en MySQL

CREATE DATABASE IF NOT EXISTS novamind
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

## 6️⃣ Ejecutar el backend

cd ..
uvicorn backend.main:app --reload --port 8000


# 📚 Documentación de la API

Ir a:

👉 http://127.0.0.1:8000/docs

Interfaz Swagger generada automáticamente.


---

# 🔌 Endpoints principales

## ▶️ POST /analizar-comentario/

Analiza un comentario individual y lo guarda en MySQL.

Ejemplo Payload:
{
  "comentario": "Me siento agotado y con mucha presión laboral.",
  "meta": {
    "departamento": "Operaciones",
    "equipo": "Turno A",
    "fecha": "2025-02-01"
  }
}


Resultado incluye:
emotion
stress
categories
summary
suggestion
meta

## ▶️ POST /analizar-lote/

Analiza un CSV completo y guarda cada fila como un registro.

{
  "ruta_csv": "../data/raw/comentarios_sinteticos.csv"
}

## ▶️ GET /historicos/

Devuelve registros recientes guardados en MySQL.

GET /historicos/?limit=50

## ▶️ GET /alertas/

Devuelve comentarios con estrés en nivel alto/medio/bajo.

GET /alertas/?nivel=alto&limite=20

---

# 🧠 IA — Detalles del análisis

Cada comentario pasa por:

## ✔ Limpieza Básica

minúsculas, espacios, normalización ligera

## ✔ Modelo de Emoción

detecta emoción principal + score

## ✔ Sentiment → Estrés

Convierte sentiment a nivel de estrés + refuerzo por palabras clave

## ✔ Zero-Shot Classification

Determina categorías del comentario (liderazgo, carga laboral, etc.)

## ✔ Resumen Automático

usa modelo distilBART

## ✔ Generación de sugerencias

Recomendaciones basadas en reglas + IA

---


# 🗄️ Base de Datos

Tabla principal: analisis_comentarios

Campos:

| Campo                       | Descripción         |
| --------------------------- | ------------------- |
| comentario                  | Texto original      |
| emotion_label               | Emoción detectada   |
| emotion_score               | Intensidad          |
| stress_level                | alto / medio / bajo |
| sent_pos/neu/neg            | distribución        |
| categories                  | lista JSON          |
| summary                     | resumen automático  |
| suggestion                  | recomendación IA    |
| departamento, equipo, fecha | metadatos           |
| created_at                  | timestamp           |


---

# 🚀 Futuras mejoras

Autenticación JWT
Dashboard avanzado
Entrenamiento de modelos propios
Exportación Excel/CSV desde API
Integración con Docker

# 📄 Licencia
MIT License