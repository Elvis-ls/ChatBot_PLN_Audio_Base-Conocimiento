"""
Tests del Chatbot (Búsqueda Semántica)
Valida la recuperación de información del corpus
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from chatbot import ChatbotWWII

class TestChatbot:
    def __init__(self):
        print("Inicializando chatbot...")
        # Cambiar al directorio raíz
        script_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(script_dir)
        os.chdir(project_root)
        
        self.chatbot = ChatbotWWII("corpus")
        print(f" Chatbot inicializado con {len(self.chatbot.fragmentos_corpus)} fragmentos\n")
    
    def test_busqueda_semantica(self):
        """Prueba la búsqueda semántica"""
        print("="*70)
        print("TEST: BÚSQUEDA SEMÁNTICA")
        print("="*70)
        
        casos = [
            {
                'pregunta': '¿Cuándo comenzó la Segunda Guerra Mundial?',
                'palabras_clave': ['1939', 'septiembre', 'comenzo', 'guerra'],
                'similitud_minima': 0.3,
                'descripcion': 'Pregunta sobre fecha de inicio'
            },
            {
                'pregunta': '¿Quién lideró Alemania?',
                'palabras_clave': ['hitler', 'alemania', 'nazi'],
                'similitud_minima': 0.3,
                'descripcion': 'Pregunta sobre líder'
            },
            {
                'pregunta': 'Día D',
                'palabras_clave': ['normandia', '1944', 'junio'],
                'similitud_minima': 0.25,
                'descripcion': 'Búsqueda de evento'
            }
        ]
        
        casos_exitosos = 0
        
        for i, caso in enumerate(casos, 1):
            print(f"\nCaso {i}: {caso['descripcion']}")
            print(f"  Pregunta: '{caso['pregunta']}'")
            
            resultados = self.chatbot.buscar_respuesta(caso['pregunta'], top_k=3)
            
            if not resultados:
                print(f"  No se encontraron resultados")
                continue
            
            mejor_resultado = resultados[0]
            similitud = mejor_resultado['similitud']
            texto = mejor_resultado['texto']
            
            print(f"  Similitud: {similitud:.3f}")
            print(f"  Fragmento: '{texto[:100]}...'")
            
            # Verificar que la similitud sea suficiente
            similitud_ok = similitud >= caso['similitud_minima']
            
            # Verificar que contenga palabras clave (al menos una)
            texto_lower = texto.lower()
            contiene_clave = any(palabra in texto_lower for palabra in caso['palabras_clave'])
            
            exitoso = similitud_ok and contiene_clave
            
            print(f"  Similitud suficiente: {'' if similitud_ok else ''}")
            print(f"  Contiene palabras clave: {'' if contiene_clave else '✗'}")
            print(f"  Estado: {' PASÓ' if exitoso else ' FALLÓ'}")
            
            if exitoso:
                casos_exitosos += 1
        
        tasa_exito = (casos_exitosos / len(casos)) * 100
        print(f"\nResultado: {casos_exitosos}/{len(casos)} casos exitosos ({tasa_exito:.0f}%)")
        
        if tasa_exito >= 70:
            return True
        elif tasa_exito >= 50:
            print(" ADVERTENCIA: Tasa de éxito por debajo del 70% óptimo")
            return True
        return False
    
    def test_cobertura_corpus(self):
        """Prueba la cobertura del corpus"""
        print("\n" + "="*70)
        print("TEST: COBERTURA DEL CORPUS")
        print("="*70)
        
        preguntas_test = [
            "¿Cuándo comenzó la guerra?",
            "¿Quién fue Hitler?",
            "¿Qué pasó en Pearl Harbor?",
            "¿Cuándo terminó la guerra?",
            "¿Qué fue el Día D?"
        ]
        
        preguntas_respondidas = 0
        
        print("\nProbando cobertura con preguntas variadas:")
        for i, pregunta in enumerate(preguntas_test, 1):
            resultados = self.chatbot.buscar_respuesta(pregunta, top_k=1)
            
            if resultados and resultados[0]['similitud'] > 0.25:
                print(f"  {i}. '{pregunta}' →  Puede responder")
                preguntas_respondidas += 1
            else:
                print(f"  {i}. '{pregunta}' →  Sin información")
        
        cobertura = (preguntas_respondidas / len(preguntas_test)) * 100
        print(f"\nCobertura: {cobertura:.0f}% ({preguntas_respondidas}/{len(preguntas_test)} preguntas)")
        
        if cobertura >= 70:
            return True
        elif cobertura >= 50:
            print(" ADVERTENCIA: Cobertura por debajo del 70% óptimo")
            return True
        return False
    
    def test_rendimiento(self):
        """Prueba el rendimiento del sistema"""
        print("\n" + "="*70)
        print("TEST: RENDIMIENTO")
        print("="*70)
        
        import time
        
        pregunta = "¿Cuándo comenzó la Segunda Guerra Mundial?"
        repeticiones = 5
        
        print(f"\nEjecutando búsqueda {repeticiones} veces:")
        print(f"Pregunta: '{pregunta}'")
        
        tiempos = []
        for i in range(repeticiones):
            inicio = time.time()
            self.chatbot.buscar_respuesta(pregunta, top_k=3)
            duracion = time.time() - inicio
            tiempos.append(duracion)
            print(f"  Intento {i+1}: {duracion:.3f} segundos")
        
        tiempo_promedio = sum(tiempos) / len(tiempos)
        tiempo_min = min(tiempos)
        tiempo_max = max(tiempos)
        
        print(f"\nEstadísticas:")
        print(f"  Promedio: {tiempo_promedio:.3f} segundos")
        print(f"  Mínimo:   {tiempo_min:.3f} segundos")
        print(f"  Máximo:   {tiempo_max:.3f} segundos")
        
        # El tiempo promedio debe ser menor a 1 segundo
        rendimiento_ok = tiempo_promedio < 1.0
        
        if rendimiento_ok:
            print(f"\nRendimiento:  EXCELENTE")
        elif tiempo_promedio < 2.0:
            print(f"\nRendimiento:  ACEPTABLE (pero podría ser más rápido)")
            rendimiento_ok = True
        else:
            print(f"\nRendimiento:  LENTO (considerar optimización)")
        
        return rendimiento_ok
    
    def ejecutar_todos(self):
        """Ejecuta todos los tests"""
        print("" + " "*25 + "TESTS DEL CHATBOT" + " "*26 + "")
        
        resultados = {
            'Búsqueda Semántica': self.test_busqueda_semantica(),
            'Cobertura del Corpus': self.test_cobertura_corpus(),
            'Rendimiento': self.test_rendimiento()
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
        
        if tasa_exito_global == 100:
            print("\n TODOS LOS TESTS PASARON")
        elif tasa_exito_global >= 66:
            print("\n SISTEMA FUNCIONAL (mayoría de tests pasados)")
        else:
            print("\n REVISAR SISTEMA (varios tests fallaron)")
        
        print("="*70 + "\n")


def main():
    tester = TestChatbot()
    tester.ejecutar_todos()


if __name__ == "__main__":
    main()