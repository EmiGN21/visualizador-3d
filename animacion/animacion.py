"""Animación del modelo: secuencia de posiciones de 5 s a 24 fps (120 cuadros).

Cada cuadro es una pose con ángulos de rotación sobre X, Y y Z. Los ángulos
recorren vueltas completas, de modo que el cuadro siguiente al último coincide
con el primero y el ciclo se repite sin saltos.
"""
from dataclasses import dataclass
import math

FPS = 24
DURACION = 5.0
TOTAL_CUADROS = int(round(FPS * DURACION))  # 120


@dataclass(frozen=True)
class Pose:
    rotacion: tuple      # (rx, ry, rz) en radianes
    traslacion: tuple = (0.0, 0.0, 0.0)


def generar_secuencia(total=TOTAL_CUADROS, vueltas=(1, 1, 1)):
    """Lista de poses: en el cuadro k el ángulo de cada eje es 2π·vueltas·k/total."""
    secuencia = []
    for k in range(total):
        t = k / total
        secuencia.append(Pose(rotacion=tuple(2.0 * math.pi * v * t for v in vueltas)))
    return secuencia


class Animacion:
    def __init__(self, secuencia=None):
        self.secuencia = secuencia if secuencia is not None else generar_secuencia()
        self.indice = 0
        self.activa = False

    @property
    def total(self):
        return len(self.secuencia)

    def pose_actual(self):
        return self.secuencia[self.indice]

    def avanzar(self):
        self.indice = (self.indice + 1) % self.total  # bucle

    def ir_a(self, cuadro):
        self.indice = int(cuadro) % self.total

    def reiniciar(self):
        self.indice = 0

    def alternar(self):
        self.activa = not self.activa
        return self.activa

    def tiempo_actual(self):
        return self.indice / FPS
