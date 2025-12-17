"""
Chatbot con búsqueda semántica en corpus
"""

from sentence_transformers import SentenceTransformer, util
import os
import torch

class ChatbotWWII:
    def __init__(self, carpeta_corpus="corpus"):
        self.modelo = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
        self.fragmentos_corpus = []
        self.cargar_corpus(carpeta_corpus)
        self.embeddings_corpus = self.modelo.encode(
            self.fragmentos_corpus, 
            convert_to_tensor=True,
            show_progress_bar=False
        )
    
    def cargar_corpus(self, carpeta):
        if not os.path.exists(carpeta):
            print(f"Error: Carpeta '{carpeta}' no existe")
            return
        
        archivos = [f for f in os.listdir(carpeta) if f.endswith('.txt')]
        
        for archivo in archivos:
            ruta = os.path.join(carpeta, archivo)
            with open(ruta, 'r', encoding='utf-8') as f:
                contenido = f.read()
                fragmentos = self.dividir_en_fragmentos(contenido)
                self.fragmentos_corpus.extend(fragmentos)
    
    def dividir_en_fragmentos(self, texto):
        parrafos = texto.split('\n\n')
        return [p.strip() for p in parrafos if len(p.strip()) > 20]
    
    def buscar_respuesta(self, pregunta, top_k=3):
        embedding_pregunta = self.modelo.encode(pregunta, convert_to_tensor=True)
        similitudes = util.cos_sim(embedding_pregunta, self.embeddings_corpus)[0]
        top_resultados = torch.topk(similitudes, k=min(top_k, len(similitudes)))
        
        respuestas = []
        for score, idx in zip(top_resultados[0], top_resultados[1]):
            respuestas.append({
                'texto': self.fragmentos_corpus[idx],
                'similitud': score.item()
            })
        
        return respuestas
    
    def responder(self, pregunta):
        resultados = self.buscar_respuesta(pregunta, top_k=1)
        
        if resultados and resultados[0]['similitud'] > 0.3:
            return resultados[0]['texto']
        else:
            return "No encontré información relevante."