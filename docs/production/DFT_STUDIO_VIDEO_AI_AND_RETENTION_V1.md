# DFT-STUDIO V3 — análisis IA del MP4 y ciclo de vida de renders

## Propósito

Esta capa cierra tres fallos de producción que no resolvía el QA técnico anterior:

1. El render debe representar el movimiento matemático escrito en el guion, no limitarse a exportar un MP4 con resolución y FPS correctos.
2. La revisión automatizada debe recibir el MP4 original como vídeo, con contexto completo de plano y timecodes, y no limitarse a una hoja de contacto.
3. Los MP4 intermedios y los renders obsoletos deben retirarse con una política verificable; no se permite borrar por glob indiscriminado.

La película sigue teniendo **45 planos explícitos, 6 actos y 12 escenas**. La discrepancia documental de 36 planos declarados frente a 45 encabezados explícitos se conserva como incidencia de trazabilidad; no se elimina contenido del guion.

## 1. Corrección del plano 3.1

El plano 3.1 demuestra la simetría conjugada de dos fasores:

    z_k(t)=c_ke^{ik\omega_0t}+c_{-k}e^{-ik\omega_0t},
    c_{-k}=\overline{c_k} \Rightarrow z_k(t)\in\mathbb R

La implementación anterior tenía tres defectos:
- imponía un desfase arbitrario de 0.55 rad a los fasores;
- conectaba los extremos de ambos fasores, en vez de representar el vector suma desde el origen;
- no creaba un marcador amarillo vinculado al extremo de la resultante.

La nueva construcción usa:

    v_plus  = r * [cos(theta),  sin(theta)]
    v_minus = r_minus * [cos(theta), -sin(theta)]
    z       = v_plus + v_minus

Durante la fase conjugada, r_minus = r, por lo que la componente imaginaria se cancela y el marcador amarillo se desplaza sobre el eje real. En la segunda fase, la amplitud negativa se reduce suavemente: la órbita pasa a ser elíptica. La guía circular se dimensiona con el radio real de los fasores y no con un círculo sobredimensionado.

La dirección de cámara del catálogo se ha corregido: plano complejo 2D ortogonal, acercamiento suave y seguimiento del marcador; no se fuerza una inclinación de perspectiva de 35 grados sobre ejes que deben conservar su geometría.

## 2. Proveedor de IA: MP4 original

Módulo: production/cinematic_qa/providers/gemini_video.py

El proveedor:
- sube el archivo de entrada original mediante Gemini Files API con MIME video/mp4;
- espera a que el recurso remoto esté en estado ACTIVE;
- pasa la referencia de vídeo a Gemini 3.8 Flash con media_processing=AGENTIC (configurable como STATIC);
- utiliza salida JSON y revisión por plano;
- solicita hallazgos con severidad, código, ID de plano, intervalo temporal, evidencia visible, expectativa del guion, recomendación y confianza;
- borra el recurso remoto tras el análisis, con limpieza adicional best-effort ante excepciones;
- no transforma la entrada en contact sheets, ni las utiliza como sustituto del vídeo.

La petición incorpora el contexto del proyecto:
- fuente de verdad y política de validación matemática;
- acto, escena, plano y rango temporal;
- familia visual, intención visual y dirección de cámara;
- extracto de pantalla y fórmula LaTeX;
- narración en español, página del PDF y etiquetas de evidencia;
- métricas nativas de movimiento calculadas por OpenCV;
- limitación explícita: el catálogo de fórmulas es un borrador de trabajo hasta la revisión documental plano por plano.

El modelo debe revisar todos los planos y declarar cobertura desde el primer timecode hasta el final. El validador rechaza IDs de plano omitidos, duplicados, timestamps fuera de rango, decisiones no admitidas o una declaración de cobertura incompleta.

### Qué puede y qué no puede certificar

Gemini ve el vídeo como vídeo. En modo AGENTIC puede solicitar segmentos relevantes durante el análisis; en modo STATIC, la documentación del proveedor describe muestreo de fotogramas por defecto a 1 FPS. Por eso el modelo no sustituye el análisis local de movimiento a 60 FPS ni garantiza observar todos los eventos sub-segundo.

La revisión IA evalúa correspondencia visual, continuidad, legibilidad y movimiento observable. **No demuestra teoremas ni certifica la corrección matemática de una fórmula.** OpenCV sigue midiendo la actividad temporal; FFmpeg/FFprobe siguen verificando decodificación y características del medio. No se fabrica una puntuación cinematográfica universal.

### Instalación y configuración en Windows PowerShell

Dentro del repositorio y con .venv activo:

    python -m pip install -e ".[cinematic-ai]"

Configura GEMINI_API_KEY en las variables de entorno de Windows o en la sesión actual de PowerShell. No la escribas en el repositorio, en archivos .env versionados, ni en un YAML.

Comprueba la instalación:

    python -m production.cinematic_qa.cli doctor --profile production/cinematic_qa/profiles/preview.json

El diagnóstico informa si el SDK está instalado, si la variable de clave existe, qué modelo se usará y qué modo de vídeo se ha configurado. No imprime la clave.

### Revisión manual de un MP4 ya renderizado

    python -m production.cinematic_qa.cli evaluate --video outputs/DFT_STUDIO_V3_FULL_FILM/acts/DFT_STUDIO_V3_ACT_01_PREVIEW_1080p60.mp4 --timing-mode preview --act 1 --profile production/cinematic_qa/profiles/preview.json

Resultados:
- qa/cinematic/CINEMATIC_QA_REPORT.json
- qa/cinematic/CINEMATIC_QA_SCORECARD.md
- qa/cinematic/providers/gemini_video/GEMINI_FULL_VIDEO_REVIEW.json

El reporte registra el SHA-256 del MP4 que se analizó. Así se puede comprobar que la revisión corresponde al archivo concreto y no a otro render con el mismo nombre.

## 3. Integración en el renderizador

production/manim/render_full_film_v3.py ejecuta ahora QA después de un render individual de acto:
- --act N --preview usa el perfil preview y evalúa el MP4 generado;
- el análisis Gemini es obligatorio en previews, render_gate y release; si faltan el SDK, la clave API o el PDF fuente verificado, el gate falla y no informa PASS;
- el render de la película completa utiliza render_gate.json, donde Gemini está marcado como requerido;
- la ausencia de SDK, clave o respuesta válida hace fallar el gate de entrega, en vez de etiquetar falsamente el archivo como revisado por IA.

Ejemplo de render preview:

    .\production\scripts\run_full_film_v3.ps1 -Act 1 -Preview

No se recomienda renderizar los actos II–VI antes de comprobar el nuevo MP4 del Acto I.

## 4. Retención y retirada segura de MP4

Módulo: production/cinematic_qa/video_retention.py

### Retirada automática permitida

Solo se pueden retirar automáticamente MP4 que estén dentro de directorios de trabajo Manim reconocidos (outputs/.../manim_media/act_XX...) y cuando se cumplan ambas condiciones:
1. existe el MP4 canónico del acto en acts/;
2. su sidecar .render.json existe y el SHA-256 del MP4 canónico coincide con el registrado.

Se eliminan únicamente los MP4 intermedios del directorio administrado. Los PNG, SVG, logs y otros recursos de depuración no se borran por esta regla.

### Retirada explícita de otros renders obsoletos

Los MP4 antiguos fuera de manim_media nunca se infieren obsoletos por el nombre. Primero se registra el archivo exacto y su hash:

    python -m production.cinematic_qa.cli retire-video --root outputs/DFT_STUDIO_V3_FULL_FILM --video acts/DFT_STUDIO_V3_ACT_01_PREVIEW_ANTERIOR.mp4 --reason "Sustituido por el preview corregido del plano 3.1"

Esto registra el archivo, pero **no lo autoriza para borrado**. Tras revisar el manifiesto, se registra la aprobación explícita:

    python -m production.cinematic_qa.cli retire-video --root outputs/DFT_STUDIO_V3_FULL_FILM --video acts/DFT_STUDIO_V3_ACT_01_PREVIEW_ANTERIOR.mp4 --reason "Sustituido por el preview corregido del plano 3.1" --approve-deletion

Plan en seco:

    python -m production.cinematic_qa.cli cleanup-videos --root outputs/DFT_STUDIO_V3_FULL_FILM

Aplicación:

    python -m production.cinematic_qa.cli cleanup-videos --root outputs/DFT_STUDIO_V3_FULL_FILM --apply

Cada ejecución escribe qa/VIDEO_CLEANUP_REPORT.json. La eliminación vuelve a comprobar SHA-256 justo antes de borrar. Si el contenido cambió, el archivo se conserva. Las rutas fuera del root, los symlinks, los vídeos de referencia y los archivos no clasificados se conservan.

Los renders canónicos —actos, picture master y score-only workprint— no se eliminan automáticamente. El render nuevo sustituye el mismo artefacto canónico tras pasar sus validaciones; no se conserva una copia silenciosa del MP4 defectuoso.

## 5. Decisiones de calidad y orden de producción

1. Corregir y renderizar Acto I.
2. Ejecutar QA nativo y análisis Gemini sobre el MP4 original.
3. Revisar los hallazgos temporizados; corregir el código de escena, no los umbrales para esconder alertas.
4. Retirar los intermediarios validados y registrar cualquier MP4 legado que deba eliminarse explícitamente.
5. Solo entonces continuar con los actos siguientes.
6. Para el máster final, exigir el provider Gemini, QA nativo, revisión CineTech humana y revisión de locución por separado.

Los hallazgos de IA son evidencia para revisión, no autoridad incuestionable. Un blocker de confianza >= 0.75 detiene el gate; un hallazgo MAJOR solo lo bloquea con confianza >= 0.90; los demás se conservan como advertencias. El informe conserva severidad, confianza, timecode y recomendación originales.

## 6. Privacidad, credenciales y coste

El modo Gemini transmite el MP4 original a la API externa de Google para inferencia. La integración solicita borrar el archivo remoto al terminar, pero eso no equivale a que el contenido nunca haya salido del equipo local. No ejecutes este provider sobre material que no estés autorizado a enviar a ese servicio.

La dependencia es opcional: google-genai>=2.0,<3. El render matemático y las pruebas deterministas no necesitan instalar el SDK de Gemini. El consumo, cuotas y coste dependen del tamaño/duración del MP4, del modelo y del tipo de cuenta/API.

## 7. Estado de validación

La CI valida contratos, contexto, validación de salida y protección de borrado mediante pruebas deterministas. El análisis Gemini real requiere una clave API y un MP4 local; no se simula en CI ni se declara PASS sin una respuesta real del proveedor.

## 8. Guion PDF original como contexto obligatorio

El repositorio no versiona el PDF fuente por separado. El catálogo referencia el archivo:

- Nombre: DFT-STUDIO_Guion_Definitivo.pdf
- Páginas: 30
- SHA-256 esperado: b46a30fe3512b161980c5b2dba415db4efbd8fdc5f553a2e1561cd4d77bf0120
- Estructura documental declarada: 6 actos, 12 escenas, 36 planos; el propio texto contiene 45 encabezados explícitos PLANO. La implementación preserva los 45 y no elimina nueve planos para forzar concordancia con la portada.

Los perfiles preview, render_gate y release requieren el PDF original y la clave Gemini. Configura las variables locales en Windows PowerShell:

    $env:DFT_STUDIO_SOURCE_PDF = "C:\\ruta\\a\\DFT-STUDIO_Guion_Definitivo.pdf"
    $env:GEMINI_API_KEY = "TU_CLAVE"

La capa calcula SHA-256 antes de subir el PDF y rechaza cualquier versión que no coincida con el hash del catálogo. Gemini recibe dos archivos independientes:

1. MP4 original (video/mp4), evidencia visual y temporal que debe revisar.
2. Guion PDF original (application/pdf), especificación autoritativa de planos, geometría, fórmula, narración y dirección cinematográfica.

El JSON derivado del catálogo y de las 45 fórmulas LaTeX también se incorpora al prompt. Las 57 fuentes científicas citadas por el guion no están empaquetadas individualmente en el repositorio; el prompt prohíbe afirmar que el modelo las ha leído.

Para obtener el PDF, colócalo en una ruta local que puedas conservar. No se sube al repositorio GitHub. Diagnóstico:

    python -m production.cinematic_qa.cli doctor --profile production/cinematic_qa/profiles/preview.json --strict

La salida muestra si SDK, API key y PDF están disponibles, y si el SHA-256 del PDF coincide con el catálogo. Nunca imprime la clave.

## 9. Modos de comprensión de vídeo y muestreo local

El perfil intenta primero AGENTIC y hace fallback a STATIC si la llamada, la generación JSON o la validación de cobertura fallan. El resultado registra el modo realmente utilizado, los modos intentados y la causa del fallback.

- AGENTIC: navegación dinámica de la línea temporal por el modelo; es el modo preferido para analizar eventos y movimientos.
- STATIC: procesamiento fijo a 1 FPS; es el fallback y puede omitir movimientos rápidos.
- OpenCV/Farneback: análisis local independiente a 4 Hz (intervalo de 0,25 s) en los perfiles del proyecto. Es complementario, no una inspección de todos los 60 fotogramas por segundo.

La cobertura temporal exigida por el contrato es una declaración del modelo validada contra los límites de cada plano. No es una prueba criptográfica de que el modelo observó cada frame. El MP4 permanece como evidencia principal y las limitaciones de muestreo se registran en el informe.
