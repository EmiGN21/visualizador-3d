"""Etapa 2 del pipeline: espacio del mundo.

La matriz de modelo coloca el objeto en la escena:
    M = T · Rz · Ry · Rx · S
Las normales se transforman con la inversa transpuesta de la parte 3x3 de M
para conservar la perpendicularidad ante escalas no uniformes.
"""
import numpy as np

from . import transformaciones as tf


def matriz_modelo(rotacion=(0.0, 0.0, 0.0), traslacion=(0.0, 0.0, 0.0), escala=1.0):
    rx, ry, rz = rotacion
    r = tf.rotacion_z(rz) @ tf.rotacion_y(ry) @ tf.rotacion_x(rx)
    return tf.traslacion(*traslacion) @ r @ tf.escala(escala)


def matriz_normales(m):
    return np.linalg.inv(m[:3, :3]).T


def a_espacio_mundo(vertices_obj, normales_obj, m):
    puntos = tf.aplicar(m, vertices_obj)[:, :3]
    normales = tf.normalizar(normales_obj @ matriz_normales(m).T)
    return puntos, normales
