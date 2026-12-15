# ESCENA 8 — Parametrización, Frenet y epiciclos de Fourier: Nautilus

**Identificación:** `PELICULA-08`  
**Timecode:** `23:56–27:21`  
**Duración:** **205 s exactos · 12 300 fotogramas a 60 fps**  
**Clase Manim:** `Scene08NautilusComplexEpicycles`  
**Picture master:** `SC08_NAUTILUS_1920x1080_60fps_205s.mp4`

## Contrato temporal

| Plano | Timecode | Duración | Fotogramas |
|---|---:|---:|---:|
| E8.1 | 23:56–24:32 | 36 s | 2 160 |
| E8.2 | 24:32–25:16 | 44 s | 2 640 |
| E8.3 | 25:16–25:56 | 40 s | 2 400 |
| E8.4 | 25:56–26:46 | 50 s | 3 000 |
| E8.5 | 26:46–27:21 | 35 s | 2 100 |
| **Total** | **23:56–27:21** | **205 s** | **12 300** |

Las duraciones se aplican con contabilidad explícita de `play` y `wait`. La escena falla si el tiempo acumulado difiere de 205 s. El script de render verifica además códec H.264, `yuv420p`, 60/1 fps, dimensiones y los 12 300 fotogramas decodificados con FFprobe.

## Procedencia y frontera de evidencia

En la rama compartida están versionados:

- `assets/digital-twin/nautilus/nautilus_source_primary.webp.b64`: fotografía WebP codificada en Base64, que se decodifica al inicio de E8.1.
- `assets/digital-twin/nautilus/nautilus_outer_silhouette_v3.svg`: contorno cerrado simplificado y derivado de la fuente, 1500 × 1024 px.

No están versionados allí `nautilus_source_original.webp`, `nautilus_threshold_binary.png`, `nautilus_single_component_mask.png` ni `nautilus_single_contour_overlay.png`. Por esa razón, el experimento carga el SVG disponible y etiqueta sus métricas como `simplified_source_derived_svg_boundary_not_binary_mask`. **No presenta las métricas de la máscara descritas en el guion como si fueran resultados obtenidos del SVG.**

Los valores del guion para la máscara original —área 492 381 px², perímetro 7 028,40 px, 5 985 vértices, separación de centroides 245,70 px, rayos multivaluados 18,44 % / 14,00 %, `|c+1|=379,63 px`, `|c-1|=132,81 px` y RMS 0,78 px en K=256— son referencias documentales pendientes de reproducción local sobre la máscara binaria real. No se codifican como mediciones.

La proyección representa exclusivamente la frontera exterior bidimensional. No se infieren septos, cámaras, volumen ni anatomía tridimensional interna.

## Desarrollo visual y matemático

### E8.1 — Imagen y frontera exterior (36 s)

La fotografía se presenta atenuada detrás del contorno SVG cerrado. La pantalla identifica explícitamente la proyección 2D y la ausencia de la máscara binaria original en esta rama. No se construye una anatomía volumétrica.

### E8.2 — Centroide, tensor y longitud de arco (44 s)

Se calculan por separado el centroide de área y el centroide de frontera ponderado por longitud de arco, sus covarianzas y ejes principales. El ray-casting cuenta intersecciones reales del polígono en 3 600 direcciones desde ambos centroides; la fracción medida se muestra con etiqueta de procedencia SVG. La curva se remuestrea en 4 096 puntos uniformes por longitud de arco, con `Δs=L/N`, y se representa en el plano complejo como `z(s)=x(s)-iy(s)`.

### E8.3 — Triedro de Frenet y regularización (40 s)

Se muestran tangente, normal, curvatura signada y la evolución del percentil 95 de `|κ|` tras suavizado gaussiano periódico de las coordenadas en longitud de arco. La advertencia distingue ese suavizado geométrico de una truncación espectral dura en `K=32`, que no debe utilizarse como regularizador de curvatura.

### E8.4 — FFT bilateral y reconstrucción (50 s)

Se calculan `c_k=FFT(z)/N` sin imponer simetría hermítica. La pareja `(+1,-1)` se muestra como una elipse y se señala la inversión de magnitud en `k=10`. La cadena se construye en orden bilateral `0,+1,-1,+2,-2,…`, con los 256 pares hasta `K=256`; la curva reconstruida se contrasta con la original y el RMS se calcula desde los coeficientes. El resultado mostrado está etiquetado como derivado del SVG disponible.

### E8.5 — Completitud y continuidad al plano Z (35 s)

La reconstrucción final da paso al círculo unitario `|z|=1`; junto a él aparece el semiplano izquierdo `Re(s)<0`. La disposición queda como estado de salida para la transformación conforme que abre la Escena 9.

## Convenciones visuales

- Fondo: `#0B101B`.
- Frontera: marfil `#F8FAFC`.
- Modos positivos: cian `#38BDF8`.
- Modos negativos: ámbar `#F59E0B`.
- Curvatura regularizada y reconstrucción: esmeralda `#10B981`.
- Ambigüedad polar y advertencias de discretización: coral `#F43F5E`.
- La locución permanece en una pista independiente; el MP4 de esta escena es un picture master silencioso.

## Reproducción y aceptación

Desde la raíz del repositorio:

```bash
uv run pytest tests/test_scene08_math.py -q
uv run python -m compileall -q src/dft_studio/experiments/scene_08_nautilus.py production/manim/v5/scene_08_nautilus_complex_epicycles.py production/manim/v5/render_scene_08.py
uv run python production/manim/v5/render_scene_08.py --quality h
```

La aceptación técnica del MP4 requiere que el script verifique 1 920 × 1 080, H.264, `yuv420p`, 60/1 fps, duración 205,000 s y exactamente 12 300 fotogramas. La revisión visual humana de toda la secuencia sigue siendo una puerta de control separada.

## Dependencia pendiente de fidelidad

Para declarar aprobadas las métricas experimentales de máscara descritas en el guion, producción debe incorporar los cuatro activos raster originales indicados arriba y ejecutar la misma canalización sobre `nautilus_single_component_mask.png`. Hasta entonces, las métricas de la escena son las del contorno SVG simplificado y no sustituyen esos invariantes.
