"""Etapa 4 del pipeline: espacio de recorte (clip space).

La proyección en perspectiva lleva el volumen de visión (frustum) a
coordenadas homogéneas de recorte. Un punto es visible si
    -w <= x <= w,  -w <= y <= w,  -w <= z <= w.
Después de recortar se realiza la división en perspectiva para obtener
coordenadas normalizadas de dispositivo (NDC) en el cubo [-1, 1]³.
"""
import numpy as np


def matriz_perspectiva(fov_y_grados, aspecto, cerca, lejos):
    f = 1.0 / np.tan(np.radians(fov_y_grados) / 2.0)
    return np.array([
        [f / aspecto, 0, 0, 0],
        [0, f, 0, 0],
        [0, 0, (lejos + cerca) / (cerca - lejos), 2 * lejos * cerca / (cerca - lejos)],
        [0, 0, -1, 0],
    ], dtype=np.float64)


def a_espacio_recorte(puntos_camara, proyeccion):
    return puntos_camara @ proyeccion.T


def caras_dentro_del_volumen(clip, caras):
    """Recorte a nivel de triángulo.

    Se descartan los triángulos completamente fuera de algún plano del frustum
    y los que cruzan el plano cercano. Los que cruzan solo los planos laterales
    se conservan y el rasterizador los limita al área de la pantalla.
    """
    x, y, z, w = (clip[caras, k] for k in range(4))
    fuera = ((x > w).all(1) | (x < -w).all(1) |
             (y > w).all(1) | (y < -w).all(1) |
             (z > w).all(1) | (z < -w).all(1))
    cruza_cerca = (z < -w).any(1) | (w <= 1e-9).any(1)
    return ~(fuera | cruza_cerca)


def division_perspectiva(clip):
    w = clip[:, 3:4]
    w = np.where(np.abs(w) < 1e-12, 1e-12, w)
    return clip[:, :3] / w
