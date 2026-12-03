"""Transformaciones geométricas básicas en coordenadas homogéneas (matrices 4x4).

Convención: vectores columna, p' = M · p. Para un arreglo de N puntos
en renglones (N, 4) se aplica P' = P · Mᵀ.
"""
import numpy as np


def identidad():
    return np.eye(4)


def traslacion(tx, ty, tz):
    m = np.eye(4)
    m[:3, 3] = (tx, ty, tz)
    return m


def escala(sx, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return np.diag([sx, sy, sz, 1.0])


def rotacion_x(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[1, 0, 0, 0],
                     [0, c, -s, 0],
                     [0, s, c, 0],
                     [0, 0, 0, 1]], dtype=np.float64)


def rotacion_y(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, 0, s, 0],
                     [0, 1, 0, 0],
                     [-s, 0, c, 0],
                     [0, 0, 0, 1]], dtype=np.float64)


def rotacion_z(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, -s, 0, 0],
                     [s, c, 0, 0],
                     [0, 0, 1, 0],
                     [0, 0, 0, 1]], dtype=np.float64)


def a_homogeneas(puntos):
    puntos = np.asarray(puntos, dtype=np.float64)
    return np.hstack([puntos, np.ones((len(puntos), 1))])


def aplicar(matriz, puntos):
    """Aplica una matriz 4x4 a puntos (N,3) o (N,4); devuelve (N,4)."""
    puntos = np.asarray(puntos, dtype=np.float64)
    if puntos.shape[1] == 3:
        puntos = a_homogeneas(puntos)
    return puntos @ matriz.T


def normalizar(v):
    n = np.sqrt(np.sum(v * v, axis=-1, keepdims=True))
    n[n == 0] = 1.0
    return v / n
