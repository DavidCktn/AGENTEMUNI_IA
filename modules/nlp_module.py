import spacy

# Cargamos el modelo de idioma español de spaCy
# (solo se carga una vez al inicio de la app)
nlp = spacy.load("es_core_news_md")

def clasificar_intencion(texto):
    """
    Analiza el texto del usuario y determina la intención principal.
    Devuelve una etiqueta como: 'tramite', 'pago', 'reporte', 'otro'
    """
    # Convierte todo el texto a minúsculas para facilitar la comparación
    texto = texto.lower()
    
    # Procesa el texto con spaCy para obtener información lingüística
    doc = nlp(texto)

    # Palabras clave simples para identificar intención de trámites
    # Verifica si alguna de estas palabras está en el texto
    if any(word in texto for word in ["licencia", "permiso", "construcción", "trámite", "documento"]):
        return "tramite"
    
    # Palabras clave para identificar intención de pagos
    elif any(word in texto for word in ["pago", "agua", "iusi", "impuesto", "servicio"]):
        return "pago"
    
    # Palabras clave para identificar reportes de problemas
    elif any(word in texto for word in ["bache", "lámpara", "basura", "problema", "dañado", "rotura", "fuga"]):
        return "reporte"
    
    else:
        # Si no encuentra coincidencia con palabras clave, analiza gramaticalmente
        # Extrae los lemas (forma base) de cada palabra del texto
        # Ejemplo: "corriendo" -> "correr", "pagué" -> "pagar"
        tokens = [t.lemma_ for t in doc]
        
        # Busca verbos relacionados con reportar
        if "reportar" in tokens or "informar" in tokens:
            return "reporte"
        
        # Busca verbos relacionados con trámites
        if "necesitar" in tokens or "sacar" in tokens:
            return "tramite"
        
        # Si nada coincidió, devuelve categoría genérica
        return "otro"

def extraer_palabras_clave(texto):
    """
    Extrae los sustantivos principales del texto.
    Sirve para buscar coincidencias en la base de conocimiento.
    """
    # Procesa el texto con spaCy
    doc = nlp(texto)
    
    # Retorna una lista con todos los sustantivos (NOUN) y nombres propios (PROPN)
    # en minúsculas para facilitar búsquedas posteriores
    # Ejemplo: "Necesito reportar un bache en la Calle Principal"
    # Devuelve: ["bache", "calle", "principal"]
    return [token.text.lower() for token in doc if token.pos_ in ("NOUN", "PROPN")]
