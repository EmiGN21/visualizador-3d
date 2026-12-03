"""Rasterizador por software con z-buffer, implementado con numpy.

Los triángulos se procesan en bloques de forma vectorizada: se generan los
píxeles candidatos de cada caja envolvente, se evalúan las funciones de arista
para obtener coordenadas baricéntricas y la prueba de profundidad se resuelve
ordenando los fragmentos por píxel y profundidad (el más cercano gana).
"""
import numpy as np

MAX_FRAGMENTOS_POR_BLOQUE = 400_000


class Rasterizador:
    def __init__(self, ancho, alto):
        self.redimensionar(ancho, alto)

    def redimensionar(self, ancho, alto):
        self.ancho, self.alto = int(ancho), int(alto)
        self.imagen = np.zeros((self.alto, self.ancho, 3), dtype=np.float32)

    def limpiar(self, fondo):
        self.imagen[:] = fondo

    # ------------------------------------------------------------ triángulos
    def fragmentos(self, pantalla, caras):
        """Devuelve los fragmentos visibles tras la prueba de profundidad.

        pantalla: (V, 3) coordenadas x, y en píxeles y z en [0, 1].
        Retorna (indice_pixel, indice_cara, baricentricas) con formas (K,), (K,), (K, 3).
        """
        vacio = (np.empty(0, np.int64), np.empty(0, np.int64), np.empty((0, 3)))
        if len(caras) == 0:
            return vacio
        W, H = self.ancho, self.alto
        tri = pantalla[caras].astype(np.float32)  # (F, 3, 3)
        x, y, z = tri[..., 0], tri[..., 1], tri[..., 2]

        xmin = np.maximum(np.ceil(x.min(1) - 0.5), 0).astype(np.int64)
        xmax = np.minimum(np.floor(x.max(1) - 0.5), W - 1).astype(np.int64)
        ymin = np.maximum(np.ceil(y.min(1) - 0.5), 0).astype(np.int64)
        ymax = np.minimum(np.floor(y.max(1) - 0.5), H - 1).astype(np.int64)
        anchos, altos = xmax - xmin + 1, ymax - ymin + 1
        area = (x[:, 1] - x[:, 0]) * (y[:, 2] - y[:, 0]) - (x[:, 2] - x[:, 0]) * (y[:, 1] - y[:, 0])
        validos = (anchos > 0) & (altos > 0) & (np.abs(area) > 1e-12)
        ids = np.nonzero(validos)[0]
        if len(ids) == 0:
            return vacio
        cuentas = anchos[ids] * altos[ids]

        res_pix, res_tri, res_b, res_z = [], [], [], []
        inicio = 0
        while inicio < len(ids):
            acumulado = np.cumsum(cuentas[inicio:])
            fin = inicio + max(1, int(np.searchsorted(acumulado, MAX_FRAGMENTOS_POR_BLOQUE, "right")))
            bloque, c = ids[inicio:fin], cuentas[inicio:fin]
            inicio = fin

            t = np.repeat(bloque, c)
            desplaz = np.repeat(np.cumsum(c) - c, c)
            local = np.arange(len(t), dtype=np.int64) - desplaz
            px = xmin[t] + local % anchos[t]
            py = ymin[t] + local // anchos[t]
            cx, cy = px.astype(np.float32) + 0.5, py.astype(np.float32) + 0.5

            x0, x1, x2 = x[t, 0], x[t, 1], x[t, 2]
            y0, y1, y2 = y[t, 0], y[t, 1], y[t, 2]
            a = area[t]
            b0 = ((x2 - x1) * (cy - y1) - (y2 - y1) * (cx - x1)) / a
            b1 = ((x0 - x2) * (cy - y2) - (y0 - y2) * (cx - x2)) / a
            b2 = 1.0 - b0 - b1
            eps = -1e-7
            dentro = (b0 >= eps) & (b1 >= eps) & (b2 >= eps)
            prof = b0 * z[t, 0] + b1 * z[t, 1] + b2 * z[t, 2]
            dentro &= (prof >= 0.0) & (prof <= 1.0)

            res_pix.append(py[dentro] * W + px[dentro])
            res_tri.append(t[dentro])
            res_b.append(np.stack([b0[dentro], b1[dentro], b2[dentro]], axis=1))
            res_z.append(prof[dentro])

        pix = np.concatenate(res_pix)
        if len(pix) == 0:
            return vacio
        tri_i = np.concatenate(res_tri)
        bar = np.concatenate(res_b)
        prof = np.concatenate(res_z)

        # Z-buffer: se escriben los fragmentos del más lejano al más cercano,
        # así en cada píxel prevalece el de menor profundidad.
        orden = np.argsort(-prof, kind="stable")
        buffer = np.full(self.ancho * self.alto, -1, dtype=np.int64)
        buffer[pix[orden]] = orden
        g = buffer[buffer >= 0]
        return pix[g], tri_i[g], bar[g]

    def escribir(self, indices_pixel, colores):
        self.imagen.reshape(-1, 3)[indices_pixel] = colores

    # ---------------------------------------------------------------- líneas
    def lineas(self, p0, p1, color):
        """Dibuja segmentos de p0 a p1 (E, 2) muestreando un punto por píxel."""
        if len(p0) == 0:
            return
        W, H = self.ancho, self.alto
        d = p1 - p0
        n = np.ceil(np.abs(d).max(axis=1)).astype(np.int64) + 1
        n = np.clip(n, 1, 4 * (W + H))
        t = np.repeat(np.arange(len(p0)), n)
        local = np.arange(len(t)) - np.repeat(np.cumsum(n) - n, n)
        s = (local / np.maximum(n[t] - 1, 1))[:, None]
        pts = p0[t] + d[t] * s
        ix, iy = np.floor(pts[:, 0]).astype(np.int64), np.floor(pts[:, 1]).astype(np.int64)
        ok = (ix >= 0) & (ix < W) & (iy >= 0) & (iy < H)
        self.imagen[iy[ok], ix[ok]] = color

    def a_uint8(self):
        return (np.clip(self.imagen, 0.0, 1.0) * 255.0 + 0.5).astype(np.uint8)
