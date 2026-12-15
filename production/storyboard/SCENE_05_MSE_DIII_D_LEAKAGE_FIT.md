# SC05 — Corrección analítica de fuga en polarimetría MSE DIII-D

**Timecode:** 13:36–17:06 · **Duración:** 210 s · **Máster objetivo:** 1920×1080, 60 FPS, 12 600 frames.

## Objetivo
Mostrar cómo la DFT compleja bajo ventana rectangular puede modelarse analíticamente para corregir fuga espectral e interferencia entre los armónicos de dos moduladores fotoelásticos. Se recupera el ángulo de pitch magnético a partir de las amplitudes en 2f1 y 2f2.

## Evidencia y límites
- Contexto publicado: Makowski & Victor, DOI 10.1063/5.0043325; muestreo PMT DIII-D de 500 kHz, corte de lock-in analógico en torno a 500 Hz, descarga #179591 / canal 8 y respuesta FFT publicada en ventanas cortas.
- La calibración f1=20 kHz, f2=23.07 kHz, gamma=3.2°, fases y retardancias de esta implementación se identifican como **S1 sintético**. No son una descarga DIII-D medida.
- Se incluyen cinco frecuencias y sus relaciones de Bessel. La etiqueta tipográfica de la última fila de la Tabla I se interpreta como 3f1−f2, según la fase y el texto circundante del documento.
- El diagnóstico de condicionamiento 18×5 y el ajuste restringido 18×2 son magnitudes distintas. La calibración S1 no reproduce por sí sola un colapso abrupto de la matriz 18×2 ni permite atribuírselo al dato publicado.

## Planos
| Plano | Intervalo | Duración | Contenido |
|---|---:|---:|---|
| E5.1 | 13:36–14:08 | 32 s | Plasma → PEM1/PEM2 → polarizador → PMT; cinco picos y límite lock-in |
| E5.2 | 14:08–14:48 | 40 s | Núcleo Dirichlet/top-hat exacto, bins contiguos y fase compleja |
| E5.3 | 14:48–15:30 | 42 s | Colisión de cinco lóbulos sinc al acortar M |
| E5.4 | 15:30–16:12 | 42 s | Ajuste lineal Re/Im en nueve bins; comparación 2/5 picos |
| E5.5 | 16:12–16:44 | 32 s | Contexto 500 Hz frente a 4.3–5 kHz y umbral M≈115 |
| E5.6 | 16:44–17:06 | 22 s | Requisitos de validez; vector de Stokes y transición a Concordia/QFT |

## Ritmo y legibilidad
Fondo #0B101B; portadoras cian #38BDF8 y verde #10B981; mezcla ámbar #F59E0B; ajuste reducido azul #60A5FA; ajuste de cinco picos rojo #F43F5E. Ecuaciones vectoriales, no paneles tipo dashboard. La locución se entrega separada; el MP4 imagen no incorpora audio.

## Salida hacia SC06
La esfera de Stokes y su vector permanecen visibles al final. Los ejes se reorientan para convertirse en el plano/basis de Concordia del inicio de SC06.


## Implementación Manim y estado de render

La escena está implementada como `ThreeDScene` nativa en `production/manim/v5/scene_05_mse_diii_d_leakage_fit.py`. Sus seis métodos son animaciones Manim (Create, Transform, Rotate, FadeIn/FadeOut, Arrow3D y geometría 3D), no una secuencia de paneles rasterizados. Los presupuestos son 32 + 40 + 42 + 42 + 32 + 22 = 210 s = 12 600 frames a 60 FPS. El propio `construct()` comprueba el total al terminar. El render real todavía no se ejecutó: la sesión de construcción carece del paquete Manim y no pudo acceder al índice de paquetes; no se etiqueta ninguna previsualización previa como máster.
