# DFT-STUDIO V4.4 — Libreto, grabación y efectos

Fuente canónica: `docs/source/DFT-STUDIO_Guion_Definitivo_v4_4.pdf`.

## Extraer el libreto original

Instalar PyMuPDF:

```powershell
uv pip install --python .venv\Scripts\python.exe -r requirements\production-audio.txt
```

Generar el libreto exacto, directrices visuales, ecuaciones por plano, manifiesto JSON, conteo CSV y SRT estimado:

```powershell
uv run python production/scripts/build_v4_4_audio_assets.py
```

Los archivos se guardan en `outputs/v4_4_audio_assets/`.

## Grabación de voz

El extractor no genera ni sintetiza voces. La interpretación y grabación se entregan como pista independiente. Nombrar los archivos `M1_1.wav`, `M1_2.wav`, etc. y colocarlos en `production/audio/voiceover/`.

La SRT producida es una estimación por conteo de palabras. Debe alinearse de nuevo contra la grabación real antes de cerrar subtítulos.

## Efectos y transiciones

El paquete de producción incluye 12 efectos originales de 10 segundos, uno por cada cambio de escena. Son efectos no verbales, no música ni locución. El cue sheet contiene además la intención de SFX por cada uno de los 52 planos.

## Tiempos

El PDF declara 6,384 palabras de voz, 2,736 s de locución a 140 ppm, 240 s de demostraciones, 120 s de transiciones y un objetivo de 3,096 s (51:36). El extractor preserva el texto del PDF y expone el conteo calculado; no fuerza la duración oficial recortando texto.

El PDF define los presupuestos de demostraciones y transiciones a nivel global; la distribución por plano requiere un EDL revisado.

## Alcance

El libreto y los efectos de transición son activos de preproducción. No constituyen por sí solos la película final: siguen siendo necesarios los renders finales, la revisión de 52 planos, la grabación de voz, el montaje, música/ambientes aprobados, subtítulos alineados, créditos, mezcla y exportación máster.
