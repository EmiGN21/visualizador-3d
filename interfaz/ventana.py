"""Interfaz gráfica del visualizador (tkinter).

Solo contiene controles y presentación; toda la geometría, iluminación y
animación vive en los paquetes pipeline, iluminacion, animacion y render.
"""
import os
import time
import tkinter as tk
from tkinter import ttk, filedialog, colorchooser, messagebox

import numpy as np
from PIL import Image, ImageTk

from modelo3d.cargador_obj import cargar_obj
from render.renderizador import Renderizador, MODOS
from animacion.animacion import Animacion, FPS

TAM_VISTA = 600


class Aplicacion:
    def __init__(self, raiz, ruta_obj=None):
        self.raiz = raiz
        self.raiz.title("Visualizador 3D - Computación Gráfica e IHC")
        self.render = Renderizador(TAM_VISTA, TAM_VISTA)
        self.anim = Animacion()
        self._id_tick = None
        self._redibujo_pendiente = False
        self._ultimo_tick = None
        self._fps = 0.0
        self._arrastre = None
        self._foto = None
        self._cache = {}  # cuadros ya calculados de la animación con la configuración actual

        self._construir()
        if ruta_obj and os.path.exists(ruta_obj):
            self._cargar(ruta_obj)
        self.solicitar_redibujo()

    # ------------------------------------------------------------ construcción
    def _construir(self):
        principal = ttk.Frame(self.raiz, padding=8)
        principal.pack(fill="both", expand=True)

        self.vista = tk.Label(principal, bg="#1c1e24", width=TAM_VISTA, height=TAM_VISTA)
        self.vista.grid(row=0, column=0, sticky="nsew")
        self.vista.bind("<ButtonPress-1>", self._inicio_arrastre)
        self.vista.bind("<B1-Motion>", self._arrastrar)
        self.vista.bind("<MouseWheel>", self._rueda)
        self.vista.bind("<Button-4>", lambda e: self._zoom(-0.15))
        self.vista.bind("<Button-5>", lambda e: self._zoom(0.15))

        col_a = ttk.Frame(principal, padding=(10, 0, 0, 0))
        col_a.grid(row=0, column=1, sticky="ns")
        col_b = ttk.Frame(principal, padding=(8, 0, 0, 0))
        col_b.grid(row=0, column=2, sticky="ns")
        panel = col_a

        # Modelo
        caja = ttk.LabelFrame(panel, text="Modelo", padding=6)
        caja.pack(fill="x", pady=(0, 6))
        ttk.Button(caja, text="Abrir archivo .obj…", command=self._abrir).pack(fill="x")
        self.lbl_modelo = ttk.Label(caja, text="Sin modelo", wraplength=200)
        self.lbl_modelo.pack(fill="x", pady=(4, 0))

        # Modo de visualización
        caja = ttk.LabelFrame(panel, text="Visualización", padding=6)
        caja.pack(fill="x", pady=6)
        self.var_modo = tk.StringVar(value=self.render.modo)
        for clave, nombre in MODOS.items():
            ttk.Radiobutton(caja, text=nombre, value=clave, variable=self.var_modo,
                            command=self._cambiar_modo).pack(anchor="w")
        self.var_superponer = tk.BooleanVar(value=False)
        ttk.Checkbutton(caja, text="Superponer wireframe", variable=self.var_superponer,
                        command=self._opciones).pack(anchor="w", pady=(6, 0))
        self.var_traseras = tk.BooleanVar(value=False)
        ttk.Checkbutton(caja, text="Ocultar aristas traseras", variable=self.var_traseras,
                        command=self._opciones).pack(anchor="w")

        # Iluminación
        panel = col_b
        caja = ttk.LabelFrame(panel, text="Iluminación", padding=6)
        caja.pack(fill="x", pady=6)
        self.var_amb = tk.BooleanVar(value=True)
        self.var_dif = tk.BooleanVar(value=True)
        self.var_esp = tk.BooleanVar(value=True)
        for texto, var in (("Ambiental", self.var_amb), ("Difusa", self.var_dif), ("Especular", self.var_esp)):
            ttk.Checkbutton(caja, text=texto, variable=var, command=self._opciones).pack(anchor="w")
        self.var_brillo = tk.DoubleVar(value=self.render.material.brillo)
        self._deslizador(caja, "Brillo", self.var_brillo, 1, 200)
        self.vars_luz = []
        for i, eje in enumerate("XYZ"):
            v = tk.DoubleVar(value=float(self.render.luz.posicion[i]))
            self.vars_luz.append(v)
            self._deslizador(caja, f"Luz {eje}", v, -8, 8)
        ttk.Button(caja, text="Color del material…", command=self._elegir_color).pack(fill="x", pady=(6, 0))

        # Animación
        panel = col_a
        caja = ttk.LabelFrame(panel, text="Animación (5 s · 24 fps)", padding=6)
        caja.pack(fill="x", pady=6)
        botones = ttk.Frame(caja)
        botones.pack(fill="x")
        self.btn_play = ttk.Button(botones, text="▶ Reproducir", command=self._alternar_animacion)
        self.btn_play.pack(side="left", expand=True, fill="x")
        ttk.Button(botones, text="⟲ Reiniciar", command=self._reiniciar).pack(side="left", expand=True, fill="x", padx=(4, 0))
        self.var_cuadro = tk.IntVar(value=0)
        ttk.Scale(caja, from_=0, to=self.anim.total - 1, variable=self.var_cuadro,
                  command=self._mover_cuadro).pack(fill="x", pady=(6, 0))
        self.lbl_cuadro = ttk.Label(caja, text="")
        self.lbl_cuadro.pack(anchor="w")

        # Cámara
        panel = col_b
        caja = ttk.LabelFrame(panel, text="Cámara", padding=6)
        caja.pack(fill="x", pady=6)
        ttk.Label(caja, text="Arrastra para orbitar, rueda para acercar", wraplength=200).pack(anchor="w")
        ttk.Button(caja, text="Restablecer cámara", command=self._restablecer_camara).pack(fill="x", pady=(4, 0))

        self.lbl_estado = ttk.Label(panel, text="", foreground="#555")
        self.lbl_estado.pack(anchor="w", pady=(6, 0))

    def _deslizador(self, padre, texto, var, desde, hasta):
        fila = ttk.Frame(padre)
        fila.pack(fill="x", pady=(4, 0))
        ttk.Label(fila, text=texto, width=7).pack(side="left")
        valor = ttk.Label(fila, width=5)
        valor.pack(side="right")

        def al_cambiar(_=None):
            valor.configure(text=f"{var.get():.1f}")
            self._opciones()

        ttk.Scale(fila, from_=desde, to=hasta, variable=var, command=al_cambiar).pack(side="left", fill="x", expand=True)
        valor.configure(text=f"{var.get():.1f}")

    # ---------------------------------------------------------------- modelo
    def _abrir(self):
        ruta = filedialog.askopenfilename(title="Abrir modelo", filetypes=[("Wavefront OBJ", "*.obj"), ("Todos", "*.*")])
        if ruta:
            self._cargar(ruta)
            self.solicitar_redibujo()

    def _cargar(self, ruta):
        try:
            malla = cargar_obj(ruta)
        except Exception as e:  # noqa: BLE001
            messagebox.showerror("Error al leer el archivo", str(e))
            return
        self.render.cargar_malla(malla)
        self._cache.clear()
        self.lbl_modelo.configure(text=f"{malla.nombre}\n{len(malla.vertices)} vértices · {len(malla.caras)} caras")

    # --------------------------------------------------------------- opciones
    def _cambiar_modo(self):
        self.render.modo = self.var_modo.get()
        self.solicitar_redibujo()

    def _opciones(self):
        r = self.render
        r.superponer_alambre = self.var_superponer.get()
        r.ocultar_traseras = self.var_traseras.get()
        r.componentes.ambiental = self.var_amb.get()
        r.componentes.difusa = self.var_dif.get()
        r.componentes.especular = self.var_esp.get()
        r.material.brillo = float(self.var_brillo.get())
        r.luz.posicion = np.array([v.get() for v in self.vars_luz])
        self.solicitar_redibujo()

    def _elegir_color(self):
        actual = "#%02x%02x%02x" % tuple(int(c * 255) for c in self.render.material.color)
        rgb, _ = colorchooser.askcolor(color=actual, title="Color del material")
        if rgb:
            self.render.material.color = np.array(rgb) / 255.0
            self.solicitar_redibujo()

    # -------------------------------------------------------------- animación
    def _alternar_animacion(self):
        if self.anim.alternar():
            self.btn_play.configure(text="⏸ Pausar")
            self._ultimo_tick = None
            self._tick()
        else:
            self.btn_play.configure(text="▶ Reproducir")
            if self._id_tick:
                self.raiz.after_cancel(self._id_tick)
                self._id_tick = None

    def _reiniciar(self):
        self.anim.reiniciar()
        self.solicitar_redibujo()

    def _mover_cuadro(self, valor):
        k = int(round(float(valor)))
        if k != self.anim.indice and not self.anim.activa:
            self.anim.ir_a(k)
            self.solicitar_redibujo()

    def _tick(self):
        if not self.anim.activa:
            return
        inicio = time.perf_counter()
        if self._ultimo_tick is not None:
            dt = inicio - self._ultimo_tick
            self._fps = 0.85 * self._fps + 0.15 * (1.0 / dt) if self._fps else 1.0 / dt
        self._ultimo_tick = inicio
        self._dibujar()
        self.anim.avanzar()
        transcurrido = (time.perf_counter() - inicio) * 1000.0
        self._id_tick = self.raiz.after(max(1, int(round(1000.0 / FPS - transcurrido))), self._tick)

    # ----------------------------------------------------------------- cámara
    def _inicio_arrastre(self, e):
        self._arrastre = (e.x, e.y)

    def _arrastrar(self, e):
        if self._arrastre is None:
            return
        dx, dy = e.x - self._arrastre[0], e.y - self._arrastre[1]
        self._arrastre = (e.x, e.y)
        r = self.render
        r.azimut -= dx * 0.01
        r.elevacion = float(np.clip(r.elevacion + dy * 0.01, -1.5, 1.5))
        self.solicitar_redibujo()

    def _rueda(self, e):
        self._zoom(-0.15 if e.delta > 0 else 0.15)

    def _zoom(self, delta):
        self.render.distancia = float(np.clip(self.render.distancia + delta, 1.8, 12.0))
        self.solicitar_redibujo()

    def _restablecer_camara(self):
        self.render.distancia, self.render.azimut, self.render.elevacion = 3.4, 0.0, np.radians(12.0)
        self.solicitar_redibujo()

    # ----------------------------------------------------------------- dibujo
    def solicitar_redibujo(self):
        self._cache.clear()  # cualquier cambio invalida los cuadros guardados
        if self.anim.activa or self._redibujo_pendiente:
            return
        self._redibujo_pendiente = True
        self.raiz.after_idle(self._redibujo_diferido)

    def _redibujo_diferido(self):
        self._redibujo_pendiente = False
        self._dibujar()

    def _dibujar(self):
        k = self.anim.indice
        arreglo = self._cache.get(k) if self.anim.activa else None
        if arreglo is None:
            pose = self.anim.pose_actual()
            arreglo = self.render.renderizar(pose.rotacion, pose.traslacion)
            if self.anim.activa:
                self._cache[k] = arreglo
        self._foto = ImageTk.PhotoImage(Image.fromarray(arreglo))
        self.vista.configure(image=self._foto, width=TAM_VISTA, height=TAM_VISTA)
        self.var_cuadro.set(k)
        self.lbl_cuadro.configure(text=f"Cuadro {k + 1}/{self.anim.total} · t = {self.anim.tiempo_actual():.2f} s")
        estado = f"Render: {self.render.tiempo_ms:.0f} ms"
        if self.anim.activa and self._fps:
            estado += f" · {self._fps:.1f} fps"
        self.lbl_estado.configure(text=estado)


def ejecutar(ruta_obj=None):
    raiz = tk.Tk()
    Aplicacion(raiz, ruta_obj)
    raiz.mainloop()
