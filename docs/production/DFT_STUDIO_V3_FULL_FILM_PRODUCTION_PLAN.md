> **Estado en `production/dft-studio-v3-recovery` (2026-12-09): HISTÓRICO / SUPERSEDED.**
>
> Este plan describe una revisión anterior de 45 planos derivada de otro PDF y una entrega 1920×1080/60 fps. El informe de producción v2 aportado en esta conversación enumera 49 IDs (seis actos, doce escenas) y especifica un perfil 1920×1080/24 fps con audio PCM estéreo 48 kHz/24-bit. La tabla de 45 fórmulas y el renderizador genérico `full_film_v3.py` no son la fuente de producción activa.
>
> La transcripción estructurada de v2 es `production/manifests/dft_studio_v2_49shot.json`. Antes de implementar o renderizar el largometraje, se debe reconciliar el conteo 45/49, la discrepancia temporal de 25 s y el parámetro incompleto del plano 1.4B. No utilice el launcher descrito abajo desde esta rama; su workflow de render se encuentra deshabilitado.

# DFT-STUDIO V3 — Producción integral del largometraje

## Decisión editorial

El guion maestro es \`DFT-STUDIO_Guion_Definitivo.pdf\` (30 páginas). Contiene seis actos y doce escenas. Su portada/auditoría declara 36 planos, pero el texto contiene 45 encabezados explícitos \`PLANO\`. La producción conserva los 45; no elimina nueve planos por una inconsistencia de conteo.

La tabla de duración declara aproximadamente 6030 palabras. A 165 palabras/minuto son 36:33 de locución; al sumar 30.5 s de pausas y unos 120 s de transiciones resultan aproximadamente 39:03. El propio PDF también indica 38:30 como estimación central. No se fija duración definitiva hasta cronometrar la locución real.

## Estándar visual obligatorio

La Biblia cinematográfica V3 es norma de arte:
- Manim Community con \`Tex\` y \`MathTex\` para toda palabra, título, anotación, eje, unidad, cifra y fórmula visible.
- Geometría vectorial generada a partir de ecuaciones, operadores, señales, contornos o datos verificables.
- Un sujeto matemático a pantalla completa por plano, con cámara y construcción progresiva motivadas.
- Nada de dashboards persistentes, grillas 2×2, plantillas izquierda/derecha, tipografía raster de Pillow o cadenas LaTeX impresas en fuentes de sistema.
- Fórmulas legibles a 1920×1080; si una expresión no cabe, se divide en etapas matemáticas y no se reduce hasta ser ilegible.
- Los marcadores \`DEMOSTRACIÓN\`, \`MODELO\`, \`APROXIMACIÓN\`, \`DATO DEL USUARIO\` y \`LAGUNA DEL CORPUS\` se preservan sin mezclar evidencia.

Los workprints Pillow/SceneGraph anteriores son prototipos técnicos rechazados como referencia estética. El render Parseval anterior representa el contenido del plano 2.3 del PDF, no del 2.2; el prototipo Bessel/ortogonalidad cubre solo parte del 2.2. Ninguno se cuenta como plano V3 aprobado.

## Arquitectura

- \`production/manim/film_v3_shot_catalog.json\`: extracción de los 45 planos, locución, dirección visual, cámara/sonido, página fuente y tiempos estimados.
- \`production/manim/shot_math_v3.json\`: una expresión TeX validable por plano.
- \`production/manim/scenes/full_film_v3.py\`: seis escenas Manim reanudables, gramática visual por familia y composición secuencial.
- \`production/manim/render_full_film_v3.py\`: render por acto, reanudación por archivo validado, ensamblaje, FFprobe, decodificación, SRT, score y paquete.
- \`production/manim/validate_full_film_v3.py\`: validación del manifiesto, 45 fórmulas, los seis actos y la política Tex/MathTex.
- \`production/scripts/run_full_film_v3.ps1\`: launcher de Windows que reutiliza el \`.venv\` existente.

## Render y entregables

Resolución/fps: 1920×1080, 60 fps. Se renderiza un acto por archivo para poder reanudar sin volver a procesar actos ya validados. La salida principal es el máster de imagen. Se genera también una pista musical procedural provisional y un SRT de guía con marcas temporales estimadas. El SRT no es voz grabada.

La voz del guion no se sintetiza ni se imita: la grabación humana y la mezcla final quedan pendientes. El render, el FFprobe y la decodificación no equivalen a aprobación artística. Cada plano requiere contacto visual, revisión de ecuaciones, legibilidad, clipping, continuidad de cámara y trazabilidad antes de marcarlo aprobado.

## Ejecución local

Desde la raíz del repositorio, en PowerShell:

\`\`\`powershell
git pull --ff-only
.\\production\\scripts\\run_full_film_v3.ps1
\`\`\`

Para ensayar un acto sin renderizar el resto:

\`\`\`powershell
.\\production\\scripts\\run_full_film_v3.ps1 -Act 1
\`\`\`

Para rehacer todos los actos:

\`\`\`powershell
.\\production\\scripts\\run_full_film_v3.ps1 -Force
\`\`\`

No se crean ni sustituyen entornos virtuales. Si faltan Manim, LaTeX o dvisvgm, el launcher utiliza el instalador existente del repositorio y reutiliza \`.venv\`.

## Estado al crear este paquete

Manifiesto, banco de fórmulas, escenas y orquestador preparados. El render del largometraje completo no se ha ejecutado desde este entorno: Manim no está instalado aquí y los runners de GitHub Actions de sesiones anteriores no llegaron a asignarse. El render completo debe ejecutarse en la estación del proyecto; no se declara película terminada hasta inspeccionar los resultados.
