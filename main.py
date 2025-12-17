"""
Sistema de Chatbot con IA por Voz
"""

from pipeline_nlp import PipelineNLP
from sistema_voz import SistemaVoz
from chatbot_llm import ChatbotConLLM
import os

class ChatbotVoz:
    def __init__(self):
        print("\n" + "="*60)
        print("CHATBOT INTELIGENTE - SEGUNDA GUERRA MUNDIAL")
        print("="*60)
        print("\nUtiliza:")
        print("  - Reconocimiento de voz (Whisper)")
        print("  - Procesamiento NLP (spaCy)")
        print("  - Inteligencia Artificial (Llama 3.1 8B)")
        print("  - Síntesis de voz (Google TTS)")
        print("\nPregunta sobre la Segunda Guerra Mundial.")
        print("="*60)
        
        print("\nInicializando sistema...")
        self.pipeline = PipelineNLP()
        self.sistema_voz = SistemaVoz()
        self.chatbot = ChatbotConLLM(modelo_ollama="llama3.1:8b")
        print("Sistema listo.\n")
    
    def preguntar(self):
        duracion = input("\nSegundos a grabar (5-10): ").strip()
        duracion = int(duracion) if duracion.isdigit() else 5
        
        print("\n" + "-"*60)
        print("PASO 1: Capturando pregunta...")
        pregunta_original = self.sistema_voz.escuchar_y_transcribir(duracion)
        print(f"Pregunta: {pregunta_original}")
        
        print("\nPASO 2: Procesando con NLP...")
        pregunta_procesada = self.pipeline.procesar_texto_simple(pregunta_original)
        print(f"Procesada: {pregunta_procesada}")
        
        print("\nPASO 3: Generando respuesta con IA...")
        respuesta = self.chatbot.responder(pregunta_original, pregunta_procesada)
        
        print("\n" + "-"*60)
        print("RESPUESTA:")
        print(f"\n{respuesta}\n")
        print("-"*60)
        
        print("\nPASO 4: Reproduciendo respuesta...")
        self.sistema_voz.texto_a_voz(respuesta)
        print("Completado.\n")
    
    def ejecutar(self):
        while True:
            try:
                self.preguntar()
                
                continuar = input("\n¿Otra pregunta? (S/N): ").strip().upper()
                if continuar != 'S':
                    print("\nFinalizando...\n")
                    break
                    
            except KeyboardInterrupt:
                print("\n\nInterrumpido.\n")
                break
            except Exception as e:
                print(f"\nError: {e}\n")


def verificar_ollama():
    import requests
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=2)
        return response.status_code == 200
    except:
        return False


def main():
    if not os.path.exists("corpus") or not os.listdir("corpus"):
        print("\nERROR: No se encontró el corpus")
        return
    
    print("\nVerificando Ollama...")
    if not verificar_ollama():
        print("\nERROR: Ollama no está corriendo")
        print("\nSOLUCION:")
        print("  1. Abre otra terminal")
        print("  2. Ejecuta: ollama serve")
        input("\nPresiona Enter cuando esté listo...")
        
        if not verificar_ollama():
            print("\nOllama no disponible. Saliendo.\n")
            return
    
    print("Ollama conectado.\n")
    
    try:
        chatbot = ChatbotVoz()
        chatbot.ejecutar()
    except Exception as e:
        print(f"\nError fatal: {e}\n")


if __name__ == "__main__":
    main()