"""
Pipeline NLP para procesamiento de texto en español
Incluye: normalización, tokenización, limpieza y lematización
"""

import spacy
import unicodedata

class PipelineNLP:
    def __init__(self):
        """Inicializar el pipeline con modelo en español"""
        try:
            self.nlp = spacy.load("es_core_news_lg")
            print("Modelo spaCy cargado correctamente")
        except OSError:
            print("Error: Modelo no encontrado")
            raise
    
    def normalizar(self, texto):
        texto = texto.lower()
        texto = self.quitar_tildes(texto)
        return texto
    
    def quitar_tildes(self, texto):
        texto_nfd = unicodedata.normalize('NFD', texto)
        texto_sin_tildes = ''.join(
            char for char in texto_nfd 
            if unicodedata.category(char) != 'Mn'
        )
        return texto_sin_tildes
    
    def tokenizar(self, texto):
        doc = self.nlp(texto)
        tokens = [token.text for token in doc]
        return tokens
    
    def limpiar(self, doc):
        tokens_limpios = []
        for token in doc:
            # Filtrar puntuación, espacios y stopwords
            if not token.is_punct and not token.is_space and not token.is_stop:
                tokens_limpios.append(token)
        return tokens_limpios
    
    def lematizar(self, tokens):
        lemas = [token.lemma_ for token in tokens]
        return lemas
    
    def procesar_completo(self, texto):
        print(f"Texto original: {texto}")
        
        # Paso 1: Normalización
        texto_normalizado = self.normalizar(texto)
        print(f"1. Normalizado: {texto_normalizado}")
        
        # Paso 2: Tokenización con spaCy
        doc = self.nlp(texto_normalizado)
        print(f"2. Tokenizado: {[token.text for token in doc]}")
        
        # Paso 3: Limpieza
        tokens_limpios = self.limpiar(doc)
        print(f"3. Limpio (sin stopwords): {[token.text for token in tokens_limpios]}")
        
        # Paso 4: Lematización
        lemas = self.lematizar(tokens_limpios)
        print(f"4. Lematizado: {lemas}")
        
        return lemas
    
    def procesar_texto_simple(self, texto):
        texto_normalizado = self.normalizar(texto)
        doc = self.nlp(texto_normalizado)
        tokens_limpios = self.limpiar(doc)
        lemas = self.lematizar(tokens_limpios)
        return " ".join(lemas)


# Prueba del pipeline
if __name__ == "__main__":
    pipeline = PipelineNLP()
    