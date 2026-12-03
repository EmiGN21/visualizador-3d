"""Lectura de archivos .obj simples.

Se interpretan únicamente las líneas de vértices (v) y caras (f). Las caras
con más de tres vértices se triangulan en abanico. Los índices de textura y
normales (f v/vt/vn) se ignoran: las normales se calculan geométricamente en
el espacio del objeto. Se admiten índices negativos (relativos).
"""
from dataclasses import dataclass
import os

import numpy as np


@dataclass
class Malla:
    nombre: str
    vertices: np.ndarray  # (V, 3) float64
    caras: np.ndarray     # (F, 3) int64, índices base 0


def cargar_obj(ruta):
    vertices, caras = [], []
    with open(ruta, "r", encoding="utf-8", errors="ignore") as archivo:
        for num, linea in enumerate(archivo, 1):
            partes = linea.split()
            if not partes or partes[0].startswith("#"):
                continue
            tipo = partes[0]
            if tipo == "v":
                if len(partes) < 4:
                    raise ValueError(f"Línea {num}: vértice incompleto")
                vertices.append([float(x) for x in partes[1:4]])
            elif tipo == "f":
                indices = []
                for p in partes[1:]:
                    i = int(p.split("/")[0])
                    indices.append(i - 1 if i > 0 else len(vertices) + i)
                if len(indices) < 3:
                    raise ValueError(f"Línea {num}: cara con menos de 3 vértices")
                for k in range(1, len(indices) - 1):
                    caras.append((indices[0], indices[k], indices[k + 1]))

    if not vertices or not caras:
        raise ValueError("El archivo no contiene vértices o caras")
    v = np.asarray(vertices, dtype=np.float64)
    c = np.asarray(caras, dtype=np.int64)
    if c.min() < 0 or c.max() >= len(v):
        raise ValueError("El archivo contiene índices de vértice fuera de rango")
    return Malla(os.path.basename(ruta), v, c)
