"""Genera el modelo de prueba: una botella de agua de uso diario en formato .obj simple.

La botella se construye como un sólido de revolución a partir de un perfil
(radio, altura). El archivo resultante solo contiene vértices (v) y caras
triangulares (f), con orientación antihoraria vista desde el exterior.

Uso:
    python herramientas/generar_botella.py [ruta_salida] [segmentos]
"""
import math
import os
import sys

# Perfil de la botella en centímetros: (radio, altura), de abajo hacia arriba.
PERFIL = [
    (3.20, 0.00),
    (3.45, 0.15),
    (3.60, 0.50),
    (3.65, 1.00),
    (3.65, 4.00),
    (3.48, 4.40),
    (3.65, 4.80),
    (3.65, 7.50),
    (3.48, 7.90),
    (3.65, 8.30),
    (3.65, 12.50),
    (3.55, 13.40),
    (3.25, 14.50),
    (2.75, 15.60),
    (2.15, 16.60),
    (1.60, 17.40),
    (1.35, 17.90),
    (1.35, 18.50),
    (1.75, 18.50),
    (1.75, 18.70),
    (1.45, 18.70),
    (1.45, 18.90),
    (1.62, 18.90),
    (1.62, 21.00),
    (1.52, 21.20),
]

ANGULO_ARISTA = 40.0  # grados; esquinas más pronunciadas se separan en tiras


def _tiras(perfil):
    """Divide el perfil en tiras suaves separadas en las esquinas agudas,
    para que las normales no se promedien a través de aristas vivas."""
    tiras, actual = [], [perfil[0]]
    for i in range(1, len(perfil) - 1):
        actual.append(perfil[i])
        ax, ay = perfil[i][0] - perfil[i - 1][0], perfil[i][1] - perfil[i - 1][1]
        bx, by = perfil[i + 1][0] - perfil[i][0], perfil[i + 1][1] - perfil[i][1]
        cos_t = (ax * bx + ay * by) / (math.hypot(ax, ay) * math.hypot(bx, by))
        if math.degrees(math.acos(max(-1.0, min(1.0, cos_t)))) > ANGULO_ARISTA:
            tiras.append(actual)
            actual = [perfil[i]]
    actual.append(perfil[-1])
    tiras.append(actual)
    return tiras


def generar(ruta, segmentos=48):
    vertices, caras = [], []

    def anillo(r, y):
        base = len(vertices)
        for j in range(segmentos):
            t = 2.0 * math.pi * j / segmentos
            vertices.append((r * math.cos(t), y, r * math.sin(t)))
        return base

    # Superficie lateral
    for tira in _tiras(PERFIL):
        anillos = [anillo(r, y) for r, y in tira]
        for a0, a1 in zip(anillos[:-1], anillos[1:]):
            for j in range(segmentos):
                k = (j + 1) % segmentos
                a, b, c, d = a0 + j, a0 + k, a1 + k, a1 + j
                caras.append((a, d, c))
                caras.append((a, c, b))

    # Fondo (normal hacia -Y)
    r, y = PERFIL[0]
    centro = len(vertices)
    vertices.append((0.0, y, 0.0))
    base = anillo(r, y)
    for j in range(segmentos):
        caras.append((centro, base + j, base + (j + 1) % segmentos))

    # Tapa superior (normal hacia +Y)
    r, y = PERFIL[-1]
    centro = len(vertices)
    vertices.append((0.0, y, 0.0))
    base = anillo(r, y)
    for j in range(segmentos):
        caras.append((centro, base + (j + 1) % segmentos, base + j))

    with open(ruta, "w", encoding="utf-8") as f:
        f.write("# Botella de agua - modelo de prueba\n")
        f.write(f"# Vertices: {len(vertices)}  Caras: {len(caras)}\n")
        for v in vertices:
            f.write("v {:.5f} {:.5f} {:.5f}\n".format(*v))
        for c in caras:
            f.write("f {} {} {}\n".format(c[0] + 1, c[1] + 1, c[2] + 1))
    return len(vertices), len(caras)


if __name__ == "__main__":
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    salida = sys.argv[1] if len(sys.argv) > 1 else os.path.join(raiz, "modelos", "botella.obj")
    segs = int(sys.argv[2]) if len(sys.argv) > 2 else 48
    nv, nc = generar(salida, segs)
    print(f"Generado {salida}: {nv} vértices, {nc} caras")
