"""Sombreado de Gouraud.

El modelo de reflexión (ambiental + difusa + especular de Phong) se evalúa una
sola vez en cada vértice usando su normal promediada. Dentro del triángulo el
color resultante se interpola linealmente con coordenadas baricéntricas.
"""
import numpy as np

from .comun import normalizar, termino_ambiental


def sombrear_vertices(puntos, normales, luz, ojo, material, comp):
    """Color RGB por vértice, forma (V, 3)."""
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


def interpolar_colores(colores_vertices, caras, indices_cara, baricentricas):
    """Color de cada fragmento a partir de los colores de los 3 vértices de su cara."""
    c = colores_vertices[caras[indices_cara]]  # (K, 3, 3)
    return np.einsum("kj,kjc->kc", baricentricas, c)
