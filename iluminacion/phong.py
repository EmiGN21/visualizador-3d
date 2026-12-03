"""Modelo de reflexión de Phong evaluado por píxel (sombreado de Phong).

Las normales y posiciones se interpolan en cada fragmento y ahí se evalúa:
    I = ka·Ia·C + kd·Il·C·max(0, N·L) + ks·Il·max(0, R·V)^n
con R = 2(N·L)N − L, el vector de reflexión de la luz.
"""
import numpy as np

from .comun import normalizar, termino_ambiental


def iluminar(puntos, normales, luz, ojo, material, comp):
    """puntos y normales en espacio del mundo, forma (K, 3). Devuelve colores (K, 3)."""
    n = normalizar(normales)
    color = termino_ambiental(len(puntos), luz, material, comp)
    l = normalizar(luz.posicion - puntos)
    n_l = np.sum(n * l, axis=1)
    if comp.difusa:
        color += material.kd * np.clip(n_l, 0.0, None)[:, None] * luz.color * material.color
    if comp.especular:
        v = normalizar(ojo - puntos)
        r = 2.0 * n_l[:, None] * n - l
        r_v = np.clip(np.sum(r * v, axis=1), 0.0, None)
        esp = np.where(n_l > 0, r_v ** material.brillo, 0.0)
        color += material.ks * esp[:, None] * luz.color
    return np.clip(color, 0.0, 1.0)


def interpolar(atributos_vertices, baricentricas):
    """Interpolación por fragmento: atributos (K, 3, 3), baricéntricas (K, 3)."""
    return np.einsum("kj,kjc->kc", baricentricas, atributos_vertices)
