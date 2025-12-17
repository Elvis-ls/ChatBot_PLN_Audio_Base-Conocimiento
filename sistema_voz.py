"""
Sistema de voz (Speech-to-Text y Text-to-Speech)
"""

import whisper
from gtts import gTTS
import pygame
import sounddevice as sd
import numpy as np
import librosa
from scipy.io.wavfile import write
import os
import time

class SistemaVoz:
    def __init__(self):
        self.modelo_whisper = whisper.load_model("base")
        pygame.mixer.init()
        self.fs = 16000
    
    def grabar_audio(self, duracion=5):
        print(f"\nGrabando {duracion} segundos...")
        audio = sd.rec(int(duracion * self.fs), 
                       samplerate=self.fs, 
                       channels=1, 
                       dtype='float32')
        sd.wait()
        
        archivo = "pregunta_temp.wav"
        audio_int16 = (audio * 32767).astype(np.int16)
        write(archivo, self.fs, audio_int16)
        return archivo
    
    def voz_a_texto(self, archivo_audio):
        try:
            audio_data, sr = librosa.load(archivo_audio, sr=16000, mono=True)
            audio_data = audio_data.astype(np.float32)
            
            resultado = self.modelo_whisper.transcribe(
                audio_data,
                language="es",
                fp16=False
            )
            
            return resultado["text"].strip()
            
        except Exception as e:
            print(f"Error al transcribir: {e}")
            return "Error en transcripción"
    
    def texto_a_voz(self, texto):
        try:
            timestamp = int(time.time() * 1000)
            archivo = f"respuesta_{timestamp}.mp3"
            
            tts = gTTS(text=texto, lang='es', slow=False)
            tts.save(archivo)
            
            pygame.mixer.music.load(archivo)
            pygame.mixer.music.play()
            
            while pygame.mixer.music.get_busy():
                pygame.time.Clock().tick(10)
            
            pygame.mixer.music.unload()
            
            time.sleep(0.2)
            try:
                os.remove(archivo)
            except:
                pass
                    
        except Exception as e:
            print(f"Error en voz: {e}")
    
    def escuchar_y_transcribir(self, duracion=5):
        archivo = self.grabar_audio(duracion)
        texto = self.voz_a_texto(archivo)
        
        try:
            os.remove(archivo)
        except:
            pass
        
        return texto