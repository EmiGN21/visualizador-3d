"""Punto de entrada del visualizador de modelos 3D.

Uso:
    python main.py                 # abre la botella de prueba
    python main.py ruta/modelo.obj
"""
import os
import sys

from interfaz.ventana import ejecutar

if __name__ == "__main__":
    raiz = os.path.dirname(os.path.abspath(__file__))
    ruta = sys.argv[1] if len(sys.argv) > 1 else os.path.join(raiz, "modelos", "botella.obj")
    ejecutar(ruta)
