"""Modelo de reflexión de Blinn-Phong evaluado por píxel.

Igual que Phong, pero el término especular usa el vector medio H entre la luz
y el observador en lugar del vector de reflexión:
    H = normalizar(L + V)
    I = ka·Ia·C + kd·Il·C·max(0, N·L) + ks·Il·max(0, N·H)^n
"""
import numpy as np

from .comun import normalizar, termino_ambiental


def iluminar(puntos, normales, luz, ojo, material, comp):
    n = normalizar(normales)
    color = termino_ambiental(len(puntos), luz, material, comp)
    l = normalizar(luz.posicion - puntos)
    n_l = np.sum(n * l, axis=1)
    if comp.difusa:
        color += material.kd * np.clip(n_l, 0.0, None)[:, None] * luz.color * material.color
    if comp.especular:
        v = normalizar(ojo - puntos)
        h = normalizar(l + v)
        n_h = np.clip(np.sum(n * h, axis=1), 0.0, None)
        # Con H el lóbulo es más ancho; se usa 4n para un brillo comparable a Phong
        esp = np.where(n_l > 0, n_h ** (4.0 * material.brillo), 0.0)
        color += material.ks * esp[:, None] * luz.color
    return np.clip(color, 0.0, 1.0)


def interpolar(atributos_vertices, baricentricas):
    return np.einsum("kj,kjc->kc", baricentricas, atributos_vertices)
