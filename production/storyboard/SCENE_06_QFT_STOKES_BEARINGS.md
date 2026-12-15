# SC06 — QFT, Stokes y diagnóstico de cojinetes

**Timecode:** 17:06–20:31 · **Duración:** 205 s · **Máster:** 1920×1080, 60 FPS.

| Plano | Tiempo | Duración | Acción |
|---|---|---:|---|
| E6.1 | 17:06–17:40 | 34 s | Esfera MSE heredada → plano Concordia; círculo equilibrado se deforma en elipse; FFT muestra asimetría y el bin 150 Hz. |
| E6.2 | 17:40–18:18 | 38 s | Elevación 3D del plano complejo; eje j ortogonal y hélice a la derecha; QFT y simetría i-hermítica. |
| E6.3 | 18:18–18:56 | 38 s | Esfera translúcida de Poincaré–Stokes; el vector recorre el ecuador lineal y los polos circulares. |
| E6.4 | 18:56–19:40 | 44 s | Métricas reportadas, ROC y matriz de confusión sintéticas, parámetros Welch y advertencia de resolución. |
| E6.5 | 19:40–20:31 | 51 s | Ventana temporal, banda finita, cociente de concentración y matriz sinc; entrega a SC07. |

La suma de planos es 34 + 38 + 38 + 44 + 51 = 205 segundos = 12 300 fotogramas a 60 FPS.

**Rigor:** Egole Rikam et al. (2022), DOI 10.1016/j.ymssp.2021.108656. Las métricas publicadas se separan de las ilustraciones S1 sintéticas. La combinación fs=4 kHz / NFFT=512 produce Δf=7.8125 Hz, insuficiente para resolver una banda de 1 Hz en torno a 54 Hz. No se reconstruyen datos crudos ni matrices de confusión del artículo.
