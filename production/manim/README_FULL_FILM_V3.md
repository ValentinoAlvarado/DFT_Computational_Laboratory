# DFT-STUDIO V3 — producción integral

## Fuentes y criterio editorial

El guion fuente es DFT-STUDIO_Guion_Definitivo.pdf. Contiene seis actos y doce escenas. Aunque su portada/auditoría declara 36 planos, el cuerpo contiene 45 encabezados PLANO; los 45 se conservan en production/manim/film_v3_shot_catalog.json. No se eliminan nueve planos para forzar la cifra declarada.

El metraje final no se fija por un cronograma legado. El PDF estima unas 6030 palabras; su cálculo de 165 palabras/minuto, pausas y transiciones presenta una discrepancia menor. Los tiempos son estimados hasta grabar y cronometrar la voz real.

## Estándar visual

La Biblia de dirección es docs/art_direction/DFT_STUDIO_CINEMATIC_BIBLE_V3.md.

El único contenido tipográfico del máster son ecuaciones y operadores matemáticos vectoriales mediante Manim MathTex/LaTeX. No aparecen títulos editoriales, etiquetas, subtítulos ni párrafos. No se usa Pillow, ImageFont, Matplotlib MathText ni cadenas ASCII para fórmulas.

Cada plano presenta un sujeto matemático a pantalla completa, con geometría derivada de ecuaciones/operadores/datos y cámara motivada. No hay dashboard permanente, mosaico 2×2 ni plantilla izquierda/derecha.

## Geometría compleja 4D y transformadas

Cada uno de los 45 planos usa el mismo motor matemático animado. Para una
coordenada compleja z = x + iy, el campo se eleva a:

X(z,t) = [Re(z), Im(z), Re(F(z,t)), Im(F(z,t))]^T ∈ R⁴

El tiempo t ∈ [0,1] gobierna la señal y una rotación Q(τ(t)) ∈ SO(4) construida
mediante rotaciones de Givens. Cada familia usa un reloj τ(t) monótono propio:
armónico, chirp, exponencial, logístico, gaussiano, cuasiperiódico o fractal. La composición muestra tres vistas sincronizadas:

- Π₄→₂ Q(t) X: proyección oblicua 4D a 2D.
- Πₓᵧ X: plano complejo de entrada.
- ΠReF,ImF X: plano complejo de salida.

Las matrices de proyección tienen filas ortonormales. No se deforman los ejes
independientemente ni se compensan desplazamientos mediante correcciones
visuales. La fase de F controla el matiz cíclico; su magnitud logarítmica
controla la luminancia. ContourPy extrae curvas de nivel de log(1+|F|) y de la
textura de escape de Julia; las mismas isolíneas se interpolan y trazan sobre
la superficie 3D y sobre las dos proyecciones 2D.

La señal x[n] se transforma mediante la TDF:

X[k] = (1/N) Σₙ₌₀ᴺ⁻¹ x[n] exp(−i 2πkn/N)

y se evalúa en el plano complejo mediante la TZ:

X(q) = Σₙ₌₀ᴺ⁻¹ x[n] q⁻ⁿ,  q = exp(z)

Sobre las raíces N-ésimas de la unidad, la TZ coincide con la TDF no normalizada.
Esta identidad, la reconstrucción IDFT, la ortogonalidad QᵀQ = I, det(Q) = 1
y las proyecciones se verifican numéricamente antes de renderizar cualquier acto.

## Bibliotecas científicas

- NumPy: álgebra lineal, arrays complejos, TDF/IDFT y rotaciones de Givens.
- Leyes temporales: relojes monótonos armónicos, chirp, exponenciales, logísticos,
  pulsos gaussianos, cuasiperiódicos y Weierstrass; cada familia tiene su perfil.
- SciPy: funciones especiales complejas y muestreo cuasi-Monte Carlo Sobol.
- SymPy: expresiones exactas, residuos y compilación NumPy de modelos.
- Matplotlib: mapas cíclicos de fase y coloración del dominio complejo.
- ContourPy: isolíneas de magnitud logarítmica y niveles de escape fractal, con
  máscaras de singularidades y contornos interpolados sobre la misma malla.
- Manim: mallas vectoriales, operadores matemáticos y animación.
- OpenCV/FFmpeg: decodificación y métricas de movimiento por plano.

No se añade una segunda biblioteca de render 3D: la proyección 4D se calcula
explícitamente mediante álgebra lineal y se compone en Manim. El máster no muestra títulos, número de plano, página del PDF, evidencia
editorial ni subtítulos: solo la ecuación fuente y operadores matemáticos.

La prueba global genera el reporte
outputs/DFT_STUDIO_V3_FULL_FILM/qa/math_geometry/COMPLEX_4D_PROJECTION_VALIDATION.json
y bloquea el render si falla cualquier plano o instante de validación.

Instalación en el entorno existente:

    uv sync --active --extra dev --extra cinema --extra scientific

## Arquitectura

- film_v3_shot_catalog.json: 45 planos y locuciones del guion.
- shot_math_v3.json: banco de fórmulas TeX por plano.
- scenes/full_film_v3.py: seis escenas Manim, una por acto.
- render_full_film_v3.py: render por acto, reanudación, ensamblaje, SRT, score provisional, contacto y paquete ZIP.
- validate_full_film_v3.py: preflight de estructura, assets y política tipográfica.
- tests/production/test_full_film_v3_manifest.py: pruebas del catálogo y la política Tex/MathTex.
- production/scripts/run_full_film_v3.ps1: launcher de Windows que reutiliza el .venv existente.

## Windows / PyCharm

En la rama production/v4-act-i-math-render-gate, desde la raíz del repositorio:

```powershell
git fetch origin
git switch production/v4-act-i-math-render-gate
git pull --ff-only
.\production\scripts\run_full_film_v3.ps1
```

El launcher comprueba el branch, el intérprete actual, FFmpeg/FFprobe, LaTeX/dvisvgm y Manim. Si faltan dependencias, llama al instalador existente, que reutiliza el .venv y no crea ni sustituye entornos virtuales.

Para ejecutar un acto de diagnóstico:

```powershell
.\production\scripts\run_full_film_v3.ps1 -Act 1
```

Para revisar ritmo y composición sin esperar el tiempo de locución, genera un **preview visual** independiente (14 s por plano). No sobrescribe el máster temporizado:

```powershell
.\production\scripts\run_full_film_v3.ps1 -Act 1 -Preview
```

El preview se guarda como `outputs/DFT_STUDIO_V3_FULL_FILM/acts/DFT_STUDIO_V3_ACT_01_PREVIEW_1080p60.mp4`. El parámetro visual evoluciona durante todo el plano; no se detiene tras unos segundos para dejar una imagen fija. El render normal conserva las duraciones estimadas del guion para la futura locución.

Para rehacer todos los actos y no reutilizar renders válidos:

```powershell
.\production\scripts\run_full_film_v3.ps1 -Force
```


## Control de calidad cinematográfica obligatorio

El ensamblado del máster ejecuta production/cinematic_qa antes de conformar la
pista musical y crear el paquete de entrega. El gate render_gate comprueba
integridad, decodificación y movimiento por plano; si falla, el empaquetado se
detiene. También genera el scorecard y el paquete de revisión CineTech para los
45 planos.

Consulta docs/production/DFT_STUDIO_CINEMATIC_QA_ARCHITECTURE.md para configurar
VBench y DOVER en entornos separados, ejecutar VMAF con una referencia y
completar la revisión de siete dimensiones.

El gate nativo del render no equivale a la aprobación editorial. Para la
aprobación final usa el perfil release.json junto con la revisión CineTech
completa; este perfil exige evidencia y timecodes para los siete criterios de
cada plano.

## Salidas

- outputs/DFT_STUDIO_V3_FULL_FILM/DFT_STUDIO_V3_PICTURE_MASTER_1080p60.mp4
- outputs/DFT_STUDIO_V3_FULL_FILM/DFT_STUDIO_V3_SCORE_ONLY_WORKPRINT_1080p60.mp4 (pista musical provisional; sin voz)
- outputs/DFT_STUDIO_V3_FULL_FILM/audio/DFT_STUDIO_V3_NARRATION_ES.md
- outputs/DFT_STUDIO_V3_FULL_FILM/audio/DFT_STUDIO_V3_NARRATION_GUIDE.srt
- outputs/DFT_STUDIO_V3_FULL_FILM/qa/DFT_STUDIO_V3_FULL_FILM_CONTACT_SHEET.jpg
- outputs/DFT_STUDIO_V3_FULL_FILM/DFT_STUDIO_V3_FULL_FILM_DELIVERY_PACKAGE.zip

La locución humana no se sintetiza. El guía Markdown/SRT se prepara para la grabación real. El picture master, aunque se decodifique correctamente, requiere inspección visual de los 45 planos. La voz y mezcla final siguen pendientes.

## Estado de partida

El paquete fuente V3 está preparado y versionado; el render completo todavía no ha sido ejecutado. GitHub Actions presentó fallos de asignación de runner en intentos anteriores. El flujo local Windows es la ruta principal; existe un workflow manual opcional para un runner alojado.