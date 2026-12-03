"""Etapa 3 del pipeline: espacio de la cámara (vista).

La matriz de vista cambia la base del mundo a la de la cámara: el ojo queda en
el origen, mirando hacia -Z, con +Y hacia arriba y +X hacia la derecha.
"""
import numpy as np

from . import transformaciones as tf


def posicion_orbital(distancia, azimut, elevacion, objetivo=(0.0, 0.0, 0.0)):
    """Posición del ojo sobre una esfera alrededor del objetivo (ángulos en radianes)."""
    x = distancia * np.cos(elevacion) * np.sin(azimut)
    y = distancia * np.sin(elevacion)
    z = distancia * np.cos(elevacion) * np.cos(azimut)
    return np.asarray(objetivo, dtype=np.float64) + np.array([x, y, z])


def matriz_vista(ojo, objetivo=(0.0, 0.0, 0.0), arriba=(0.0, 1.0, 0.0)):
    ojo = np.asarray(ojo, dtype=np.float64)
    adelante = tf.normalizar(np.asarray(objetivo, dtype=np.float64) - ojo)
    derecha = tf.normalizar(np.cross(adelante, arriba))
    arriba_real = np.cross(derecha, adelante)
    m = np.eye(4)
    m[0, :3] = derecha
    m[1, :3] = arriba_real
    m[2, :3] = -adelante
    m[:3, 3] = -m[:3, :3] @ ojo
    return m


def a_espacio_camara(puntos_mundo, vista):
    return tf.aplicar(vista, puntos_mundo)
