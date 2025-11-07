import os
from sentence_transformers import SentenceTransformer
import chromadb
import json

# 🔹 Modelo de embeddings
# "all-MiniLM-L6-v2" es un modelo ligero y rápido que convierte texto en vectores numéricos
# Estos vectores permiten medir similitud semántica entre textos
model_name = "all-MiniLM-L6-v2"
model = SentenceTransformer(model_name)

# 🔹 Ruta de base vectorial
# Define dónde se guardará la base de datos vectorial en el disco
CHROMA_PATH = "data/chroma_db"

# 🔹 Cliente Chroma persistente
# Crea/conecta un cliente de ChromaDB que guarda los datos en disco (persistente)
# ChromaDB es una base de datos especializada en almacenar y buscar vectores
client = chromadb.PersistentClient(path=CHROMA_PATH)

# Variable global de colección
# Se inicializa en None y se cargará cuando se necesite
collection = None


def get_collection():
    """
    Devuelve la colección actual; si no existe, la crea o la abre.
    """
    global collection  # Indica que usaremos la variable global 'collection'
    
    # Si la colección aún no ha sido cargada
    if collection is None:
        try:
            # Intenta obtener una colección existente llamada "municipal_docs"
            collection = client.get_collection(name="municipal_docs")
        except Exception:
            # Si no existe, la crea desde cero
            collection = client.create_collection(name="municipal_docs")
    
    # Devuelve la colección (ya sea existente o recién creada)
    return collection


def generar_base_vectorial(json_path="data/municipal_info.json"):
    """
    Convierte los textos del JSON en vectores y los guarda en la colección.
    """
    global collection  # Usamos la variable global
    
    # Abre y lee el archivo JSON que contiene la información municipal
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Listas para almacenar la información procesada
    documentos = []  # Textos que se convertirán en vectores
    metadatos = []   # Información adicional de cada documento
    ids = []         # Identificadores únicos para cada documento

    # Recorre cada categoría (ej: "tramites", "pagos") y sus secciones
    for categoria, secciones in data.items():
        # Recorre cada elemento dentro de la categoría
        for key, item in secciones.items():
            # Combina título y descripción en un solo texto
            texto = item["titulo"] + ". " + item["descripcion"]
            documentos.append(texto)
            
            # Guarda metadatos: información adicional sobre el documento
            metadatos.append({
                "categoria": categoria,
                "clave": key,
                "departamento": item.get("departamento", "Desconocido")  # Si no existe, usa "Desconocido"
            })
            
            # Crea un ID único combinando categoría y clave
            # Ejemplo: "tramites_licencia_construccion"
            ids.append(f"{categoria}_{key}")

    # 🔸 Borramos colección previa si existe
    # Esto asegura que empezamos con una base limpia
    try:
        client.delete_collection(name="municipal_docs")
    except Exception:
        # Si no existe, simplemente continúa (no hay nada que borrar)
        pass

    # 🔸 Creamos y cargamos la nueva colección
    collection = client.create_collection(name="municipal_docs")
    
    # Agrega todos los documentos a la colección
    # ChromaDB automáticamente convierte los textos en vectores usando el modelo
    collection.add(documents=documentos, metadatas=metadatos, ids=ids)

    # Mensaje de confirmación
    print(f"✅ Base vectorial generada con {len(documentos)} documentos.")


def buscar_respuesta_semantica(pregunta, k=2):
    """
    Busca los documentos más similares semánticamente a la pregunta.
    Devuelve el texto del documento más relevante.
    
    Parámetros:
    - pregunta: el texto de la consulta del usuario
    - k: número de resultados más similares a buscar (por defecto 2)
    """
    try:
        # Obtiene la colección (la carga si no está cargada)
        col = get_collection()

        # Realiza la búsqueda semántica
        # Convierte la pregunta en vector y busca los k documentos más similares
        resultados = col.query(
            query_texts=[pregunta],  # La pregunta a buscar
            n_results=k              # Número de resultados a devolver
        )

        # Validación de resultados
        # Verifica que la búsqueda devolvió algo útil
        if not resultados or not resultados.get("documents") or not resultados["documents"][0]:
            return "No encontré información relacionada en la base de conocimiento."

        # Devuelve el primer resultado (el más similar)
        # resultados["documents"] es una lista de listas: [[doc1, doc2], ...]
        # [0][0] accede al primer documento del primer resultado
        return resultados["documents"][0][0]

    except Exception as e:
        # Si ocurre algún error, devuelve un mensaje descriptivo
        return f"Ocurrió un error al buscar: {e}"
