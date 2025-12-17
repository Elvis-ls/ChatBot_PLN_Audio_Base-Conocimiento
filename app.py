"""
Servidor Flask para Chatbot de Voz
Versión SIN FFmpeg - usa solo scipy y numpy
"""

from flask import Flask, render_template, request, jsonify, send_file
import os
import tempfile
import time
import numpy as np
from scipy.io import wavfile
import io
import librosa

from pipeline_nlp import PipelineNLP
from chatbot_llm import ChatbotConLLM
import whisper
from gtts import gTTS

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

# Usar directorio temporal con ruta absoluta
temp_dir = os.path.abspath(tempfile.gettempdir())
app.config['UPLOAD_FOLDER'] = temp_dir

print(f"Directorio temporal: {temp_dir}")

print("\n" + "="*70)
print("INICIALIZANDO SERVIDOR...")
print("="*70)
pipeline = PipelineNLP()
print("Cargando Whisper...")
modelo_whisper = whisper.load_model("base")
print("Cargando LLM...")
chatbot = ChatbotConLLM(modelo_ollama="llama3.1:8b")
print("="*70)
print("SISTEMA LISTO (Sin FFmpeg)")
print("="*70 + "\n")


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/procesar_voz', methods=['POST'])
def procesar_voz():
    """Procesa audio de voz del navegador"""
    temp_wav = None
    
    try:
        if 'audio' not in request.files:
            return jsonify({'error': 'No se recibió audio'}), 400
        
        audio_file = request.files['audio']
        
        if not audio_file or audio_file.filename == '':
            return jsonify({'error': 'Archivo vacío'}), 400
        
        # Guardar el archivo WAV directamente
        timestamp = int(time.time() * 1000)
        temp_dir = os.path.abspath(tempfile.gettempdir())
        temp_wav = os.path.join(temp_dir, f"chatbot_audio_{timestamp}.wav")
        
        # Guardar el archivo recibido
        audio_file.save(temp_wav)
        
        # Verificar que el archivo se creó
        if not os.path.exists(temp_wav):
            return jsonify({'error': 'No se pudo guardar el audio'}), 500
        
        file_size = os.path.getsize(temp_wav)
        print(f"Audio recibido y guardado: {temp_wav}")
        print(f"Tamaño del archivo: {file_size} bytes")
        
        # Verificar tamaño mínimo
        if file_size < 10000:  # Menos de 10KB es muy pequeño
            return jsonify({'error': 'Audio muy corto. Graba al menos 3 segundos.'}), 400
        
        # Transcribir con Whisper
        try:
            print("Transcribiendo con Whisper...")
            print(f"Archivo a transcribir: {temp_wav}")
            
            # Verificar nuevamente que el archivo existe
            if not os.path.exists(temp_wav):
                return jsonify({'error': 'El archivo de audio desapareció antes de la transcripción'}), 500
            
            # Cargar el audio directamente como array numpy para Whisper
            import librosa
            audio_data, sr = librosa.load(temp_wav, sr=16000, mono=True)
            
            # Transcribir usando el array numpy directamente
            resultado = modelo_whisper.transcribe(
                audio_data,
                language="es",
                fp16=False,
                verbose=False
            )
            pregunta_original = resultado["text"].strip()
            print(f"Transcripción: '{pregunta_original}'")
            
        except Exception as e:
            print(f"Error al transcribir: {e}")
            return jsonify({'error': 'Error al transcribir audio'}), 500
        
        if not pregunta_original or pregunta_original == "":
            return jsonify({'error': 'No se detectó voz. Habla más fuerte o graba más tiempo'}), 400
        
        # Procesar con NLP
        pregunta_procesada = pipeline.procesar_texto_simple(pregunta_original)
        print(f"Procesada: {pregunta_procesada}")
        
        # Generar respuesta con LLM
        print("Generando respuesta con LLM...")
        respuesta = chatbot.responder(pregunta_original, pregunta_procesada)
        print(f"Respuesta: {respuesta[:100]}...")
        
        # Generar audio de respuesta
        audio_filename = f"respuesta_{timestamp}.mp3"
        audio_path = os.path.abspath(os.path.join(app.config['UPLOAD_FOLDER'], audio_filename))
        
        tts = gTTS(text=respuesta, lang='es', slow=False)
        tts.save(audio_path)
        
        print(f"Audio de respuesta guardado: {audio_path}")
        print("✓ Respuesta completa generada\n")
        
        return jsonify({
            'pregunta': pregunta_original,
            'pregunta_procesada': pregunta_procesada,
            'respuesta': respuesta,
            'audio_url': f'/api/audio/{audio_filename}'
        })
    
    except Exception as e:
        print(f"ERROR GENERAL: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500
    
    finally:
        # Limpiar archivo temporal
        if temp_wav and os.path.exists(temp_wav):
            try:
                os.remove(temp_wav)
                print(f"Limpiado: {temp_wav}")
            except:
                pass


@app.route('/api/procesar_texto', methods=['POST'])
def procesar_texto():
    """Procesa texto directo"""
    try:
        data = request.get_json()
        pregunta = data.get('pregunta', '').strip()
        
        if not pregunta:
            return jsonify({'error': 'Pregunta vacía'}), 400
        
        print(f"\nPregunta texto: {pregunta}")
        
        # Procesar con NLP
        pregunta_procesada = pipeline.procesar_texto_simple(pregunta)
        print(f"Procesada: {pregunta_procesada}")
        
        # Generar respuesta con LLM
        print("Generando respuesta...")
        respuesta = chatbot.responder(pregunta, pregunta_procesada)
        print(f"Respuesta: {respuesta[:100]}...")
        
        # Generar audio
        timestamp = int(time.time() * 1000)
        audio_filename = f"respuesta_{timestamp}.mp3"
        audio_path = os.path.abspath(os.path.join(app.config['UPLOAD_FOLDER'], audio_filename))
        
        tts = gTTS(text=respuesta, lang='es', slow=False)
        tts.save(audio_path)
        
        print(f"Audio guardado: {audio_path}")
        print("✓ Respuesta completa\n")
        
        return jsonify({
            'pregunta': pregunta,
            'pregunta_procesada': pregunta_procesada,
            'respuesta': respuesta,
            'audio_url': f'/api/audio/{audio_filename}'
        })
    
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@app.route('/api/audio/<filename>')
def get_audio(filename):
    """Sirve archivos de audio"""
    try:
        # Usar ruta absoluta
        filepath = os.path.abspath(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        
        print(f"Sirviendo audio: {filepath}")
        
        if not os.path.exists(filepath):
            print(f"Archivo no encontrado: {filepath}")
            return jsonify({'error': 'Audio no encontrado'}), 404
        
        return send_file(filepath, mimetype='audio/mpeg')
    
    except Exception as e:
        print(f"Error sirviendo audio: {e}")
        return jsonify({'error': str(e)}), 404


@app.route('/api/salud')
def salud():
    """Verifica estado del servidor"""
    try:
        return jsonify({
            'estado': 'activo',
            'modelo': 'Llama 3.1 8B',
            'fragmentos_corpus': len(chatbot.chatbot_busqueda.fragmentos_corpus)
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    print("\n" + "="*70)
    print("SERVIDOR WEB INICIADO (Sin dependencia de FFmpeg)")
    print("="*70)
    print("\n  URL: http://localhost:5000")
    print("\n  IMPORTANTE: Graba al menos 3-5 segundos al usar el micrófono")
    print("\n  Presiona Ctrl+C para detener el servidor")
    print("\n" + "="*70 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000, threaded=True)