import sqlite3
import os
import time
from datetime import datetime
#aca es donde guardamos la base local
DB_PATH = "data/agente_logs.db"

def inicializar_bd():
# esta funcion crea la base de datos sqlite y la tabla si no existieran

    if not os.path.exists("data"):
        os.makedirs("data")

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

cursor.execute("""
    CREATE TABLE IF NOT EXISTS interacciones (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fecha TEXT,
        usuario TEXT,
        respuesta TEXT,
        intencion TEXT,
        fuente TEXT, 
        duracion REAL
    )
""")

conn.commit()
conn.close()

def registrar_interaccion(usuario, respuesta, intencion, fuente, duracion):
    #esta funcion inserta un nuevo registro de interaccion en la base de sqlite
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO interacciones (fecha, usuario, respuesta, intencion, fuente, duracion)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        usuario,
        respuesta,
        intencion,
        fuente,
        duracion
    ))

    conn.commit()
    conn.close()

def obtener_metricas():
    # esta funcion calculara las metricas simples de calidad
    # ve el total de las interacciones, promedio de tiempo de respuestas
    #consultas respondidas contras las que no se respondieron

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM interacciones")
    total = cursor.fetchone()[0]

    cursor.execute("SELECT AVG(duracion) FROM interacciones")
    promedio = cursor.fetchone()[0] or 0

    cursor.execute("SELECT COUNT(*) FROM interacciones WHERE respuesta LIKE 'No encontrado'")
    sin_respuesta = cursor.fetchone()[0]

    respodidas = total - sin_respuesta

    conn.close

    return {
        "total_consultas": total,
        "tiempo_promedio_seg": round(promedio, 2),
        "respondidas": respodidas,
        "sin_respuesta": sin_respuesta,
        "porcentaje_exito": round((respodidas / total) * 100, 2) if total > 0 else 0
    }
