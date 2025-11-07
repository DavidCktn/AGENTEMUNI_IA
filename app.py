from flask import Flask, render_template, request, jsonify
import json, datetime
from modules.nlp_module import clasificar_intencion, extraer_palabras_clave
from modules.rag_module import buscar_respuesta_semantica
import time
from modules.qa_module import inicializar_bd, registrar_interaccion
from modules.qa_module import obtener_metricas

#creamos la app flask 
app = Flask(__name__)


#se llama el html que es la interfaz que ve el ciudadano. 
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/preguntar', methods=['POST'])
def preguntar():
    data = request.get_json()
    pregunta = data.get('mensaje', '').lower()

    # Iniciamos medición de tiempo
    inicio = time.time()

    intencion = clasificar_intencion(pregunta)
    palabras = extraer_palabras_clave(pregunta)

    with open("data/municipal_info.json", "r", encoding="utf-8") as f:
        info = json.load(f)

    respuesta = None
    fuente = "json"

    for categoria, secciones in info.items():
        for key, item in secciones.items():
            if any(p in key or p in item["descripcion"].lower() for p in palabras):
                respuesta = item["descripcion"]
                break
        if respuesta:
            break

    if not respuesta:
        respuesta = buscar_respuesta_semantica(pregunta)
        fuente = "vectorial"

    fin = time.time()
    duracion = fin - inicio

    # Guardamos interacción en SQLite
    registrar_interaccion(pregunta, respuesta, intencion, fuente, duracion)

    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return jsonify({
        "respuesta": respuesta,
        "hora": timestamp,
        "intencion": intencion,
        "palabras": palabras
    })

if __name__ == '__main__':
    inicializar_bd()

    try:
        app.run(debug=True)
    finally:
        # 🔹 Cuando detengas el servidor (Ctrl + C), muestra las métricas
        from modules.qa_module import obtener_metricas
        print("\n📊 Métricas actuales:")
        print(obtener_metricas())