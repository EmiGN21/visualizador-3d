"""Etapa final del pipeline: transformación de ventana (viewport).

Convierte NDC a coordenadas de pantalla en píxeles. El eje Y se invierte porque
en la imagen el origen está en la esquina superior izquierda. La profundidad
se lleva de [-1, 1] a [0, 1] para el z-buffer.
"""
import numpy as np

from . import transformaciones as tf


def matriz_viewport(ancho, alto):
    return np.array([
        [ancho / 2.0, 0, 0, ancho / 2.0],
        [0, -alto / 2.0, 0, alto / 2.0],
        [0, 0, 0.5, 0.5],
        [0, 0, 0, 1],
    ], dtype=np.float64)


def a_espacio_pantalla(ndc, viewport):
    return tf.aplicar(viewport, ndc)[:, :3]


def caras_frontales(ndc, caras):
    """Eliminación de caras traseras: en NDC las caras frontales son antihorarias."""
    p0, p1, p2 = ndc[caras[:, 0], :2], ndc[caras[:, 1], :2], ndc[caras[:, 2], :2]
    area = (p1[:, 0] - p0[:, 0]) * (p2[:, 1] - p0[:, 1]) - (p2[:, 0] - p0[:, 0]) * (p1[:, 1] - p0[:, 1])
    return area > 0
