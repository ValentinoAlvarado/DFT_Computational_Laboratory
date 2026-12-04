# Storyboard multicámara — Fourier Epicycles Film Pilot

**Duración:** 72 s · **Formato:** 16:9 · **Máster:** 1920×1080 / 60 FPS  
**Locución:** guion y SRT independientes; el MP4 es picture-only.

| Tiempo | Plano | Cámara / montaje | Motivación matemática |
|---|---|---|---|
| 00–06 | 01 Establishing | Cenital ortográfico, general | Mostrar el contorno cerrado y el parámetro temporal. |
| 06–11 | 02 Coefficient | Corte y dolly-in | Aislar un coeficiente complejo. |
| 11–15 | 03 Polar macro | Macro de módulo y argumento | Módulo como radio; argumento como fase inicial. |
| 15–21 | 04 Signed rotation | Doble vista sincronizada | Comparar \(k>0\) y \(k<0\). |
| 21–27 | 05 Hermitian check | Primer plano cabeza-cola | Verificar la simetría conjugada del ejemplo real. |
| 27–34 | 06 Head-to-tail | Travelling siguiendo la cadena | El extremo acumulado es la suma de vectores. |
| 34–44 | 07 Synchronized multiview | Cuatro paneles A–D | \(t\) y \(K\) sincronizan señal, vectores, curva y RMSE. |
| 44–54 | 08 Panel takeovers | Dolly-in A→B→C→D | Cada vista toma el cuadro completo. |
| 54–60 | 09 Oblique 3D | Órbita oblicua controlada | Puente entre contorno y distribución espectral. |
| 60–66 | 10 Error / Parseval | Corte cenital al RMSE | Mostrar el error y la energía de coeficientes omitidos. |
| 66–72 | 11 Synthesis | Plano general final | Contorno y espectro juntos; sin FadeOut global. |

## Cuatro vistas sincronizadas
- **A — señal:** \(\operatorname{Re}z(t)\) y \(\operatorname{Im}z(t)\), playhead común \(t/T\), amplitud en a.u.
- **B — vectores:** \(v_k(t)=c_ke^{jk\omega_0t}\), índice entero \(k\), módulo en a.u. y sentidos positivo/negativo identificados.
- **C — contorno:** curva objetivo y reconstrucción truncada \(z_K(t)\), extremo en movimiento.
- **D — error:** \(\operatorname{RMSE}(K)\), orden entero \(K\), RMSE en a.u. y marcador sincronizado.

Las cuatro vistas actualizan sus elementos durante la misma animación; luego cada panel se amplía con un movimiento de cámara dedicado.

## Continuidad
Curva → coeficiente → forma polar → signo de frecuencia → par conjugado → suma cabeza-cola → multivista → espectro → error → síntesis. No se permiten rotaciones gratuitas, paneles inmóviles ni un cierre negro.

## Entregables
Picture master 1080p60, catorce stills representativos (incluidos los cuatro takeovers A–D), hoja de contacto 4×4, secuencia de revisión a 1 FPS, metadatos FFprobe, locución y SRT separados, informes matemático y visual.
