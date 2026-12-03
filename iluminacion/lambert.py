"""Iluminación plana (flat shading) con el modelo difuso de Lambert.

Se calcula un solo color por triángulo usando su normal geométrica y su
centroide:
    I = ka·Ia·C + kd·Il·C·max(0, N·L)
El modelo de Lambert es puramente difuso, por lo que no tiene término especular.
"""
import numpy as np

from .comun import normalizar, termino_ambiental


def normales_y_centroides(puntos_mundo, caras):
    p0, p1, p2 = puntos_mundo[caras[:, 0]], puntos_mundo[caras[:, 1]], puntos_mundo[caras[:, 2]]
    normales = normalizar(np.cross(p1 - p0, p2 - p0))
    centroides = (p0 + p1 + p2) / 3.0
    return normales, centroides


def sombrear_caras(puntos_mundo, caras, luz, material, comp):
    """Devuelve un color RGB por cara, forma (F, 3)."""
    n, c = normales_y_centroides(puntos_mundo, caras)
    color = termino_ambiental(len(caras), luz, material, comp)
    if comp.difusa:
        l = normalizar(luz.posicion - c)
        lambert = np.clip(np.sum(n * l, axis=1), 0.0, None)[:, None]
        color += material.kd * lambert * luz.color * material.color
    return np.clip(color, 0.0, 1.0)
