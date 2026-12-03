"""Definiciones compartidas por los modelos de iluminación."""
from dataclasses import dataclass, field

import numpy as np


@dataclass
class Luz:
    posicion: np.ndarray = field(default_factory=lambda: np.array([3.0, 4.0, 5.0]))
    color: np.ndarray = field(default_factory=lambda: np.array([1.0, 1.0, 1.0]))
    ambiente: np.ndarray = field(default_factory=lambda: np.array([1.0, 1.0, 1.0]))


@dataclass
class Material:
    color: np.ndarray = field(default_factory=lambda: np.array([0.20, 0.55, 0.95]))
    ka: float = 0.15
    kd: float = 0.75
    ks: float = 0.60
    brillo: float = 32.0


@dataclass
class Componentes:
    """Permite activar o desactivar cada término de la iluminación."""
    ambiental: bool = True
    difusa: bool = True
    especular: bool = True


def normalizar(v):
    n = np.sqrt(np.sum(v * v, axis=-1, keepdims=True))
    n[n == 0] = 1.0
    return v / n


def termino_ambiental(n_puntos, luz, material, comp):
    if not comp.ambiental:
        return np.zeros((n_puntos, 3))
    return np.tile(material.ka * luz.ambiente * material.color, (n_puntos, 1))
