# PROMPT MAESTRO V3.0 — DFT-STUDIO / LARGOMETRAJE CIENTÍFICO COMPLETO

Versión: 3.0
Fecha: 6 de diciembre de 2026
Proyecto: DFT-STUDIO — El espectro y el plano complejo
Idioma: español
Backend final: Manim Community + LaTeX vectorial (Tex / MathTex)
Máster de imagen previsto: 1920×1080, 60 fps

## 1. MANDATO

Construir el largometraje completo de principio a fin a partir del PDF maestro proporcionado por el usuario y los assets verificables del repositorio. No producir una colección de dashboards, diapositivas o demostraciones sueltas. Cada plano debe ser una secuencia cinematográfica matemática con una idea, una construcción, una transformación, una consecuencia y una transición narrativa.

Trabaja directamente en el repositorio y rama existentes. Consulta el HEAD antes de cada cambio. Reutiliza los modelos y assets que sean válidos; no dupliques el motor por plano. No solicites confirmación para decisiones que el guion, la Biblia cinematográfica o el código ya fijan. No prometas multiplicadores de velocidad sin benchmark medido.

## 2. FUENTES Y RECONCILIACIÓN EDITORIAL

Fuente narrativa de autoridad:
- Archivo de biblioteca proporcionado por el usuario: DFT-STUDIO_Guion_Definitivo.pdf
- SHA-256: b46a30fe3512b161980c5b2dba415db4efbd8fdc5f553a2e1561cd4d77bf0120
- 30 páginas.
- El catálogo extraído y versionado es production/manim/film_v3_shot_catalog.json.

Estructura del documento:
- Declara seis actos y doce escenas.
- La portada/auditoría declara 36 planos.
- El cuerpo contiene 45 encabezados explícitos PLANO.
- La producción conserva los 45 encabezados; no omite nueve para forzar el total declarado.
- El manifiesto histórico del repositorio contiene otra estructura (41 planos/49 min) y queda como legado, no como autoridad sobre el PDF.
- La estimación central del PDF dice 38:30, pero su tabla de palabras, pausas y transiciones suma aproximadamente 39:03. El minutaje sigue siendo editorialmente estimado hasta cronometrar la locución grabada.

La matriz del corpus y production/manifests/figure_traceability.json gobiernan las etiquetas de evidencia. Diferencia siempre:
- DEMOSTRACIÓN: consecuencia matemática derivada.
- MODELO: simulación o esquema.
- APROXIMACIÓN: reconstrucción/truncamiento con error explícito.
- DATO DEL USUARIO: dato/asset proporcionado por el usuario.
- LAGUNA DEL CORPUS: marco clásico o dato que no está documentado en el corpus.

No inventes resultados experimentales, benchmarks, referencias, archivos ni fuentes primarias. Usa el Nautilus original y sus coordenadas verificables, no una silueta de conveniencia.

## 3. BIBLIA VISUAL OBLIGATORIA

La norma de dirección artística es docs/art_direction/DFT_STUDIO_CINEMATIC_BIBLE_V3.md.

Toda tipografía visible del largometraje debe ser vectorial y compuesta por LaTeX:
- Fórmulas: MathTex.
- Títulos, palabras, encabezados, referencias, marcadores epistemológicos y anotaciones: Tex.
- Ejes, marcas, números, unidades, métricas, leyendas y rótulos: Tex/MathTex.
- Prohibidos para el máster: Pillow ImageFont/default font, ImageDraw text, Matplotlib MathText, etiquetas de sistema, cadenas LaTeX sin componer y texto rasterizado.
- Si una fórmula no cabe, se divide en pasos o se transforma en secuencia; nunca se reduce hasta ser ilegible.

Gramática visual:
- Un sujeto matemático dominante a pantalla completa por plano.
- La matemática es espacio, materia, geometría y movimiento; no un texto colocado junto a una gráfica.
- Prohibidos dashboards persistentes, grillas 2×2, tarjetas y plantilla izquierda-texto/derecha-imagen.
- Alterna ondas, espectros, matrices, geometría compleja, contornos, epiciclos, polos/ceros, regiones ROC, operadores, campos físicos, redes y reconstrucciones.
- Toda curva, campo, matriz, órbita o diagrama debe proceder de una ecuación, modelo, asset o dato rastreable.
- Cámara motivada por la operación: orbit, dolly, tracking, macro, pan, tilt, cambio de focal o pull-back.
- Fondo negro; color semántico: señal plata, frecuencia positiva cian, negativa ámbar, coeficiente oro, reconstrucción verde azulado, residuo/error magenta/carmín.
- Anchos de línea de la Biblia V3: auxiliares 0.45–0.7 px; ejes 0.7–0.9; contexto 0.8–1.1; principal 1.2–1.6; vectores 1.4–1.8; énfasis excepcional ≤2.2 px a 1920×1080.
- Pantalla sin párrafos: solo geometría, símbolos, fórmulas, variables, unidades, métricas y referencias discretas.

## 4. ESTRUCTURA CANÓNICA DE PRODUCCIÓN

El catálogo film_v3_shot_catalog.json preserva:
- 45 IDs de plano, desde 1.1 hasta 12.3.
- Seis actos y doce escenas.
- Texto de locución extraído por plano.
- Tipo de plano, dirección visual, cámara/sonido, página fuente, marcadores de evidencia y duración estimada.

shot_math_v3.json proporciona una expresión TeX de trabajo por cada plano. Audita las convenciones matemáticas y unidades antes del render final; una fórmula en el banco no sustituye la revisión científica.

No confundas el guion con prototipos antiguos:
- Los workprints V2/V3-test tipo dashboard no son referencia estética aprobada.
- El clip Pillow/SceneGraph etiquetado Parseval fue un prototipo técnicamente decodificable, pero el usuario lo rechazó visualmente. Corresponde al contenido del plano 2.3 del PDF, no al 2.2.
- El prototipo Bessel/ortogonalidad solo cubre parcialmente el plano 2.2 y no sustituye el 2.1 de espacios funcionales.
- Ninguno de estos prototipos se cuenta como plano V3 aprobado.

## 5. MOTOR Y RENDER

Motor:
- production/manim/scenes/full_film_v3.py
- production/manim/render_full_film_v3.py
- production/manim/validate_full_film_v3.py

El largometraje se divide en seis renders reanudables, uno por acto. El ensamblador:
1. verifica el catálogo y las fórmulas;
2. renderiza cada acto en 1920×1080/60 fps;
3. reanuda únicamente actos existentes que pasan FFprobe;
4. concatena los seis actos;
5. valida frames, dimensiones, fps y duración;
6. ejecuta decodificación completa;
7. genera contacto de 45 planos, informe, guía de locución, SRT y paquete ZIP.

La optimización debe reducir recomputación y trabajo repetido: precomputación, FFT reutilizable, assets vectoriales, render por acto, caché de escenas seguras y benchmark en hardware idéntico. No sacrifiques calidad tipográfica o matemática para acelerar.

## 6. VOZ, SONIDO Y ENTREGA

La locución del PDF es la guía verbal. No sintetices, clones ni inventes la voz del usuario.
- Entrega narration_es.md y narration_guide.srt con tiempos estimados.
- La grabación humana de voz y el conformado final se mantienen pendientes hasta disponer de la pista real.
- La música procedural de 41 Hz/FM es una pista provisional, no sustituye narración ni mezcla final.

Entregables previstos:
- Máster de imagen: outputs/DFT_STUDIO_V3_FULL_FILM/DFT_STUDIO_V3_PICTURE_MASTER_1080p60.mp4
- Workprint con score y sin voz: outputs/DFT_STUDIO_V3_FULL_FILM/DFT_STUDIO_V3_SCORE_ONLY_WORKPRINT_1080p60.mp4
- Guion de locución y SRT.
- Contact sheet con 45 planos.
- Informe QA y checksums.
- ZIP de producción.

## 7. APROBACIÓN

Un plano solo pasa a aprobado si:
1. La fórmula, hipótesis, dominio, unidades y resultado son correctos.
2. La tipografía está compuesta con TeX y se lee en 1920×1080.
3. No hay clipping, colisiones, fórmulas cortadas, glifos ausentes ni anotaciones ambiguas.
4. La cámara y la geometría explican la operación matemática.
5. El plano mantiene continuidad de color, sonido, escala y narrativa.
6. El vídeo pasa FFprobe y decodificación completa.
7. El contacto es revisado visualmente por una persona.

Decodificación correcta no equivale a aprobación artística. No llames “película terminada” a un picture master sin revisión visual y sin la pista de voz real.

## 8. ESTADO DE ARRANQUE V3

- La implementación fuente de 45 planos está preparada en este branch.
- El renderer final es Manim/TeX; el antiguo renderer Pillow/SceneGraph no se usa como backend final.
- Los seis actos aún deben renderizarse en la estación de trabajo del proyecto.
- Los runners anteriores de GitHub Actions fallaron antes de asignarse; no se declara CI verde.
- El usuario debe ejecutar production/scripts/run_full_film_v3.ps1 desde la raíz del repo y revisar el informe/contact sheet.
- La producción avanza hasta terminar todos los actos; no volver a producir planos aislados de manera que pierdan coherencia con el metraje global.
