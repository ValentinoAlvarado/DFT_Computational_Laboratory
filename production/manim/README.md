# DFT-STUDIO Scientific Film — 30 minutes

## Especificación

- Película principal: 30:00.
- 48 clips independientes de 37,5 segundos.
- 8 capítulos de 3:45.
- 1920×1080, 60 fps, H.264, yuv420p.
- Render Manim con preset high quality (-qh).
- Ensamblado FFmpeg por concat con stream copy.

## Alcance científico

La película recorre fundamentos matemáticos, teoremas de DFT, FFT, análisis espectral, aplicaciones eléctricas, plasma, diagnóstico cuaterniónico, BCI, radar, imagen médica, óptica, EDP, grafos y Transformada Z.

DFT/FFT, DTFT, QFT, GFT, métodos de Fourier espacial y Transformada Z se mantienen diferenciados. Los casos S1 son simulaciones sintéticas; R2 son reimplementaciones verificables. Las extensiones y lagunas documentales se identifican explícitamente.

## Renderizar en el entorno del proyecto

    uv sync --locked --extra cinema
    uv run python production/manim/render_course.py --validate-only
    uv run python production/manim/render_course.py

## Entregables

- outputs/DFT_STUDIO_30MIN/final/DFT_STUDIO_SCIENTIFIC_FILM_30MIN_1080P60.mp4
- outputs/DFT_STUDIO_30MIN/chapters/ (ocho MP4)
- outputs/DFT_STUDIO_30MIN/clips/ (48 MP4)
- outputs/DFT_STUDIO_30MIN/DFT_STUDIO_48_INDIVIDUAL_CLIPS_1080P60.zip
- outputs/DFT_STUDIO_30MIN/storyboard/NARRATION_SCRIPT.md

## Audio

El MP4 renderizado es una película visual sin voz sintética. Se entrega un guion sincronizado para grabación y mezcla posterior.

El script valida el catálogo antes de renderizar y comprueba con FFprobe la duración de cada clip y los 1800 segundos de la película final.
