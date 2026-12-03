# Visualizador de modelos 3D en Python

Proyecto final de Computación Gráfica e Interacción Humano-Computadora, Facultad de Ingeniería, UNAM.

Renderizador por software, sin OpenGL, MeshLib, Open3D ni ninguna librería de graficación 3D. Usa numpy para el cálculo vectorial, Pillow para convertir el arreglo de píxeles en imagen y tkinter para la interfaz.

## Instalación y ejecución

```
pip install -r requirements.txt
python main.py                      # carga modelos/botella.obj
python main.py ruta/a/otro.obj      # cualquier .obj simple
```

En Linux, si falta tkinter: `sudo apt install python3-tk`.

## Estructura

```
main.py                         Punto de entrada
interfaz/ventana.py             Interfaz gráfica (solo controles y presentación)
modelo3d/cargador_obj.py        Lectura de .obj simple (v, f; triangulación en abanico)
pipeline/
  transformaciones.py           Matrices homogéneas 4x4: traslación, escala, rotaciones
  espacio_objeto.py             Centrado y normalización del modelo, normales de cara y vértice
  espacio_mundo.py              Matriz de modelo M = T·Rz·Ry·Rx·S y matriz de normales
  espacio_camara.py             Matriz de vista (lookAt) y cámara orbital
  espacio_recorte.py            Proyección en perspectiva, recorte del frustum, división en perspectiva
  espacio_pantalla.py           Viewport y eliminación de caras traseras
iluminacion/
  comun.py                      Luz, material y activación de componentes
  lambert.py                    Iluminación plana (Lambert)
  gouraud.py                    Sombreado de Gouraud
  phong.py                      Iluminación y sombreado de Phong
  blinn_phong.py                Iluminación y sombreado de Blinn-Phong
animacion/animacion.py          Secuencia de 120 poses (5 s a 24 fps), rotación sobre X, Y, Z en bucle
render/
  rasterizador.py               Rasterización vectorizada con z-buffer y trazado de líneas
  renderizador.py               Encadena las etapas del pipeline para cada cuadro
modelos/botella.obj             Modelo de prueba: botella de agua
herramientas/generar_botella.py Genera botella.obj como sólido de revolución
```

## Pipeline

1. Espacio del objeto: los vértices del .obj se centran en el origen y se escalan a [-1, 1].
2. Espacio del mundo: se aplica la matriz de modelo con la rotación del cuadro de animación.
3. Espacio de la cámara: la matriz de vista coloca el ojo en el origen mirando hacia -Z.
4. Espacio de recorte: la proyección en perspectiva genera coordenadas homogéneas; se descartan los triángulos fuera del frustum.
5. División en perspectiva a NDC y transformación de viewport a píxeles.
6. Rasterización con z-buffer y cálculo de color según el modo de iluminación. La iluminación se evalúa en espacio del mundo, con interpolación corregida por perspectiva.

## Modos de visualización

- Wireframe: aristas de todos los triángulos, con opción de ocultar las traseras.
- Plano (Lambert): un color por cara, con componente ambiental y difusa.
- Gouraud: el modelo de reflexión se evalúa en los vértices y el color se interpola.
- Phong: normales interpoladas por píxel, especular con el vector de reflexión R.
- Blinn-Phong: normales interpoladas por píxel, especular con el vector medio H.

## Controles

- Selección del modo de visualización y opción de superponer wireframe.
- Activación de los componentes ambiental, difuso y especular, brillo, posición de la luz y color del material.
- Animación: reproducir o pausar, reiniciar y selector de cuadro. La primera vuelta se calcula en tiempo real y se guarda en memoria, de modo que el bucle se reproduce a 24 fps aunque el equipo sea lento.
- Cámara: arrastrar con el ratón para orbitar y usar la rueda para acercar o alejar.
