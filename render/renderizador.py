"""Orquesta el pipeline de renderizado completo para un cuadro.

objeto → mundo → cámara → recorte → NDC → pantalla → rasterización + iluminación
"""
import time

import numpy as np

from pipeline import espacio_objeto, espacio_mundo, espacio_camara, espacio_recorte, espacio_pantalla
from iluminacion import lambert, gouraud, phong, blinn_phong
from iluminacion.comun import Luz, Material, Componentes
from .rasterizador import Rasterizador

MODOS = {
    "wireframe": "Wireframe",
    "lambert": "Plano (Lambert)",
    "gouraud": "Gouraud",
    "phong": "Phong",
    "blinn_phong": "Blinn-Phong",
}


class Renderizador:
    def __init__(self, ancho=600, alto=600):
        self.rasterizador = Rasterizador(ancho, alto)
        self.luz = Luz()
        self.material = Material()
        self.componentes = Componentes()
        self.modo = "phong"
        self.superponer_alambre = False
        self.ocultar_traseras = False
        self.fondo = np.array([0.11, 0.12, 0.14])
        self.color_alambre = np.array([0.55, 0.95, 0.65])
        # Cámara
        self.distancia = 3.4
        self.azimut = 0.0
        self.elevacion = np.radians(12.0)
        self.fov = 45.0
        self.cerca = 0.1
        self.lejos = 50.0
        self.tiempo_ms = 0.0
        self.caras = None

    @property
    def ancho(self):
        return self.rasterizador.ancho

    @property
    def alto(self):
        return self.rasterizador.alto

    def cargar_malla(self, malla):
        self.malla = malla
        self.v_obj, self.m_obj = espacio_objeto.a_espacio_objeto(malla.vertices)
        self.n_obj = espacio_objeto.normales_de_vertices(self.v_obj, malla.caras)
        self.caras = malla.caras

    def renderizar(self, rotacion=(0.0, 0.0, 0.0), traslacion=(0.0, 0.0, 0.0)):
        t0 = time.perf_counter()
        rast = self.rasterizador
        rast.limpiar(self.fondo)
        if self.caras is None:
            return rast.a_uint8()

        # 1-2. Objeto → mundo
        m = espacio_mundo.matriz_modelo(rotacion, traslacion)
        p_mundo, n_mundo = espacio_mundo.a_espacio_mundo(self.v_obj, self.n_obj, m)

        # 3. Mundo → cámara
        ojo = espacio_camara.posicion_orbital(self.distancia, self.azimut, self.elevacion)
        vista = espacio_camara.matriz_vista(ojo)
        p_cam = espacio_camara.a_espacio_camara(p_mundo, vista)

        # 4. Cámara → recorte → NDC → pantalla
        proy = espacio_recorte.matriz_perspectiva(self.fov, self.ancho / self.alto, self.cerca, self.lejos)
        clip = espacio_recorte.a_espacio_recorte(p_cam, proy)
        caras = self.caras[espacio_recorte.caras_dentro_del_volumen(clip, self.caras)]
        ndc = espacio_recorte.division_perspectiva(clip)
        pantalla = espacio_pantalla.a_espacio_pantalla(ndc, espacio_pantalla.matriz_viewport(self.ancho, self.alto))
        w = clip[:, 3]

        if self.modo == "wireframe":
            if self.ocultar_traseras:
                caras = caras[espacio_pantalla.caras_frontales(ndc, caras)]
            self._alambre(pantalla, caras)
        else:
            caras = caras[espacio_pantalla.caras_frontales(ndc, caras)]
            pix, tri, bar = rast.fragmentos(pantalla, caras)
            if len(pix):
                colores = self._sombrear(p_mundo.astype(np.float32), n_mundo.astype(np.float32),
                                         w.astype(np.float32), ojo.astype(np.float32), caras, tri, bar)
                rast.escribir(pix, colores)
            if self.superponer_alambre:
                self._alambre(pantalla, caras)

        self.tiempo_ms = (time.perf_counter() - t0) * 1000.0
        return rast.a_uint8()

    def _sombrear(self, p_mundo, n_mundo, w, ojo, caras, tri, bar):
        luz, mat, comp = self.luz, self.material, self.componentes
        if self.modo == "lambert":
            return lambert.sombrear_caras(p_mundo, caras, luz, mat, comp)[tri]

        # Corrección de perspectiva: se interpola atributo/w y se renormaliza
        bc = bar / w[caras[tri]]
        bc /= bc.sum(axis=1, keepdims=True)

        if self.modo == "gouraud":
            colores_v = gouraud.sombrear_vertices(p_mundo, n_mundo, luz, ojo, mat, comp)
            return gouraud.interpolar_colores(colores_v, caras, tri, bc)

        modelo = phong if self.modo == "phong" else blinn_phong
        puntos = modelo.interpolar(p_mundo[caras[tri]], bc)
        normales = modelo.interpolar(n_mundo[caras[tri]], bc)
        return modelo.iluminar(puntos, normales, luz, ojo, mat, comp)

    def _alambre(self, pantalla, caras):
        if len(caras) == 0:
            return
        aristas = espacio_objeto.aristas_unicas(caras)
        self.rasterizador.lineas(pantalla[aristas[:, 0], :2], pantalla[aristas[:, 1], :2], self.color_alambre)
