"""
Test Interactivo del Análisis del Corpus
Muestra estadísticas y detalles de los archivos en el corpus
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import re
from collections import Counter

class TestCorpusInteractivo:
    def __init__(self, carpeta_corpus="corpus"):
        self.carpeta = carpeta_corpus
        self.textos_completos = {}
        self.cargar_textos()
    
    def cargar_textos(self):
        """Carga todos los archivos del corpus"""
        if not os.path.exists(self.carpeta):
            print(f" ERROR: Carpeta '{self.carpeta}' no existe")
            return
        
        archivos = [f for f in os.listdir(self.carpeta) if f.endswith('.txt')]
        
        for archivo in archivos:
            ruta = os.path.join(self.carpeta, archivo)
            with open(ruta, 'r', encoding='utf-8') as f:
                self.textos_completos[archivo] = f.read()
    
    def mostrar_archivos(self):
        """Muestra información detallada de cada archivo"""
        print("\n" + "="*70)
        print(" ARCHIVOS EN EL CORPUS")
        print("="*70)
        
        if not self.textos_completos:
            print("\n No se encontraron archivos en el corpus")
            return
        
        print(f"\n✓ Total de archivos encontrados: {len(self.textos_completos)}\n")
        
        for i, (archivo, contenido) in enumerate(self.textos_completos.items(), 1):
            palabras = contenido.split()
            parrafos = [p.strip() for p in contenido.split('\n\n') if len(p.strip()) > 20]
            lineas = contenido.count('\n') + 1
            
            print(f"{i}.  {archivo}")
            print(f"   ├─ Tamaño: {len(contenido):,} caracteres")
            print(f"   ├─ Palabras: {len(palabras):,}")
            print(f"   ├─ Párrafos: {len(parrafos)}")
            print(f"   └─ Líneas: {lineas}")
            
            # Mostrar primeras líneas como preview
            lineas_preview = contenido.split('\n')[:2]
            if lineas_preview:
                print(f"\n   Vista previa:")
                for linea in lineas_preview:
                    if linea.strip():
                        print(f"   > {linea[:60]}...")
            print()
    
    def analizar_corpus_completo(self):
        """Analiza estadísticas generales del corpus"""
        print("\n" + "="*70)
        print(" ANÁLISIS COMPLETO DEL CORPUS")
        print("="*70)
        
        texto_total = "\n".join(self.textos_completos.values())
        palabras = texto_total.split()
        fragmentos = [p.strip() for p in texto_total.split('\n\n') if len(p.strip()) > 20]
        
        print(f"\n Estadísticas Generales:")
        print(f"   • Total de palabras: {len(palabras):,}")
        print(f"   • Total de caracteres: {len(texto_total):,}")
        print(f"   • Fragmentos/Párrafos: {len(fragmentos)}")
        
        if fragmentos:
            longitudes = [len(f.split()) for f in fragmentos]
            print(f"   • Longitud promedio de fragmento: {sum(longitudes)/len(longitudes):.1f} palabras")
            print(f"   • Fragmento más corto: {min(longitudes)} palabras")
            print(f"   • Fragmento más largo: {max(longitudes)} palabras")
    
    def palabras_clave_corpus(self):
        """Encuentra las palabras más relevantes del corpus"""
        print("\n" + "="*70)
        print(" PALABRAS CLAVE DEL CORPUS")
        print("="*70)
        
        texto_total = "\n".join(self.textos_completos.values()).lower()
        palabras = re.findall(r'\b\w+\b', texto_total)
        
        # Filtrar stopwords
        stopwords = {'de', 'la', 'el', 'en', 'y', 'a', 'los', 'las', 'del', 
                     'un', 'una', 'por', 'con', 'para', 'al', 'lo', 'su', 'se', 
                     'que', 'como', 'fue', 'fue', 'mas', 'esta', 'este'}
        
        palabras_filtradas = [p for p in palabras if len(p) > 4 and p not in stopwords]
        contador = Counter(palabras_filtradas)
        
        print("\n Top 15 palabras más frecuentes:\n")
        for i, (palabra, frecuencia) in enumerate(contador.most_common(15), 1):
            barra = "█" * int(frecuencia / 3)
            print(f"   {i:2d}. {palabra:15s} {barra} {frecuencia:3d}x")
    
    def ejecutar_tests(self):
        """Ejecuta todos los tests de forma interactiva"""
        print("" + " "*17 + "TEST INTERACTIVO DEL CORPUS" + " "*23 + "")
  
        
        if not self.textos_completos:
            print("\n No hay archivos para analizar")
            return
        
        # Test 1: Mostrar archivos
        self.mostrar_archivos()
        input("\n Presiona Enter para continuar...")
        
        # Test 2: Análisis completo
        self.analizar_corpus_completo()
        input("\n Presiona Enter para ver palabras clave...")
        
        # Test 3: Palabras clave
        self.palabras_clave_corpus()
        
        print("\n" + "="*70)
        print(" ANÁLISIS DEL CORPUS COMPLETADO")
        print("="*70)


def main():

    # Cambiar al directorio raíz del proyecto
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    os.chdir(project_root)
    
    tester = TestCorpusInteractivo("corpus")
    tester.ejecutar_tests()


if __name__ == "__main__":
    main()