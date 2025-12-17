import requests
from chatbot import ChatbotWWII

class ChatbotConLLM:
    def __init__(self, carpeta_corpus="corpus", modelo_ollama="llama3.1:8b"):
        self.chatbot_busqueda = ChatbotWWII(carpeta_corpus)
        self.modelo = modelo_ollama
        self.url_ollama = "http://localhost:11434/api/chat"
        self._verificar_ollama()
    
    def _verificar_ollama(self):
        try:
            response = requests.get("http://localhost:11434/api/tags", timeout=2)
            if response.status_code != 200:
                raise ConnectionError("Ollama no responde")
        except:
            print("ERROR: Ollama no está corriendo")
            raise ConnectionError("Ollama no disponible")
    
    def responder(self, pregunta, pregunta_procesada=None):
        pregunta_buscar = pregunta_procesada if pregunta_procesada else pregunta
        resultados = self.chatbot_busqueda.buscar_respuesta(pregunta_buscar, top_k=5)
        
        contexto = "\n\n".join([
            r['texto'] for r in resultados 
            if r['similitud'] > 0.25
        ])
        
        if not contexto:
            contexto = "No se encontró información específica."
        
        prompt = f"""Eres un historiador experto en la Segunda Guerra Mundial.

CONTEXTO:
{contexto}

PREGUNTA: {pregunta}

INSTRUCCIONES:
- Responde basándote únicamente en el contexto
- Máximo 3-4 oraciones
- Sé preciso con fechas y nombres
- Si no hay información, dilo claramente

RESPUESTA:"""

        return self._llamar_ollama(prompt)
    
    def _llamar_ollama(self, prompt):
        try:
            payload = {
                "model": self.modelo,
                "messages": [{"role": "user", "content": prompt}],
                "stream": False,
                "options": {"temperature": 0.7, "num_predict": 200}
            }
            
            response = requests.post(self.url_ollama, json=payload, timeout=60)
            
            if response.status_code == 200:
                return response.json().get('message', {}).get('content', '').strip()
            else:
                return f"Error al generar respuesta (código {response.status_code})"
                
        except requests.exceptions.Timeout:
            return "El modelo tardó demasiado en responder."
        except Exception as e:
            return f"Error: {str(e)}"