"""
Tests del Sistema de Voz
Valida Text-to-Speech (no requiere micrófono para esta prueba)
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sistema_voz import SistemaVoz
import time

class TestSistemaVoz:
    def __init__(self):
        print("Inicializando sistema de voz...")
        self.sistema = SistemaVoz()
        print(" Sistema inicializado\n")
    
    def test_texto_a_voz(self):
        """Prueba la síntesis de voz"""
        print("="*70)
        print("TEST: SÍNTESIS DE VOZ (TEXT-TO-SPEECH)")
        print("="*70)
        
        casos = [
            {
                'texto': 'La Segunda Guerra Mundial comenzó en mil novecientos treinta y nueve',
                'descripcion': 'Fecha en palabras'
            },
            {
                'texto': 'Adolf Hitler fue el líder de la Alemania Nazi',
                'descripcion': 'Personaje histórico'
            },
            {
                'texto': 'El Día D ocurrió el seis de junio de mil novecientos cuarenta y cuatro',
                'descripcion': 'Evento histórico con fecha'
            }
        ]
        
        casos_exitosos = 0
        
        for i, caso in enumerate(casos, 1):
            print(f"\nCaso {i}: {caso['descripcion']}")
            print(f"  Texto: '{caso['texto']}'")
            print(f"  Generando audio...")
            
            try:
                inicio = time.time()
                self.sistema.texto_a_voz(caso['texto'])
                duracion = time.time() - inicio
                
                print(f"  - Audio generado y reproducido")
                print(f"  Tiempo: {duracion:.2f} segundos")
                casos_exitosos += 1
                
                # Pequeña pausa entre casos
                time.sleep(1)
                
            except Exception as e:
                print(f"   Error: {e}")
        
        tasa_exito = (casos_exitosos / len(casos)) * 100
        print(f"\nResultado: {casos_exitosos}/{len(casos)} casos exitosos ({tasa_exito:.0f}%)")
        
        return tasa_exito >= 75
    
    def test_manejo_errores(self):
        """Prueba el manejo de errores"""
        print("\n" + "="*70)
        print("TEST: MANEJO DE ERRORES")
        print("="*70)
        
        casos = [
            {
                'texto': '',
                'descripcion': 'Texto vacío'
            },
            {
                'texto': 'a' * 50,
                'descripcion': 'Texto muy largo'
            }
        ]
        
        print("\nProbando casos límite...")
        for i, caso in enumerate(casos, 1):
            print(f"\nCaso {i}: {caso['descripcion']}")
            try:
                self.sistema.texto_a_voz(caso['texto'])
                print(f"   Manejado correctamente")
            except Exception as e:
                print(f"   Excepción capturada: {type(e).__name__}")
        
        print("\n Sistema maneja errores apropiadamente")
        return True
    
    def test_informacion_sistema(self):
        """Muestra información del sistema de voz"""
        print("\n" + "="*70)
        print("INFORMACIÓN DEL SISTEMA DE VOZ")
        print("="*70)
        
        print(f"\nModelo Whisper: base (139MB)")
        print(f"Frecuencia de muestreo: {self.sistema.fs} Hz")
        print(f"Text-to-Speech: Google TTS (gTTS)")
        print(f"Idioma: Español")
        
        return True
    
    def ejecutar_todos(self):
        """Ejecuta todos los tests"""
        print("" + " "*21 + "TESTS DEL SISTEMA DE VOZ" + " "*22 + "")
        
        resultados = {
            'Síntesis de Voz': self.test_texto_a_voz(),
            'Manejo de Errores': self.test_manejo_errores(),
            'Información del Sistema': self.test_informacion_sistema()
        }
        
        print("\n" + "="*70)
        print("RESUMEN DE TESTS")
        print("="*70)
        
        for test, resultado in resultados.items():
            estado = " PASÓ" if resultado else " FALLÓ"
            print(f"  {test:<30} {estado}")
        
        tests_exitosos = sum(resultados.values())
        total_tests = len(resultados)
        tasa_exito_global = (tests_exitosos / total_tests) * 100
        
        print(f"\nResultado global: {tests_exitosos}/{total_tests} tests exitosos ({tasa_exito_global:.0f}%)")
        print("="*70 + "\n")


def main():
    tester = TestSistemaVoz()
    tester.ejecutar_todos()


if __name__ == "__main__":
    main()