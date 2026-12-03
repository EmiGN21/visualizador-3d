"""Etapa 1 del pipeline: espacio del objeto.

Los vértices leídos del .obj se llevan a un sistema local canónico: el centro
de su caja envolvente queda en el origen y el modelo se escala uniformemente
para que su mayor dimensión mida 2 unidades (cabe en el cubo [-1, 1]³).
En este espacio también se calculan las normales de cara y de vértice.
"""
import numpy as np

from . import transformaciones as tf


def matriz_objeto(vertices):
    minimo, maximo = vertices.min(axis=0), vertices.max(axis=0)
    centro = (minimo + maximo) / 2.0
    tamano = float((maximo - minimo).max())
    s = 2.0 / tamano if tamano > 0 else 1.0
    return tf.escala(s) @ tf.traslacion(*(-centro))


def a_espacio_objeto(vertices):
    m = matriz_objeto(vertices)
    return tf.aplicar(m, vertices)[:, :3], m


def normales_de_caras(vertices, caras):
    """Normales de cara (sin normalizar su magnitud = 2·área)."""
    p0, p1, p2 = vertices[caras[:, 0]], vertices[caras[:, 1]], vertices[caras[:, 2]]
    return np.cross(p1 - p0, p2 - p0)


def normales_de_vertices(vertices, caras):
    """Promedio de las normales de las caras adyacentes, ponderado por área."""
    nc = normales_de_caras(vertices, caras)
    nv = np.zeros_like(vertices)
    for k in range(3):
        np.add.at(nv, caras[:, k], nc)
    return tf.normalizar(nv)


def aristas_unicas(caras):
    e = np.concatenate([caras[:, [0, 1]], caras[:, [1, 2]], caras[:, [2, 0]]])
    e.sort(axis=1)
    n = np.int64(e.max()) + 1
    claves = np.unique(e[:, 0] * n + e[:, 1])
    return np.stack([claves // n, claves % n], axis=1)
